#!/usr/bin/env python3
"""
compile_excel.py
Builds an IELTS Speaking results spreadsheet from student score data.

Usage:
    python3 compile_excel.py --data '<json>' --output /path/to/output.xlsx

JSON schema (list of student objects):
[
  {
    "name": "Student A",
    "page": 1,
    "fc_codes": "FC-6-1, FC-6-2, FC-5-3",
    "fc": 6,
    "lr_codes": "LR-5-1, LR-5-2",
    "lr": 5,
    "gra_codes": "GRA-6-1, GRA-6-2",
    "gra": 6,
    "pro_codes": "PRO-5-1",
    "pro": 5,
    "overall": 5.5,
    "notes": "âm cuối từ, trọng âm"
  },
  ...
]
"""

import argparse
import json
import sys

try:
    import openpyxl
    from openpyxl.styles import (
        Font, PatternFill, Alignment, Border, Side
    )
    from openpyxl.utils import get_column_letter
except ImportError:
    sys.exit("openpyxl is not installed. Install it first, e.g.:  python3 -m pip install openpyxl")


# ── Colour palette ────────────────────────────────────────────────────────────
CLR_HEADER_BG  = "C00000"   # dark red  (IELTS brand)
CLR_HEADER_FG  = "FFFFFF"   # white text
CLR_GREEN      = "C6EFCE"   # band ≥ 7.0
CLR_YELLOW     = "FFEB9C"   # band 6.0–6.5
CLR_ALT_ROW    = "F5F5F5"   # light grey alternate rows
CLR_SUBHEADER  = "404040"   # dark grey sub-headers


def thin_border():
    thin = Side(style="thin", color="CCCCCC")
    return Border(left=thin, right=thin, top=thin, bottom=thin)


def header_fill():
    return PatternFill("solid", fgColor=CLR_HEADER_BG)


def subheader_fill():
    return PatternFill("solid", fgColor="D9D9D9")


def build_workbook(students: list) -> openpyxl.Workbook:
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Kết quả Speaking"

    # ── Column definitions ────────────────────────────────────────────────────
    # (header text, width, is_score_col)
    COLUMNS = [
        ("STT",             6,  False),
        ("Họ và tên",      22, False),
        ("FC",              6,  True),
        ("LR",              6,  True),
        ("GR",              6,  True),
        ("PR",              6,  True),
        ("Ovr",             7,  True),
        ("Nhận xét chung", 70, False),
    ]

    COL_IDX = {name: i + 1 for i, (name, _, _) in enumerate(COLUMNS)}

    # ── Set column widths ─────────────────────────────────────────────────────
    for i, (_, width, _) in enumerate(COLUMNS, start=1):
        ws.column_dimensions[get_column_letter(i)].width = width

    # ── Header row ────────────────────────────────────────────────────────────
    header_font    = Font(bold=True, color=CLR_HEADER_FG, size=11)
    header_align   = Alignment(horizontal="center", vertical="center",
                                wrap_text=True)

    for i, (name, _, _) in enumerate(COLUMNS, start=1):
        cell = ws.cell(row=1, column=i, value=name)
        cell.font      = header_font
        cell.fill      = header_fill()
        cell.alignment = header_align
        cell.border    = thin_border()

    ws.row_dimensions[1].height = 28
    ws.freeze_panes = "A2"

    # ── Data rows ─────────────────────────────────────────────────────────────
    green_fill  = PatternFill("solid", fgColor=CLR_GREEN)
    yellow_fill = PatternFill("solid", fgColor=CLR_YELLOW)
    alt_fill    = PatternFill("solid", fgColor=CLR_ALT_ROW)

    center  = Alignment(horizontal="center", vertical="center")
    left    = Alignment(horizontal="left",   vertical="center", wrap_text=True)
    code_al = Alignment(horizontal="left",   vertical="center",
                         wrap_text=True, shrink_to_fit=False)

    for row_idx, student in enumerate(students, start=2):
        is_alt = (row_idx % 2 == 0)
        row_bg = alt_fill if is_alt else None

        overall = student.get("overall")
        try:
            band = float(overall)  # used for the row colour only
        except (TypeError, ValueError):
            band = None  # missing or not a number: leave the row uncoloured

        def cell(col_name, value, align=center, is_score=False):
            col = COL_IDX[col_name]
            c   = ws.cell(row=row_idx, column=col, value=value)
            c.alignment = align
            c.border    = thin_border()
            if is_score and band is not None and band >= 7.0:
                c.fill = green_fill
            elif is_score and band is not None and 6.0 <= band <= 6.5:
                c.fill = yellow_fill
            elif row_bg:
                c.fill = row_bg
            return c

        # STT
        cell("STT",             student.get("page", row_idx - 1))
        # Name
        cell("Họ và tên",      student.get("name", ""), align=left)
        # Criterion scores
        cell("FC",              student.get("fc",  ""), is_score=True)
        cell("LR",              student.get("lr",  ""), is_score=True)
        cell("GR",              student.get("gra", ""), is_score=True)
        cell("PR",              student.get("pro", ""), is_score=True)
        # Overall
        ov_cell = cell("Ovr",  overall, is_score=True)
        ov_cell.font = Font(bold=True)
        # Remarks
        cell("Nhận xét chung", student.get("notes", ""), align=left)

        # Row height: scale with remarks length so text is visible
        notes_text = str(student.get("notes") or "")
        col_width_chars = 70  # matches Nhận xét chung column width
        estimated_lines = max(1, len(notes_text) // col_width_chars + notes_text.count("\n") + 1)
        ws.row_dimensions[row_idx].height = max(30, min(estimated_lines * 15, 300))

    # ── Summary row ───────────────────────────────────────────────────────────
    summary_row = len(students) + 2
    ws.row_dimensions[summary_row].height = 20

    def avg(key):
        vals = [s.get(key, 0) for s in students if isinstance(s.get(key), (int, float))]
        return round(sum(vals) / len(vals), 2) if vals else ""

    summary_font = Font(bold=True, italic=True, color="404040")
    summary_fill = PatternFill("solid", fgColor="E8E8E8")

    summary_data = [
        ("STT",             "TB lớp"),
        ("Họ và tên",      ""),
        ("FC",              avg("fc")),
        ("LR",              avg("lr")),
        ("GR",              avg("gra")),
        ("PR",              avg("pro")),
        ("Ovr",             avg("overall")),
        ("Nhận xét chung", ""),
    ]

    for col_name, value in summary_data:
        col = COL_IDX[col_name]
        c = ws.cell(row=summary_row, column=col, value=value)
        c.font      = summary_font
        c.fill      = summary_fill
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.border    = thin_border()

    return wb


def main():
    # Vietnamese file names must print even when Windows output is not UTF-8
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Compile IELTS Speaking Excel report")
    parser.add_argument("--data",   required=True, help="JSON string of student data")
    parser.add_argument("--output", required=True, help="Output .xlsx path")
    args = parser.parse_args()

    try:
        students = json.loads(args.data)
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON: {e}", file=sys.stderr)
        sys.exit(1)

    if not isinstance(students, list):
        students = [students]

    wb = build_workbook(students)
    wb.save(args.output)
    print(f"Saved: {args.output}  ({len(students)} student(s))")


if __name__ == "__main__":
    main()
