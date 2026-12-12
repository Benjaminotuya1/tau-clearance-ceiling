"""Assemble the Neurobiology of Aging submission package.

Copies the Word files built by build_manuscript_noa.py / build_frontmatter_noa.py /
build_supplementary_noa.py into manuscript/Submission_Package_NOA, renders the
checklist and reviewer list as Word, regenerates the reference-audit table, and
writes the standalone Highlights file required by Elsevier.
"""
import os
import shutil
import sys

from docx import Document
from docx.shared import Pt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MS = os.path.join(ROOT, "manuscript")
FIG = os.path.join(ROOT, "figures")
PKG = os.path.join(MS, "Submission_Package_NOA")
MD = os.path.join(MS, "markdown_sources")

sys.path.insert(0, HERE)
from build_package_docs import render, audit_docx  # noqa: E402

HIGHLIGHTS = [
    "Reachability, not potency, caps the benefit of a tau-clearing molecule",
    "Tau level, not accumulation rate, predicts CDR-SB decline in ADNI",
    "Level endpoint, total burden: 15-22/arm; rate 67-286; excess-tau in Table S3",
    "A reported PET reduction bounds the reachable fraction f from below",
    "Turnover inequality is slack by 2-4 orders of magnitude below a decade",
]


def copy(src, dst):
    shutil.copyfile(os.path.join(MS, src), os.path.join(PKG, dst))
    print("copied", dst)


def build_highlights():
    d = Document()
    st = d.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(11)
    p = d.add_paragraph()
    r = p.add_run("Highlights")
    r.bold = True
    for h in HIGHLIGHTS:
        assert len(h) <= 85, "highlight over 85 chars: %s" % h
        par = d.add_paragraph(style="List Bullet")
        par.add_run(h)
    out = os.path.join(PKG, "08_Highlights.docx")
    d.save(out)
    print("saved", out)


def main():
    os.makedirs(os.path.join(PKG, "04_Figures"), exist_ok=True)

    copy("Cover_Letter_NOA.docx", "01_Cover_Letter_NOA.docx")
    copy("Title_Page_NOA.docx", "02_Title_Page_NOA.docx")
    copy("Manuscript_NOA.docx", "03_Manuscript_NOA.docx")
    copy("Supplementary_Material_NOA.docx", "07_Supplementary_Material_NOA.docx")

    for n in (1, 2, 3):
        for f in os.listdir(FIG):
            if f.startswith("Fig%d_" % n):
                shutil.copyfile(os.path.join(FIG, f),
                                os.path.join(PKG, "04_Figures", f))
                print("figure", f)

    audit_csv = os.path.join(MS, "Reference_Audit.csv")
    shutil.copyfile(audit_csv, os.path.join(PKG, "05_Reference_Audit.csv"))
    audit_docx(os.path.join(PKG, "05_Reference_Audit.csv"),
               os.path.join(PKG, "05_Reference_Audit.docx"))

    render(os.path.join(MD, "00_Submission_Checklist_NOA.md"),
           os.path.join(PKG, "00_Submission_Checklist.docx"))
    render(os.path.join(MD, "06_Suggested_Reviewers_NOA.md"),
           os.path.join(PKG, "06_Suggested_Reviewers.docx"))

    build_highlights()
    print("package assembled at", PKG)


if __name__ == "__main__":
    main()
