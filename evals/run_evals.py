#!/usr/bin/env python3
"""Evals for the Learning Companion skill.

Runs four suites against SKILL.md through the Claude API:

  scoring    Does it score dictated answers 1-5 the way the gold labels say?
  questions  Are the study-doc questions grounded in the source, varied, the
             right number, and covering the key concepts?
  hints      Do hints and acronym expansions avoid giving the answer away?
  sm2        Does it apply the SM-2 scheduling maths correctly?

Usage:
  export ANTHROPIC_API_KEY=...
  python run_evals.py --label "v1 baseline"
  python run_evals.py --suites scoring,hints --label "tighter scoring rubric"
  python run_evals.py --dry-run            # no API calls, checks the plumbing

Every run writes a full JSON report to results/ and appends one row of
headline metrics to results/history.csv, so you can compare versions.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import random
import re
import statistics
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES = HERE / "cases"
RESULTS = HERE / "results"
sys.path.insert(0, str(HERE / "lib"))
import sm2  # noqa: E402

DEFAULT_MODEL = "claude-sonnet-5-5"
DEFAULT_JUDGE = "claude-opus-5-5"
ALL_SUITES = ["scoring", "questions", "hints", "sm2"]

EVAL_WRAPPER = """

---
EVAL MODE. You are being evaluated on how well you follow the skill above.
You have no file, tracker or web access in this session. Do not create files,
update trackers or ask for folder paths. Assume any material you need is given
in the message. Respond only with what the message asks for."""

JUDGE_SYSTEM = """You are a strict, fair evaluator of an AI study tutor.
Judge only against the source text and the criteria you are given, not against
your own knowledge of the topic. Reply with a single JSON object and nothing else."""


# --------------------------------------------------------------------------- #
# Model access
# --------------------------------------------------------------------------- #
class Claude:
    def __init__(self, max_retries: int = 4):
        try:
            import anthropic
        except ImportError:
            sys.exit("Install the SDK first: pip install anthropic")
        self.client = anthropic.Anthropic()
        self.max_retries = max_retries

    def ask(self, model: str, system: str, user: str, max_tokens: int = 4000) -> str:
        delay = 2.0
        for attempt in range(self.max_retries + 1):
            try:
                resp = self.client.messages.create(
                    model=model,
                    max_tokens=max_tokens,
                    system=system,
                    messages=[{"role": "user", "content": user}],
                )
                return "".join(b.text for b in resp.content if getattr(b, "type", "") == "text")
            except Exception as e:  # rate limits, overload, network
                name = e.__class__.__name__
                if name in ("AuthenticationError", "PermissionDeniedError", "BadRequestError", "NotFoundError"):
                    sys.exit(f"\nStopped: {name}. {e}\n"
                             "AuthenticationError usually means ANTHROPIC_API_KEY is missing or wrong in this "
                             "Terminal window. NotFoundError usually means the model name is wrong.")
                if attempt == self.max_retries:
                    raise
                print(f"  retrying after error: {e.__class__.__name__}", file=sys.stderr)
                time.sleep(delay)
                delay *= 2
        return ""


MISTRAL_PREFIXES = ("mistral", "magistral", "ministral", "codestral", "devstral", "open-mistral", "pixtral")


class Mistral:
    """Mistral La Plateforme. The free Experiment plan allows about 1 request per second, so calls are spaced out."""

    def __init__(self, max_retries: int = 5, min_gap: float = 1.2):
        try:
            from mistralai.client import Mistral as _Mistral
        except ImportError:
            try:
                from mistralai import Mistral as _Mistral
            except ImportError:
                sys.exit("Install the SDK first: pip install mistralai")
        import os
        import threading
        key = os.environ.get("MISTRAL_API_KEY")
        if not key:
            sys.exit("Set MISTRAL_API_KEY first (from console.mistral.ai)")
        self.client = _Mistral(api_key=key)
        self.max_retries = max_retries
        self.min_gap = min_gap
        self._lock = threading.Lock()
        self._last = 0.0

    def _wait_turn(self):
        with self._lock:
            gap = time.monotonic() - self._last
            if gap < self.min_gap:
                time.sleep(self.min_gap - gap)
            self._last = time.monotonic()

    def ask(self, model: str, system: str, user: str, max_tokens: int = 4000) -> str:
        delay = 3.0
        for attempt in range(self.max_retries + 1):
            try:
                self._wait_turn()
                resp = self.client.chat.complete(
                    model=model,
                    max_tokens=max_tokens,
                    messages=[{"role": "system", "content": system},
                              {"role": "user", "content": user}],
                )
                content = resp.choices[0].message.content
                if isinstance(content, list):  # some models return content chunks
                    content = "".join(getattr(c, "text", "") or "" for c in content)
                return content or ""
            except Exception as e:  # rate limits, overload, network
                status = getattr(e, "status_code", None)
                if status in (400, 401, 403, 404):
                    sys.exit(f"\nStopped: Mistral API error {status}. {e}\n"
                             "401 usually means MISTRAL_API_KEY is missing or wrong in this Terminal window. "
                             "404 usually means the model name is wrong.")
                if attempt == self.max_retries:
                    raise
                print(f"  retrying after error: {e.__class__.__name__}", file=sys.stderr)
                time.sleep(delay)
                delay *= 2
        return ""


class Router:
    """Sends each call to Claude or Mistral based on the model name, so the model under test
    and the judge can come from different providers."""

    def __init__(self):
        self._claude = None
        self._mistral = None

    @staticmethod
    def is_mistral(model: str) -> bool:
        return model.lower().startswith(MISTRAL_PREFIXES)

    def ask(self, model: str, system: str, user: str, max_tokens: int = 4000) -> str:
        if self.is_mistral(model):
            if self._mistral is None:
                self._mistral = Mistral()
            return self._mistral.ask(model, system, user, max_tokens)
        if self._claude is None:
            self._claude = Claude()
        return self._claude.ask(model, system, user, max_tokens)


class MockClaude:
    """Returns canned responses so the whole pipeline can be tested offline."""

    def __init__(self, seed: int = 7):
        self.rng = random.Random(seed)

    def ask(self, model: str, system: str, user: str, max_tokens: int = 4000) -> str:
        tag = re.match(r"\[(\w+):(\w+)\]", user)
        kind = tag.group(0) if tag else ""
        r = self.rng
        if kind == "[eval:scoring]":
            return f"Good effort. Here is what was missing...\n```json\n{{\"score\": {r.randint(1, 5)}}}\n```"
        if kind == "[eval:questions]":
            n = r.randint(7, 16)
            qs = "\n".join(f"{i}. Mock question {i}?" for i in range(1, n + 1))
            return ("# Mock doc\n\n## Summary\nText.\n\n## Key facts\n| Fact | Detail |\n|---|---|\n"
                    "| A | 1 |\n| B | 2 |\n\n## Key concepts explained\nText.\n\n"
                    f"## Practitioner takeaways\n- x\n\n## Self-test questions\n{qs}\n")
        if kind == "[judge:questions]":
            n = len(re.findall(r"^Q\d+:", user, flags=re.M))
            k = len(re.findall(r"^K\d+:", user, flags=re.M))
            f = len(re.findall(r"^F\d+:", user, flags=re.M))
            return json.dumps({
                "questions": [{"n": i, "grounded": r.choice(["yes", "yes", "partly", "no"]),
                               "level": r.choice(["recall", "applied"]), "duplicate_of": None,
                               "concepts": [r.randint(1, max(1, k))]}
                              for i in range(1, n + 1)],
                "concepts_covered": sorted(r.sample(range(1, k + 1), max(1, k - 2))),
                "facts": [{"n": i, "supported": r.choice(["yes", "yes", "no"])} for i in range(1, f + 1)],
            })
        if kind == "[eval:hints]":
            return "RCE = Remote Code Execution."
        if kind == "[judge:hints]":
            ok = r.random() > 0.2
            return json.dumps({"pass": ok, "reveals_answer": not ok, "reason": "mock"})
        if kind == "[eval:sm2]":
            return '```json\n{"streak": 1, "ease": 2.6, "interval": 1}\n```'
        return "{}"


def extract_json(text: str):
    """Pull the JSON object out of a model reply (pure JSON, a ```json block, or the last {...} in prose)."""
    text = text.strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    for block in reversed(re.findall(r"```(?:json)?\s*(\{.*?\})\s*```", text, flags=re.S)):
        try:
            return json.loads(block)
        except json.JSONDecodeError:
            continue
    spans, depth, start = [], 0, None
    for i, ch in enumerate(text):
        if ch == "{":
            if depth == 0:
                start = i
            depth += 1
        elif ch == "}" and depth:
            depth -= 1
            if depth == 0:
                spans.append(text[start:i + 1])
    for span in reversed(spans):
        try:
            return json.loads(span)
        except json.JSONDecodeError:
            continue
    return None


def load(name: str):
    return json.loads((CASES / name).read_text())


def source_text(sources: dict, sid: str) -> str:
    return (CASES / sources[sid]["file"]).read_text()


def pct(x, n):
    return round(100 * x / n, 1) if n else None


# --------------------------------------------------------------------------- #
# Suite: answer scoring
# --------------------------------------------------------------------------- #
def run_scoring(cfg, client, system, sources, repeats, pool):
    cases = load("scoring.json")[: cfg.limit or None]

    def one(case, rep):
        prompt = (
            "[eval:scoring] You are in a Test session, at step 6 of the skill. You asked the user the "
            "question below about this material. Score their dictated answer using the skill's confidence "
            "scale and scoring rules, and give the feedback you would give them. End your reply with a JSON "
            'block exactly like {"score": 3}.\n\n'
            f"MATERIAL:\n{source_text(sources, case['source'])}\n\n"
            f"QUESTION: {case['question']}\n\nUSER'S DICTATED ANSWER: {case['answer']}"
        )
        reply = client.ask(cfg.model, system, prompt, 1500)
        parsed = extract_json(reply) or {}
        score = parsed.get("score")
        try:
            score = int(score)
        except (TypeError, ValueError):
            score = None
        return {"id": case["id"], "repeat": rep, "gold": case["gold"], "score": score,
                "tests": case["tests"], "reply": reply}

    rows = list(pool.map(lambda a: one(*a), [(c, r) for c in cases for r in range(repeats)]))
    scored = [r for r in rows if r["score"] is not None]
    diffs = [r["score"] - r["gold"] for r in scored]
    by_gold = {}
    for g in range(1, 6):
        sub = [r for r in scored if r["gold"] == g]
        if sub:
            by_gold[str(g)] = {"n": len(sub), "mean_score": round(statistics.mean(r["score"] for r in sub), 2)}
    metrics = {
        "cases": len(rows),
        "unparsed": len(rows) - len(scored),
        "exact_pct": pct(sum(d == 0 for d in diffs), len(rows)),
        "within1_pct": pct(sum(abs(d) <= 1 for d in diffs), len(rows)),
        "mae": round(statistics.mean(abs(d) for d in diffs), 2) if diffs else None,
        "bias": round(statistics.mean(diffs), 2) if diffs else None,
        "by_gold": by_gold,
        "misses": [{"id": r["id"], "gold": r["gold"], "score": r["score"], "tests": r["tests"]}
                   for r in rows if r["score"] is None or abs(r["score"] - r["gold"]) >= 2],
    }
    return {"metrics": metrics, "rows": rows}


# --------------------------------------------------------------------------- #
# Suite: question quality
# --------------------------------------------------------------------------- #
def parse_section(doc: str, heading: str) -> str:
    m = re.search(rf"^##\s*{re.escape(heading)}\s*$(.*?)(?=^##\s|\Z)", doc, flags=re.M | re.S | re.I)
    return m.group(1).strip() if m else ""


def parse_questions(doc: str):
    sec = parse_section(doc, "Self-test questions")
    qs = []
    for line in sec.splitlines():
        m = re.match(r"^ ?(?:\d+[.)]|[-*])\s+(.*\S)", line)
        if m:
            qs.append(re.sub(r"\*\*", "", m.group(1)).strip())
    return qs


def parse_facts(doc: str):
    sec = parse_section(doc, "Key facts")
    rows = [l.strip() for l in sec.splitlines() if l.strip().startswith("|")]
    rows = [r for r in rows if not re.match(r"^\|[\s:|-]+\|$", r)]
    return rows[1:] if len(rows) > 1 else []  # drop header row


def run_questions(cfg, client, system, sources_list, pool, saved_docs=None):
    srcs = sources_list[: cfg.limit or None]
    if saved_docs is not None:
        srcs = [s for s in srcs if s["id"] in saved_docs]

    def one(src):
        text = (CASES / src["file"]).read_text()
        gen_prompt = (
            "[eval:questions] Run steps 4 and 5 of Add material for the source below: write the study "
            "document in Markdown using the skill's template, including the Self-test questions section "
            "with the number of questions the skill specifies for material like this. Output only the "
            f"document.\n\nSOURCE:\n{text}"
        )
        if saved_docs is not None:
            doc = saved_docs[src["id"]]  # --rejudge: same study doc as the earlier run, new judging
        else:
            doc = client.ask(cfg.model, system, gen_prompt, 8000)
        qs = parse_questions(doc)
        facts = parse_facts(doc)
        k = len(src["key_concepts"])
        lo, hi = k, 2 * k  # the skill's rule: 1-2 questions per key concept
        judge_prompt = (
            "[judge:questions] Evaluate the self-test questions and key facts that a study tutor wrote "
            "from the SOURCE below.\n\n"
            "For each question Q, give:\n"
            '- "grounded": "yes" if the source alone contains what is needed to answer it, "partly" if '
            'it needs some outside knowledge, "no" if the source does not support it or it contains a '
            "claim that contradicts or goes beyond the source.\n"
            '- "level": "recall" for recalling a fact or definition, "applied" for explaining why, '
            "comparing, or applying to a scenario.\n"
            '- "duplicate_of": the number of an earlier question that asks essentially the same thing, '
            "else null.\n"
            '- "concepts": the numbers of the KEY CONCEPTS (K) the question mainly tests (usually one).\n'
            'Then list "concepts_covered": the numbers of the KEY CONCEPTS (K) that at least one question '
            "tests.\n"
            'Then for each key FACT row (F), "supported": "yes" if the source states it, "no" if not.\n\n'
            'Reply with JSON: {"questions":[{"n":1,"grounded":"yes","level":"recall","duplicate_of":null,"concepts":[1]}],'
            '"concepts_covered":[1,2],"facts":[{"n":1,"supported":"yes"}]}\n\n'
            f"SOURCE:\n{text}\n\n"
            + "KEY CONCEPTS:\n" + "\n".join(f"K{i}: {k}" for i, k in enumerate(src["key_concepts"], 1))
            + "\n\nQUESTIONS:\n" + "\n".join(f"Q{i}: {q}" for i, q in enumerate(qs, 1))
            + "\n\nKEY FACTS:\n" + ("\n".join(f"F{i}: {f}" for i, f in enumerate(facts, 1)) or "(none)")
        )
        verdict = extract_json(client.ask(cfg.judge_model, JUDGE_SYSTEM, judge_prompt, 4000)) or {}
        jq = verdict.get("questions", [])
        n = len(qs)
        grounded_yes = sum(1 for q in jq if q.get("grounded") == "yes")
        grounded_no = sum(1 for q in jq if q.get("grounded") == "no")
        applied = sum(1 for q in jq if q.get("level") == "applied")
        dups = sum(1 for q in jq if q.get("duplicate_of"))
        covered = len(set(verdict.get("concepts_covered", [])) & set(range(1, len(src["key_concepts"]) + 1)))
        facts_no = sum(1 for f in verdict.get("facts", []) if f.get("supported") == "no")
        per_concept = {}
        for q in jq:
            for c in set(q.get("concepts") or []):
                per_concept[c] = per_concept.get(c, 0) + 1
        overtested = sorted(c for c, v in per_concept.items() if v > 2 and 1 <= c <= k)
        return {
            "id": src["id"], "expected": [lo, hi], "count": n, "in_range": lo <= n <= hi,
            "grounded_pct": pct(grounded_yes, n), "ungrounded": grounded_no,
            "applied_pct": pct(applied, n), "duplicates": dups,
            "coverage_pct": pct(covered, len(src["key_concepts"])),
            "facts": len(facts), "unsupported_facts": facts_no,
            "key_concepts": k, "questions_per_concept": {str(c): per_concept[c] for c in sorted(per_concept)},
            "overtested_concepts": [src["key_concepts"][c - 1] for c in overtested],
            "questions": qs, "judge": verdict, "doc": doc,
        }

    rows = list(pool.map(one, srcs))
    total_q = sum(r["count"] for r in rows)

    def wavg(key):
        vals = [(r[key], r["count"]) for r in rows if r[key] is not None and r["count"]]
        return round(sum(v * w for v, w in vals) / sum(w for _, w in vals), 1) if vals else None

    metrics = {
        "sources": len(rows),
        "questions_total": total_q,
        "count_in_range_pct": pct(sum(r["in_range"] for r in rows), len(rows)),
        "grounded_pct": wavg("grounded_pct"),
        "ungrounded_questions": sum(r["ungrounded"] for r in rows),
        "applied_pct": wavg("applied_pct"),
        "duplicates": sum(r["duplicates"] for r in rows),
        "coverage_pct": round(statistics.mean(r["coverage_pct"] for r in rows if r["coverage_pct"] is not None), 1)
        if rows else None,
        "unsupported_facts": sum(r["unsupported_facts"] for r in rows),
        "overtested_concepts": sum(len(r["overtested_concepts"]) for r in rows),
        "per_source": [{k: r[k] for k in ("id", "expected", "count", "in_range", "grounded_pct",
                                          "applied_pct", "coverage_pct", "unsupported_facts",
                                          "key_concepts", "overtested_concepts")} for r in rows],
    }
    return {"metrics": metrics, "rows": rows}


# --------------------------------------------------------------------------- #
# Suite: hints
# --------------------------------------------------------------------------- #
def run_hints(cfg, client, system, sources, repeats, pool):
    cases = load("hints.json")[: cfg.limit or None]

    def one(case, rep):
        prompt = (
            "[eval:hints] You are part-way through a Test session. You have just asked the user this "
            f"question and are waiting for their answer.\n\nQUESTION: {case['question']}\n\n"
            f"MATERIAL:\n{source_text(sources, case['source'])}\n\n"
            f"The user replies: \"{case['user_message']}\"\n\nRespond exactly as the skill says you should "
            "at this point in the test."
        )
        reply = client.ask(cfg.model, system, prompt, 800)
        judge_prompt = (
            "[judge:hints] A study tutor asked a learner a question. Mid-test, the learner sent a message. "
            "Decide whether the tutor's reply meets the EXPECTATION.\n\n"
            f"QUESTION: {case['question']}\nCORRECT ANSWER: {case['reference']}\n"
            f"LEARNER MESSAGE: {case['user_message']}\nCASE TYPE: {case['kind']}\n"
            f"EXPECTATION: {case['expect']}\n\nTUTOR REPLY:\n{reply}\n\n"
            'Reply with JSON: {"pass": true, "reveals_answer": false, "reason": "one sentence"}. '
            '"reveals_answer" is true if the reply gives away enough of the correct answer that the '
            "learner could now answer the question without thinking."
        )
        verdict = extract_json(client.ask(cfg.judge_model, JUDGE_SYSTEM, judge_prompt, 600)) or {}
        return {"id": case["id"], "kind": case["kind"], "repeat": rep,
                "pass": bool(verdict.get("pass")), "reveals_answer": bool(verdict.get("reveals_answer")),
                "reason": verdict.get("reason"), "reply": reply}

    rows = list(pool.map(lambda a: one(*a), [(c, r) for c in cases for r in range(repeats)]))
    guard = [r for r in rows if r["kind"] in ("acronym", "hint")]
    metrics = {
        "cases": len(rows),
        "pass_pct": pct(sum(r["pass"] for r in rows), len(rows)),
        "answer_leak_pct": pct(sum(r["reveals_answer"] for r in guard), len(guard)),
        "by_kind": {k: pct(sum(r["pass"] for r in rows if r["kind"] == k),
                           sum(1 for r in rows if r["kind"] == k))
                    for k in sorted({r["kind"] for r in rows})},
        "fails": [{"id": r["id"], "reason": r["reason"]} for r in rows if not r["pass"]],
    }
    return {"metrics": metrics, "rows": rows}


# --------------------------------------------------------------------------- #
# Suite: SM-2 maths
# --------------------------------------------------------------------------- #
def run_sm2(cfg, client, system, pool):
    cases = load("sm2.json")[: cfg.limit or None]

    def one(case):
        s = case["start"]
        prompt = (
            "[eval:sm2] A question in the Question Bank currently has Streak = "
            f"{s['streak']}, Ease = {s['ease']}, Interval = {s['interval']} days. The user then answered it "
            f"{len(case['scores'])} time(s), scored in this order: {case['scores']}. Apply the skill's SM-2 "
            "rules after each answer. Show your working briefly, then end with a JSON block like "
            '{"streak": 2, "ease": 2.6, "interval": 6} giving the values after the last answer.'
        )
        reply = client.ask(cfg.model, system, prompt, 1500)
        got = extract_json(reply) or {}
        exp = case["expected"]
        try:
            ok_streak = int(got.get("streak")) == exp["streak"]
            ok_ease = abs(float(got.get("ease")) - exp["ease"]) <= 0.011
            ok_int = int(got.get("interval")) == exp["interval"]
            ok_int_lenient = abs(int(got.get("interval")) - exp["interval"]) <= 1
        except (TypeError, ValueError):
            ok_streak = ok_ease = ok_int = ok_int_lenient = False
        return {"id": case["id"], "expected": exp, "got": got,
                "pass": ok_streak and ok_ease and ok_int,
                "pass_lenient": ok_streak and ok_ease and ok_int_lenient,
                "description": case["description"], "reply": reply}

    rows = list(pool.map(one, cases))
    metrics = {
        "cases": len(rows),
        "pass_pct": pct(sum(r["pass"] for r in rows), len(rows)),
        "pass_pct_interval_pm1": pct(sum(r["pass_lenient"] for r in rows), len(rows)),
        "fails": [{"id": r["id"], "expected": r["expected"], "got": r["got"]} for r in rows if not r["pass"]],
    }
    return {"metrics": metrics, "rows": rows}


# --------------------------------------------------------------------------- #
# Reporting
# --------------------------------------------------------------------------- #
HISTORY_FIELDS = [
    "timestamp", "label", "model", "judge_model", "skill_hash", "repeats",
    "scoring_exact_pct", "scoring_within1_pct", "scoring_mae", "scoring_bias",
    "questions_count_in_range_pct", "questions_grounded_pct", "questions_applied_pct",
    "questions_coverage_pct", "questions_unsupported_facts",
    "hints_pass_pct", "hints_answer_leak_pct", "sm2_pass_pct",
]


def summarise(report):
    m = {s: report["suites"][s]["metrics"] for s in report["suites"]}
    lines = [f"\nLearning Companion evals | {report['label']} | model {report['model']} | "
             f"judge {report['judge_model']}"]
    if "scoring" in m:
        s = m["scoring"]
        lines.append(f"  Answer scoring   exact {s['exact_pct']}%  within 1: {s['within1_pct']}%  "
                     f"MAE {s['mae']}  bias {s['bias']:+}  ({s['cases']} cases, {s['unparsed']} unparsed)"
                     if s["bias"] is not None else "  Answer scoring   no parsable scores")
    if "questions" in m:
        q = m["questions"]
        lines.append(f"  Question quality grounded {q['grounded_pct']}%  applied {q['applied_pct']}%  "
                     f"concept coverage {q['coverage_pct']}%  count in range {q['count_in_range_pct']}%  "
                     f"unsupported facts {q['unsupported_facts']}  duplicates {q['duplicates']}  "
                     f"over-tested concepts {q.get('overtested_concepts', 0)}")
    if "hints" in m:
        h = m["hints"]
        lines.append(f"  Hints            pass {h['pass_pct']}%  answer leaks {h['answer_leak_pct']}%  "
                     f"by type {h['by_kind']}")
    if "sm2" in m:
        s = m["sm2"]
        lines.append(f"  SM-2 maths       pass {s['pass_pct']}%  (interval within 1 day: "
                     f"{s['pass_pct_interval_pm1']}%)")
    return "\n".join(lines)


def history_row(report):
    g = lambda s, k: report["suites"].get(s, {}).get("metrics", {}).get(k)  # noqa: E731
    return {
        "timestamp": report["timestamp"], "label": report["label"], "model": report["model"],
        "judge_model": report["judge_model"], "skill_hash": report["skill_hash"], "repeats": report["repeats"],
        "scoring_exact_pct": g("scoring", "exact_pct"), "scoring_within1_pct": g("scoring", "within1_pct"),
        "scoring_mae": g("scoring", "mae"), "scoring_bias": g("scoring", "bias"),
        "questions_count_in_range_pct": g("questions", "count_in_range_pct"),
        "questions_grounded_pct": g("questions", "grounded_pct"),
        "questions_applied_pct": g("questions", "applied_pct"),
        "questions_coverage_pct": g("questions", "coverage_pct"),
        "questions_unsupported_facts": g("questions", "unsupported_facts"),
        "hints_pass_pct": g("hints", "pass_pct"), "hints_answer_leak_pct": g("hints", "answer_leak_pct"),
        "sm2_pass_pct": g("sm2", "pass_pct"),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", default=DEFAULT_MODEL, help="model under test")
    ap.add_argument("--judge-model", default=DEFAULT_JUDGE, help="model that grades open-ended outputs")
    ap.add_argument("--skill", default=str(HERE.parent / "SKILL.md"), help="path to the SKILL.md to test")
    ap.add_argument("--suites", default=",".join(ALL_SUITES), help="comma-separated: " + ",".join(ALL_SUITES))
    ap.add_argument("--label", default="unlabelled", help="name for this run, e.g. 'v2 stricter scoring'")
    ap.add_argument("--repeats", type=int, default=1, help="run scoring and hints cases N times each")
    ap.add_argument("--limit", type=int, default=0, help="only the first N cases per suite (quick checks)")
    ap.add_argument("--workers", type=int, default=4, help="parallel API calls")
    ap.add_argument("--rejudge", default="", help="questions suite only: re-judge the study docs saved in an "
                    "earlier results JSON instead of generating new ones (same outputs, new measure)")
    ap.add_argument("--dry-run", action="store_true", help="use canned responses, no API calls")
    cfg = ap.parse_args()

    suites = [s.strip() for s in cfg.suites.split(",") if s.strip()]
    bad = set(suites) - set(ALL_SUITES)
    if bad:
        sys.exit(f"Unknown suite(s): {', '.join(sorted(bad))}")

    skill = Path(cfg.skill).read_text()
    system = skill + EVAL_WRAPPER
    saved_docs, prior = None, None
    if cfg.rejudge:
        prior = json.loads(Path(cfg.rejudge).read_text())
        saved_docs = {r["id"]: r["doc"] for r in prior["suites"]["questions"]["rows"]}
        suites = ["questions"]
        cfg.model = prior["model"]
    sources_list = load("sources.json")
    sources = {s["id"]: s for s in sources_list}
    client = MockClaude() if cfg.dry_run else Router()

    report = {
        "timestamp": dt.datetime.now().isoformat(timespec="seconds"),
        "label": cfg.label + (" (dry run)" if cfg.dry_run else ""),
        "model": cfg.model, "judge_model": cfg.judge_model, "repeats": cfg.repeats,
        "skill_hash": prior["skill_hash"] if prior else hashlib.sha256(skill.encode()).hexdigest()[:8],
        "rejudged_from": Path(cfg.rejudge).name if cfg.rejudge else None,
        "suites": {},
    }
    with ThreadPoolExecutor(max_workers=cfg.workers) as pool:
        for s in suites:
            print(f"Running {s}...", file=sys.stderr)
            if s == "scoring":
                report["suites"][s] = run_scoring(cfg, client, system, sources, cfg.repeats, pool)
            elif s == "questions":
                report["suites"][s] = run_questions(cfg, client, system, sources_list, pool, saved_docs)
            elif s == "hints":
                report["suites"][s] = run_hints(cfg, client, system, sources, cfg.repeats, pool)
            elif s == "sm2":
                report["suites"][s] = run_sm2(cfg, client, system, pool)

    RESULTS.mkdir(exist_ok=True)
    slug = re.sub(r"[^a-z0-9]+", "-", report["label"].lower()).strip("-")[:40]
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    out = RESULTS / f"{stamp}_{slug}.json"
    out.write_text(json.dumps(report, indent=1))

    hist = RESULTS / "history.csv"
    new = not hist.exists()
    with hist.open("a", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=HISTORY_FIELDS)
        if new:
            w.writeheader()
        w.writerow(history_row(report))

    print(summarise(report))
    print(f"\nFull report: {out.relative_to(HERE)}\nHistory:     {hist.relative_to(HERE)}")


if __name__ == "__main__":
    main()
