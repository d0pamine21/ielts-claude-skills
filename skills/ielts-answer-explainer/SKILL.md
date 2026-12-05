---
name: ielts-answer-explainer
description: >-
  Answer and explain IELTS Reading and Listening practice tests. Use whenever a
  user supplies an IELTS Reading passage or Listening transcript with its
  questions — as a PDF, images, or text — and wants the answers, an answer key,
  or worked explanations. Triggers include "answer this reading passage", "do
  this IELTS test and explain the answers", "give me the answer key with
  explanations", "mark this practice test", "why is the answer C", and uploads
  of a passage or transcript with numbered questions. Always produces a detailed
  explanation Word document (.docx) with an answer-key table and a per-question
  breakdown showing the evidence, the paraphrase link, and why the wrong options
  fail. Covers Academic and General Training, Reading and Listening, and every
  question type (multiple choice, TRUE/FALSE/NOT GIVEN, YES/NO/NOT GIVEN,
  matching, summary/note/table/sentence completion, short answer). Do NOT use
  for IELTS Writing essays or Speaking — those have separate skills.
---

# IELTS Reading & Listening Answer Explainer

## Purpose

Turn an IELTS Reading or Listening practice test into a polished Word document
that contains the correct answers and a clear, teacher-style explanation of
every question. The learner should finish the document understanding not just
*what* the answer is but *how to find it themselves* next time.

## Workflow

Work through these six steps in order.

### 1. Extract the test

Read every input file completely (PDF, images, or text). Capture:

- Each Reading passage or Listening transcript — enough, and accurately enough,
  to quote exact sentences later.
- Every question with its number, all answer options, and the task instructions
  — especially word limits such as "ONE WORD ONLY" or "NO MORE THAN TWO WORDS",
  and label lists for matching tasks.

If the Listening input is audio with no transcript, you cannot answer reliably.
Tell the user you need the transcript or the script that accompanies the
question sheet.

Inputs are often OCR'd from a PDF, which can drop sentence breaks, punctuation,
and line boundaries — especially in summary/note boxes. Before answering, read
each garbled question carefully and reconstruct the intended sentence. A summary
gap that looks like "advice on how the (32) ____ when satellites are no longer
active" may really be two sentences: "advice on space (32) ____. When satellites
are no longer active, ...". Misreading the sentence boundary leads straight to a
wrong answer.

### 2. Confirm scope

If the input holds several passages or sections, confirm which one(s) the user
wants, or offer to do all of them. If they named one specifically, do that one
and don't silently answer extra material. If the user hasn't said what language
they want the explanations in, ask once — default to English.

### 3. Answer every question

Go through the questions in order. For each one, find the exact place in the
passage or transcript that decides the answer. Read `references/question-types.md`
before answering — it gives the method and the common traps for each question
type, including the distinctions that cause most errors: TRUE/FALSE/NOT GIVEN
versus YES/NO/NOT GIVEN, NOT GIVEN versus FALSE/NO, the answer-order rules, and
respecting word limits. Copy completion answers exactly as spelled in the text
and check them against the stated word limit.

### 4. Write the explanation for each question

Every explanation needs three components, because a learner has to see the
reasoning, not just the result:

- **Evidence** — the exact sentence(s) from the passage/transcript that decide
  the answer. Quote it.
- **Reasoning** — how the question or the correct option paraphrases that
  evidence: name the synonym, the grammatical link, or the inference.
- **Why the distractors fail** — for multiple choice and matching, say briefly
  why each other option is wrong. For TRUE/FALSE/NOT GIVEN and YES/NO/NOT GIVEN,
  explain why it is that label and not the other two (this is what learners get
  wrong most often).

Keep explanations concrete and tied to the text. Avoid vague statements like
"it is mentioned in the passage" — point to the words.

### 5. Build the Word document

Assemble all the content into one JSON file, then run the bundled builder.
Do not hand-build the .docx — the script already handles the styling, the
answer-key table, the coloured headings, the evidence quote blocks, and
Word-compatible borders.

```
python3 scripts/build_explanation_doc.py content.json "<output>.docx"
```

The JSON schema, with a worked example, is in `references/doc-content-schema.md`.
Save the finished `.docx` to the user's workspace folder.

**Environment note:** the builder uses `python-docx`, which is preinstalled.
Do not try `npm install docx` — the npm registry is normally blocked in this
sandbox, so docx-js is unavailable. The bundled script is the reliable path.

### 6. Verify before delivering

- Re-check each answer against the passage one more time.
- For every completion/gap answer, read the **whole sentence aloud with your
  answer inserted**. If it is not grammatical and sensible, the answer is wrong
  — fix it before delivering. A classic miss is choosing a word that simply
  repeats a word already next to the gap (e.g. answering "satellites" for
  "advice on how the ____ when satellites are no longer active"); that
  duplication is a red flag that the sentence was misread.
- Confirm every completion answer obeys the word limit and is spelled as in the
  text.
- Convert the .docx to PDF/images and skim it to confirm it renders cleanly.
- Then share the link to the document and a short answer-key summary.

## Output document structure

The builder produces, in this order: a title block, an overview of the task
types, an answer-key table, one "Part" per question-type group with the
per-question explanations inside it, optional notes (e.g. unused matching
options), and a short list of study takeaways specific to that test.

Group questions by type into Parts (for example "Part 1 · Multiple Choice",
"Part 2 · TRUE/FALSE/NOT GIVEN"). Within a Part, keep questions in numerical
order.
