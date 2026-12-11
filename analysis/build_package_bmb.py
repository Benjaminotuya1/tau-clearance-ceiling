"""Assemble the Bulletin of Mathematical Biology submission package.

Copies the Word files built by build_manuscript_bmb.py / build_frontmatter_bmb.py
and build_supplementary.py into manuscript/Submission_Package_BMB, renders the
checklist and reviewer list as Word, and regenerates the reference-audit table.
"""

import os
import shutil
import sys
import csv
import io

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MS = os.path.join(ROOT, "manuscript")
FIG = os.path.join(ROOT, "figures")
PKG = os.path.join(MS, "Submission_Package_BMB")
MD = os.path.join(MS, "markdown_sources")

sys.path.insert(0, HERE)
from build_package_docs import render, audit_docx  # noqa: E402


def copy(src, dst):
    shutil.copyfile(os.path.join(MS, src), os.path.join(PKG, dst))
    print("copied", dst)


def main():
    os.makedirs(os.path.join(PKG, "04_Figures"), exist_ok=True)

    copy("Cover_Letter_BMB.docx", "01_Cover_Letter_BMB.docx")
    copy("Title_Page_BMB.docx", "02_Title_Page_BMB.docx")
    copy("Manuscript_BMB.docx", "03_Manuscript_BMB.docx")
    copy("Supplementary_Material_JTB.docx", "07_Supplementary_Material_BMB.docx")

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

    render(os.path.join(MD, "00_Submission_Checklist_BMB.md"),
           os.path.join(PKG, "00_Submission_Checklist.docx"))
    render(os.path.join(MD, "06_Suggested_Reviewers_BMB.md"),
           os.path.join(PKG, "06_Suggested_Reviewers.docx"))
    print("package assembled at", PKG)


if __name__ == "__main__":
    main()
