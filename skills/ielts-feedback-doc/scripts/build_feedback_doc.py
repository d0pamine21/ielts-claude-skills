#!/usr/bin/env python3
"""Build an IELTS feedback Word document from a JSON spec.

Usage:
    python build_feedback_doc.py spec.json output.docx

The spec format is documented in the skill's SKILL.md. In short:

    {
      "reviewer_name": "Michael",
      "reviewer_initials": "M",          # optional, defaults to first letter of reviewer_name
      "title": "IELTS Writing Feedback", # optional
      "tasks": [
        {
          "task_type": "Task 1",         # "Task 1" or "Task 2"
          "title": "Bar chart: ...",     # optional
          "prompt": "...",               # optional, shown above the grading
          "grading": {
            "overall": "5.0",
            "criteria": [
              {"name": "TA", "score": 5},
              {"name": "CC", "score": 5},
              {"name": "LR", "score": 5},
              {"name": "GRA", "score": 5}
            ],
            "strengths": ["paragraph 1", "paragraph 2"],
            "weaknesses": ["paragraph 1", "paragraph 2", ...]
          },
          "paragraphs": [
            {"segments": [
              {"plain": "..."},
              {"del": "...", "ins": "...", "comment": "..."},
              {"text": "...", "comment": "..."}
            ]}
          ]
        }
      ]
    }

Segment types:
  - {"plain": "X"}                       — untouched text.
  - {"del": "X", "ins": "Y", "comment"?} — tracked change. Either field
                                           may be empty for pure insert/delete.
  - {"text": "X", "comment": "..."}      — comment-only span (no track change).

The script produces a valid .docx with Track Changes and Comments embedded
inline. Open in Microsoft Word or Google Docs to interact with them.
"""

import json
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path


W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


# ---------- helpers ----------

def now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def xml_escape(s: str) -> str:
    # Drop control characters that XML 1.0 forbids; Word refuses to open a file containing them.
    s = "".join(c for c in s if c in "\t\n\r" or (c >= " " and c not in "\ufffe\uffff"))
    return (s.replace("&", "&amp;")
             .replace("<", "&lt;")
             .replace(">", "&gt;")
             .replace('"', "&quot;"))


def initials_from(name: str) -> str:
    parts = name.strip().split()
    return parts[0][0].upper() if parts and parts[0] else "R"


# ---------- validation ----------

def validate_spec(spec) -> None:
    if not isinstance(spec, dict):
        raise SystemExit("spec must be a JSON object")
    if not spec.get("reviewer_name"):
        raise SystemExit("spec.reviewer_name is required")
    tasks = spec.get("tasks")
    if not isinstance(tasks, list) or not tasks:
        raise SystemExit("spec.tasks must be a non-empty array")

    for ti, task in enumerate(tasks):
        ctx = f"tasks[{ti}]"
        if not isinstance(task, dict):
            raise SystemExit(f"{ctx} must be an object")
        if not task.get("task_type"):
            raise SystemExit(f"{ctx}.task_type is required")

        g = task.get("grading")
        if not isinstance(g, dict):
            raise SystemExit(f"{ctx}.grading is required and must be an object")
        if "overall" not in g:
            raise SystemExit(f"{ctx}.grading.overall is required")
        criteria = g.get("criteria")
        if not isinstance(criteria, list) or not criteria:
            raise SystemExit(f"{ctx}.grading.criteria must be a non-empty array")
        for ci, crit in enumerate(criteria):
            if not isinstance(crit, dict) or "name" not in crit or "score" not in crit:
                raise SystemExit(f"{ctx}.grading.criteria[{ci}] must have 'name' and 'score'")

        paragraphs = task.get("paragraphs")
        if not isinstance(paragraphs, list):
            raise SystemExit(f"{ctx}.paragraphs must be an array")
        for pi, para in enumerate(paragraphs):
            pctx = f"{ctx}.paragraphs[{pi}]"
            segs = para.get("segments")
            if not isinstance(segs, list):
                raise SystemExit(f"{pctx}.segments must be an array")
            for si, seg in enumerate(segs):
                sctx = f"{pctx}.segments[{si}]"
                if not isinstance(seg, dict):
                    raise SystemExit(f"{sctx} must be an object")
                keys = set(seg.keys())
                if "plain" in keys:
                    if not isinstance(seg["plain"], str):
                        raise SystemExit(f"{sctx}.plain must be a string")
                elif "del" in keys or "ins" in keys:
                    if "del" in keys and not isinstance(seg["del"], str):
                        raise SystemExit(f"{sctx}.del must be a string")
                    if "ins" in keys and not isinstance(seg["ins"], str):
                        raise SystemExit(f"{sctx}.ins must be a string")
                    if not seg.get("del") and not seg.get("ins"):
                        raise SystemExit(
                            f"{sctx} is a change segment but both 'del' and 'ins' are empty"
                        )
                elif "text" in keys:
                    if not isinstance(seg["text"], str):
                        raise SystemExit(f"{sctx}.text must be a string")
                    if not seg.get("comment"):
                        raise SystemExit(
                            f"{sctx} is a comment-only segment but has no 'comment'"
                        )
                else:
                    raise SystemExit(
                        f"{sctx} must contain one of: 'plain', 'del'/'ins', or 'text'+'comment'"
                    )


# ---------- state ----------

class State:
    def __init__(self, author: str, initials: str, date: str):
        self.author = author
        self.initials = initials
        self.date = date
        self._next_change_id = 1000
        self._next_comment_id = 0
        self.comments: list[tuple[int, str]] = []

    def new_change_id(self) -> int:
        cid = self._next_change_id
        self._next_change_id += 1
        return cid

    def add_comment(self, text: str) -> int:
        cid = self._next_comment_id
        self._next_comment_id += 1
        self.comments.append((cid, text))
        return cid

    @property
    def change_count(self) -> int:
        return self._next_change_id - 1000

    @property
    def comment_count(self) -> int:
        return self._next_comment_id


# ---------- segment + paragraph rendering ----------

def render_segment(seg: dict, state: State) -> str:
    out = []

    if "plain" in seg:
        text = seg["plain"]
        if text:
            out.append(f'<w:r><w:t xml:space="preserve">{xml_escape(text)}</w:t></w:r>')
        return "".join(out)

    is_change = "del" in seg or "ins" in seg
    comment_text = seg.get("comment")
    cid = state.add_comment(comment_text) if comment_text else None

    if cid is not None:
        out.append(f'<w:commentRangeStart w:id="{cid}"/>')

    if is_change:
        del_text = seg.get("del", "")
        ins_text = seg.get("ins", "")
        if del_text:
            did = state.new_change_id()
            out.append(
                f'<w:del w:id="{did}" w:author="{xml_escape(state.author)}" '
                f'w:date="{state.date}">'
                f'<w:r><w:delText xml:space="preserve">{xml_escape(del_text)}</w:delText></w:r>'
                f'</w:del>'
            )
        if ins_text:
            iid = state.new_change_id()
            out.append(
                f'<w:ins w:id="{iid}" w:author="{xml_escape(state.author)}" '
                f'w:date="{state.date}">'
                f'<w:r><w:t xml:space="preserve">{xml_escape(ins_text)}</w:t></w:r>'
                f'</w:ins>'
            )
    else:
        # comment-only span
        text = seg["text"]
        out.append(f'<w:r><w:t xml:space="preserve">{xml_escape(text)}</w:t></w:r>')

    if cid is not None:
        out.append(f'<w:commentRangeEnd w:id="{cid}"/>')
        out.append(
            '<w:r><w:rPr><w:rStyle w:val="CommentReference"/></w:rPr>'
            f'<w:commentReference w:id="{cid}"/></w:r>'
        )

    return "".join(out)


def heading_paragraph(text: str, style_id: str) -> str:
    return (
        f'<w:p><w:pPr><w:pStyle w:val="{style_id}"/></w:pPr>'
        f'<w:r><w:t xml:space="preserve">{xml_escape(text)}</w:t></w:r></w:p>'
    )


def prose_paragraph(text: str) -> str:
    return (
        '<w:p><w:pPr><w:spacing w:after="120"/></w:pPr>'
        f'<w:r><w:t xml:space="preserve">{xml_escape(text)}</w:t></w:r></w:p>'
    )


def grading_paragraph(text: str) -> str:
    return (
        '<w:p><w:pPr><w:spacing w:before="60" w:after="160"/></w:pPr>'
        '<w:r><w:rPr><w:b/><w:sz w:val="26"/></w:rPr>'
        f'<w:t xml:space="preserve">{xml_escape(text)}</w:t></w:r></w:p>'
    )


def prompt_paragraph(text: str) -> str:
    return (
        '<w:p><w:pPr><w:spacing w:before="120" w:after="240"/></w:pPr>'
        '<w:r><w:rPr><w:b/><w:i/></w:rPr>'
        '<w:t xml:space="preserve">Prompt: </w:t></w:r>'
        '<w:r><w:rPr><w:i/></w:rPr>'
        f'<w:t xml:space="preserve">{xml_escape(text)}</w:t></w:r></w:p>'
    )


def marked_paragraph(para: dict, state: State) -> str:
    body = "".join(render_segment(s, state) for s in para["segments"])
    return f'<w:p><w:pPr><w:spacing w:after="120"/></w:pPr>{body}</w:p>'


def render_task(task: dict, state: State) -> str:
    out = []
    title = task["task_type"]
    if task.get("title"):
        title = f'{task["task_type"]} — {task["title"]}'
    out.append(heading_paragraph(title, "Heading2"))

    if task.get("prompt"):
        out.append(prompt_paragraph(task["prompt"]))

    g = task["grading"]
    out.append(heading_paragraph("Grading", "Heading3"))
    score_line = "Overall " + str(g["overall"]) + "  (" + " | ".join(
        f'{c["name"]} {c["score"]}' for c in g["criteria"]
    ) + ")"
    out.append(grading_paragraph(score_line))

    if g.get("strengths"):
        out.append(heading_paragraph("Strengths", "Heading3"))
        for p in g["strengths"]:
            out.append(prose_paragraph(p))

    if g.get("weaknesses"):
        out.append(heading_paragraph("Weaknesses", "Heading3"))
        for p in g["weaknesses"]:
            out.append(prose_paragraph(p))

    if task.get("paragraphs"):
        out.append(heading_paragraph(
            "Marked-up essay (tracked changes + comments)", "Heading3"
        ))
        for para in task["paragraphs"]:
            out.append(marked_paragraph(para, state))

    return "".join(out)


# ---------- document assembly ----------

def build_document_xml(spec: dict, state: State) -> str:
    body = [heading_paragraph(spec.get("title", "IELTS Writing Feedback"), "Heading1")]
    for task in spec["tasks"]:
        body.append(render_task(task, state))
    body_xml = "".join(body)
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<w:document xmlns:w="{W_NS}">'
        '<w:body>'
        f'{body_xml}'
        '<w:sectPr>'
        '<w:pgSz w:w="12240" w:h="15840"/>'
        '<w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" '
        'w:header="708" w:footer="708" w:gutter="0"/>'
        '</w:sectPr>'
        '</w:body>'
        '</w:document>'
    )


def build_comments_xml(state: State) -> str:
    parts = []
    for cid, text in state.comments:
        parts.append(
            f'<w:comment w:id="{cid}" w:author="{xml_escape(state.author)}" '
            f'w:date="{state.date}" w:initials="{xml_escape(state.initials)}">'
            '<w:p>'
            '<w:r><w:rPr><w:rStyle w:val="CommentReference"/></w:rPr>'
            '<w:annotationRef/></w:r>'
            f'<w:r><w:t xml:space="preserve">{xml_escape(text)}</w:t></w:r>'
            '</w:p></w:comment>'
        )
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<w:comments xmlns:w="{W_NS}">{"".join(parts)}</w:comments>'
    )


STYLES_XML = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    f'<w:styles xmlns:w="{W_NS}">'
    '<w:docDefaults>'
    '<w:rPrDefault><w:rPr>'
    '<w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/>'
    '<w:sz w:val="22"/><w:szCs w:val="22"/>'
    '</w:rPr></w:rPrDefault>'
    '<w:pPrDefault><w:pPr>'
    '<w:spacing w:after="120" w:line="280" w:lineRule="auto"/>'
    '</w:pPr></w:pPrDefault>'
    '</w:docDefaults>'
    '<w:style w:type="paragraph" w:default="1" w:styleId="Normal">'
    '<w:name w:val="Normal"/><w:qFormat/></w:style>'
    '<w:style w:type="paragraph" w:styleId="Heading1">'
    '<w:name w:val="heading 1"/><w:basedOn w:val="Normal"/>'
    '<w:next w:val="Normal"/><w:qFormat/>'
    '<w:pPr><w:spacing w:before="240" w:after="200"/><w:outlineLvl w:val="0"/></w:pPr>'
    '<w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:b/>'
    '<w:color w:val="1F3864"/><w:sz w:val="36"/></w:rPr></w:style>'
    '<w:style w:type="paragraph" w:styleId="Heading2">'
    '<w:name w:val="heading 2"/><w:basedOn w:val="Normal"/>'
    '<w:next w:val="Normal"/><w:qFormat/>'
    '<w:pPr><w:spacing w:before="300" w:after="160"/><w:outlineLvl w:val="1"/></w:pPr>'
    '<w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:b/>'
    '<w:color w:val="2E74B5"/><w:sz w:val="28"/></w:rPr></w:style>'
    '<w:style w:type="paragraph" w:styleId="Heading3">'
    '<w:name w:val="heading 3"/><w:basedOn w:val="Normal"/>'
    '<w:next w:val="Normal"/><w:qFormat/>'
    '<w:pPr><w:spacing w:before="200" w:after="100"/><w:outlineLvl w:val="2"/></w:pPr>'
    '<w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/><w:b/>'
    '<w:color w:val="2E74B5"/><w:sz w:val="24"/></w:rPr></w:style>'
    '<w:style w:type="character" w:styleId="CommentReference">'
    '<w:name w:val="annotation reference"/>'
    '<w:rPr><w:sz w:val="16"/><w:szCs w:val="16"/></w:rPr></w:style>'
    '</w:styles>'
)

CONTENT_TYPES_XML = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
    '<Default Extension="rels" '
    'ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
    '<Default Extension="xml" ContentType="application/xml"/>'
    '<Override PartName="/word/document.xml" '
    'ContentType="application/vnd.openxmlformats-officedocument'
    '.wordprocessingml.document.main+xml"/>'
    '<Override PartName="/word/styles.xml" '
    'ContentType="application/vnd.openxmlformats-officedocument'
    '.wordprocessingml.styles+xml"/>'
    '<Override PartName="/word/comments.xml" '
    'ContentType="application/vnd.openxmlformats-officedocument'
    '.wordprocessingml.comments+xml"/>'
    '<Override PartName="/word/settings.xml" '
    'ContentType="application/vnd.openxmlformats-officedocument'
    '.wordprocessingml.settings+xml"/>'
    '</Types>'
)

ROOT_RELS_XML = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" '
    'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" '
    'Target="word/document.xml"/>'
    '</Relationships>'
)

DOC_RELS_XML = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
    '<Relationship Id="rId1" '
    'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" '
    'Target="styles.xml"/>'
    '<Relationship Id="rId2" '
    'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/comments" '
    'Target="comments.xml"/>'
    '<Relationship Id="rId3" '
    'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/settings" '
    'Target="settings.xml"/>'
    '</Relationships>'
)

SETTINGS_XML = (
    '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
    f'<w:settings xmlns:w="{W_NS}"></w:settings>'
)


def write_docx(out_path: Path, spec: dict) -> State:
    state = State(
        author=spec["reviewer_name"],
        initials=spec.get("reviewer_initials") or initials_from(spec["reviewer_name"]),
        date=now_iso(),
    )
    document_xml = build_document_xml(spec, state)
    comments_xml = build_comments_xml(state)

    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", CONTENT_TYPES_XML)
        zf.writestr("_rels/.rels", ROOT_RELS_XML)
        zf.writestr("word/document.xml", document_xml)
        zf.writestr("word/styles.xml", STYLES_XML)
        zf.writestr("word/comments.xml", comments_xml)
        zf.writestr("word/settings.xml", SETTINGS_XML)
        zf.writestr("word/_rels/document.xml.rels", DOC_RELS_XML)

    return state


def main() -> None:
    if len(sys.argv) != 3:
        print(
            "Usage: build_feedback_doc.py spec.json output.docx",
            file=sys.stderr,
        )
        sys.exit(1)

    spec_path = Path(sys.argv[1])
    out_path = Path(sys.argv[2])

    try:
        spec = json.loads(spec_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise SystemExit(f"Invalid JSON in {spec_path}: {e}")

    validate_spec(spec)
    state = write_docx(out_path, spec)
    print(
        f"Wrote {out_path} — {state.comment_count} comments, "
        f"{state.change_count} tracked-change runs"
    )


if __name__ == "__main__":
    main()
