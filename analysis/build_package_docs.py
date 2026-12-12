"""Render the submission-package text files as Word documents.

Editorial Manager wants Word files, so the checklist, the suggested reviewers and
the reference audit are generated here from their plain-text sources. Figures
stay as PNG and the audit also stays available as CSV.

Run after 00_Submission_Checklist.md / 06_Suggested_Reviewers.md change.
"""

import os
import re
import csv
import io

import docx
from docx.shared import Pt, Cm, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

PKG = os.path.dirname(os.path.abspath(__file__)).replace("analysis", "manuscript/Submission_Package")
SRC = os.path.dirname(os.path.abspath(__file__)).replace("analysis", "manuscript")

BODY_FONT = "Times New Roman"


def _set_font(run, size=11, bold=False, italic=False, mono=False):
    run.font.name = "Consolas" if mono else BODY_FONT
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic


def _add_runs(par, text):
    """Handle **bold**, *italic* and `code` inline markers."""
    text = text.replace("`", "")
    pattern = re.compile(r"\*\*(.+?)\*\*|\*(.+?)\*")
    pos = 0
    for m in pattern.finditer(text):
        if m.start() > pos:
            _set_font(par.add_run(text[pos:m.start()]))
        if m.group(1):
            _set_font(par.add_run(m.group(1)), bold=True)
        else:
            _set_font(par.add_run(m.group(2)), italic=True)
        pos = m.end()
    if pos < len(text):
        _set_font(par.add_run(text[pos:]))


def _page_number_footer(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    _set_font(run, size=9, italic=True)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    run._r.addnext(fld)


def _style_base(doc):
    st = doc.styles["Normal"]
    st.font.name = BODY_FONT
    st.font.size = Pt(11)
    st.paragraph_format.space_after = Pt(6)
    st.paragraph_format.line_spacing = 1.15


def _split_blocks(text):
    blocks, cur = [], []
    for line in text.splitlines():
        if line.strip() == "":
            if cur:
                blocks.append(cur)
                cur = []
        else:
            cur.append(line.rstrip())
    if cur:
        blocks.append(cur)
    return blocks


def _render_prose(doc, block):
    """One paragraph per block, but keep short "Label: value" lines separate."""
    meta = re.compile(r"^[A-Z][A-Za-z \-]{0,25}:\s")
    groups, cur = [], []
    for l in block:
        s = l.strip()
        if meta.match(s):
            if cur:
                groups.append(cur)
            cur = [s]
        else:
            cur.append(s)
    if cur:
        groups.append(cur)
    for g in groups:
        par = doc.add_paragraph()
        _add_runs(par, " ".join(g))
        par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY


def _is_table(block):
    return all(l.strip().startswith("|") for l in block) and len(block) >= 3


def _table(doc, block, widths=None):
    cells = [[c.strip() for c in l.strip().strip("|").split("|")] for l in block]
    header = cells[0]
    body = [r for r in cells[2:]]
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    for i, h in enumerate(header):
        cell = t.rows[0].cells[i]
        cell.text = ""
        par = cell.paragraphs[0]
        _set_font(par.add_run(h), size=9, bold=True)
    for row in body:
        cells_row = t.add_row().cells
        for i, v in enumerate(row[: len(header)]):
            par = cells_row[i].paragraphs[0]
            _set_font(par.add_run(v), size=9)
    if widths:
        for r in t.rows:
            for i, w in enumerate(widths):
                r.cells[i].width = Cm(w)
    return t


def render(md_path, out_path, title=None, landscape=False):
    text = io.open(md_path, encoding="utf-8").read()
    doc = docx.Document()
    _style_base(doc)
    sec = doc.sections[0]
    sec.top_margin = Cm(2.2)
    sec.bottom_margin = Cm(2.2)
    sec.left_margin = Cm(2.4)
    sec.right_margin = Cm(2.4)
    if landscape:
        sec.orientation = WD_ORIENT.LANDSCAPE
        sec.page_width, sec.page_height = sec.page_height, sec.page_width
    _page_number_footer(sec)

    for block in _split_blocks(text):
        first = block[0]
        if first.startswith("# "):
            par = doc.add_paragraph()
            _set_font(par.add_run(first[2:].strip()), size=15, bold=True)
            par.paragraph_format.space_after = Pt(10)
        elif first.startswith("## "):
            par = doc.add_paragraph()
            _set_font(par.add_run(first[3:].strip()), size=12.5, bold=True)
            par.paragraph_format.space_before = Pt(10)
            par.paragraph_format.space_after = Pt(4)
        elif _is_table(block):
            ncol = len([c for c in block[0].strip().strip("|").split("|")])
            widths = {4: [4.4, 2.0, 6.6, 2.3], 3: [7.0, 2.2, 2.4]}.get(ncol)
            _table(doc, block, widths=widths)
            doc.add_paragraph().paragraph_format.space_after = Pt(2)
        elif all(l.lstrip().startswith(("- ", "* ")) for l in block):
            for l in block:
                body = l.lstrip()[2:]
                body = body.replace("[x]", "\u2713").replace("[ ]", "\u2610")
                par = doc.add_paragraph(style="List Bullet")
                _add_runs(par, body)
                par.paragraph_format.space_after = Pt(3)
        elif all(re.match(r"^\d+\.\s", l.lstrip()) for l in block):
            for l in block:
                body = re.sub(r"^\d+\.\s", "", l.lstrip())
                par = doc.add_paragraph(style="List Number")
                _add_runs(par, body)
                par.paragraph_format.space_after = Pt(3)
        else:
            _render_prose(doc, block)
    doc.save(out_path)
    print("saved", out_path)
    return out_path


def audit_docx(csv_path, out_path):
    rows = list(csv.DictReader(io.open(csv_path, encoding="utf-8")))
    doc = docx.Document()
    _style_base(doc)
    sec = doc.sections[0]
    sec.orientation = WD_ORIENT.LANDSCAPE
    sec.page_width, sec.page_height = sec.page_height, sec.page_width
    sec.top_margin = sec.bottom_margin = Cm(1.8)
    sec.left_margin = sec.right_margin = Cm(1.8)
    _page_number_footer(sec)

    par = doc.add_paragraph()
    _set_font(par.add_run("Reference audit \u2014 %d entries, resolved DOI by DOI" % len(rows)), size=14, bold=True)
    par = doc.add_paragraph()
    _set_font(
        par.add_run(
            "Every entry was resolved against a live bibliographic record. Match score is the "
            "token-overlap similarity between the title in the manuscript and the title returned by "
            "the resolver; 1.000 means an exact match. Role is the job the citation does in the "
            "argument, so that a reviewer can check any single claim without re-searching. "
            "Produced by analysis/build_references.py and re-verified before submission."
        ),
        size=9,
        italic=True,
    )

    cols = ["#", "Key", "Citation", "DOI", "Journal", "Year", "Vol", "Pages", "Match", "Role"]
    t = doc.add_table(rows=1, cols=len(cols))
    t.style = "Table Grid"
    for i, c in enumerate(cols):
        cell = t.rows[0].cells[i]
        cell.text = ""
        _set_font(cell.paragraphs[0].add_run(c), size=8, bold=True)
    for n, r in enumerate(rows, start=1):
        cit = re.sub(r"\.\.+", ".", r["citation"]).replace(" .", ".")
        cells = t.add_row().cells
        vals = [str(n), r["key"], cit, r["doi"], r["journal"], r["year"],
                r["volume"], r["pages"], r["match_score"], r["role"]]
        for i, v in enumerate(vals):
            cells[i].text = ""
            _set_font(cells[i].paragraphs[0].add_run(v), size=7.5)
    widths = [0.8, 2.4, 9.6, 4.4, 3.4, 1.2, 1.0, 1.9, 1.2, 2.4]
    for row in t.rows:
        for i, w in enumerate(widths):
            row.cells[i].width = Cm(w)
    doc.save(out_path)
    print("saved", out_path)


if __name__ == "__main__":
    render(os.path.join(SRC, "markdown_sources", "00_Submission_Checklist.md"),
           os.path.join(PKG, "00_Submission_Checklist.docx"))
    render(os.path.join(SRC, "markdown_sources", "06_Suggested_Reviewers.md"),
           os.path.join(PKG, "06_Suggested_Reviewers.docx"))
    audit_docx(os.path.join(PKG, "05_Reference_Audit.csv"),
               os.path.join(PKG, "05_Reference_Audit.docx"))
