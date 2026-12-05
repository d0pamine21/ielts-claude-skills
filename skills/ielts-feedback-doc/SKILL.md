---
name: ielts-feedback-doc
description: Grade an IELTS Writing essay (Task 1, Task 2, or both) and produce a Word document where the original text is marked up inline using Track Changes and Comments, in the style of a teacher reviewing on paper. Use this skill whenever a user submits an IELTS essay and wants both a band-score grading AND a returned-with-corrections Word doc — including phrasings like "grade and mark up my essay", "fix my IELTS writing in Word", "return my essay with comments", "track changes feedback on my IELTS essay", or when the user uploads a Task 1 / Task 2 response and asks for written-on-the-page feedback. Trigger even when the user says only "grade this and send it back" if an IELTS essay is the input — the marked-up Word doc is the expected output. Do NOT use this skill if the user only wants prose feedback with no Word document, or only wants a grade with no inline corrections (use the ielts-grading skill for those instead).
---

# IELTS Feedback Doc

This skill produces a single Word document that combines IELTS band-score grading with an inline marked-up version of the essay — deletions, insertions, and reviewer comments embedded directly in the original text, exactly like a teacher returning a paper with red pen.

## What the output looks like

```
IELTS Writing Feedback

Task 1 — <chart title>
  Grading
    Overall <band>  (TA <n> | CC <n> | LR <n> | GRA <n>)
  Strengths
    <prose paragraph(s)>
  Weaknesses
    <prose paragraph per criterion>
  Marked-up essay (tracked changes + comments)
    <essay with <w:del>, <w:ins>, comments>

Task 2 — <topic>
  Prompt: <verbatim prompt, if supplied>
  Grading
    Overall <band>  (TR <n> | CC <n> | LR <n> | GRA <n>)
  Strengths / Weaknesses / Marked-up essay (same shape)
```

Open the doc in Microsoft Word or Google Docs — Track Changes shows the corrections inline (strikethrough on deletions, underline on insertions) and Comments appear in the margin.

## Workflow

1. **Identify the reviewer.** The reviewer name is whose initials show on every tracked change and comment. Default to the chat user's first name from the session context (e.g., `Michael` from `<user>Name: Michael</user>`). If the session context has no name, ask the user before running the script. The user's first letter becomes the initials.

2. **Identify which tasks are present.** The user may submit Task 1 only, Task 2 only, or both. Build the output around whichever they sent — don't pad with empty sections. If a Task 2 prompt is given, include it verbatim in the doc; if not, omit the prompt block.

3. **Grade each task.** Read `references/grading_rubric.md` for the band descriptors and ceilings. Score TA/TR, CC, LR, and GR as whole numbers; overall is the average rounded to the nearest 0.5 (half-up at .25 and .75). Write strengths and weaknesses in flowing prose paragraphs, not bullet lists — examiners are evaluating writing quality, so the feedback should read like writing too.

4. **Plan the markup.** Read `references/markup_patterns.md` for how to choose between a tracked change and a comment-only span. The short version: tracked change for any single-point fix (grammar, word form, preposition, collocation), comment-only for structural or stylistic issues where there isn't one obvious replacement. Aim for the highest-impact errors per paragraph, not every error — 8–15 markups per body paragraph is plenty.

5. **Write the spec.** Build a JSON file matching the format below.

6. **Run the bundled script.**
   ```bash
   python <skill-path>/scripts/build_feedback_doc.py <spec.json> <output.docx>
   ```
   The script is pure Python (standard library only) — no `pip install` needed.

   Timestamps are staggered by default, so the doc reads like a teacher marking in one sitting rather than every mark landing in the same second. Each tracked change gets its own time in reading order, its comment lands a few seconds later (longer comments take longer), each paragraph's first mark comes after a short reading pause, and there is an occasional longer break. The whole timeline is back-dated so the last mark falls at the moment the script runs, never in the future. A typical essay spans 10 to 25 minutes.

7. **Share the doc.** Save the output into the user's selected folder and surface a `computer://` link. Don't paste the full grading prose into chat afterwards; the user can read it in the doc.

## Spec format

The script accepts a JSON file with this shape. Every field except `reviewer_name` and `tasks` is optional.

```json
{
  "reviewer_name": "Michael",
  "reviewer_initials": "M",
  "title": "IELTS Writing Feedback",
  "language": "en",
  "stagger_timestamps": true,
  "review_end": "2026-11-21T05:30:00Z",
  "timestamp_seed": 42,
  "tasks": [
    {
      "task_type": "Task 1",
      "title": "Bar chart: activities by gender, ages 18–20",
      "prompt": null,
      "grading": {
        "overall": "5.0",
        "criteria": [
          {"name": "TA", "score": 5},
          {"name": "CC", "score": 5},
          {"name": "LR", "score": 5},
          {"name": "GRA", "score": 5}
        ],
        "strengths": [
          "First strengths paragraph as prose.",
          "Second strengths paragraph if needed."
        ],
        "weaknesses": [
          "Task Achievement paragraph as prose.",
          "Coherence & Cohesion paragraph as prose.",
          "Lexical Resource paragraph as prose.",
          "Grammar paragraph as prose."
        ]
      },
      "paragraphs": [
        {
          "segments": [
            {"plain": "The bar chart depicts the proportion of men and women "},
            {"del": "ages", "ins": "aged", "comment": "Word form — use the past participle."},
            {"plain": " 18-20 engaging in various activities "},
            {"del": "during one month", "ins": "in a given month", "comment": "More natural collocation."},
            {"plain": "."}
          ]
        }
      ]
    }
  ]
}
```

### Segment types

A `segment` is one of:

- `{"plain": "text"}` — untouched text. The reader sees it as-is.
- `{"del": "X", "ins": "Y", "comment": "..."}` — tracked change. `del` is what gets struck through; `ins` is what gets underlined as new text. `comment` is optional but recommended for non-trivial fixes. Either `del` or `ins` may be empty string for a pure insertion or pure deletion.
- `{"text": "X", "comment": "..."}` — comment-only span. The text is kept verbatim, but a comment marker covers it. Use this when you want to flag a span without proposing a single fix.

The concatenation of all `plain`, `del`, and `text` fields across the segments of a paragraph MUST equal the student's original paragraph exactly. The script checks this and aborts if it doesn't match — this catches accidental edits to the student's text. If validation fails, fix the segments rather than the script.

### Language

- `language` (default `"en"`). Set `"vi"` for a Vietnamese feedback doc. This switches the fixed headings (title, Đề bài, Điểm, Tổng, Điểm mạnh, Điểm cần cải thiện, Bài đã chữa) and uses `Task 2: <title>` instead of an em dash. Any other value is rejected.
- When `language` is `"vi"`, write `strengths`, `weaknesses` and every `comment` in Vietnamese yourself. The script does not translate. Keep criterion labels (Task Response, Lexical Resource, etc.) and quoted English phrases from the essay in English inside the Vietnamese prose, in straight quotes.
- Never translate the prompt, the student's text, or any `ins` text. Those stay English in both languages.
- Leave `title` out so the language default applies, unless the user wants a custom title.
- Use Vietnamese when the user asks for it ("bản tiếng Việt", "nhận xét bằng tiếng Việt") or when the student is a lower-band learner the user says needs Vietnamese explanations. Otherwise default to English. Add `_VI` to the output file name for Vietnamese docs.

### Timestamp fields

- `stagger_timestamps` (default `true`). Set `false` to give every mark the same time, as before.
- `review_end` (optional ISO time). When the last mark should appear to have been made. Defaults to now. Use it if the user says when they marked the essay (for example, "I marked it last night around 9"). Convert local Vietnam time (GMT+7) to UTC.
- `timestamp_seed` (optional integer). Fixes the random gaps so reruns of the same spec give the same timeline. Leave it out normally.

### Grading block

- `overall` is a string like `"5.5"` or `"6.0"` so the trailing zero is preserved.
- `criteria` uses `TA` for Task 1, `TR` for Task 2 (the other three are always `CC`, `LR`, `GRA`).
- `strengths` and `weaknesses` are arrays of paragraphs; each entry is one prose paragraph. Don't include bullet points or headings inside them — the doc treats each entry as a standalone paragraph.

## Tips

- **Corrections stay in English.** Tracked changes are always English so they map to IELTS criteria. Only the explanatory prose and comments follow `language`. The user writing to you in Vietnamese is not by itself a request for a Vietnamese doc.
- **Pick the issues that move the band.** A Band 5 essay has dozens of errors — flagging all of them clutters the page. Mark the errors that, if fixed, would actually raise the score: position contradictions, sentence fragments, subject–verb agreement, key word-form errors, collocation errors that change meaning.
- **Don't rewrite whole paragraphs as a single tracked change.** Examiners and students learn more from many small targeted fixes than from one monolithic rewrite. Split a problem sentence into multiple smaller changes when you can.
- **Use comment-only for structural problems.** If a topic sentence is too long, if the conclusion contradicts the introduction, if an example is too vague — flag it with a comment and explain. Don't try to invent a tracked change that fixes it.
- **Keep comments short.** Two sentences is a good ceiling. One sentence with the rule + one with the fix is the sweet spot.
- **Don't paste the full doc back to the user.** Once the file is written and linked, the user can read it themselves. A one-sentence summary of the band scores is fine; reproducing the prose feedback in chat is noise.

## Failure modes to watch for

- **Segment-original mismatch.** If you accidentally retype the student's text with a different apostrophe, dash, or extra space inside `plain`, the validator will reject the spec. Always copy-paste the student's original text into the `plain` and `del` fields, never retype.
- **Wrong criterion label.** Task 1 uses TA; Task 2 uses TR. Don't switch them.
- **Empty `weaknesses`.** Every essay has weaknesses — even Band 9. If the array is empty the doc will look like a clean grade with no critique.
- **Reviewer name placeholder.** If `reviewer_name` is left as `"Reviewer"` or `"Claude"` on the final run, the doc will say `Reviewer` on every tracked change. Always set this before running.