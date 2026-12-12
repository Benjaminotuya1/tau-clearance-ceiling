"""Paper 5, v4: robustness layer.

v3 established the arithmetic and the measured calibration. v4 adds everything a
referee would ask for before the claim "potency is not the constraint" can stand:

1. The inequality is not just slack at plausible half-lives, it is slack across a
   40000-fold range of turnover rates. This script locates the crossover: the
   turnover half-life at which a 3x degrader just satisfies each requirement.
2. The turnable fraction f is an unidentified parameter. v4 makes the mapping
   explicit (a perfect degrader of the soluble pool reduces the PET signal by
   exactly f) so that any observed reduction in a trial identifies a lower bound.
3. The clinical ceiling is reported with bootstrap confidence intervals, and
   against three drift assumptions, so the reader can see how much of the number
   is the coefficient, how much is the endpoint, and how much is the drift.
4. The level/rate dissociation is quantified properly: incremental R2 over
   amyloid, partial F, standardised coefficients, and a within-person
   change-on-change test, which is the one an epidemiologist will demand.
5. Trial size is given as both a sample size at fixed effect and a minimum
   detectable effect at fixed size, for the rate endpoint and the level endpoint.

Run: python analysis/tau_kinetics_v4.py
Writes: results/v4_robustness.json, results/v4_tables.csv
"""
import csv, json, math, os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "results")
RNG = np.random.default_rng(20261211)

# ---------------------------------------------------------------- cohort
rows = []
with open(os.path.join(OUT, "tau_cdrsb_join.csv"), newline="", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        rows.append({k: (float(v) if v not in ("", "NA") else float("nan"))
                     for k, v in r.items() if k != "DIAG"})

pos = lambda r: r["amyloid_pos"] == 1.0
neg = lambda r: r["amyloid_pos"] == 0.0
P = [r for r in rows if pos(r)]
N = [r for r in rows if neg(r)]

def v(key, rs):
    return np.array([r[key] for r in rs])

y, cl, tau0, tslope = v("slope", P), v("CL", P), v("tau0", P), v("tau_slope", P)
span = v("span_yr", P)
g_med = float(np.median(tslope) / np.median(tau0))
g_mean = float(np.mean(tslope) / np.mean(tau0))
g_neg = float(np.mean(v("tau_slope", N)) / np.mean(v("tau0", N)))
tau0_mean = float(tau0.mean())
tau0_sd = float(tau0.std(ddof=1))
tau0_neg_mean = float(np.mean(v("tau0", N)))

def ols(y, X):
    X = np.column_stack([np.ones(len(y))] + X)
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    n, p = X.shape
    s2 = resid @ resid / (n - p)
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    r2 = 1 - (resid @ resid) / ((y - y.mean()) @ (y - y.mean()))
    return beta, se, r2, n, resid

# ---------------------------------------------------------------- 1. crossover
# growth stops iff m > 1 + g/k0 ; shrink by delta in t yr iff m > 1 + (g + r)/k0
r25 = -math.log(0.75) / 2.0
half_lives = [1, 2, 5, 10, 20, 60, 365, 1825, 7305, 18262, 36525]  # days, to 100 yr
k0_of = lambda hl: math.log(2) / (hl / 365.25)
grid = [{"half_life_d": hl,
         "k0_per_yr": k0_of(hl),
         "m_stop": 1 + g_med / k0_of(hl),
         "m_reduce25pct_2yr": 1 + (g_med + r25) / k0_of(hl)}
        for hl in half_lives]
# crossover half-lives: where a 3x multiplier exactly meets each requirement
hl_stop_3x = math.log(2) / (g_med / (3 - 1)) if g_med > 0 else float("inf")      # years
hl_shrink_3x = math.log(2) / ((g_med + r25) / (3 - 1))                            # years
# and the multiplier a 3x degrader would deliver at those crossovers is by
# construction 3; the quantity that matters is how far below 3 the requirement
# sits at a plausible half-life (5 d is the canonical cytosolic protein half-life)

# ---------------------------------------------------------------- 2. turnable fraction
# observed PET reduction after a perfect soluble-pool degrader equals f, exactly.
# so any trial that reports a reduction rho implies f >= rho.
beta_level = float(ols(y, [cl, tau0])[0][2])
beta_level_t = float(ols(y, [cl, tau0])[0][2] / ols(y, [cl, tau0])[1][2])
drifts = {"slow": 1.29, "trial_average": 1.66, "fast": 2.40}

def months_for(f, drift, beta=beta_level, horizon=1.5):
    d_slope = beta * f * tau0_mean
    return d_slope * horizon / drift * 12.0

frac_grid = [0.05, 0.10, 0.15, 0.20, 0.30, 0.40, 0.50]
obs_reductions = [0.10, 0.20, 0.30, 0.50]  # hypothetical trial-reported PET reductions

# bootstrap over participants
B = 4000
boot_beta, boot_months = [], {f: [] for f in frac_grid}
idx_all = np.arange(len(y))
for _ in range(B):
    i = RNG.choice(idx_all, len(y), replace=True)
    try:
        b = np.linalg.lstsq(np.column_stack([np.ones(len(i)), cl[i], tau0[i]]), y[i], rcond=None)[0]
    except np.linalg.LinAlgError:
        continue
    boot_beta.append(b[2])
    for f in frac_grid:
        boot_months[f].append(b[2] * f * tau0_mean * 1.5 / drifts["trial_average"] * 12.0)
boot_beta = np.array(boot_beta)
beta_ci = [float(np.percentile(boot_beta, 2.5)), float(np.percentile(boot_beta, 97.5))]
ceil_rows = []
for f in frac_grid:
    bm = np.array(boot_months[f])
    ceil_rows.append({"f": f, "delta_suvr": f * tau0_mean,
                      "months": months_for(f, drifts["trial_average"]),
                      "months_ci": [float(np.percentile(bm, 2.5)), float(np.percentile(bm, 97.5))],
                      "months_slow_drift": months_for(f, drifts["slow"]),
                      "months_fast_drift": months_for(f, drifts["fast"])})

# ---------------------------------------------------------------- 3. level vs rate
b_cl, se_cl, r2_cl, n, res_cl = ols(y, [cl])
b_lv, se_lv, r2_lv, n, res_lv = ols(y, [cl, tau0])
b_rt, se_rt, r2_rt, n, res_rt = ols(y, [cl, tslope])
b_tau_only, se_to, r2_to, n, _ = ols(y, [tau0])
F_level = ((res_cl @ res_cl - res_lv @ res_lv) / 1) / ((res_lv @ res_lv) / (n - 3))
F_rate = ((res_cl @ res_cl - res_rt @ res_rt) / 1) / ((res_rt @ res_rt) / (n - 3))
std_y = float(y.std(ddof=1))
std_tau = float(tau0.std(ddof=1))
std_rate = float(tslope.std(ddof=1))

# within-person: change on change
dTau = v("tau_end", P) - tau0
dCdr = y * span
r_within = float(np.corrcoef(dTau, dCdr)[0, 1])
r_rate_within = float(np.corrcoef(tslope, y)[0, 1])
def fisher_ci(r, n):
    z = np.arctanh(r); se = 1 / math.sqrt(n - 3)
    return [float(np.tanh(z - 1.96 * se)), float(np.tanh(z + 1.96 * se))]
# adjusted within-person model: dCDR ~ rate + baseline level + CL + span
b_wp, se_wp, r2_wp, n_wp, _ = ols(dCdr, [tslope, tau0, cl, span])

# slope noise: fraction of amyloid-positive with a non-positive estimated slope
frac_neg_slope = float(np.mean(tslope <= 0))

# ---------------------------------------------------------------- 4. power
z_a, z_b = 1.96, 0.840
sd_rate = float(tslope.std(ddof=1))
def n_for(delta, sd):
    return math.ceil(2 * ((z_a + z_b) * sd / delta) ** 2)
def mde(n_per_arm, sd):
    return 2 * (z_a + z_b) ** 2 * sd ** 2 / (n_per_arm) if n_per_arm > 0 else float("nan")
def mde_from(n):
    return math.sqrt(2 * (z_a + z_b) ** 2 * sd_rate ** 2 / n)
power_rows = [{"delta": d, "n": n_for(d, sd_rate), "n_dropout": math.ceil(n_for(d, sd_rate) / 0.8)}
              for d in [0.02, 0.03, 0.0414, 0.06, 0.08]]
power_fixed = [{"n": n, "mde_rate": mde_from(n)} for n in [50, 100, 150, 200, 300]]
# level endpoint: detect a 20/25% reduction under two spread assumptions.
# sd_level = cross-sectional baseline SD; sd_change = empirical first-to-last
# within-person change SD (dTau), the change-from-baseline endpoint spread.
sd_level = tau0_sd
sd_change = float(dTau.std(ddof=1))
excess = tau0_mean - tau0_neg_mean
def level_rows(spread):
    rows = []
    for pct in (0.20, 0.25):
        d_total = pct * tau0_mean
        d_excess = pct * excess
        rows.append({"pct": pct,
                     "n_total": n_for(d_total, spread),
                     "n_excess": n_for(d_excess, spread)})
    return rows
level_by_baseline = level_rows(sd_level)
level_by_change = level_rows(sd_change)
n_level_25 = n_for(0.25 * tau0_mean, sd_level)
n_level_20 = n_for(0.20 * tau0_mean, sd_level)

# ---------------------------------------------------------------- 5. coherence with Paper 4
# Paper 4 ceiling: 0.55 SUVR/yr plaque clearance buying 4.1-7.7 months over 18 months.
coherence = {"paper4_months_18mo": [4.1, 7.7],
             "tau_months_18mo_at_f_0.2": months_for(0.2, drifts["trial_average"]),
             "note": "not additive: tau level carries part of amyloid's effect (CL t falls from 5.15 to 1.81 once tau level is in the model)"}

out = {
    "cohort": {"n_with_both_slopes": len(rows), "n_positive": len(P), "n_negative": len(N),
               "tau0_mean": tau0_mean, "tau0_sd": tau0_sd, "tau0_neg_mean": tau0_neg_mean,
               "g_median": g_med, "g_mean": g_mean, "g_negative": g_neg,
               "frac_negative_slope": frac_neg_slope},
    "crossover": {"half_life_for_stop_at_3x_yr": hl_stop_3x,
                  "half_life_for_shrink25pct_at_3x_yr": hl_shrink_3x,
                  "grid": grid},
    "models": {
        "cdrsb_on_CL": {"beta": float(b_cl[1]), "t": float(b_cl[1] / se_cl[1]), "R2": float(r2_cl)},
        "cdrsb_on_CL_level": {"beta_CL": float(b_lv[1]), "t_CL": float(b_lv[1] / se_lv[1]),
                              "beta_tau": float(b_lv[2]), "t_tau": float(b_lv[2] / se_lv[2]),
                              "R2": float(r2_lv)},
        "cdrsb_on_CL_rate": {"beta_CL": float(b_rt[1]), "t_CL": float(b_rt[1] / se_rt[1]),
                             "beta_tau": float(b_rt[2]), "t_tau": float(b_rt[2] / se_rt[2]),
                             "R2": float(r2_rt)},
        "cdrsb_on_level_only": {"beta": float(b_tau_only[1]), "t": float(b_tau_only[1] / se_to[1]), "R2": float(r2_to)}},
    "inference": {"deltaR2_level": float(r2_lv - r2_cl), "deltaR2_rate": float(r2_rt - r2_cl),
                  "F_level": float(F_level), "F_rate": float(F_rate), "df": n - 3,
                  "std_beta_level": float(b_lv[2] * std_tau / std_y),
                  "std_beta_rate": float(b_rt[2] * std_rate / std_y),
                  "beta_level": beta_level, "beta_level_ci": beta_ci},
    "within_person": {"r": r_within, "r_ci": fisher_ci(r_within, len(y)),
                      "r_rate": r_rate_within, "r_rate_ci": fisher_ci(r_rate_within, len(y)),
                      "adjusted": {"beta_rate": float(b_wp[1]), "t_rate": float(b_wp[1] / se_wp[1]),
                                   "beta_level": float(b_wp[2]), "t_level": float(b_wp[2] / se_wp[2]),
                                   "R2": float(r2_wp)},
                      "mean_dtau": float(dTau.mean()), "mean_dcdr": float(dCdr.mean())},
    "ceiling": {"rows": ceil_rows, "obs_implied": [{"reduction": o, "months": months_for(o, drifts["trial_average"])} for o in obs_reductions]},
    "power": {"by_effect": power_rows, "by_n": power_fixed,
              "n_level_25pct": n_level_25, "n_level_20pct": n_level_20,
              "sd_rate": sd_rate, "sd_level": sd_level, "sd_change": sd_change,
              "excess": excess,
              "level_by_baseline": level_by_baseline,
              "level_by_change": level_by_change},
    "coherence": coherence,
}
with open(os.path.join(OUT, "v4_robustness.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2)

# ---------------------------------------------------------------- tables
with open(os.path.join(OUT, "v4_tables.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["table", "row", "value", "unit", "note"])
    for r in grid:
        w.writerow(["T1", "t1/2 %g d" % r["half_life_d"], round(r["m_stop"], 5), "x",
                    "shrink 25%%/2yr: %.4f" % r["m_reduce25pct_2yr"]])
    for r in ceil_rows:
        w.writerow(["T2", "f=%.2f" % r["f"], round(r["months"], 2), "months/18mo",
                    "95%% CI %.2f-%.2f; slow drift %.2f; fast drift %.2f" % (r["months_ci"][0], r["months_ci"][1], r["months_slow_drift"], r["months_fast_drift"])])
    for r in power_rows:
        w.writerow(["T3", "delta %.4f" % r["delta"], r["n"], "per arm", "with dropout %d" % r["n_dropout"]])
print("crossover: 3x stops growth if t1/2 < %.1f yr; shrinks 25%%/2yr if t1/2 < %.2f yr" % (hl_stop_3x, hl_shrink_3x))
print("beta_level %.4f (t %.2f) CI %.3f-%.3f  dR2 %.3f F %.1f" % (beta_level, beta_level_t, beta_ci[0], beta_ci[1], r2_lv - r2_cl, F_level))
print("rate: dR2 %.3f F %.2f t %.2f" % (r2_rt - r2_cl, F_rate, b_rt[2] / se_rt[2]))
print("within: r(dTau,dCDR)=%.3f [%.3f,%.3f]  r(rate,slope)=%.3f" % (r_within, *fisher_ci(r_within, len(y)), r_rate_within))
for r in ceil_rows[:5]:
    print("f=%.2f months %.2f [%.2f,%.2f]" % (r["f"], r["months"], r["months_ci"][0], r["months_ci"][1]))
print("n level25 %.0f level20 %.0f" % (n_level_25, n_level_20), "frac neg slope %.2f" % frac_neg_slope)
print("wrote", OUT)
