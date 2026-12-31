# Learning Companion

An AI-driven study system for building deep, practitioner-level knowledge in cybersecurity (or any field). Feed it an article, video, PDF or course chapter, and it turns the material into a structured study document, writes a bank of questions, quizzes you out loud, and schedules reviews with the **SM-2 spaced repetition algorithm**.

It runs as a [Claude](https://claude.ai) skill: the behaviour lives in [`SKILL.md`](SKILL.md), and your progress lives in a plain Excel file you own.

![Mastery dashboard](docs/dashboard.png)
*Dashboard with sample data: overall mastery, plus one chart per study material.*

## Why I built it

Reading security news and tutorials is easy. Being able to explain integer underflows or the CIA triad under pressure during a customer call, less so. Passive reading fades fast. This system forces **active recall** (you answer before seeing the answer), **verbal explanation** (answers are dictated, not typed) and **spaced repetition** (each question returns just before you'd forget it). 

## How it works

1. **Add material.** Say "help me learn this" with a link or file. The assistant writes a Markdown study doc (summary, key facts, concepts explained, defender and attacker takeaways, self-test questions) and files it by topic or course.
   No resource? Say "test me on Encryption" and it starts a topic-only bank of 5 questions, growing harder as you improve.
2. **Question bank.** The number of questions scales with the number of key concepts, 1-2 per concept. Every question gets its own row in the tracker.
3. **Test.** Say "test me". It pulls questions that are due across all materials, weakest first, and asks one at a time. Ask what an acronym means and you get only the expansion, never the answer.
4. **Score.** Each answer is scored 1 (can't explain) to 5 (fully right) and logged.
5. **Schedule.** SM-2 sets the next review per question: a miss comes back tomorrow, a run of correct answers stretches to 1 → 6 → 16 → 45 → 131 days.
6. **Track.** The Excel tracker and the dashboard show mastery (% of questions at 5), weak concepts, and what's due.

## What's in the repo

| Path | What it is |
|---|---|
| `SKILL.md` | The skill: triggers, folder rules, doc template, testing rules, SM-2 maths, dashboard refresh |
| `templates/Learning Tracker.xlsx` | Empty tracker: Tracker, Question Bank, Review Log and How it works tabs, with formulas and colour coding |
| `templates/dashboard.html` | Self-contained dashboard page (sample data) |
| `examples/` | An example study document generated from a freeCodeCamp article |
| `docs/dashboard.png` | Dashboard screenshot |
| `evals/` | Test suite for the skill, with results across Claude and Mistral models |

## Setup

1. Create a folder for your learning, e.g. `~/Documents/Learning`, with a `Learning material` subfolder.
2. Copy `templates/Learning Tracker.xlsx` into it.
3. Add `SKILL.md` as a skill in Claude (or paste it as project instructions) and tell it your folder path.
4. Give Claude access to the folder (e.g. via the desktop app), then send your first link with "help me learn this".

## The scheduling algorithm (SM-2)

Each question stores a **streak**, an **ease** (starts at 2.5) and an **interval**. After an answer scored `q`:

- `q < 3`: streak resets, interval = 1 day.
- `q ≥ 3`: streak + 1; interval = 1, then 6, then previous interval × ease. Ease moves by +0.10 (score 5), 0 (score 4) or −0.14 (score 3), with a floor of 1.3.

## Colour scale

| Score | Meaning | Colour |
|---|---|---|
| 1 | Can't explain it | Red |
| 2 | Patchy recall | Orange |
| 3 | Mostly right, some gaps | Yellow |
| 4 | Solid, minor slips | Blue |
| 5 | Fully right | Green |
| – | Not asked yet | Grey |

## Evals

A test suite checks the skill on answer scoring, question quality, hints and SM-2 maths, using an LLM judge and hand-labelled gold answers. Fixes found this way raised the hint pass rate from 73% to 97% on Claude Sonnet. On the same hint tests, Mistral Large scored 85% and Mistral Small 64%. Mistral Large matched Claude on answer scoring and the SM-2 maths. Summary snapshot below and full results [here](evals/README.md).

![Learning Companion eval results across Claude Sonnet, Mistral Large and Mistral Small](docs/evals-across-models.png)

## Roadmap

- Expand eval set with more cases beyond realm of cybersecurity to have more conclusive results on Mistral vs Claude models
- Re-run Scoring, questions and SM-2 maths
- Daily "due today" reminder
- Live dashboard that reads the tracker directly
- Import/export to Anki

## License

MIT, see [LICENSE](LICENSE).
