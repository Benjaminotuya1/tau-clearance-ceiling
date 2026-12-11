"""Build title page and cover letter for the Paper 5 submission (Bulletin of Mathematical Biology)."""
import json, os, re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RES = os.path.join(ROOT, "results")

TITLE = ("Potency is not the binding constraint: a kinetic calibration of what "
         "tau-clearing modalities can and cannot achieve")
AUTHOR = "Benjamin Goodluck Otuya"
AFFIL = ("Department of Biomedical Engineering, Ahmadu Bello University, "
         "Zaria, Kaduna State, Nigeria")
EMAIL = "otuyabenjamin2000@gmail.com"
ORCID = "0009-0005-9583-6728"
RUNNING = "Kinetic ceiling for tau clearance"
JOURNAL = "Bulletin of Mathematical Biology"
PUBLISHER = "Springer"

J = json.load(open(os.path.join(RES, "v4_robustness.json"), encoding="utf-8"))


def base_doc():
    d = Document()
    s = d.sections[0]
    s.page_height, s.page_width = Cm(29.7), Cm(21.0)
    for a in ("top_margin", "bottom_margin", "left_margin", "right_margin"):
        setattr(s, a, Cm(2.5))
    st = d.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(11.5)
    pf = st.paragraph_format
    pf.line_spacing = 1.5
    pf.space_after = Pt(6)
    return d


def para(doc, text, size=11.5, bold=False, italic=False, align="left",
         space_before=0, space_after=6):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    p.alignment = {"left": WD_ALIGN_PARAGRAPH.LEFT,
                   "center": WD_ALIGN_PARAGRAPH.CENTER,
                   "justify": WD_ALIGN_PARAGRAPH.JUSTIFY}[align]
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    return p


def counts():
    d = Document(os.path.join(HERE, "Manuscript_BMB.docx"))
    ps = [p.text.strip() for p in d.paragraphs]
    abs_i = next(i for i, t in enumerate(ps) if t.lower().startswith("abstract"))
    kw_i = next(i for i, t in enumerate(ps) if t.lower().startswith("keywords"))
    abstract = " ".join(t for t in ps[abs_i + 1:kw_i] if t)
    body_i = next(i for i, t in enumerate(ps) if t.startswith("1. Introduction"))
    end_i = next(i for i, t in enumerate(ps) if t.startswith("Statements and Declarations") or t == "References")
    keep = []
    for t in ps[body_i:end_i]:
        if not t:
            continue
        if re.match(r"^(Table|Fig\.|Figure)\s", t):
            continue
        if re.match(r"^\d+(\.\d+)?\.?\s", t) and len(t.split()) < 12:
            continue
        keep.append(t)
    body = " ".join(keep)
    return len(abstract.split()), len(body.split())


def title_page():
    d = base_doc()
    para(d, "Title page", 11.5, bold=True, space_after=12)
    para(d, TITLE, 14, bold=True, space_after=12)
    para(d, AUTHOR, 12, bold=True, space_after=4)
    para(d, AFFIL, 11, italic=True, space_after=12)

    para(d, "Corresponding author", 11.5, bold=True, space_after=2)
    for line in [AUTHOR, AFFIL, "E-mail: " + EMAIL, "ORCID: " + ORCID]:
        para(d, line, 11, space_after=0)

    n_abs, n_body = counts()
    rows = [
        ("Running title", RUNNING),
        ("Article type", "Original Research"),
        ("Target journal", JOURNAL + " (Springer, hybrid; subscription route, no APC)"),
        ("Abstract length", "%d words" % n_abs),
        ("Main text length", "{:,} words (Introduction to Conclusions)".format(
            json.load(open(os.path.join(HERE, "manuscript_meta_bmb.json")))["body_words"])),
        ("Tables", "3 (Tables 1-3, main text)"),
        ("Figures", "3 (Figs. 1-3, main text)"),
        ("References", "45"),
        ("Supplementary material", "1 file (Tables S1-S5, Notes S1-S3)"),
        ("Keywords", "tau; targeted protein degradation; clearance kinetics; "
                     "Alzheimer's disease; tau PET; mathematical model"),
    ]
    para(d, "Manuscript metrics", 11.5, bold=True, space_before=12, space_after=2)
    for k, v in rows:
        p = d.add_paragraph()
        r1 = p.add_run(k + ": ")
        r1.bold = True
        r1.font.size = Pt(11)
        r2 = p.add_run(v)
        r2.font.size = Pt(11)
        p.paragraph_format.space_after = Pt(2)

    para(d, "Statements and Declarations", 11.5, bold=True, space_before=12, space_after=2)
    for line in [
        "Single author; no co-authors to declare.",
        "No funding received for this work.",
        "No competing interests.",
        "No ethics approval required (secondary analysis of de-identified public data).",
        "Data availability: ADNI (adni.loni.usc.edu) and the ADNI Data Use Agreement.",
        "Code availability: https://github.com/Benjaminotuya1/tau-clearance-ceiling",
    ]:
        p = d.add_paragraph(line, style="List Bullet")
        p.paragraph_format.space_after = Pt(2)
        for r in p.runs:
            r.font.size = Pt(11)

    out = os.path.join(HERE, "Title_Page_BMB.docx")
    d.save(out)
    print("saved", out)
    return n_abs


def cover_letter(n_abs):
    d = base_doc()
    para(d, "11 December 2026", 11, space_after=12)
    para(d, "Professor Matthew J. Simpson", 11, space_after=0)
    para(d, "Editor-in-Chief", 11, italic=True, space_after=0)
    para(d, JOURNAL, 11, italic=True, space_after=0)
    para(d, PUBLISHER, 11, space_after=0)
    para(d, "Single-blind peer review", 11, italic=True, space_after=12)

    para(d, "Dear Professor Simpson,", 11.5, space_after=8)

    body = [
        ("I submit for consideration as an Original Research article the manuscript entitled "
         "\u201c" + TITLE + "\u201d. It is a single-author theoretical-and-empirical "
         "study that asks a question the field has largely avoided: not whether a "
         "tau-lowering modality is potent, but whether potency is even the variable "
         "that decides the outcome."),

        ("The paper makes three claims, each supported by analysis reported in the "
         "text. First, the arithmetic of turnover sets a ceiling that no binding "
         "affinity can lift: a modality three times faster than physiological "
         "clearance still leaves the pool growing unless the human turnover "
         "half-life exceeds 57 years, and fails a 25%% reduction over two years "
         "unless it exceeds 8.3 years. Across four orders of magnitude of plausible "
         "half-lives the required multiplier runs from 1.0001 to 4.5, so the "
         "ceiling is not an artefact of an unlucky parameter choice. "
         "Second, in 545 participants with at least two tau PET scans from ADNI, 442 "
         "of whom also have paired clinical follow-up, measured accumulation is "
         "%0.1f%% per year (median), small enough relative to turnover that the "
         "inequality is satisfied by a multiplier near 1.001: the algebra is "
         "calibrated against data rather than asserted. Third, and most "
         "importantly for trial design, the quantity that carries the clinical "
         "signal is the tau level, not its rate: adding tau level to a model of "
         "CDR-SB change raises R\u00b2 by 0.222 (partial F = 56.8), whereas adding "
         "the rate raises it by 0.012 (F = 2.3), and this dissociation also holds "
         "within person. The practical consequence is quantitative: a level-based "
         "endpoint needs 15-22 participants per arm, a rate-based endpoint 67-286."
         % (100 * J["cohort"]["g_median"])),

        ("I believe the manuscript fits the " + JOURNAL + " specifically because its "
         "argument is a modelling argument: an ordinary-differential-equation "
         "inequality, calibrated against longitudinal imaging, used to derive "
         "design constraints for experiments. The closest prior work "
         "(Weickenmeier et al., 2019; Sch\u00e4fer et al., 2021) models spatial "
         "spread of tau; none of it addresses the clearance-side budget that this "
         "paper isolates, and none of it converts that budget into sample sizes. "
         "The work is written to be falsifiable: the text states in advance the "
         "three observations that would refute it."),

        ("The manuscript is not under consideration elsewhere, has not been "
         "published in any form, and I am its sole author. I have no funding and "
         "no competing interests, and I request the subscription route so that no "
         "article processing charge is incurred. All data are previously published "
         "and de-identified (ADNI, adni.loni.usc.edu); all code and derived tables "
         "are archived at https://github.com/Benjaminotuya1/tau-clearance-ceiling. "
         "Every reference was verified against Crossref or PubMed, and the audit "
         "table (DOI, volume, pages, and match score for each entry) is provided as "
         "supplementary material so that the editor and reviewers can check it "
         "without re-searching."),

        ("I would be glad to respond to any query, and I thank you for considering "
         "the work."),
    ]
    for t in body:
        para(d, t, 11, align="justify", space_after=8)

    para(d, "Yours sincerely,", 11, space_before=8, space_after=16)
    para(d, AUTHOR, 11.5, bold=True, space_after=0)
    para(d, AFFIL, 10.5, italic=True, space_after=0)
    para(d, EMAIL + "  |  ORCID " + ORCID, 10.5, space_after=0)

    out = os.path.join(HERE, "Cover_Letter_BMB.docx")
    d.save(out)
    print("saved", out)


if __name__ == "__main__":
    n = title_page()
    cover_letter(n)
