# JSON content schema for build_explanation_doc.py

Write all answer and explanation content into one JSON file, then run:

```
python3 scripts/build_explanation_doc.py content.json "output.docx"
```

The script handles all styling. You only supply the wording.

## Top-level fields

| Field | Required | Purpose |
|-------|----------|---------|
| `title` | yes | Document title, e.g. "IELTS Academic Reading — Answer Key & Detailed Explanations" |
| `passage_title` | recommended | Name of the passage / listening section |
| `subtitle` | optional | e.g. "Questions 27–40 · Multiple Choice, TRUE/FALSE/NOT GIVEN, Summary Completion" |
| `overview` | recommended | One paragraph introducing the test and how to read the document |
| `task_types` | optional | List of `[label, text]` pairs, rendered as bullets describing each question group |
| `answer_key` | recommended | List of `[number, answer, type]` rows for the at-a-glance table |
| `parts` | yes | List of Part objects (the explanations) |
| `notes` | optional | List of `[heading, text]` pairs for extra notes (e.g. unused matching options) |
| `takeaways` | optional | List of `[label, text]` pairs, rendered as closing study-tip bullets |

## Part object

```json
{
  "heading": "Part 1 · Multiple Choice (Questions 27–31)",
  "intro": "Optional italic sentence shown under the part heading, or omit.",
  "questions": [ ... ]
}
```

Group questions by type into Parts; keep numerical order inside each Part.

## Question objects

There are three layouts, chosen by the `type` field.

### type "mc" — multiple choice

```json
{
  "type": "mc",
  "number": "27",
  "answer": "D",
  "question": "What point does Shester make about Barr's book in the first paragraph?",
  "options": [
    ["A", "It gives a highly original explanation for urban development."],
    ["B", "Elements of Barr's research papers are incorporated throughout the book."],
    ["C", "Other books on the subject have taken a different approach."],
    ["D", "It covers a range of factors that affected the development of New York."]
  ],
  "evidence": "The book combines geology, history, economics, and a lot of data ...",
  "why_right": "The first paragraph stresses that the book draws on several fields ...",
  "why_wrong": "A — never claims the explanation is original. B — a trap: only the latter chapters ..."
}
```

The option whose letter equals `answer` is automatically highlighted green.

### type "statement" — TRUE/FALSE/NOT GIVEN or YES/NO/NOT GIVEN

```json
{
  "type": "statement",
  "number": "32",
  "answer": "NO",
  "statement": "The description in the first chapter ... lacks interest.",
  "evidence": "Barr begins chapter one by ... giving a fascinating account ...",
  "explanation": "The writer calls it a 'fascinating account', the opposite of 'lacks interest' ..."
}
```

`answer` may be YES / NO / NOT GIVEN / TRUE / FALSE — the Explanation label is
colour-coded automatically (green / red / amber).

### type "match" — everything else

Use for matching headings, matching information/features/names, matching
sentence endings, summary/note/table/flow-chart/diagram completion, sentence
completion, and short answer.

```json
{
  "type": "match",
  "number": "36",
  "answer": "H — specific areas",
  "prompt": "... the lack of bedrock does not explain why skyscrapers are absent from (36) ...",
  "evidence": "Chapter seven tackles the 'bedrock myth' ...",
  "explanation": "The passage explains skyscrapers are missing from one particular zone ..."
}
```

For `answer`, include both the option letter and the value when relevant
(e.g. `"H — specific areas"`); for completion-from-passage just give the word(s).
`prompt` is the gapped sentence, the heading list item, or the statement being
matched.

## Notes

- `evidence` may be a single string **or a list of strings** if more than one
  quotation is needed.
- Use straight quotes in the JSON; the script adds curly quotation marks around
  evidence automatically.
- Omit any optional field rather than passing an empty value.
- All text is plain — no Markdown. Keep each explanation a few sentences long.
