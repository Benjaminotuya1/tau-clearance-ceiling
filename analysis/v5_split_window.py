"""Split-window test for the level-versus-rate question (Section 3.4, Table S5).

For participants with at least three tau PET scans, the meta-temporal SUVR at the
first scan ("level") and the slope fitted to the later scans ("late slope") are
computed in disjoint windows and regressed against each other. Requires ADNI
access (UCBERKELEY_TAUPVC_6MM) and results/tau_cdrsb_join.csv; writes
results/v5_out_of_sample.json and a participant-level table used locally only.
"""

import rdata, pandas as pd, numpy as np, sys, warnings, json, os
warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")
from scipy import stats

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "results")
DATA = os.environ.get("ADNI_TAU_RDA")
if not DATA:
    sys.exit("Set ADNI_TAU_RDA to the path of UCBERKELEY_TAUPVC_6MM.rda from ADNIMERGE2.")
JOIN = os.path.join(OUT, "tau_cdrsb_join.csv")
if not os.path.exists(JOIN):
    sys.exit("results/tau_cdrsb_join.csv is not distributed here (ADNI data-use agreement); "
             "request it from the author or rebuild it with analysis/tau_pet_models.py.")

raw = rdata.read_rda(DATA)
df = list(raw.values())[0]
df = df.copy()
df["RID"] = df["RID"].astype(int)
sd = df["SCANDATE"]
if pd.api.types.is_numeric_dtype(sd):
    df["SCANDATE"] = pd.to_datetime(sd.astype(float), unit="D", origin="1970-01-01", errors="coerce")
else:
    df["SCANDATE"] = pd.to_datetime(sd, errors="coerce")
df["suvr"] = pd.to_numeric(df["META_TEMPORAL_SUVR"], errors="coerce")
df = df.dropna(subset=["SCANDATE", "suvr"])
print("scans", len(df), "rids", df.RID.nunique())
print(df.groupby("RID").size().value_counts().sort_index().to_string())

join = pd.read_csv(JOIN)
am = join.set_index("RID")["amyloid_pos"].to_dict()

rows = []
for rid, g in df.groupby("RID"):
    g = g.sort_values("SCANDATE")
    t = (g["SCANDATE"] - g["SCANDATE"].iloc[0]).dt.days.values / 365.25
    s = g["suvr"].values
    if len(g) < 3:
        continue
    if t[1] - t[0] < 0.4:
        continue
    late = t[1:]
    if late[-1] - late[0] < 0.5:
        continue
    b = np.polyfit(late, s[1:], 1)[0]
    early = (s[1] - s[0]) / (t[1] - t[0])
    rows.append({"RID": rid, "level": s[0], "late_slope": b, "early_slope": early,
                 "n": len(g), "span_late": late[-1] - late[0], "amyloid": am.get(rid, np.nan)})

d = pd.DataFrame(rows).dropna(subset=["amyloid"])
print("\nout-of-sample cohort: n =", len(d), " amyloid+ =", int((d.amyloid==1).sum()), " amyloid- =", int((d.amyloid==0).sum()))

def reg(y, x):
    r, p = stats.pearsonr(y, x)
    b = np.polyfit(x, y, 1)
    r2 = r*r
    return dict(r=float(r), p=float(p), beta=float(b[0]), r2=float(r2), n=len(y))

out = {}
for lab, sub in [("all", d), ("amyloid_pos", d[d.amyloid==1]), ("amyloid_neg", d[d.amyloid==0])]:
    if len(sub) < 8: continue
    out[lab] = {
        "level_to_late": reg(sub.late_slope.values, sub.level.values),
        "early_to_late": reg(sub.late_slope.values, sub.early_slope.values),
    }
    print(lab, "n=", len(sub))
    print("  level -> late slope   r=%.3f p=%.4g beta=%.4f R2=%.3f" % (out[lab]["level_to_late"]["r"], out[lab]["level_to_late"]["p"], out[lab]["level_to_late"]["beta"], out[lab]["level_to_late"]["r2"]))
    print("  early -> late slope   r=%.3f p=%.4g beta=%.4f R2=%.3f" % (out[lab]["early_to_late"]["r"], out[lab]["early_to_late"]["p"], out[lab]["early_to_late"]["beta"], out[lab]["early_to_late"]["r2"]))

# multivariable on amyloid+
sub = d[d.amyloid==1]
X = np.column_stack([np.ones(len(sub)), sub.level, sub.early_slope])
X[:,1] = (X[:,1]-X[:,1].mean())/X[:,1].std()
X[:,2] = (X[:,2]-X[:,2].mean())/X[:,2].std()
y = sub.late_slope.values
beta, *_ = np.linalg.lstsq(X, y, rcond=None)
resid = y - X@beta
s2 = resid.var(ddof=3)
cov = s2*np.linalg.inv(X.T@X)
se = np.sqrt(np.diag(cov))
tt = beta/se
R2 = 1 - resid.var()/y.var()
print("\namyloid+ joint model (std predictors): beta_level=%.3f t=%.2f | beta_early=%.3f t=%.2f | R2=%.3f" % (beta[1], tt[1], beta[2], tt[2], R2))
out["joint_pos"] = dict(beta_level=float(beta[1]), t_level=float(tt[1]), beta_early=float(beta[2]), t_early=float(tt[2]), r2=float(R2), n=len(sub))

json.dump(out, open(os.path.join(OUT, "v5_out_of_sample.json"), "w"), indent=1)
d.to_csv(os.path.join(OUT, "v5_oos_table.csv"), index=False)
print("\nsaved")
