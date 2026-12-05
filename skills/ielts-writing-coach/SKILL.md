---
name: ielts-writing-coach
description: "Use this skill whenever the user wants approaches and sample answers for IELTS Writing tasks — Task 1, Task 2, or both. Triggers include: 'draft a model answer for this Task 2', 'write sample answers for these IELTS topics', 'add approaches and samples to this livestream prep doc', 'make a Band 7 essay', 'fill in approaches under each task', 'plan + write an IELTS Task 1 description'. Also triggers when the user supplies a Word document containing 'Task 1' and/or 'Task 2' headings (typical of teacher prep / livestream files) and wants the approaches and model answers inserted under each heading. Handles both Academic and General Training, Task 1 and Task 2, with sample answers calibrated to Band 7–8. Do NOT use for grading existing essays (use ielts-grading instead)."
---

# IELTS Writing Coach

This skill produces an **approach** (a clear 4-paragraph plan plus the language to aim for) and a **Band 7–8 model answer** for IELTS Writing Task 1 and Task 2. The deliverable is usually a Word document where each task heading is followed by its approach and sample answer.

The skill is built for teacher prep, livestream materials, and serious self-study. It is not a grader — for scoring essays, use `ielts-grading`.

---

## Core workflow

Run the steps in order. Don't skip the verification step at the end.

### Step 1 — Get the prompts

Two starting points are common:

- **The user provides a Word document** (often titled like "Livestream 22-05.docx") containing a "Task 1" heading (typically followed by a chart image whose caption holds the Task 1 prompt) and a "Task 2" paragraph with the essay prompt. Read the file, extract the Task 1 image and view it to capture the prompt and the data, then capture the Task 2 prompt text.
- **The user types or pastes the prompts directly.** In that case there is no source file to edit; you will create a new docx at the end.

If only one task is given, just produce one. Don't invent a second.

### Step 2 — Plan the approach

For each task, produce a structured approach that the user (or their students) can study before reading the sample answer. The shape is always the same:

- A one-sentence label of the prompt type.
- A four-paragraph plan, with each paragraph element on its own line (this is important for readability — never collapse the plan into a single dense paragraph).
- A closing "Language to aim for" line listing the specific structures, hedges, connectors, and topic-specific lexis that the sample will showcase.

Match the plan to the prompt type. See `references/approach_templates.md` for type-specific plan skeletons (bar/line/pie/table/map/process/two-chart for Task 1, and opinion/discussion/advantages-disadvantages/problem-solution/two-part for Task 2). Read that file before drafting the plan unless the prompt is unmistakably a type you already have in your head.

### Step 3 — Write the sample answer

Target length:

- **Task 1: ~190–220 words.** Anything below 150 is under-length and capped at Band 5 for TA. Anything past ~230 starts inviting error density without earning marks.
- **Task 2: ~280–320 words.** ~300 is the sweet spot. Length itself earns nothing — examiners reward focused development, not volume.

Calibrate to **Band 7–8** using `references/band_calibration.md`. Read it before writing. The short version: clear overview / clear position, focused paragraph topics, accurate complex sentences, precise topic-specific collocations, and at least a couple of less-common items used naturally.

For Task 2 "discuss both views and give your own opinion" prompts, prefer the structure we use as the default: state allegiance in the introduction, present View A neutrally as the supporters' view, present View B in the writer's own voice (signalled by *"I, however, contend…"*), and close with a conclusion that briefly concedes View A before reaffirming the writer's position. This collapses "present View B" with "give your own opinion" without sacrificing balance.

### Step 4 — Insert into the source docx (or create a new one)

If the user gave you a docx, **edit it in place** so the chart image, the original prompts, and any existing styling are preserved. Use the `docx` skill's unpack → edit → repack workflow. The precise insertion recipe — what XML to write, where to put smart quotes, how to break the approach across paragraphs — is in `references/docx_insertion.md`. Follow it; the mistakes that recipe heads off (run-on approach paragraphs, straight apostrophes, lost image relationships) all cost real time when they slip through.

If there's no source docx, create a fresh one using the `docx` skill. Use the same paragraph structure: task prompt → **Approach** (bold) → plan paragraphs → **Sample answer (~N words)** (bold) → body paragraphs.

### Step 5 — Verify (always)

After writing, open the final docx and check four things:

1. Both tasks (or the single task asked for) have an Approach block and a Sample answer block.
2. The approach is split across multiple paragraphs — not a single block of prose.
3. The original chart image is still embedded (count `<w:drawing>` elements or check `word/media/`).
4. Word counts are within target ranges. Use `python -c "from docx import Document; doc = Document('…'); print(sum(len(p.text.split()) for p in doc.paragraphs))"` or split per section.

If anything is off, fix it before handing the file back to the user. Don't claim verification was done if it wasn't.

---

## Output structure inside the docx

Always use this exact paragraph structure when inserting under a task heading. The blank paragraphs matter — they give the document breathing room and let the reader skim.

```
[Task heading + chart image / prompt — already in the doc]

Approach                                  ← bold
A <prompt-type> task. Plan in four paragraphs:
(1) Introduction — …
(2) Overview / Body 1 — …
(3) Body 1 / Body 2 — …
(4) Body 2 / Conclusion — …
Language to aim for: …

                                          ← blank paragraph

Sample answer (~N words)                  ← bold
[body paragraph 1]
[body paragraph 2]
[body paragraph 3]
[body paragraph 4 if relevant]

                                          ← blank paragraph (only if Task 1, before Task 2 prompt)
```

The numbered lines in the approach must each live on their own paragraph — collapsing them into one block reads like a wall of text and we have explicit user feedback that it's harder to study from.

---

## Style and language guardrails

A few rules-of-thumb that keep the sample answers calibrated correctly. These pull from human-examiner calibration notes (see `references/band_calibration.md` for the long version).

**Task 1:**
- Always include an overview that names two big-picture observations. Without it, TA is capped at Band 5.
- **Keep specific figures OUT of the overview.** The overview is for trends, rankings, and cross-category contrasts in words — *"Commerce was rated highest across every category, while Law lagged behind"* — not for percentages, raw numbers, year-by-year figures, or quoted data points. Save data for the body paragraphs. An overview that contains "95%", "around 80%", or "a rise of 20 percentage points" reads like a misplaced body sentence and pulls TA down.
- Use approximate language for figures (*around, roughly, just under, approximately*) when they DO appear in body paragraphs. Hard numbers without "approximately" are fine sparingly but read mechanically if overused.
- Combine both charts in body paragraphs when the prompt has two charts — don't describe one chart at a time. The link between participation and time spent is part of the "key features" examiners reward.
- Don't speculate about reasons. Task 1 is description, not explanation.

**Task 2:**
- State the position in the introduction. Don't make the reader infer it.
- Each body paragraph: one clear topic → specific reason → concrete example or mechanism → tie-back to the prompt. Avoid generic moralising.
- Use *"I, however, contend / I share the latter view / In my opinion"* once each at most. Repeating opinion markers reads anxious.
- Avoid empty intensifiers (*very, really, a lot of*). Prefer *considerably, markedly, noticeably*.
- The conclusion should restate the position and briefly summarise the reasoning. It must not introduce new ideas.

**Both tasks:**
- Smart quotes and apostrophes only — straight quotes look amateurish in print and inserted Word docs.
- Em-dashes are fine. Hyphens used as em-dashes are not.
- One topic per paragraph. If a body paragraph is doing two things, split it.

---

## Files in this skill

- `references/approach_templates.md` — plan skeletons for each Task 1 chart type and each Task 2 prompt type. Read whenever the prompt type isn't obvious.
- `references/band_calibration.md` — what Band 7–8 looks like across the four criteria, with examples drawn from real sessions. Read before writing the sample.
- `references/docx_insertion.md` — exact recipe for unpacking the source docx, inserting paragraph blocks under the right task headings, repacking, and verifying. Read whenever the deliverable is a Word file.
