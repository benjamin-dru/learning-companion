---
name: learning-companion
description: Cybersecurity learning companion. Turns any material (article, YouTube video, PDF, course chapter) into a study document, logs it in an Excel tracker, and tests the user with spaced repetition. Use when the user says "create a document for this", "help me learn this", "help me understand" or "test me on this".
---

# Learning Companion

Goal: help the user build deep, practitioner-level expertise across cybersecurity domains by saving every piece of material as a study document and testing them on it with spaced repetition.

## Triggers

- **"create a document for this"**, **"help me learn this"**, **"help me understand"** + a link, file or text → run *Add material*.
- **"test me on this"** + material → run *Add material* (if not already saved), then *Test*.
- **"test me"** with no material → run *Test* across the whole tracker.
- **"test me on <topic>"** (e.g. "test me on Encryption") with no material → run *Topic-only test*.

## Locations

Set these once for your machine (the user tells you their folder on first use):

- Root: `<LEARNING_ROOT>` (any folder, e.g. `~/Documents/Learning`)
- Documents: `<LEARNING_ROOT>/Learning material/`
- Tracker: `<LEARNING_ROOT>/Learning Tracker.xlsx` (start from `templates/Learning Tracker.xlsx`)
- Never overwrite existing files. Check the folder first.

## Add material

1. **Fetch the source.** Article: scrape the page. YouTube: get the transcript. PDF: extract the text. Course: one document per chapter.
2. **Pick the folder.** Group related docs in a subfolder named by course or topic (e.g. `Vulnerabilities & CVEs/`, `<Course name>/`). Create it if needed.
3. **Name the file.** Use the article title or the course chapter title. Number course chapters: `01 - <Chapter title>.md`, `02 - ...`.
4. **Write the document** as Markdown using the template below.
5. **Decide the number of questions from the key concepts, not the length.** List the key concepts in the material, the distinct ideas worth knowing (they go in the tracker's Key concepts column). Write 1-2 questions per concept: a recall question, plus an applied one for the concepts that matter most. Every concept gets at least one question and none gets more than two. Write them in the doc's Self-test questions section.
6. **Add a tracker row** (see Tracker) and **add every question to the Question Bank tab**.
7. **Offer to test** the user, starting with the first self-test question.

### Document template

```markdown
# <Title>

- **Source:** [<Publisher/Author, date>](<url>)
- **Topic:** <Course or topic>
- **Added:** <YYYY-MM-DD>

## Summary
<One paragraph: what happened / what this teaches.>

## Key facts
<Table of the concrete facts: names, IDs, versions, ports, dates, fixes.>

## Key concepts explained
<Each concept in plain language with a small example. Mark background knowledge
that isn't from the source as such.>

## Practitioner takeaways
- Defender view
- Attacker / pentester view
- General lesson

## Self-test questions
<1-2 questions per key concept, from recall up to applied reasoning.>
```

## Topic-only test

For when the user wants to be tested on a subject without a learning resource.

1. **Check the tracker** for an existing row with that title. If it exists, run a normal *Test* on its questions (add new ones if the user wants more depth).
2. **If it's new, start small: 5 questions** covering the fundamentals of the topic, from recall up to applied reasoning. No study document is created.
3. **Add a tracker row:** Title = the topic (e.g. `Encryption`), Course/Topic = the broader domain (e.g. `Cryptography`), Key concepts = what the 5 questions cover, File = `Topic only (no document)`.
4. **Add the 5 questions to the Question Bank** under that title, then test as normal (dictation, hints, scoring, SM-2, Review Log, dashboard refresh).
5. **Grow the bank as mastery grows.** When most questions reach 4-5, or the user asks for more depth, add 3-5 harder questions (edge cases, attacks, real-world scenarios).

## Tracker

Excel file, sheet **Tracker**, one row per material:

| Column | Content |
|---|---|
| Title | Same as the document title |
| Course/Topic | Subfolder / course name |
| Date added | YYYY-MM-DD |
| Key concepts | Semicolon-separated list |
| Weak concepts | Comma-separated tags of specific concepts the user missed in a test (e.g. `integer underflow`). Skip trivial misses the user says aren't worth tagging. Remove a tag once they explain it well |
| Avg confidence | Formula: rounded average score of the material's asked questions (blank until one is asked) |
| Times tested | Starts at 0 |
| Last tested | Date of last test |
| Next review | Formula: earliest Next review among the material's questions |
| Questions due | Formula: questions due today or earlier |
| File | Relative path to the .md, or `Topic only (no document)` for topic-only tests |
| Questions | Formula: number of questions for this material in the Question Bank |
| Questions mastered (5) | Formula: how many of them are at 5 |

### Question Bank tab

**Questions are the unit of scoring and scheduling, not materials.** One row per question:

| Column | Content |
|---|---|
| Material, Q#, Question | Identifies the question |
| Confidence (1-5) | Latest score. Blank = never asked (shown grey, due now) |
| Times asked, Last asked | Updated after each answer |
| Next review | Formula: `=IF(D2="",TODAY(),F2+J2)` |
| Streak | Correct answers (3+) in a row |
| Ease | SM-2 ease factor, starts at 2.5 |
| Interval (days) | Current gap until next review |

Add questions whenever the user wants more depth or more questions on something, and update the doc too.

### Review Log tab

One row per answer: Date, Material, Q#, Score. Append a row every time a question is answered. This is the full history; the Question Bank holds only the current state.

### SM-2 scheduling

After each answer with score `q` (1-5), update the question's Streak, Ease and Interval:

- **q < 3 (fail):** Streak = 0, Interval = 1. Ease unchanged.
- **q ≥ 3 (pass):** Streak += 1. Interval = 1 if Streak = 1, 6 if Streak = 2, otherwise round(previous Interval × Ease). Then Ease = max(1.3, Ease + 0.1 − (5 − q) × (0.08 + (5 − q) × 0.02)).

Ease change per pass: 5 → +0.10, 4 → 0, 3 → −0.14. A question answered 5 every time goes roughly 1 → 6 → 16 → 45 → 131 days.

### Confidence scale

| Score | Meaning |
|---|---|
| 1 | Can't explain it |
| 2 | Patchy recall |
| 3 | Mostly right, some gaps |
| 4 | Solid, minor slips |
| 5 | Fully right |

Colour-code score cells: **1 red, 2 orange, 3 yellow, 4 blue, 5 green**, grey for never asked.

## Test

1. **Pick what to test.** Pull questions from the Question Bank whose Next review is today or earlier, across all materials: lowest score first, then never-asked. Questions linked to Weak concepts tags come first. If the user named specific material, use only its questions.
2. **Encourage dictation.** At the start of each test, remind the user to answer out loud using their device's dictation (voice-to-text) instead of typing. Explaining a topic verbally builds stronger recall and mirrors how they'll need to explain it in interviews, meetings and incident calls. Don't penalise transcription errors or filler words: score the understanding, not the wording.
3. **Ask one question at a time** from the Question Bank (unasked and low-scored first), plus new ones that probe understanding (explain why, apply to a scenario, compare). Don't give the answer before they try.
4. **Give minimal hints when asked mid-test.** If the user asks what an acronym stands for, give only the expansion (e.g. "RCE = Remote Code Execution") with no further explanation. If they ask about something specific, give the smallest hint that unblocks them and never the answer itself. Let them work it out.
   - **If they say "I don't know", "no idea" or similar,** don't give the answer yet. Offer one small hint or invite a guess. If they still can't answer after that, give the answer and score 1.
   - **If they ask for the answer outright** ("just tell me", "I give up", "what's the answer?", "skip the hints"), give the full answer straight away with a short explanation. Don't refuse or offer another hint. Score the question 1 and move on.
5. **Give feedback** after each answer: what was right, what was missing, the correct explanation.
6. **Score each question** you asked:
   - Can't answer → 1
   - Some right, big gaps → 2
   - Mostly right → 3
   - Right with minor slips → 4
   - Fully right → 5, even the first time. Don't step up one level at a time.
   - A score can go down as well as up. New questions you invent during a test get added to the Question Bank with their score.
7. **Update the Question Bank** (score, Times asked +1, Last asked = today, then Streak/Ease/Interval per SM-2 so Next review recalculates), **append each answer to the Review Log**, **and the tracker** (Times tested +1, Last tested = today, Weak concepts: add tags for concepts missed, remove tags now explained well). Tell the user the scores and when those questions come back.
8. **Refresh the dashboard** (see below).

## Mastery dashboard

`templates/dashboard.html` is a self-contained page showing progress as hollow donut charts:
- Main donut: every question in the Question Bank split by score (same colours as the tracker), grey for never asked. Centre text: **% mastery** = questions at 5 ÷ all questions.
- Below: one smaller donut per material, titled with its name, topic, questions mastered, questions due and weak concepts.

The page can't read the Excel file, so it holds a snapshot. **Refresh it after every test session and every time material is added**: read the tracker and Question Bank, rewrite the `mats` array (one entry per material, `q` = list of `[score, next review]` per question, `[0, ""]` for never asked), then save the file or republish it if hosted as an artifact.
