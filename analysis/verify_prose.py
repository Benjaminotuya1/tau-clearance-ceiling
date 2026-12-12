"""Verify prose statistics against the join CSV; do not write anything."""
import csv, math, os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
rows = list(csv.DictReader(open(os.path.join(ROOT, "results", "tau_cdrsb_join.csv"), encoding="utf-8")))

def col(name, rs, cast=float):
    return np.array([cast(r[name]) for r in rs])

P = [r for r in rows if float(r["amyloid_pos"]) == 1.0]
N = [r for r in rows if float(r["amyloid_pos"]) == 0.0]
print("rows total", len(rows), "P", len(P), "N", len(N))

slope = col("tau_slope", P)
tau0 = col("tau0", P)
print("P slope mean", round(slope.mean(), 4), "median", round(np.median(slope), 4),
      "sd", round(slope.std(ddof=1), 4))
print("P tau0 mean", round(tau0.mean(), 3), "sd", round(tau0.std(ddof=1), 3))
print("g mean/mean", round(np.mean(slope) / np.mean(tau0), 4),
      "g median/median", round(np.median(slope) / np.median(tau0), 4),
      "frac neg", round(np.mean(slope <= 0), 4))

nslope = col("tau_slope", N)
print("N slope mean", round(nslope.mean(), 4),
      "ratio", round(np.mean(nslope) / np.mean(col("tau0", N)), 4))

span = col("span_yr", P)
dTau = col("tau_end", P) - tau0
dCdr = col("slope", P) * span
cl = col("CL", P)
X = np.column_stack([np.ones(len(P)), slope, tau0, cl, span])
beta, *_ = np.linalg.lstsq(X, dCdr, rcond=None)
resid = dCdr - X @ beta
n, p = X.shape
s2 = resid @ resid / (n - p)
se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
r2 = 1 - (resid @ resid) / ((dCdr - dCdr.mean()) @ (dCdr - dCdr.mean()))
labels = ["intercept", "rate(tslope)", "level(tau0)", "amyloid(CL)", "span"]
for i, lab in enumerate(labels):
    print("wp", lab, "beta", round(beta[i], 4), "t", round(beta[i] / se[i], 2))
print("wp R2", round(r2, 3), "n", n, "p", p)
print("wp adj R2", round(1 - (1 - r2) * (n - 1) / (n - p - 1), 3))
