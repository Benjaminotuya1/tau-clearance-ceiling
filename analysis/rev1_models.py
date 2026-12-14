"""Revision (post NBA-26-973 desk decision) re-estimation.

Reads the released per-participant derived table plus a covariate table
(age, sex, education, APOE, diagnosis) and writes results/rev1_models.json.

Paths come from the environment:
  TAU_JOIN   default results/tau_cdrsb_join.csv
  ADNI_COV   default ../015_ADNI_SexCoupling/adni_baseline_merged.csv

Models: CDR-SB slope ~ age + sex + edu + apo + C(dx) + CL, then + tau0 (level)
or + tau_slope (rate). Bootstrap of the level coefficient, 4000 resamples,
seed 20261214. Months-bought table recomputed at the adjusted coefficient.
"""
import json, os
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from patsy import dmatrices
from statsmodels.stats.anova import anova_lm

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
JOIN = os.environ.get("TAU_JOIN", os.path.join(ROOT, "results", "tau_cdrsb_join.csv"))
COV = os.environ.get("ADNI_COV", os.path.join(os.path.dirname(ROOT), "015_ADNI_SexCoupling", "adni_baseline_merged.csv"))
OUT = os.environ.get("REV1_OUT", os.path.join(ROOT, "results", "rev1_models.json"))

d = pd.read_csv(JOIN)
cov = pd.read_csv(COV, usecols=lambda c: c in {"RID", "sex", "edu", "dx", "apo", "age"}).drop_duplicates("RID")
m = d.merge(cov, on="RID", how="left")
m = m[m.amyloid_pos == 1].dropna(subset=["tau_slope", "slope", "tau0", "CL", "sex", "edu", "apo", "age", "dx"]).copy()
for k in ("dx", "sex", "apo"):
    m[k] = m[k].astype(str)

out = {"n": int(len(m))}
out["dx_counts"] = m.dx.value_counts().to_dict()
out["sex_counts"] = m.sex.value_counts().to_dict()
out["apo_counts"] = m.apo.value_counts().to_dict()
out["age_mean"] = round(float(m.age.mean()), 1); out["age_sd"] = round(float(m.age.std()), 1)
out["edu_mean"] = round(float(m.edu.mean()), 1); out["edu_sd"] = round(float(m.edu.std()), 1)
out["tau0_mean"] = round(float(m.tau0.mean()), 3); out["tau0_sd"] = round(float(m.tau0.std()), 3)
out["CL_mean"] = round(float(m.CL.mean()), 1); out["cdrsb0_mean"] = round(float(m.cdrsb0.mean()), 2)
out["slope_mean"] = round(float(m.slope.mean()), 3); out["slope_sd"] = round(float(m.slope.std()), 3)
out["rate_sd"] = round(float(m.tau_slope.std()), 3)
out["apo4_carriers"] = int(m.apo.isin(["3/4", "4/4", "2/4"]).sum())

B = "age + sex + edu + apo + C(dx) + CL"
f0, f1, f2 = f"slope ~ {B}", f"slope ~ {B} + tau0", f"slope ~ {B} + tau_slope"
r0, r1, r2 = smf.ols(f0, data=m).fit(), smf.ols(f1, data=m).fit(), smf.ols(f2, data=m).fit()
out["r2"] = {"M0": round(r0.rsquared, 4), "M1": round(r1.rsquared, 4), "M2": round(r2.rsquared, 4)}
out["adj"] = {"M0": round(r0.rsquared_adj, 4), "M1": round(r1.rsquared_adj, 4), "M2": round(r2.rsquared_adj, 4)}
out["dR2"] = {"level": round(r1.rsquared - r0.rsquared, 4), "rate": round(r2.rsquared - r0.rsquared, 4)}
out["coefs"] = {
    "M0_CL": [round(r0.params["CL"], 4), round(r0.tvalues["CL"], 2)],
    "M1_CL": [round(r1.params["CL"], 4), round(r1.tvalues["CL"], 2)],
    "M1_tau": [round(r1.params["tau0"], 4), round(r1.tvalues["tau0"], 2)],
    "M2_CL": [round(r2.params["CL"], 4), round(r2.tvalues["CL"], 2)],
    "M2_rate": [round(r2.params["tau_slope"], 4), round(r2.tvalues["tau_slope"], 2)],
    "dx_dem": [round(r1.params["C(dx)[T.Dementia]"], 3), round(r1.tvalues["C(dx)[T.Dementia]"], 2)],
    "dx_mci": [round(r1.params["C(dx)[T.MCI]"], 3), round(r1.tvalues["C(dx)[T.MCI]"], 2)],
    "edu": [round(r1.params["edu"], 4), round(r1.tvalues["edu"], 2)],
    "age": [round(r1.params["age"], 4), round(r1.tvalues["age"], 2)],
    "sex": [round(r1.params.get("sex[T.M]", 0), 4), round(r1.tvalues.get("sex[T.M]", 0), 2)],
    "apo": [round(r1.params.get("apo[T.4/4]", 0), 4), round(r1.tvalues.get("apo[T.4/4]", 0), 2)],
}
out["F_level"] = [round(anova_lm(r0, r1).iloc[1]["F"], 2), float("%.3g" % anova_lm(r0, r1).iloc[1]["Pr(>F)"])]
out["F_rate"] = [round(anova_lm(r0, r2).iloc[1]["F"], 2), round(float(anova_lm(r0, r2).iloc[1]["Pr(>F)"]), 4)]
out["df_resid"] = int(r1.df_resid)
out["std_beta_level"] = round(float(r1.params["tau0"]) * m.tau0.std() / m.slope.std(), 3)
out["std_beta_rate"] = round(float(r2.params["tau_slope"]) * m.tau_slope.std() / m.slope.std(), 3)

# bootstrap of the level coefficient in the fully adjusted model
y, X = dmatrices(f1, m, return_type="dataframe")
bidx = list(X.columns).index("tau0")
rng = np.random.default_rng(20261214)
bs = np.empty(4000)
Xv, yv = X.values, y.values.ravel()
for i in range(4000):
    idx = rng.integers(0, len(yv), len(yv))
    b, *_ = np.linalg.lstsq(Xv[idx], yv[idx], rcond=None)
    bs[i] = b[bidx]
ci = np.percentile(bs, [2.5, 97.5])
out["beta_tau"] = round(float(r1.params["tau0"]), 3)
out["beta_ci"] = [round(float(ci[0]), 3), round(float(ci[1]), 3)]
out["median_boot"] = round(float(np.median(bs)), 3)

# within-person model
mw = m.dropna(subset=["tau_end", "cdrsb0", "span_yr"]).copy()
mw["d_cdrsb"] = mw.slope * mw.span_yr
mw["d_tau"] = mw.tau_end - mw.tau0
rw = smf.ols("d_cdrsb ~ d_tau + tau0 + CL + age + sex + edu + apo + C(dx) + span_yr", data=mw).fit()
out["within"] = {
    "n": int(len(mw)),
    "d_tau": [round(rw.params["d_tau"], 3), round(rw.tvalues["d_tau"], 2), round(rw.pvalues["d_tau"], 4)],
    "tau0": [round(rw.params["tau0"], 3), round(rw.tvalues["tau0"], 2)],
    "r_dtau_dcdrsb": round(float(mw[["d_tau", "d_cdrsb"]].corr().iloc[0, 1]), 3),
    "median_span": round(float(mw.span_yr.median()), 2),
}

# months-bought table at the adjusted coefficient
B0, t_h, D = 1.43, 1.5, 1.66
def months(beta, f, Dv=D): return 12 * beta * f * B0 * t_h / Dv
rows = []
for f in [0.05, 0.10, 0.15, 0.20, 0.30, 0.40, 0.50]:
    rows.append([f, round(f * B0, 3), round(r1.params["tau0"] * f * B0, 2),
                 round(months(r1.params["tau0"], f), 1),
                 [round(months(ci[0], f), 1), round(months(ci[1], f), 1)],
                 round(months(r1.params["tau0"], f, 1.29), 1),
                 round(months(r1.params["tau0"], f, 2.40), 1)])
out["months"] = rows
out["ceiling_upper"] = round(months(ci[1], 0.5), 1)

json.dump(out, open(OUT, "w", encoding="utf-8"), indent=1)
print(json.dumps({k: out[k] for k in ("n", "dR2", "F_level", "F_rate", "beta_tau", "beta_ci", "std_beta_level", "within")}, indent=1))
print("written:", OUT)
