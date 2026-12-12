"""Final QA on the revised NOA package DOCXs; read-only assertions."""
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
cl = load("01_Cover_Letter_NOA.docx")

checks = []
def check(label, cond):
    checks.append((label, bool(cond)))

for bad in ["Paper 4", "0.18%", "0.358", "0.146", "0.312",
            "positive Centiloid value", "Bulletin", "Springer", "BMB-D",
            "UCBERKELEY_AMY_PVC", "480", "760", "three claims",
            "change-from-baseline standard deviation was not available"]:
    check("manuscript absent: %s" % bad, bad not in man)

for good in ["State versus flux", "Verification", "Sato et al. (2018)",
             "23 \u00b1 6.4", "1.185", "0.244", "0.338", "0.213",
             "484", "756", "193", "301", "0.049", "0.061", "0.17%"]:
    check("manuscript present: %s" % good, good in man)

for decl in ["Declaration of interest", "Generative AI", "Funding",
             "Data availability", "Verification"]:
    check("declaration present: %s" % decl, decl in man)

n_doi = man.count("https://doi.org/")
check("46 reference DOI links (got %d)" % n_doi, n_doi == 46)

# Cover letter: two main claims, no stale count
check("cover letter two main claims", "two main claims" in cl)
check("cover letter no three claims", "three claims" not in cl)

# SI: fixes landed
check("SI S4 caption n=166", "(n = 166, amyloid-positive)" in si)
check("SI no old S4 n=442", "n = 442)" not in si)
check("SI S2 header Delta SUVR", "\u0394 SUVR" in si)
check("SI no old S2 header", "SUVR at 18 mo" not in si)
check("SI TAU_6MM named", "UCBERKELEY_TAU_6MM" in si)
check("SI AMY_6MM named", "UCBERKELEY_AMY_6MM" in si)
check("SI split-window TAUPVC_6MM named", "UCBERKELEY_TAUPVC_6MM" in si)
check("SI Note S3 present", "Note S3" in si)
check("SI Note S2 present", "Note S2" in si)
check("SI level excess rows present",
      all(x in si for x in ["excess tau", "756", "484", "301", "193"]))
check("SI change SD row present", "change SD" in si and "0.213" in si)

fails = [l for l, ok in checks if not ok]
for l, ok in checks:
    print(("PASS" if ok else "FAIL"), l)
print("\n%d checks, %d failures" % (len(checks), len(fails)))
raise SystemExit(1 if fails else 0)
