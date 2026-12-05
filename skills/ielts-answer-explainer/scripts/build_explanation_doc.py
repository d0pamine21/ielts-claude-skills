# -*- coding: utf-8 -*-
"""
Build an IELTS Reading/Listening answer-explanation Word document from a JSON
content file.

Usage:
    python3 build_explanation_doc.py content.json "output.docx"

The JSON schema is documented in references/doc-content-schema.md. This script
only handles layout and styling; all wording comes from the JSON. It uses
python-docx (preinstalled) so there is no need for npm / docx-js.
"""
import json
import sys

from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

NAVY = RGBColor(0x1F, 0x39, 0x64)
BLUE = RGBColor(0x2E, 0x75, 0xB6)
GREEN = RGBColor(0x1E, 0x7A, 0x34)
RED = RGBColor(0xB3, 0x1B, 0x1B)
AMBER = RGBColor(0xB8, 0x6A, 0x00)
GREY = RGBColor(0x44, 0x44, 0x44)


def answer_color(answer):
    """Pick a colour for an answer label based on its text."""
    a = (answer or "").strip().upper()
    if a in ("YES", "TRUE", "T", "Y"):
        return GREEN
    if a in ("NO", "FALSE", "F", "N"):
        return RED
    if a in ("NOT GIVEN", "NG"):
        return AMBER
    return GREEN  # multiple choice / matching: correct answer shown in green


def shade(cell, hex_color):
    el = OxmlElement('w:shd')
    el.set(qn('w:val'), 'clear')
    el.set(qn('w:color'), 'auto')
    el.set(qn('w:fill'), hex_color)
    cell._tc.get_or_add_tcPr().append(el)


def add_border(paragraph, edge='bottom', size='6', color='2E75B6', space='2'):
    """Insert a paragraph border. pBdr must precede spacing/ind in w:pPr, so
    insert at position 0."""
    pPr = paragraph._p.get_or_add_pPr()
    bd = OxmlElement('w:pBdr')
    e = OxmlElement('w:' + edge)
    e.set(qn('w:val'), 'single')
    e.set(qn('w:sz'), size)
    e.set(qn('w:space'), space)
    e.set(qn('w:color'), color)
    bd.append(e)
    pPr.insert(0, bd)


class Builder:
    def __init__(self):
        self.doc = Document()
        style = self.doc.styles['Normal']
        style.font.name = 'Calibri'
        style.font.size = Pt(11)
        style.element.rPr.rFonts.set(qn('w:eastAsia'), 'Calibri')
        for sec in self.doc.sections:
            sec.left_margin = Inches(1)
            sec.right_margin = Inches(1)
            sec.top_margin = Inches(0.9)
            sec.bottom_margin = Inches(0.9)

    # ---- low-level helpers ----
    def heading(self, text, size=14, color=NAVY, before=16, after=6, rule=False):
        p = self.doc.add_paragraph()
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        r = p.add_run(text)
        r.bold = True
        r.font.size = Pt(size)
        r.font.color.rgb = color
        if rule:
            add_border(p)
        return p

    def body(self, text, italic=False, color=None, before=2, after=6, size=11):
        p = self.doc.add_paragraph()
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        r = p.add_run(text)
        r.italic = italic
        r.font.size = Pt(size)
        if color:
            r.font.color.rgb = color
        return p

    def labelled(self, label, text='', label_color=BLUE, text_color=None,
                 bold_text=False, after=6):
        p = self.doc.add_paragraph()
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(after)
        rl = p.add_run(label + '  ')
        rl.bold = True
        rl.font.color.rgb = label_color
        rl.font.size = Pt(11)
        if text:
            rt = p.add_run(text)
            rt.font.size = Pt(11)
            rt.bold = bold_text
            if text_color:
                rt.font.color.rgb = text_color
        return p

    def bullet(self, label, text):
        p = self.doc.add_paragraph(style='List Bullet')
        p.paragraph_format.space_after = Pt(4)
        if label:
            rl = p.add_run(label)
            rl.bold = True
            rl.font.size = Pt(11)
            rl.font.color.rgb = NAVY
        rt = p.add_run((' ' if label else '') + text)
        rt.font.size = Pt(11)
        return p

    def quote(self, text):
        p = self.doc.add_paragraph()
        p.paragraph_format.left_indent = Inches(0.3)
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(6)
        add_border(p, edge='left', size='18', color='BBD3EA', space='8')
        r = p.add_run('“' + text + '”')
        r.italic = True
        r.font.size = Pt(10.5)
        r.font.color.rgb = GREY
        return p

    def evidence(self, ev):
        """ev may be a string or a list of strings."""
        self.labelled('Evidence in the passage:')
        if isinstance(ev, (list, tuple)):
            for q in ev:
                self.quote(q)
        elif ev:
            self.quote(ev)

    # ---- sections ----
    def title_block(self, data):
        t = self.doc.add_paragraph()
        t.alignment = WD_ALIGN_PARAGRAPH.CENTER
        t.paragraph_format.space_after = Pt(2)
        r = t.add_run(data.get('title', 'IELTS — Answer Key & Detailed Explanations'))
        r.bold = True
        r.font.size = Pt(17)
        r.font.color.rgb = NAVY

        if data.get('passage_title'):
            s = self.doc.add_paragraph()
            s.alignment = WD_ALIGN_PARAGRAPH.CENTER
            s.paragraph_format.space_after = Pt(2)
            r = s.add_run(data['passage_title'])
            r.bold = True
            r.font.size = Pt(12.5)
            r.font.color.rgb = BLUE

        if data.get('subtitle'):
            s = self.doc.add_paragraph()
            s.alignment = WD_ALIGN_PARAGRAPH.CENTER
            s.paragraph_format.space_after = Pt(10)
            r = s.add_run(data['subtitle'])
            r.italic = True
            r.font.size = Pt(10.5)
            r.font.color.rgb = GREY

        div = self.doc.add_paragraph()
        div.paragraph_format.space_after = Pt(8)
        add_border(div, edge='bottom', size='12', color='1F3964', space='1')

    def overview(self, data):
        if not (data.get('overview') or data.get('task_types')):
            return
        self.heading('Overview', size=14)
        if data.get('overview'):
            self.body(data['overview'])
        for item in data.get('task_types', []):
            label, txt = (item if isinstance(item, (list, tuple)) else (item, ''))
            self.bullet(label, txt)

    def answer_key(self, data):
        rows = data.get('answer_key', [])
        if not rows:
            return
        self.heading('Answer Key at a Glance', size=14, rule=True)
        tbl = self.doc.add_table(rows=1, cols=3)
        tbl.style = 'Table Grid'
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        widths = [Inches(1.1), Inches(2.9), Inches(2.4)]
        hdr = tbl.rows[0].cells
        for i, txt in enumerate(['Q #', 'Answer', 'Question Type']):
            hdr[i].text = ''
            p = hdr[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(txt)
            r.bold = True
            r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            r.font.size = Pt(11)
            shade(hdr[i], '1F3964')
        for idx, row in enumerate(rows):
            row = list(row) + [''] * (3 - len(row))
            cells = tbl.add_row().cells
            for i, v in enumerate(row[:3]):
                cells[i].text = ''
                p = cells[i].paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                r = p.add_run(str(v))
                r.font.size = Pt(10.5)
                if i == 0:
                    r.bold = True
                    r.font.color.rgb = NAVY
                if i == 1:
                    r.bold = True
                    r.font.color.rgb = BLUE
            if idx % 2 == 1:
                for c in cells:
                    shade(c, 'EEF3F9')
        for r in tbl.rows:
            for i, c in enumerate(r.cells):
                c.width = widths[i]
        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)

    def question(self, q):
        qtype = q.get('type', 'match')
        num = q.get('number', '')
        ans = q.get('answer', '')
        self.heading('Question %s  —  Answer: %s' % (num, ans),
                     size=12.5, color=BLUE, before=14, after=4)

        if qtype == 'mc':
            if q.get('question'):
                self.body(q['question'], italic=True, color=GREY, after=4)
            for opt in q.get('options', []):
                letter, txt = (opt if isinstance(opt, (list, tuple)) else ('', opt))
                p = self.doc.add_paragraph()
                p.paragraph_format.left_indent = Inches(0.25)
                p.paragraph_format.space_after = Pt(1)
                rl = p.add_run((letter + '.  ') if letter else '')
                rt = p.add_run(txt)
                is_ans = bool(letter) and letter.strip().upper() == str(ans).strip().upper()
                if is_ans:
                    rl.bold = rt.bold = True
                    rl.font.color.rgb = rt.font.color.rgb = GREEN
                rl.font.size = rt.font.size = Pt(10.5)
            self.evidence(q.get('evidence'))
            if q.get('why_right'):
                self.labelled('Why %s is correct:' % ans, q['why_right'])
            if q.get('why_wrong'):
                self.labelled('Why the other options fail:', q['why_wrong'],
                              label_color=RED, after=8)
        elif qtype == 'statement':
            if q.get('statement'):
                self.labelled('Statement:', q['statement'], label_color=NAVY,
                              text_color=GREY, after=4)
            self.evidence(q.get('evidence'))
            if q.get('explanation'):
                self.labelled('Explanation:', q['explanation'],
                              label_color=answer_color(ans), after=8)
        else:  # 'match' and any completion/matching layout
            if q.get('prompt'):
                self.labelled('Summary / sentence:', q['prompt'],
                              label_color=NAVY, text_color=GREY, after=4)
            self.evidence(q.get('evidence'))
            if q.get('explanation'):
                self.labelled('Explanation:', q['explanation'],
                              label_color=GREEN, after=8)

    def parts(self, data):
        for part in data.get('parts', []):
            self.heading(part.get('heading', 'Questions'), size=14, rule=True)
            if part.get('intro'):
                self.body(part['intro'], italic=True, color=GREY, after=8)
            for q in part.get('questions', []):
                self.question(q)

    def notes(self, data):
        for item in data.get('notes', []):
            head, txt = (item if isinstance(item, (list, tuple)) else ('Note', item))
            self.heading(head, size=12, color=NAVY, before=14, after=4)
            self.body(txt, after=8)

    def takeaways(self, data):
        tk = data.get('takeaways', [])
        if not tk:
            return
        self.heading('Key Takeaways for This Test', size=14, rule=True)
        for item in tk:
            label, txt = (item if isinstance(item, (list, tuple)) else ('', item))
            self.bullet(label, txt)

    def build(self, data, out_path):
        self.title_block(data)
        self.overview(data)
        self.answer_key(data)
        self.parts(data)
        self.notes(data)
        self.takeaways(data)
        self.doc.save(out_path)


def main():
    if len(sys.argv) < 3:
        print('Usage: python3 build_explanation_doc.py content.json output.docx')
        sys.exit(1)
    with open(sys.argv[1], 'r', encoding='utf-8') as f:
        data = json.load(f)
    Builder().build(data, sys.argv[2])
    print('SAVED:', sys.argv[2])


if __name__ == '__main__':
    main()
