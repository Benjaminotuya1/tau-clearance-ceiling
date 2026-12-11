"""Paper 5, v3: re-anchoring the clearance model on the measured accumulation rate.

The v1 model asked how large a clearance multiplier must be for the effective
reproduction number of seeded tau to fall below one, and swept R0 from 1.2 to 3.0
without any measurement behind it. v2 measured the accumulation rate in ADNI.
This script does four things:

1. recomputes the cohort constants from the joined tau-PET / CDR-SB table;
2. states the turnover inequality m > 1 + g/k0, and reports it over a grid of
   tau half-lives;
3. converts that inequality into the three design quantities v1 used (coverage,
   dosing interval, trial size) so the reader can see how far each is from binding;
4. computes the ceiling that turnover cannot cross, namely the fraction of the
   measured burden that is in a turnable pool at all, and what that buys on the
   CDR-SB.

Run: python analysis/tau_kinetics_v3.py
Writes: results/v3_calibration.json, results/v3_tables.csv
"""
import csv, json, math, os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "results")

# ---------------------------------------------------------------- 1. cohort
rows = []
with open(os.path.join(OUT, "tau_cdrsb_join.csv"), newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        rows.append({k: (float(v) if v not in ("", "NA") else float("nan")) for k, v in r.items()
                     if k not in ("DIAG",)})

def col(k, filt=None):
    return np.array([r[k] for r in rows if (filt is None or filt(r)) and not math.isnan(r[k])])

pos = lambda r: r["amyloid_pos"] == 1.0
neg = lambda r: r["amyloid_pos"] == 0.0

g_mean = float(np.mean(col("tau_slope", pos)) / np.mean(col("tau0", pos)))
g_med = float(np.median(col("tau_slope", pos)) / np.median(col("tau0", pos)))
g_neg = float(np.mean(col("tau_slope", neg)) / np.mean(col("tau0", neg)))
n_pos = int(pos_sum := sum(1 for r in rows if pos(r)))
n_neg = sum(1 for r in rows if neg(r))

# regression helper: y ~ 1 + x1 + x2 with t statistics
def ols(y, X):
    X = np.column_stack([np.ones(len(y))] + X)
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    n, p = X.shape
    s2 = resid @ resid / (n - p)
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    r2 = 1 - (resid @ resid) / ((y - y.mean()) @ (y - y.mean()))
    return beta, se, r2, n

y = col("slope", pos)
cl = col("CL", pos)
tau0 = col("tau0", pos)
tslope = col("tau_slope", pos)
b_level, se_level, r2_level, n_model = ols(y, [cl, tau0])
b_rate, se_rate, r2_rate, _ = ols(y, [cl, tslope])
b_ts, se_ts, r2_ts, _ = ols(tslope, [cl])

# ---------------------------------------------------------------- 2. inequality
# net accumulation g = synthesis/T - k0  =>  s/T = g + k0.
# treatment multiplies k0 by m:  dT/dt = (g - (m-1)k0) T, so growth stops iff
# m > 1 + g/k0.  To shrink by fraction delta within t years, the net decay rate
# must be r = -ln(1-delta)/t, so m > 1 + (g + r)/k0.
half_lives_d = [2, 5, 10, 20]
k0_yr = {hl: math.log(2) / (hl / 365.25) for hl in half_lives_d}

grid = []
for hl in half_lives_d:
    k0 = k0_yr[hl]
    m_stop_med = 1 + g_med / k0
    m_stop_mean = 1 + g_mean / k0
    r25 = -math.log(0.75) / 2.0                      # 25% reduction in 2 years
    m_red = 1 + (g_med + r25) / k0
    grid.append({"half_life_d": hl, "k0_per_yr": k0,
                 "m_stop_median_g": m_stop_med, "m_stop_mean_g": m_stop_mean,
                 "m_reduce25pct_2yr": m_red,
                 "slack_vs_3x": 3.0 / m_red})

# ---------------------------------------------------------------- 3. design quantities
# coverage: tissue multiplier m = 1 + phi*(P-1)
# interval: mean multiplier over a duty cycle 1 + (W/I)(P-1)
W_h = 72.0
design = []
for hl in half_lives_d:
    k0 = k0_yr[hl]
    m_req = 1 + g_med / k0
    for P in [3.0, 5.0, 10.0]:
        phi = (m_req - 1) / (P - 1)
        I_h = W_h * (P - 1) / (m_req - 1)
        design.append({"half_life_d": hl, "P": P,
                       "phi_required": phi, "phi_required_pct": 100 * phi,
                       "max_interval_h": I_h, "max_interval_d": I_h / 24})

# ---------------------------------------------------------------- 4. turnable ceiling
# Only a fraction f of the measured (PET-visible) burden sits in a pool that
# turnover can reach.  A perfect degrader (m -> inf) removes f of the signal, so
# the observable reduction is capped at f, and the CDR-SB effect is
#   d(slope) = beta_level * f * tau0_pos
beta_per_suvr = float(b_level[2])            # points per year per SUVR
tau0_pos = float(np.mean(tau0))
drift = 1.66                                  # Paper 4 trial-average decline
ceil_rows = []
for f_d in [0.1, 0.2, 0.3, 0.4, 0.6, 0.8]:
    d_slope = beta_per_suvr * f_d * tau0_pos
    pts_18mo = d_slope * 1.5
    months = pts_18mo / drift * 12
    ceil_rows.append({"turnable_fraction": f_d, "delta_suvr": f_d * tau0_pos,
                      "delta_cdrsb_per_yr": d_slope, "points_18mo": pts_18mo,
                      "months_18mo": months})

# ---------------------------------------------------------------- 5. power
z_a, z_b = 1.96, 0.84
sd_tau_slope = float(np.std(tslope, ddof=1))
power = []
for delta in [0.02, 0.03, 0.0414, 0.06]:
    n = 2 * ((z_a + z_b) * sd_tau_slope / delta) ** 2
    power.append({"delta_suvr_per_yr": delta, "n_per_arm": math.ceil(n),
                  "n_with_20pct_dropout": math.ceil(n / 0.8)})

out = {
    "cohort": {"n_with_both_slopes": len(rows), "n_amyloid_positive": n_pos,
               "n_amyloid_negative": n_neg,
               "tau0_mean_positive": tau0_pos, "g_median_per_yr": g_med,
               "g_mean_per_yr": g_mean, "g_negative_per_yr": g_neg},
    "models": {
        "cdrsb_slope_on_CL_and_tau_level": {"beta_CL": float(b_level[1]), "t_CL": float(b_level[1] / se_level[1]),
                                            "beta_tau_level": beta_per_suvr, "t_tau_level": float(b_level[2] / se_level[2]),
                                            "R2": float(r2_level), "n": n_model},
        "cdrsb_slope_on_CL_and_tau_rate": {"beta_CL": float(b_rate[1]), "t_CL": float(b_rate[1] / se_rate[1]),
                                           "beta_tau_rate": float(b_rate[2]), "t_tau_rate": float(b_rate[2] / se_rate[2]),
                                           "R2": float(r2_rate), "n": len(y)},
        "tau_rate_on_CL": {"beta_CL": float(b_ts[1]), "t_CL": float(b_ts[1] / se_ts[1]),
                           "R2": float(r2_ts), "n": len(tslope)}},
    "inequality": grid, "design": design, "turnable_ceiling": ceil_rows,
    "power": power, "sd_tau_slope": sd_tau_slope,
}
with open(os.path.join(OUT, "v3_calibration.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2)

with open(os.path.join(OUT, "v3_tables.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["block", "item", "value", "note"])
    w.writerow(["cohort", "n", len(rows), "amyloid-positive with tau PET and CDR-SB slopes"])
    w.writerow(["cohort", "g_median", round(g_med, 5), "fractional tau accumulation per year, median slope over mean baseline"])
    w.writerow(["cohort", "g_mean", round(g_mean, 5), "mean slope over mean baseline"])
    w.writerow(["cohort", "g_negative", round(g_neg, 5), "amyloid-negative participants"])
    for b, lab in [(b_level, "level"), (b_rate, "rate")]:
        w.writerow(["model", "beta_CL_" + lab, round(float(b[1]), 5), "t=" + str(round(float(b[1] / (se_level if lab == "level" else se_rate)[1]), 2))])
        w.writerow(["model", "beta_tau_" + lab, round(float(b[2]), 4), "t=" + str(round(float(b[2] / (se_level if lab == "level" else se_rate)[2]), 2))])
    for r in grid:
        w.writerow(["inequality", "t_half_%dd_stop" % r["half_life_d"], round(r["m_stop_median_g"], 5),
                    "required multiplier m > 1 + g/k0; reduce 25%% in 2 yr: m>%.4f; slack vs 3x: %.0fx" % (r["m_reduce25pct_2yr"], r["slack_vs_3x"])])
    for r in design:
        w.writerow(["design", "t_half_%dd_P%d" % (r["half_life_d"], r["P"]),
                    "phi %.5f%%" % r["phi_required_pct"], "max interval %.0f d" % r["max_interval_d"]])
    for r in ceil_rows:
        w.writerow(["ceiling", "turnable_%.1f" % r["turnable_fraction"],
                    round(r["months_18mo"], 2), "delta SUVR %.3f, points/18mo %.3f" % (r["delta_suvr"], r["points_18mo"])])
    for r in power:
        w.writerow(["power", "delta_%.4f" % r["delta_suvr_per_yr"], r["n_per_arm"], "with 20%% dropout %d" % r["n_with_20pct_dropout"]])

print("cohort n=%d pos=%d neg=%d  g_med=%.4f/yr  g_mean=%.4f/yr" % (len(rows), n_pos, n_neg, g_med, g_mean))
for r in grid:
    print("t1/2 %2d d: m_stop %.4f  m_reduce25%%_2yr %.4f  slack %.0fx" % (r["half_life_d"], r["m_stop_median_g"], r["m_reduce25pct_2yr"], r["slack_vs_3x"]))
for r in design[:6]:
    print("t1/2 %2d d P=%2.0f: phi %.5f%%  I<= %.0f d" % (r["half_life_d"], r["P"], r["phi_required_pct"], r["max_interval_d"]))
print("beta level %.4f (t %.2f), beta rate %.4f (t %.2f), R2 %.3f" % (beta_per_suvr, b_level[2] / se_level[2], b_rate[2], b_rate[2] / se_rate[2], r2_level))
for r in ceil_rows:
    print("turnable %.1f -> +%.2f months over 18 months" % (r["turnable_fraction"], r["months_18mo"]))
print("sd tau slope %.4f" % sd_tau_slope, [ (p["delta_suvr_per_yr"], p["n_per_arm"]) for p in power])
print("wrote", OUT)
