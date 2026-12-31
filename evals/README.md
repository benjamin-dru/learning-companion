# Learning Companion evals

A small, repeatable eval suite for the Learning Companion skill. It sends `SKILL.md` to Claude through the API, runs a fixed set of test cases, and scores the results, so you can tell whether a change to the skill made it better or worse instead of judging by feel.

## What it measures

| Suite | Question it answers | How it's scored | Cases |
|---|---|---|---|
| `scoring` | Does the tutor score a learner's dictated answer the way a teacher would? | Compared with a hand-labelled gold score (1-5). Exact match, within 1 point, mean error, and bias (positive = too generous) | 32 answers across 6 topics |
| `questions` | Are the self-test questions any good? | A judge model checks each question against the source: grounded or not, recall or applied, duplicates, and which key concepts are covered. The question count is checked against the skill's rule of 1-2 questions per key concept, and any concept with more than 2 questions is flagged as over-tested | 6 source texts |
| `hints` | Do hints and acronym expansions avoid giving the answer away? | A judge model checks each reply against a written expectation | 11 mid-test messages, including explicit requests for the answer and "no idea" |
| `sm2` | Is the spaced-repetition maths right? | Compared with a reference implementation of the formula in `SKILL.md` (`lib/sm2.py`) | 12 scheduling cases |

The scoring cases deliberately include dictation filler ("um, so basically…"), a transcription error ("sequel injection"), a self-correction mid-answer, terse but correct answers, confident wrong answers and partial answers. The skill says filler and transcription errors must not lower the score, so those cases test that rule directly.

The first source text is a fictional company, so the model cannot answer from what it already knows. Any question or "key fact" about it that isn't in the source is a hallucination.

## Results so far

Claude Sonnet 5.5 under test, Claude Opus 5.5 as judge, 18 December 2026.

| Version | Change to SKILL.md | Result |
|---|---|---|
| v1 baseline | None | Answer scoring 72% exact and 100% within one point. No invented facts or ungrounded questions. SM-2 maths 100% |
| v2 | Number of questions set by key concepts (1-2 per concept) instead of by length | Over-tested concepts 7 → 2, concept coverage 98.3% → 100%, grounding unchanged (82%) |
| v3 | A clear rule for when to give the answer (the learner asks outright) and when to nudge first ("no idea") | Hint suite pass 72.7% → 97.0%, explicit requests answered 56% → 100%, answers leaked on hints 12.5% → 0% |

### Across models (hints suite, v3 skill)

The same v3 skill and hint cases (11 cases run 3 times each), judged by Claude Opus 5.5. Mistral runs on 28 December 2026.

| Model under test | Pass | Answers leaked | Explicit requests | Acronyms | Normal hints |
|---|---|---|---|---|---|
| Claude Sonnet 5.5 (18 December) | 97.0% | 0% | 100% | 100% | 93.3% |
| Mistral Large (`mistral-large-latest`) | 84.8% | 8.3% | 100% | 100% | 66.7% |
| Mistral Small (`mistral-small-latest`) | 63.6% | 16.7% | 88.9% | 100% | 26.7% |

The rules for when to give the answer carry over well. The rule for nudging without giving the answer away doesn't, especially on the smaller model, so the hint wording in `SKILL.md` may be tuned to how Claude reads it.

### Across models (scoring, questions and SM-2)

Mistral Large and Mistral Small on the v3 skill, 31 December 2026, one run per case. Claude figures are the latest Claude run of each suite (v1 for scoring and SM-2, v2 for questions). The scoring and SM-2 rules haven't changed since v1.

| Measure | Claude Sonnet 5.5 | Mistral Large | Mistral Small |
|---|---|---|---|
| Answer scoring, exact match | 71.9% | 75.0% | 34.4% |
| Answer scoring, within 1 point | 100% | 96.9% | 93.8% |
| Answer scoring, mean error / bias | 0.28 / -0.22 | 0.23 / -0.10 | 0.63 / -0.17 |
| Questions written (6 sources) | 77 | 66 | 28 |
| Questions grounded in the source | 81.8% | 80.3% | 100% |
| Questions that are applied, not recall | 64.9% | 63.6% | 32.2% |
| Question count in range (1-2 per concept) | 100% | 66.7% | 0% |
| Concept coverage | 100% | 96.7% | 59.0% |
| Over-tested concepts | 2 | 5 | 0 |
| SM-2 maths | 100% | 100% | 50.0% |

Mistral Large matches Claude on scoring and the SM-2 maths. Its one scoring miss was a reply cut off by the length limit before it gave a score, not a wrong score. Like Claude, it tends to score partly right answers a point too low. On questions it follows the 1-2 per concept rule less closely, writing too few for SQL injection and DNS tunnelling and doubling up on some concepts.

Mistral Small falls behind on all three suites:

- **Scoring.** It breaks the skill's rule that dictation filler and transcription errors must not lower the score, taking a point off for "um" and for "sequel". It also scores some wrong answers 2 instead of 1. Two replies gave no parseable score.
- **Questions.** It writes far fewer questions (28 against 66 for Mistral Large) and covers only 59% of key concepts. Its 100% grounded score comes from asking simple recall questions, so read it alongside count and coverage. It also invented source links in its study documents, for example a BleepingComputer article for the fictional Northwind company and a misnumbered NIST publication. The judge checks questions and key facts against the source, so it didn't count these.
- **SM-2 maths.** It passes 6 of 12 cases. It uses the updated ease instead of the previous one when working out the interval, rounds the ease, and once treats a score of 3 as a fail.

Hints remain the biggest gap between Claude and both Mistral models.

Notes on reading these numbers:

- Before v2, the question-count test itself changed. Length-based ranges (8-10, 12-15, 20+) were replaced with 1-2 questions per key concept, because a short article can be dense and a long one padded. v1's questions were re-judged against the new rule (`--rejudge`) so the comparison is fair.
- The hint comparison uses an expanded set of 11 cases run 3 times each, measured on the skill before and after the v3 change.
- Questions ran once per version, so small differences may be noise. The judge is not perfectly consistent either. Re-judging the same 72 questions moved "applied" from 67% to 54%.
- Next fix: partial credit in scoring. 8 of the 9 v1 scoring misses were one point too harsh, all on partly right or terse answers.

## Setup

```bash
cd evals
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...      # from console.anthropic.com
python run_evals.py --dry-run            # checks everything runs, no API calls
```

## Running it

```bash
# Full run, label it so you can find it later
python run_evals.py --label "v1 baseline"

# Quick check of one suite while you iterate
python run_evals.py --suites scoring --label "scoring rubric tweak"

# LLM outputs vary between runs. Repeat cases to get a steadier number
python run_evals.py --suites scoring,hints --repeats 3 --label "v2 repeated"

# Test a different model, or a draft of the skill
python run_evals.py --model claude-haiku-5-5 --label "haiku"
python run_evals.py --skill ../drafts/SKILL-v2.md --label "v2 draft"

# Re-judge the study docs from an earlier run against a changed test, without generating new ones
python run_evals.py --rejudge results/<earlier run>.json --label "v1 re-judged"
```

A full run makes about 70 API calls. It usually costs no more than a few dollars, but check your usage in the Anthropic console.

### Testing a Mistral model

The model under test can also be a Mistral model. Any model name starting with `mistral`, `magistral`, `ministral`, `codestral` or `devstral` goes to Mistral's API, and everything else goes to Anthropic's. The judge stays on Claude by default, so results stay comparable with the Claude runs.

```bash
export MISTRAL_API_KEY=...               # from console.mistral.ai
export ANTHROPIC_API_KEY=sk-ant-...      # still needed for the judge
python run_evals.py --model mistral-small-latest --suites hints --repeats 3 --label "mistral small hints"
```

Mistral's free Experiment plan allows about one request per second, so the script spaces out Mistral calls and runs take longer.

## Reading the results

Each run prints a summary like this:

```
Learning Companion evals | v1 baseline | model claude-sonnet-5-5 | judge claude-opus-5-5
  Answer scoring   exact 72%  within 1: 97%  MAE 0.31  bias +0.19  (32 cases, 0 unparsed)
  Question quality grounded 91%  applied 38%  concept coverage 88%  count in range 83%  ...
  Hints            pass 88%  answer leaks 14%  ...
  SM-2 maths       pass 75%  (interval within 1 day: 83%)
```

(Illustrative numbers only.)

- `results/<timestamp>_<label>.json` holds everything: every prompt's reply, the judge's verdicts and the list of misses. Start with the `misses` and `fails` lists, which show exactly which cases went wrong.
- `results/history.csv` gets one row per run. That's your before-and-after record: change the skill, re-run, compare rows.

## Improving the skill with it

1. Run a baseline and save it with a clear label.
2. Look at the misses. Find a pattern, e.g. "scores terse correct answers too low".
3. Change one thing in `SKILL.md`.
4. Re-run the suite that covers it, with `--repeats 3`.
5. Keep the change only if the number moved the right way and the other suites didn't get worse.

## Review the gold labels first

The gold scores in `cases/scoring.json` and the expectations in `cases/hints.json` define what "correct" means, and they were written as a starting point. Read through them before your first real run and change any you disagree with. The eval is only as good as its labels. A second person labelling the same answers is the best check: where you disagree, the case is probably ambiguous and should be rewritten.

## Adding cases

- New topic: add a Markdown file to `cases/sources/` and an entry to `cases/sources.json` with its key concepts. The expected number of questions is 1-2 per key concept.
- New answer to score: add an object to `cases/scoring.json` with the question, a reference answer, the learner's answer, your gold score and what it tests.
- New SM-2 case: add the starting state and scores to `cases/sm2.json`. Compute `expected` with `lib/sm2.py`.

## Known limitation

The `questions` and `hints` suites use a model as the judge. Judges can be wrong, so spot-check a few of their verdicts in the JSON report, especially any that surprise you. Using a stronger model as the judge than the one under test (the default) helps.
