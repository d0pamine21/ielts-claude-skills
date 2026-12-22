# Docx Insertion Recipe

This is the exact recipe for inserting an Approach + Sample block under each task heading in a source Word file (the typical livestream-prep file: "Livestream 22-05.docx" or similar). Follow these steps; the mistakes the recipe heads off are the ones that cost real time when they slip through.

The recipe relies on the `docx` skill — load it first if you haven't already.

---

## Why edit XML instead of using python-docx for writes

The source file usually contains a chart image, custom paragraph IDs (`w14:paraId`, `w14:textId`), and styling that we want to preserve. The safest path is to **unpack the docx**, edit the XML directly using string replacement, and **repack** with validation. python-docx is fine for reading and verification, but for inserts that need to land at exact positions (between the chart image and the Task 2 prompt, for instance), XML editing is more reliable.

---

## Step-by-step

### 1. Unpack a fresh copy

Always unpack from the current state of the file. If you've packed and want to make further edits, unpack the just-packed file again — don't rely on the previous `unpacked/` directory.

```bash
python3 /path/to/skills/docx/scripts/office/unpack.py "/path/to/Source.docx" unpacked/
```

The unpack script pretty-prints the XML, merges adjacent runs, and converts smart quotes to XML entities so they survive editing.

### 2. Read `unpacked/word/document.xml`

Find the existing "Task 1" and "Task 2" anchor points. The pattern is usually:

- `Task 1` text inside `<w:t>Task 1</w:t>` in a paragraph.
- A following paragraph holding the chart image (`<w:drawing>` block with `<wp:inline>` and a `<pic:pic>` reference to `rId4` or similar).
- A `Task 2:` paragraph containing the essay prompt.

Locate the **closing `</w:p>` of the image-holding paragraph** (this is the insertion point for the Task 1 block) and the **closing `</w:p>` of the Task 2 prompt paragraph** (the insertion point for the Task 2 block).

### 3. Build the insertion XML

Each block follows the same shape: bold "Approach" heading → one paragraph per plan element → blank paragraph → bold "Sample answer" heading → one paragraph per body paragraph → trailing blank paragraph (only before Task 2 prompt, to give breathing room).

Use this paragraph template for plain prose:

```xml
<w:p>
  <w:pPr><w:rPr><w:lang w:val="en-US"/></w:rPr></w:pPr>
  <w:r><w:rPr><w:lang w:val="en-US"/></w:rPr><w:t xml:space="preserve">PROSE GOES HERE</w:t></w:r>
</w:p>
```

For a bold heading, add `<w:b/>` to the run properties:

```xml
<w:p>
  <w:pPr><w:rPr><w:lang w:val="en-US"/></w:rPr></w:pPr>
  <w:r><w:rPr><w:b/><w:lang w:val="en-US"/></w:rPr><w:t>Approach</w:t></w:r>
</w:p>
```

For a blank paragraph (vertical breathing room):

```xml
<w:p>
  <w:pPr><w:rPr><w:lang w:val="en-US"/></w:rPr></w:pPr>
</w:p>
```

Always use `xml:space="preserve"` on `<w:t>` when the text has leading/trailing spaces or contains special characters. It's harmless to use it everywhere.

### 4. Use XML entities for smart quotes and apostrophes

Real apostrophes and curly quotes don't survive round-trips reliably. Always encode:

| Entity | Character |
|---|---|
| `&#x2018;` | left single quote `‘` |
| `&#x2019;` | right single / apostrophe `’` |
| `&#x201C;` | left double quote `“` |
| `&#x201D;` | right double quote `”` |
| `&#x2014;` | em-dash `—` (literal em-dash is also fine; the entity is just safer for diffs) |

For example, *women's 5* should be written `women&#x2019;s 5`. *"do housework"* should be written `&#x201C;do housework&#x201D;`.

### 5. Break the approach across paragraphs

The plan must be one paragraph per numbered item — never a single dense block. Use this exact pattern under the **Approach** heading:

```
<bold> Approach
A <prompt-type> task. Plan in four paragraphs:
(1) Introduction — …
(2) Overview / Body 1 — …
(3) Body 1 / Body 2 — …
(4) Body 2 / Conclusion — …
Language to aim for: …
<blank paragraph>
<bold> Sample answer (~N words)
<body paragraph 1>
<body paragraph 2>
<body paragraph 3>
<body paragraph 4 if relevant>
```

The dashes inside the plan items can be em-dashes (`—`) or hyphens; em-dashes read more professional.

### 6. Insert with the `Edit` tool

Use `Edit` to find the existing closing `</w:p>` of the anchor paragraph and replace it with the same `</w:p>` followed by the new block. Keep the original `</w:p>` intact — you're appending sibling paragraphs after it, not modifying it.

For an in-place edit between two known siblings (e.g. after the image paragraph and before the Task 2 prompt paragraph), use enough surrounding XML in the `old_string` to uniquely identify the position.

### 7. Repack and validate

```bash
python3 /path/to/skills/docx/scripts/office/pack.py unpacked/ "/path/to/Source.docx" --original "/path/to/Source.docx"
```

Passing `--original` to the same file rewrites it in place. The pack script auto-validates; expect to see *"All validations PASSED!"*. If validation fails:

- Check for unbalanced XML tags first.
- Check that `xml:space="preserve"` is on any `<w:t>` with leading/trailing whitespace.
- Check that all `<w:r>` runs are properly closed.

### 8. Verify with python-docx

Read the final file back and confirm the structure end-to-end:

```python
from docx import Document
doc = Document('/path/to/Source.docx')
for i, p in enumerate(doc.paragraphs):
    text = p.text.strip()
    print(f'[{i}] {text[:100] if text else "(blank)"}')
```

Check that:

- *"Approach"* appears after each task prompt.
- The numbered plan items are on separate paragraphs (not merged).
- *"Sample answer"* appears in bold (the text alone will show — bold won't, but if the prior paragraphs match the template, it's almost certainly fine).
- The body paragraphs follow in order.
- The chart image is still present (count `<w:drawing>` elements via zipfile if you want to be sure).

If anything looks wrong, fix the XML and re-pack. Don't tell the user the work is done if verification reveals a problem.

---

## When there's no source docx

If the user provided typed prompts instead of a file, build a fresh docx using the `docx` skill's `docx-js` creation flow. Use the same paragraph structure as above (task prompt → Approach → plan paragraphs → blank → Sample answer → body paragraphs), and save to the user's Co-working space folder with a sensible filename (e.g. `IELTS-sample-<date>.docx`).

---

## Common failure modes

- **Approach reads as a wall of text.** You collapsed the plan into one paragraph. Re-split into one item per paragraph.
- **Straight apostrophes (`'`) show up in the final file.** You forgot to encode `&#x2019;`. Re-unpack, find-and-replace, repack.
- **Image is gone.** You probably edited at the wrong anchor or deleted a paragraph that contained the `<w:drawing>` block. Restore from the source and try again with a smaller surgical edit.
- **Validation fails on repack.** Look for unclosed tags or missing `xml:space="preserve"`. The pack script error message usually points at the line.
