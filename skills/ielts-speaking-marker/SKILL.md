---
name: ielts-speaking-marker
description: |
  Automates IELTS Speaking assessment marking from annotated band descriptor PDFs.
  Use this skill whenever a teacher has a PDF of IELTS Speaking Band Descriptor sheets
  where bullet points have been circled/annotated by hand to mark student performance.
  The skill reads each page, identifies which descriptors were annotated, converts them
  to standardised codes, computes band scores, and compiles everything into an Excel
  spreadsheet — one row per student.

  Trigger on any of these situations:
  - "mark my speaking sheets", "read my annotations from the PDF"
  - "score the speaking PDF", "compile speaking results into a spreadsheet"
  - "process IELTS speaking assessments", "extract my marking from the band descriptor PDF"
  - "build a spreadsheet from my speaking scores"
  - Any upload of a speaking band descriptor PDF where the teacher mentions annotations,
    circles, markings, or wants scores extracted
  - Any request that combines an IELTS speaking PDF with "Excel", "spreadsheet",
    "scores", "report", or "codes"
---

# IELTS Speaking Marker

Automates the full marking pipeline: PDF → annotations → codes → scores → Excel report.

## What each page looks like

Each PDF page is one student's assessment sheet. The sheet shows the IELTS Speaking
Band Descriptor table (public version) with four columns: Fluency and Coherence (FC),
Lexical Resource (LR), Grammatical Range and Accuracy (GRA), and Pronunciation (PRO).

The teacher marks a student by circling bullet points in the table. A page typically has:
- A handwritten circled number (①②③…) at top-left indicating the student's order
- The student's name handwritten next to the number
- Circles drawn around relevant bullet points in some or all columns
- Occasionally handwritten notes alongside a descriptor (e.g. specific words, issues)

## Workflow

### Step 1 — Render the PDF as images

Use Ghostscript to render each relevant page as a PNG. 150 DPI gives sufficient
resolution to read both printed text and handwritten annotations clearly.

```bash
gs -dNOPAUSE -dBATCH -sDEVICE=png16m -r150 \
   -dFirstPage=FIRST -dLastPage=LAST \
   -sOutputFile=/tmp/ielts_page_%02d.png \
   /path/to/file.pdf
```

If the user doesn't specify a page range, render all pages. If they say "pages 1–3",
set FIRST=1 LAST=3 accordingly.

### Step 2 — Read each page image

For each rendered PNG, use the Read tool to view the image. Extract:

1. **Student name** — handwritten at the top of the page (next to circled number)
2. **Student number** — the circled digit (①=1, ②=2, etc.) — use as the page/order reference
3. **Annotated descriptors** — for each of the four columns, identify which bullet
   points have been circled. A circle appears as a drawn ring around the bullet dot
   at the start of the descriptor text, or around the whole line.
4. **Handwritten notes** — any text written alongside a descriptor (e.g. "ending sounds",
   "stress", specific overused words like "and / like")

### Step 3 — Map annotations to codes

Look up each annotated descriptor in `references/band_descriptors_coded.md` and find
its code. The code format is `[CRITERION]-[BAND]-[ITEM]` (e.g. FC-6-1, PRO-5-1).

Match by descriptor text. The reference file groups descriptors by criterion and band
with their codes — scan for the closest textual match to what was circled on the sheet.

If a descriptor is ambiguous or unclear, flag it with a `?` suffix (e.g. `FC-6-1?`)
so the teacher can verify.

### Step 4 — Compute scores

**Criterion score** (FC, LR, GRA, PRO individually):
- Extract the band number from each code (the middle digit: FC-**6**-1 → 6)
- Mean of all band numbers for that criterion
- Round to the nearest whole number (if exactly 0.5, round up)

Example: FC-6-1, FC-6-2, FC-5-3 → (6+6+5)/3 = 5.67 → FC = 6
Example: FC-6-1, FC-5-2, FC-5-3 → (6+5+5)/3 = 5.33 → FC = 5

**Overall score**:
- Mean of the four criterion scores
- Round to the nearest 0.5 (standard IELTS rounding)

Example: FC=6, LR=5, GRA=6, PRO=5 → (6+5+6+5)/4 = 5.5 → Overall = 5.5
Example: FC=5, LR=6, GRA=6, PRO=6 → (5+6+6+6)/4 = 5.75 → Overall = 6.0

### Step 5 — Write remarks (Nhận xét chung)

For each student, write a single Vietnamese paragraph covering all four criteria,
suitable for parents and students to read. Keep the language accessible — avoid
technical jargon where possible.

Structure the remarks in this order:
1. One sentence on Độ trôi chảy (FC score) — what the student does well and what limits them
2. One sentence on Từ vựng (LR score) — range and paraphrase ability
3. One sentence on Ngữ pháp (GR score) — accuracy and range of structures
4. One sentence on Phát âm (PR score) — intelligibility and specific issues if noted
5. One or two sentences on Điểm cần cải thiện — the 1–2 most impactful things to work on

Use the descriptor text from `references/band_descriptors_coded.md` as the source
of truth for what each code means. Translate the meaning into plain Vietnamese.
Include any handwritten teacher notes (e.g. "âm cuối từ", specific overused words)
naturally within the relevant criterion sentence.

**Example tone** (Band 5–6 student):
"Em nói tương đối lưu loát với các chủ đề đơn giản, tuy nhiên khi nói về các ý
phức tạp hơn thì mạch nói còn bị gián đoạn. Vốn từ đủ để diễn đạt nhưng chưa
linh hoạt, việc thay đổi từ ngữ đôi khi chưa thành công. Ngữ pháp ở mức khá —
em dùng được cả câu đơn và câu phức, dù lỗi trong câu phức còn xảy ra thường
xuyên. Phát âm cần chú ý hơn ở âm cuối từ và trọng âm. Để cải thiện, em nên
luyện nói về các chủ đề trừu tượng và mở rộng vốn từ theo chủ đề."

### Step 6 — Compile the Excel report

Collect all students' data into a Python list, then run `scripts/compile_excel.py`
to produce the spreadsheet.

Pass data as a JSON string argument — the `notes` field should contain the full
Vietnamese remarks paragraph generated in Step 5:

```bash
python3 /path/to/skill/scripts/compile_excel.py \
  --data '[{"name":"Student A","page":1,"fc":6,"lr":5,"gra":6,"pro":5,"overall":5.5,"notes":"Em nói tương đối lưu loát..."},...]' \
  --output /path/to/output/IE2504_Speaking_Scores.xlsx
```

Save the output Excel file to the user's workspace folder.

## Output format

The Excel file has one row per student with these columns:

| Column | Content |
|--------|---------|
| STT | Student order number (from circled digit) |
| Họ và tên | Student name |
| FC | FC criterion score (whole number) |
| LR | LR criterion score |
| GR | GRA criterion score |
| PR | PRO criterion score |
| Ovr | Overall speaking score (nearest 0.5) |
| Nhận xét chung | Natural language remarks compiled from the codes |

Use bold headers, freeze the top row, and auto-fit column widths.
Apply conditional formatting to the Ovr column:
- ≥ 7.0 → green fill
- 6.0–6.5 → yellow fill
- ≤ 5.5 → no fill (default)

## Error handling

- If Ghostscript is not available, instruct the user to install poppler-utils and use
  pdfimages, or ask them to provide the pages as image files directly.
- If a page has no visible annotations, record all code columns as empty and scores
  as 0, and add "Không có khoanh" in Ghi chú.
- If the student name is illegible, use "Học viên [STT]" as a placeholder and flag
  in Ghi chú.

## Reference files

- `references/band_descriptors_coded.md` — Full lookup table: descriptor text → code,
  organised by criterion and band. Load this when mapping annotations to codes.
- `scripts/compile_excel.py` — Python script to build the Excel file. Run via bash.
