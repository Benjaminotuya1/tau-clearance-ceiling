"""Offline refresh of Reference_Audit.csv from references.json (no live Crossref call).

Mirrors the citation string in build_references.py so the audit table stays consistent
with the verified records. Writes manuscript/Reference_Audit.csv.
"""
import csv, json, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RES = os.path.join(ROOT, "results")
MS = os.path.join(ROOT, "manuscript")

def cite(r):
    vol = r["volume"]
    tail = vol
    if r["issue"]:
        tail += "(%s)" % r["issue"]
    if r["pages"]:
        tail += ":" + r["pages"]
    return "%s %s. %s. %s;%s. doi:%s" % (
        r["authors"].rstrip(".") + ".", r["title"].rstrip(".") + ".",
        r["journal"].rstrip(".") + ".", r["year"], tail if tail else "", r["doi"])

ref = json.load(open(os.path.join(RES, "references.json"), encoding="utf-8"))["verified"]
ref = sorted(ref, key=lambda r: (r["key"]))
with open(os.path.join(MS, "Reference_Audit.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["key", "citation", "doi", "journal", "year", "volume", "pages",
                "match_score", "role"])
    for r in ref:
        w.writerow([r["key"], cite(r), r["doi"], r["journal"], r["year"],
                    r["volume"], r["pages"], r["match"], r["role"]])
print("audit rows:", len(ref))
