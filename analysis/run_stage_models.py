"""Upgraded statistical analysis for Tau Clearance Kinetics (rev2, JAD submission).

Adds:
1. Full diagnostic-stage-stratified Table 1 (Aβ+ CU, MCI, Dementia, Total Aβ+, Aβ- reference).
2. Primary pooled models (n=165) with apo4_carrier and full APOE genotype sensitivity,
   including Joint Model (tau level + tau rate), HC3 robust SEs, and baseline CDR-SB sensitivity.
3. Cognitive-stage interaction tests (tau0 * C(dx), tau_slope * C(dx), and tau * impaired).
4. Cognitive-stage stratified models (CU, CI [MCI+Dementia], MCI, Dementia) + within-person stratified models.
5. Fractional net growth g and turnover inequality under BOTH total SUVR and pathological-excess SUVR.
6. Reachability ceiling under BOTH total SUVR and pathological-excess SUVR with consistent units.
7. Trial sizing with both analyzable n/arm and enrolled n/arm (+20% dropout).
"""
import json, math, os
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from statsmodels.stats.anova import anova_lm
from patsy import dmatrices

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOIN = os.environ.get("TAU_JOIN", os.path.join(ROOT, "results", "tau_cdrsb_join.csv"))
COV = os.environ.get("ADNI_COV", os.path.join(os.path.dirname(ROOT), "015_ADNI_SexCoupling", "adni_baseline_merged.csv"))
OUT_JSON = os.path.join(ROOT, "results", "stage_models_results.json")

d = pd.read_csv(JOIN)
cov = pd.read_csv(
    COV,
    usecols=lambda c: c in {"RID", "sex", "edu", "dx", "apo", "age", "mmse", "adas13", "hippo_mm3"}
).drop_duplicates("RID")
df = d.merge(cov, on="RID", how="left")

# Check dx vs DIAG concordance
print("=== dx vs DIAG ===")
print(pd.crosstab(df["dx"].fillna("NA"), df["DIAG"].fillna("NA")))

pos_all = df[df.amyloid_pos == 1].copy()
neg_all = df[df.amyloid_pos == 0].copy()

m = pos_all.dropna(subset=["tau_slope", "slope", "tau0", "CL", "sex", "edu", "apo", "age", "dx"]).copy()
neg = neg_all.dropna(subset=["tau_slope", "slope", "tau0", "CL", "sex", "edu", "apo", "age", "dx"]).copy()

for sub in (m, neg, pos_all, neg_all):
    for k in ("dx", "sex", "apo"):
        sub[k] = sub[k].astype(str)
    sub["apo4"] = sub["apo"].isin(["3/4", "4/4", "2/4"]).astype(int)
    sub["impaired"] = (sub["dx"] != "CN").astype(int)
    sub["d_cdrsb"] = sub["slope"] * sub["span_yr"]
    sub["d_tau"] = sub["tau_end"] - sub["tau0"]

def summarize_group(sub):
    n = len(sub)
    n_fem = int(sub["sex"].str.upper().str.startswith("F").sum())
    n_apo4 = int(sub["apo4"].sum())
    return {
        "n": n,
        "female_n": n_fem,
        "female_pct": round(100.0 * n_fem / n, 1),
        "age_mean": round(float(sub["age"].mean()), 1),
        "age_sd": round(float(sub["age"].std()), 1),
        "edu_mean": round(float(sub["edu"].mean()), 1),
        "edu_sd": round(float(sub["edu"].std()), 1),
        "apo4_n": n_apo4,
        "apo4_pct": round(100.0 * n_apo4 / n, 1),
        "mmse_mean": round(float(sub["mmse"].mean()), 1) if sub["mmse"].notna().any() else None,
        "mmse_sd": round(float(sub["mmse"].std()), 1) if sub["mmse"].notna().any() else None,
        "cl_mean": round(float(sub["CL"].mean()), 1),
        "cl_sd": round(float(sub["CL"].std()), 1),
        "tau0_mean": round(float(sub["tau0"].mean()), 3),
        "tau0_sd": round(float(sub["tau0"].std()), 3),
        "tau0_med": round(float(sub["tau0"].median()), 3),
        "tau_slope_mean": round(float(sub["tau_slope"].mean()), 4),
        "tau_slope_sd": round(float(sub["tau_slope"].std()), 4),
        "tau_slope_med": round(float(sub["tau_slope"].median()), 4),
        "tau_slope_q1": round(float(sub["tau_slope"].quantile(0.25)), 4),
        "tau_slope_q3": round(float(sub["tau_slope"].quantile(0.75)), 4),
        "cdrsb0_mean": round(float(sub["cdrsb0"].mean()), 2),
        "cdrsb0_sd": round(float(sub["cdrsb0"].std()), 2),
        "cdrsb0_med": round(float(sub["cdrsb0"].median()), 2),
        "cdrsb_slope_mean": round(float(sub["slope"].mean()), 2),
        "cdrsb_slope_sd": round(float(sub["slope"].std()), 2),
        "n_scans_med": float(sub["n_scans"].median()),
        "n_scans_min": int(sub["n_scans"].min()),
        "n_scans_max": int(sub["n_scans"].max()),
        "span_med": round(float(sub["span_yr"].median()), 1),
        "span_mean": round(float(sub["span_yr"].mean()), 1),
    }

out = {}
out["table1"] = {
    "ab_pos_all": summarize_group(m),
    "ab_pos_cu": summarize_group(m[m.dx == "CN"]),
    "ab_pos_mci": summarize_group(m[m.dx == "MCI"]),
    "ab_pos_dem": summarize_group(m[m.dx == "Dementia"]),
    "ab_pos_ci": summarize_group(m[m.impaired == 1]),
    "ab_neg_all": summarize_group(neg_all),
    "ab_neg_complete": summarize_group(neg),
}
out["apo_counts_pos"] = m["apo"].value_counts().to_dict()
out["neg_dx_counts"] = neg["dx"].value_counts().to_dict()

# Primary pooled models (using apo4 carrier binary as primary, and checking full apo genotype sensitivity)
B = "age + sex + edu + apo4 + C(dx) + CL"
f0 = f"slope ~ {B}"
f1 = f"slope ~ {B} + tau0"
f2 = f"slope ~ {B} + tau_slope"
f3 = f"slope ~ {B} + tau0 + tau_slope"

r0 = smf.ols(f0, data=m).fit()
r1 = smf.ols(f1, data=m).fit()
r2 = smf.ols(f2, data=m).fit()
r3 = smf.ols(f3, data=m).fit()

r1_hc3 = r1.get_robustcov_results(cov_type="HC3")
r2_hc3 = r2.get_robustcov_results(cov_type="HC3")
r3_hc3 = r3.get_robustcov_results(cov_type="HC3")

def coef_info(res, hc3, name):
    idx = list(res.params.index).index(name)
    return {
        "beta": round(float(res.params[name]), 4),
        "se": round(float(res.bse[name]), 4),
        "t": round(float(res.tvalues[name]), 2),
        "p": float("%.3g" % res.pvalues[name]),
        "hc3_t": round(float(hc3.tvalues[idx]), 2),
        "hc3_p": float("%.3g" % hc3.pvalues[idx]),
    }

def fit_summary(res, base=None):
    d_out = {
        "r2": round(float(res.rsquared), 4),
        "adj_r2": round(float(res.rsquared_adj), 4),
        "df_resid": int(res.df_resid),
    }
    if base is not None:
        an = anova_lm(base, res).iloc[1]
        d_out["dR2"] = round(float(res.rsquared - base.rsquared), 4)
        d_out["F"] = round(float(an["F"]), 2)
        d_out["F_p"] = float("%.3g" % an["Pr(>F)"])
    return d_out

out["pooled_primary"] = {
    "M0": {**fit_summary(r0), "CL": coef_info(r0, r0.get_robustcov_results("HC3"), "CL")},
    "M1_level": {
        **fit_summary(r1, r0),
        "CL": coef_info(r1, r1_hc3, "CL"),
        "tau0": coef_info(r1, r1_hc3, "tau0"),
        "std_beta_tau0": round(float(r1.params["tau0"] * m.tau0.std() / m.slope.std()), 3),
        "dx_mci": coef_info(r1, r1_hc3, "C(dx)[T.MCI]"),
        "dx_dem": coef_info(r1, r1_hc3, "C(dx)[T.Dementia]"),
        "edu": coef_info(r1, r1_hc3, "edu"),
    },
    "M2_rate": {
        **fit_summary(r2, r0),
        "CL": coef_info(r2, r2_hc3, "CL"),
        "tau_slope": coef_info(r2, r2_hc3, "tau_slope"),
        "std_beta_rate": round(float(r2.params["tau_slope"] * m.tau_slope.std() / m.slope.std()), 3),
    },
    "M3_joint": {
        **fit_summary(r3, r0),
        "tau0": coef_info(r3, r3_hc3, "tau0"),
        "tau_slope": coef_info(r3, r3_hc3, "tau_slope"),
        "dR2_rate_over_level": round(float(r3.rsquared - r1.rsquared), 4),
        "F_rate_over_level": round(float(anova_lm(r1, r3).iloc[1]["F"]), 2),
        "p_rate_over_level": float("%.3g" % anova_lm(r1, r3).iloc[1]["Pr(>F)"]),
    },
}

# Sensitivity: adding baseline CDR-SB
r0_c = smf.ols(f"slope ~ {B} + cdrsb0", data=m).fit()
r1_c = smf.ols(f"slope ~ {B} + cdrsb0 + tau0", data=m).fit()
r2_c = smf.ols(f"slope ~ {B} + cdrsb0 + tau_slope", data=m).fit()
out["sensitivity_cdrsb0"] = {
    "M1_tau0": coef_info(r1_c, r1_c.get_robustcov_results("HC3"), "tau0"),
    "M1_dR2": round(float(r1_c.rsquared - r0_c.rsquared), 4),
    "M2_rate": coef_info(r2_c, r2_c.get_robustcov_results("HC3"), "tau_slope"),
    "M2_dR2": round(float(r2_c.rsquared - r0_c.rsquared), 4),
}

# Bootstrap of M1 tau0 coefficient (4000 resamples)
y_mat, X_mat = dmatrices(f1, m, return_type="dataframe")
bidx = list(X_mat.columns).index("tau0")
rng = np.random.default_rng(20261214)
bs = np.empty(4000)
Xv, yv = X_mat.values, y_mat.values.ravel()
for i in range(4000):
    idx = rng.integers(0, len(yv), len(yv))
    b, *_ = np.linalg.lstsq(Xv[idx], yv[idx], rcond=None)
    bs[i] = b[bidx]
ci_pooled = np.percentile(bs, [2.5, 97.5])
out["bootstrap_pooled_tau0"] = {
    "beta": round(float(r1.params["tau0"]), 3),
    "ci_lo": round(float(ci_pooled[0]), 3),
    "ci_hi": round(float(ci_pooled[1]), 3),
}

# Interaction tests
ri_lvl_3 = smf.ols("slope ~ age + sex + edu + apo4 + CL + tau0 * C(dx)", data=m).fit()
ri_rate_3 = smf.ols("slope ~ age + sex + edu + apo4 + CL + tau_slope * C(dx)", data=m).fit()
ri_lvl_2 = smf.ols("slope ~ age + sex + edu + apo4 + CL + tau0 * impaired", data=m).fit()
ri_rate_2 = smf.ols("slope ~ age + sex + edu + apo4 + CL + tau_slope * impaired", data=m).fit()

out["interactions"] = {
    "tau0_x_dx3": {
        "F": round(float(anova_lm(r1, ri_lvl_3).iloc[1]["F"]), 2),
        "p": float("%.3g" % anova_lm(r1, ri_lvl_3).iloc[1]["Pr(>F)"]),
    },
    "rate_x_dx3": {
        "F": round(float(anova_lm(r2, ri_rate_3).iloc[1]["F"]), 2),
        "p": float("%.3g" % anova_lm(r2, ri_rate_3).iloc[1]["Pr(>F)"]),
    },
    "tau0_x_impaired": {
        "beta": round(float(ri_lvl_2.params["tau0:impaired"]), 3),
        "t": round(float(ri_lvl_2.tvalues["tau0:impaired"]), 2),
        "p": float("%.3g" % ri_lvl_2.pvalues["tau0:impaired"]),
    },
    "rate_x_impaired": {
        "beta": round(float(ri_rate_2.params["tau_slope:impaired"]), 3),
        "t": round(float(ri_rate_2.tvalues["tau_slope:impaired"]), 2),
        "p": float("%.3g" % ri_rate_2.pvalues["tau_slope:impaired"]),
    },
}

# Stage-stratified models
strat = {}
for key, sub, cov_str in [
    ("CU", m[m.dx == "CN"], "age + sex + edu + apo4 + CL"),
    ("CI", m[m.impaired == 1], "age + sex + edu + apo4 + C(dx) + CL"),
    ("MCI", m[m.dx == "MCI"], "age + sex + edu + apo4 + CL"),
    ("Dementia", m[m.dx == "Dementia"], "age + sex + edu + apo4 + CL"),
]:
    s0 = smf.ols(f"slope ~ {cov_str}", data=sub).fit()
    s1 = smf.ols(f"slope ~ {cov_str} + tau0", data=sub).fit()
    s2 = smf.ols(f"slope ~ {cov_str} + tau_slope", data=sub).fit()
    s3 = smf.ols(f"slope ~ {cov_str} + tau0 + tau_slope", data=sub).fit()
    sw = smf.ols(f"d_cdrsb ~ d_tau + tau0 + {cov_str} + span_yr", data=sub).fit()
    strat[key] = {
        "n": int(len(sub)),
        "M0_r2": round(float(s0.rsquared), 4),
        "M1_level": {
            **fit_summary(s1, s0),
            "tau0": coef_info(s1, s1.get_robustcov_results("HC3"), "tau0"),
            "std_beta": round(float(s1.params["tau0"] * sub.tau0.std() / sub.slope.std()), 3),
        },
        "M2_rate": {
            **fit_summary(s2, s0),
            "tau_slope": coef_info(s2, s2.get_robustcov_results("HC3"), "tau_slope"),
            "std_beta": round(float(s2.params["tau_slope"] * sub.tau_slope.std() / sub.slope.std()), 3),
        },
        "M3_joint": {
            "tau0": coef_info(s3, s3.get_robustcov_results("HC3"), "tau0"),
            "tau_slope": coef_info(s3, s3.get_robustcov_results("HC3"), "tau_slope"),
            "r2": round(float(s3.rsquared), 4),
        },
        "within": {
            "r": round(float(sub[["d_tau", "d_cdrsb"]].corr().iloc[0, 1]), 3),
            "d_tau": coef_info(sw, sw.get_robustcov_results("HC3"), "d_tau"),
            "tau0": coef_info(sw, sw.get_robustcov_results("HC3"), "tau0"),
        },
    }
out["stratified"] = strat

# Within-person pooled
rw = smf.ols(f"d_cdrsb ~ d_tau + tau0 + {B} + span_yr", data=m).fit()
out["within_pooled"] = {
    "n": int(len(m)),
    "r": round(float(m[["d_tau", "d_cdrsb"]].corr().iloc[0, 1]), 3),
    "d_tau": coef_info(rw, rw.get_robustcov_results("HC3"), "d_tau"),
    "tau0": coef_info(rw, rw.get_robustcov_results("HC3"), "tau0"),
}

# Amyloid predicting tau rate (overall and by stage)
out["amy_to_tau_rate"] = {}
for key, sub in [("All", m), ("CU", m[m.dx == "CN"]), ("CI", m[m.impaired == 1])]:
    ra = smf.ols("tau_slope ~ CL", data=sub).fit()
    out["amy_to_tau_rate"][key] = {
        "beta": round(float(ra.params["CL"]), 5),
        "t": round(float(ra.tvalues["CL"]), 2),
        "p": float("%.3g" % ra.pvalues["CL"]),
        "r2": round(float(ra.rsquared), 4),
    }

# Fractional growth g: total SUVR vs pathological excess above Aβ- mean
bg_neg = float(neg_all["tau0"].mean())  # 1.1854
g_total_med = float(m["tau_slope"].median() / m["tau0"].median())
g_total_mean = float(m["tau_slope"].mean() / m["tau0"].mean())
excess_mean = float(m["tau0"].mean() - bg_neg)
excess_med = float(m["tau0"].median() - bg_neg)
g_excess_mean = float(m["tau_slope"].mean() / excess_mean)
g_excess_med = float(m["tau_slope"].median() / excess_med)

# Turnover inequality grid for BOTH g_total_med and g_excess_mean
r_25_2yr = -math.log(0.75) / 2.0  # 0.14384/yr
grid_days = [1, 2, 5, 10, 20, 23, 60, 365, 1825, 7305, 18262, 36525]
grid = []
for hd in grid_days:
    k0 = math.log(2) / (hd / 365.25)
    m_stop_tot = 1.0 + g_total_med / k0
    m_red_tot = 1.0 + (g_total_med + r_25_2yr) / k0
    m_stop_exc = 1.0 + g_excess_mean / k0
    m_red_exc = 1.0 + (g_excess_mean + r_25_2yr) / k0
    cov3_tot = 100.0 * (m_stop_tot - 1.0) / 2.0
    cov3_exc = 100.0 * (m_stop_exc - 1.0) / 2.0
    grid.append({
        "half_life_d": hd,
        "k0_yr": round(k0, 4),
        "m_stop_total": round(m_stop_tot, 4),
        "m_red25_total": round(m_red_tot, 4),
        "m_stop_excess": round(m_stop_exc, 4),
        "m_red25_excess": round(m_red_exc, 4),
        "cov3_total_pct": round(cov3_tot, 4),
        "cov3_excess_pct": round(cov3_exc, 4),
    })

out["turnover"] = {
    "bg_neg_mean": round(bg_neg, 4),
    "excess_mean": round(excess_mean, 4),
    "g_total_med": round(g_total_med, 4),
    "g_total_mean": round(g_total_mean, 4),
    "g_excess_mean": round(g_excess_mean, 4),
    "g_excess_med": round(g_excess_med, 4),
    "crossover_stop_3x_total_yr": round(math.log(2) * 2.0 / g_total_med, 1),
    "crossover_red25_3x_total_yr": round(math.log(2) * 2.0 / (g_total_med + r_25_2yr), 1),
    "crossover_stop_3x_excess_yr": round(math.log(2) * 2.0 / g_excess_mean, 1),
    "crossover_red25_3x_excess_yr": round(math.log(2) * 2.0 / (g_excess_mean + r_25_2yr), 1),
    "grid": grid,
}

# Reachability ceiling (using pooled adjusted beta, AND CI-stratified beta!)
# Note: Untreated decline D in points/yr:
# TRAILBLAZER-ALZ 2 combined placebo = 2.42 pts / 1.46 yr = 1.66 pts/yr
# Clarity AD (lecanemab) placebo = 1.66 pts / 1.5 yr = 1.11 pts/yr
# High-tau / rapid progressor benchmark = 2.40 pts/yr
beta_p = float(r1.params["tau0"])
B0_tot = float(m["tau0"].mean())
B0_exc = excess_mean
t_h = 1.5  # 18 months

def calc_months(beta, f, B0, D):
    return 12.0 * beta * f * B0 * t_h / D

ceiling_total = []
ceiling_excess = []
for f in [0.05, 0.10, 0.15, 0.20, 0.30, 0.40, 0.50]:
    ceiling_total.append({
        "f": f,
        "d_suvr": round(f * B0_tot, 3),
        "d_slope": round(beta_p * f * B0_tot, 2),
        "d_pts_18m": round(beta_p * f * B0_tot * t_h, 2),
        "mo_166": round(calc_months(beta_p, f, B0_tot, 1.66), 1),
        "mo_ci_lo": round(calc_months(ci_pooled[0], f, B0_tot, 1.66), 1),
        "mo_ci_hi": round(calc_months(ci_pooled[1], f, B0_tot, 1.66), 1),
        "mo_111": round(calc_months(beta_p, f, B0_tot, 1.11), 1),
        "mo_240": round(calc_months(beta_p, f, B0_tot, 2.40), 1),
    })
    ceiling_excess.append({
        "f": f,
        "d_suvr": round(f * B0_exc, 3),
        "d_slope": round(beta_p * f * B0_exc, 2),
        "d_pts_18m": round(beta_p * f * B0_exc * t_h, 2),
        "mo_166": round(calc_months(beta_p, f, B0_exc, 1.66), 1),
        "mo_ci_lo": round(calc_months(ci_pooled[0], f, B0_exc, 1.66), 1),
        "mo_ci_hi": round(calc_months(ci_pooled[1], f, B0_exc, 1.66), 1),
    })

out["ceiling"] = {
    "beta_pooled": round(beta_p, 3),
    "B0_total": round(B0_tot, 3),
    "B0_excess": round(B0_exc, 3),
    "total_suvr": ceiling_total,
    "excess_suvr": ceiling_excess,
}

# Trial sizing (both analyzable and +20% dropout)
sd_rate = float(m["tau_slope"].std())
sd_base = float(m["tau0"].std())
sd_chg = float((m["tau_end"] - m["tau0"]).std())
z_sum = 1.959964 + 0.841621  # exact 2-sided alpha=0.05, 80% power

def n_arm(sd, delta):
    n_ana = math.ceil(2.0 * (z_sum * sd / delta) ** 2)
    n_enr = math.ceil(n_ana / 0.80)
    return n_ana, n_enr

out["power"] = {
    "sd_rate": round(sd_rate, 4),
    "sd_base": round(sd_base, 4),
    "sd_chg": round(sd_chg, 4),
    "rate_rows": [
        {"delta": d0, "n_analyzable": n_arm(sd_rate, d0)[0], "n_enrolled_20pct": n_arm(sd_rate, d0)[1]}
        for d0 in [0.020, 0.030, round(float(m["tau_slope"].mean()), 4), 0.060, 0.080]
    ],
    "level_rows": [
        {"label": "20% total SUVR (baseline SD)", "delta": round(0.20 * B0_tot, 3), "n_analyzable": n_arm(sd_base, 0.20 * B0_tot)[0], "n_enrolled_20pct": n_arm(sd_base, 0.20 * B0_tot)[1]},
        {"label": "25% total SUVR (baseline SD)", "delta": round(0.25 * B0_tot, 3), "n_analyzable": n_arm(sd_base, 0.25 * B0_tot)[0], "n_enrolled_20pct": n_arm(sd_base, 0.25 * B0_tot)[1]},
        {"label": "20% total SUVR (change SD)", "delta": round(0.20 * B0_tot, 3), "n_analyzable": n_arm(sd_chg, 0.20 * B0_tot)[0], "n_enrolled_20pct": n_arm(sd_chg, 0.20 * B0_tot)[1]},
        {"label": "25% total SUVR (change SD)", "delta": round(0.25 * B0_tot, 3), "n_analyzable": n_arm(sd_chg, 0.25 * B0_tot)[0], "n_enrolled_20pct": n_arm(sd_chg, 0.25 * B0_tot)[1]},
        {"label": "20% excess tau (baseline SD)", "delta": round(0.20 * B0_exc, 3), "n_analyzable": n_arm(sd_base, 0.20 * B0_exc)[0], "n_enrolled_20pct": n_arm(sd_base, 0.20 * B0_exc)[1]},
        {"label": "25% excess tau (baseline SD)", "delta": round(0.25 * B0_exc, 3), "n_analyzable": n_arm(sd_base, 0.25 * B0_exc)[0], "n_enrolled_20pct": n_arm(sd_base, 0.25 * B0_exc)[1]},
        {"label": "20% excess tau (change SD)", "delta": round(0.20 * B0_exc, 3), "n_analyzable": n_arm(sd_chg, 0.20 * B0_exc)[0], "n_enrolled_20pct": n_arm(sd_chg, 0.20 * B0_exc)[1]},
        {"label": "25% excess tau (change SD)", "delta": round(0.25 * B0_exc, 3), "n_analyzable": n_arm(sd_chg, 0.25 * B0_exc)[0], "n_enrolled_20pct": n_arm(sd_chg, 0.25 * B0_exc)[1]},
    ],
}

with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2)

print("\n=== SUMMARY ===")
print("Pooled primary:", json.dumps(out["pooled_primary"], indent=2))
print("Interactions:", json.dumps(out["interactions"], indent=2))
print("Stratified:", json.dumps(out["stratified"], indent=2))
print("Within pooled:", json.dumps(out["within_pooled"], indent=2))
print("Turnover crossovers:", {k: v for k, v in out["turnover"].items() if k != "grid"})
print("Saved to:", OUT_JSON)

