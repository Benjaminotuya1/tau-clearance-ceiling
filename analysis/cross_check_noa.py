"""Cross-file consistency check: counts, title, audit row, Note S3 references."""
import os, csv, io, re, json
from docx import Document

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PKG = os.path.join(ROOT, "manuscript", "Submission_Package_NOA")

def load(name):
    d = Document(os.path.join(PKG, name))
    parts = [p.text for p in d.paragraphs]
    for t in d.tables:
        for row in t.rows:
            for c in row.cells:
                parts.append(c.text)
    return "\n".join(parts)

man = load("03_Manuscript_NOA.docx")
cl = load("01_Cover_Letter_NOA.docx")
tp = load("02_Title_Page_NOA.docx")
si = load("07_Supplementary_Material_NOA.docx")

# abstract / body word counts from builder manifest
meta = json.load(open(os.path.join(ROOT, "manuscript", "manuscript_meta_noa.json"), encoding="utf-8"))
print("meta body_words:", meta.get("body_words"), "n_refs:", meta.get("n_refs"), "cited:", meta.get("cited"))

# DOI count and citation keys
dois = man.count("https://doi.org/")
print("manuscript DOI links:", dois)

# title present in front matter
print("title in cover letter:", "State versus flux" in cl)
print("title in title page:", "State versus flux" in tp)
print("old title absent in cover letter:", "Potency is not the binding constraint: a kinetic" not in cl)

# audit CSV
csv_path = os.path.join(PKG, "05_Reference_Audit.csv")
rows = list(csv.DictReader(io.open(csv_path, encoding="utf-8")))
print("audit rows:", len(rows))
keys = [r["key"] for r in rows]
print("sato2018 in audit:", "sato2018" in keys)
sato = next(r for r in rows if r["key"] == "sato2018")
print("sato doi:", sato["doi"], "| match:", sato["match_score"])

# Note S3 / audit table mentions in manuscript 2.5 and cover letter
print("manuscript mentions Note S3:", "Note S3" in man)
print("cover letter mentions audit table:", "audit" in cl.lower())
print("SI Note S3 heading:", "Reference verification protocol" in si)
print("SI audit CSV named:", "Reference_Audit" in si or "audit table" in si.lower())

# citation key coverage: every listed key appears in text author-year form
refs = json.load(open(os.path.join(ROOT, "results", "references.json"), encoding="utf-8"))["verified"]
missing = []
for r in refs:
    fam = r["authors"].split(",")[0].strip()
    year = str(r["year"])
    if (fam + " " + year) not in man and (fam + " et al. " + year) not in man and (fam + " and") not in man:
        missing.append(r["key"])
print("uncited-by-key heuristic:", missing)
