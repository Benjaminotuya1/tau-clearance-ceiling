import pandas as pd, numpy as np, rdata, warnings, numpy.linalg as la
warnings.filterwarnings("ignore")
DATA = r"C:\Users\otuya\Downloads\Compressed\ADNIMERGE2\ADNIMERGE2\data\UCBERKELEY_TAU_6MM.rda"
TANK = r"C:\Users\otuya\OneDrive\Documents\001_manuscrip writing\016_Amyloid_Transfer_Function\Paper4_Ceiling\results\patient_tank.csv"
OUT  = r"C:\Users\otuya\OneDrive\Documents\001_manuscrip writing\017_Tau_Clearance_Kinetics\results"

conv = rdata.conversion.convert(rdata.parser.parse_file(DATA))
raw = conv[list(conv.keys())[0]]
raw = raw[raw.TRACER.astype(str).str.upper.isin([])] if False else raw
raw = raw[raw["TRACER"].astype(str).str.upper().isin(["FTP","AV1451"])].copy()

rows = []
for rid, g in raw.dropna(subset=["META_TEMPORAL_SUVR"]).groupby("RID"):
    g = g.sort_values("SCANDATE")
    if g["SCANDATE"].nunique() < 2: continue
    span = (float(g["SCANDATE"].max()) - float(g["SCANDATE"].min())) / 365.25
    if span < 0.5: continue
    y = g["META_TEMPORAL_SUVR"].values.astype(float)
    t = g["SCANDATE"].values.astype(float)
    b = float(np.polyfit(t - t.min(), y, 1)[0] * 365.25)
    rows.append([float(rid), b, int(len(g)), float(span), float(y[0]), float(y[-1])])
ts = pd.DataFrame(rows, columns=["RID","tau_slope","n_scans","span_yr","tau0","tau_end"])

tk = pd.read_csv(TANK).drop_duplicates(subset="RID")
m = ts.merge(tk, on="RID", how="inner")
print("tau-slope subjects:", len(ts), "| merged:", len(m))
print("annual change in MetaTemporal SUVR: mean %.4f  sd %.4f  median %.4f" %
      (ts.tau_slope.mean(), ts.tau_slope.std(), ts.tau_slope.median()))

for lab, pos in [("amyloid positive (CL>=25)",1), ("amyloid negative",0)]:
    d = m[m.amyloid_pos == pos]
    if len(d)==0: continue
    print(" %-26s n=%4d  mean %+0.4f/yr  median %+0.4f  tau0 %.2f  span %.1fy" %
          (lab, len(d), d.tau_slope.mean(), d.tau_slope.median(), d.tau0.mean(), d.span_yr.median()))

ap = m[(m.amyloid_pos==1)].dropna(subset=["slope","tau_slope","PTAU","WMH_pct"])
print("amyloid+ with tau slope + CDR-SB slope + covariates:", len(ap))
print(" corr(tau_slope, CDR-SB slope) r=%.3f rho=%.3f  corr(tau_slope, CL) r=%.3f  corr(tau_slope, tau0) r=%.3f" %
      (ap.tau_slope.corr(ap.slope), ap.tau_slope.corr(ap.slope, method="spearman"),
       ap.tau_slope.corr(ap.CL), ap.tau_slope.corr(ap.tau0)))

def ols(yv, X, names):
    X1 = np.column_stack([np.ones(len(X))] + [np.asarray(X[:, i], float) for i in range(X.shape[1])])
    b, *_ = la.lstsq(X1, np.asarray(yv, float), rcond=None)
    r = np.asarray(yv, float) - X1 @ b
    r2 = 1 - (r**2).sum() / ((np.asarray(yv,float) - np.mean(yv))**2).sum()
    n, p = X1.shape; s2 = (r**2).sum()/(n-p); se = np.sqrt(np.diag(s2*np.linalg.inv(X1.T@X1)))
    print("  %s  R2=%.3f  n=%d" % (names[0], r2, n))
    for nm, bb, ss in zip(names[1:], b[1:], se[1:]):
        print("    %-12s %+0.4f  (se %0.4f, t %+0.2f)" % (nm, bb, ss, bb/ss))

print("\nModel 1: CDR-SB slope ~ amyloid CL + tau_slope + log p-tau + WMH%")
ols(ap.slope.values, np.column_stack([ap.CL.values, ap.tau_slope.values, np.log(ap.PTAU.values), ap.WMH_pct.values]),
    ["slope_cdrsb","amyloid CL","tau slope","log p-tau","WMH%"])
print("\nModel 2: tau_slope ~ amyloid CL")
ols(ap.tau_slope.values, np.column_stack([ap.CL.values]), ["tau_slope","amyloid CL"])
print("\nModel 3: CDR-SB slope ~ amyloid CL + tau_slope only")
ols(ap.slope.values, np.column_stack([ap.CL.values, ap.tau_slope.values]), ["slope_cdrsb","amyloid CL","tau slope"])

ts.to_csv(OUT + r"\tau_pet_slopes.csv", index=False)
m.to_csv(OUT + r"\tau_cdrsb_join.csv", index=False)
print("\nsaved", len(ts), len(m))
