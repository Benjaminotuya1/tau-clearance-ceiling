"""Final QA on the built NOA package DOCXs; read-only assertions."""
import os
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
si = load("07_Supplementary_Material_NOA.docx")

checks = []
def check(label, cond):
    checks.append((label, bool(cond)))

# Manuscript: forbidden residue
for bad in ["Paper 4", "0.18%", "0.358", "0.146", "0.312",
            "positive Centiloid value", "Bulletin", "Springer", "BMB-D"]:
    check("manuscript absent: %s" % bad, bad not in man)

# Manuscript: corrected values present
for good in ["Centiloid value of at least 25", "0.134", "0.354", "0.141",
             "0.345", "0.307", "0.17%"]:
    check("manuscript present: %s" % good, good in man)

# Declarations and AI disclosure
check("Declaration of interest present", "Declaration of interest" in man)
check("Generative AI disclosure present", "Declaration of Generative AI" in man)
check("Funding statement present", "Funding" in man)
check("Data availability present", "Data availability" in man)

# Reference count from DOI links
n_doi = man.count("https://doi.org/")
check("45 reference DOI links (got %d)" % n_doi, n_doi == 45)

# SI: fixes landed
check("SI S4 caption n=166", "(n = 166, amyloid-positive)" in si)
check("SI no old S4 n=442", "n = 442)" not in si)
check("SI S2 header Delta SUVR", "\u0394 SUVR" in si)
check("SI no old S2 header", "SUVR at 18 mo" not in si)
check("SI TAU_6MM named", "UCBERKELEY_TAU_6MM" in si)
check("SI AMY_6MM named", "UCBERKELEY_AMY_6MM" in si)
check("SI split-window TAUPVC_6MM named", "UCBERKELEY_TAUPVC_6MM" in si)
check("SI no legacy TAUPVC/AMY_PVC names",
      "UCBERKELEY_TAUPVC" not in si.replace("UCBERKELEY_TAUPVC_6MM", "") and
      "UCBERKELEY_AMY_PVC" not in si)

# SI reference count
check("SI 45 refs audit referenced", "45" in si)

fails = [l for l, ok in checks if not ok]
for l, ok in checks:
    print(("PASS" if ok else "FAIL"), l)
print("\n%d checks, %d failures" % (len(checks), len(fails)))
raise SystemExit(1 if fails else 0)
