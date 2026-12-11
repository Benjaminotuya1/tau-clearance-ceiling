"""Builds results/tau_pet_slopes.csv and results/tau_cdrsb_join.csv (participant-level, not distributed).

Requires: ADNIMERGE2 UCBERKELEY_TAU_6MM.rda, and the amyloid-clearance table from the
companion Paper 4 model (columns RID, CL, amyloid_pos, slope, PTAU, WMH_pct).
Set ADNI_TAU_RDA and PAPER4_TANK_CSV before running.
"""
import os, sys, pandas as pd, numpy as np, rdata, warnings, numpy.linalg as la
warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "results")
DATA = os.environ.get("ADNI_TAU_RDA")
TANK = os.environ.get("PAPER4_TANK_CSV")
if not DATA or not TANK:
    sys.exit("Set ADNI_TAU_RDA (UCBERKELEY_TAU_6MM.rda) and PAPER4_TANK_CSV (patient_tank.csv).")

conv = rdata.conversion.convert(rdata.parser.parse_file(DATA))
raw = conv[list(conv.keys())[0]]
raw = raw[raw["TRACER"].astype(str).str.upper().isin(["FTP","AV1451"])].copy()
rows = []
for rid, g in raw.dropna(subset=["META_TEMPORAL_SUVR"]).groupby("RID"):
    g = g.sort_values("SCANDATE")
    if g["SCANDATE"].nunique() < 2: continue
    span = (float(g["SCANDATE"].max()) - float(g["SCANDATE"].min()))/365.25
    if span < 0.5: continue
    y = g["META_TEMPORAL_SUVR"].values.astype(float); t = g["SCANDATE"].values.astype(float)
    b = float(np.polyfit(t-t.min(), y, 1)[0]*365.25)
    rows.append([float(rid), b, int(len(g)), float(span), float(y[0]), float(y[-1])])
ts = pd.DataFrame(rows, columns=["RID","tau_slope","n_scans","span_yr","tau0","tau_end"])
tk = pd.read_csv(TANK).drop_duplicates(subset="RID")
m  = ts.merge(tk, on="RID", how="inner")
ts.to_csv(os.path.join(OUT, "tau_pet_slopes.csv"), index=False)
m.to_csv(os.path.join(OUT, "tau_cdrsb_join.csv"), index=False)
print("saved:", len(ts), len(m))

def spear(x, y):
    x = pd.Series(x); y = pd.Series(y)
    r = np.corrcoef(x.rank(), y.rank())[0,1]
    return float(r)

ap = m[m.amyloid_pos==1]
print("\namyloid+ n=%d ; with CDR-SB slope %d ; with p-tau %d ; all three %d" %
      (len(ap), ap.slope.notna().sum(), ap.PTAU.notna().sum(),
       ap.dropna(subset=["slope","PTAU","WMH_pct"]).shape[0]))

apx = ap.dropna(subset=["slope","tau_slope"])
print("amyloid+ with both slopes: n=%d" % len(apx))
print("  r(tau_slope, CDR-SB slope) = %+.3f ; rho = %+.3f" % (apx.tau_slope.corr(apx.slope), spear(apx.tau_slope, apx.slope)))
print("  r(tau_slope, baseline tau0) = %+.3f ; r(tau0, CDR-SB slope) = %+.3f" % (apx.tau_slope.corr(apx.tau0), apx.tau0.corr(apx.slope)))
print("  r(tau_slope, amyloid CL) = %+.3f" % apx.tau_slope.corr(apx.CL))
print("  tau slope: mean %+.4f  sd %.4f  median %+.4f  frac_negative %.1f%%" %
      (apx.tau_slope.mean(), apx.tau_slope.std(), apx.tau_slope.median(), 100*(apx.tau_slope<0).mean()))

def ols(yv, X, names):
    X1 = np.column_stack([np.ones(len(X))] + [np.asarray(X[:,i], float) for i in range(X.shape[1])])
    y = np.asarray(yv, float); b, *_ = la.lstsq(X1, y, rcond=None)
    res = y - X1@b; r2 = 1 - (res**2).sum()/((y-y.mean())**2).sum()
    n,p = X1.shape; s2 = (res**2).sum()/(n-p); se = np.sqrt(np.diag(s2*np.linalg.inv(X1.T@X1)))
    print("  %-28s R2=%.3f n=%d" % (names[0], r2, n))
    for nm, bb, ss in zip(names[1:], b[1:], se[1:]):
        print("     %-12s %+0.4f (se %0.4f, t %+0.2f)" % (nm, bb, ss, bb/ss))

print("\n[A] CDR-SB slope ~ amyloid CL + tau_slope + log p-tau + WMH%")
a1 = ap.dropna(subset=["slope","tau_slope","PTAU","WMH_pct"])
ols(a1.slope.values, np.column_stack([a1.CL, a1.tau_slope, np.log(a1.PTAU), a1.WMH_pct]),
    ["slope_cdrsb","amyloid CL","tau slope","log p-tau","WMH%"])
print("\n[B] CDR-SB slope ~ amyloid CL + tau_slope   (no p-tau, larger n)")
a2 = apx.dropna(subset=["slope","tau_slope","CL"])
ols(a2.slope.values, np.column_stack([a2.CL, a2.tau_slope]), ["slope_cdrsb","amyloid CL","tau slope"])
print("\n[C] tau_slope ~ amyloid CL  (does amyloid load drive tau accumulation?)")
a3 = apx.dropna(subset=["tau_slope","CL"])
ols(a3.tau_slope.values, np.column_stack([a3.CL]), ["tau_slope","amyloid CL"])
print("\n[D] tau_slope ~ baseline tau0 + amyloid CL")
a4 = apx.dropna(subset=["tau_slope","tau0","CL"])
ols(a4.tau_slope.values, np.column_stack([a4.tau0, a4.CL]), ["tau_slope","baseline tau","amyloid CL"])
