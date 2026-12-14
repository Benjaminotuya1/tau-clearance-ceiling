"""Generate publication-quality 300-dpi figures for JAD submission (rev2).

Fixes all visual issues from rev1 and adds cognitive-stage color-coding,
stage-stratified incremental R2 comparison, and pathological-excess sensitivity.
"""
import json, math, os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOIN = os.environ.get("TAU_JOIN", os.path.join(ROOT, "results", "tau_cdrsb_join.csv"))
COV = os.environ.get("ADNI_COV", os.path.join(os.path.dirname(ROOT), "015_ADNI_SexCoupling", "adni_baseline_merged.csv"))
RES_JSON = os.path.join(ROOT, "results", "stage_models_results.json")
OUT_DIR = os.path.join(ROOT, "figures")
os.makedirs(OUT_DIR, exist_ok=True)

R = json.load(open(RES_JSON, encoding="utf-8"))
d = pd.read_csv(JOIN)
cov = pd.read_csv(COV, usecols=lambda c: c in {"RID", "sex", "edu", "dx", "apo", "age"}).drop_duplicates("RID")
df = d.merge(cov, on="RID", how="left")
pos = df[df.amyloid_pos == 1].dropna(subset=["tau_slope", "slope", "tau0", "CL", "sex", "edu", "apo", "age", "dx"]).copy()
neg = df[df.amyloid_pos == 0].copy()

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8.5,
    "axes.titlesize": 9.5,
    "axes.labelsize": 8.5,
    "axes.linewidth": 0.8,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "legend.fontsize": 7.5,
    "legend.frameon": False,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "savefig.dpi": 300,
    "figure.dpi": 300,
})

BLUE = "#1f4e79"
TEAL = "#2b8cbe"
AMBER = "#d95f02"
RED = "#b02418"
GREY = "#7f7f7f"
STAGE_COLORS = {"CN": TEAL, "MCI": AMBER, "Dementia": RED}
STAGE_LABELS = {"CN": "CU (n=72)", "MCI": "MCI (n=67)", "Dementia": "Dementia (n=26)"}

# ==================================================================== Fig 1
fig, ax = plt.subplots(2, 2, figsize=(7.6, 6.0))
rng = np.random.default_rng(42)

# Panel A: Tau accumulation rate by Aβ status and cognitive stage
a = ax[0, 0]
groups = [
    (pos[pos.dx == "Dementia"]["tau_slope"].values, RED, "Aβ+ Dementia\n(n = 26)", 0),
    (pos[pos.dx == "MCI"]["tau_slope"].values, AMBER, "Aβ+ MCI\n(n = 67)", 1),
    (pos[pos.dx == "CN"]["tau_slope"].values, TEAL, "Aβ+ CU\n(n = 72)", 2),
    (neg["tau_slope"].values, GREY, "Aβ− Reference\n(n = 276)", 3),
]
for vals, col, lab, ypos in groups:
    clipped = np.clip(vals, -0.09, 0.19)
    jitter = rng.normal(ypos, 0.08, len(clipped))
    a.scatter(clipped, jitter, s=7, color=col, alpha=0.45, linewidth=0)
    q1, med, q3 = np.percentile(vals, [25, 50, 75])
    a.plot([q1, q3], [ypos, ypos], color="black", lw=1.6, zorder=4)
    a.plot([med], [ypos], "|", color="black", ms=12, mew=2.0, zorder=5)
a.axvline(0, color="black", lw=0.7, ls=":")
a.set_yticks([0, 1, 2, 3])
a.set_yticklabels([g[2] for g in groups])
a.set_xlim(-0.095, 0.195)
a.set_xlabel("Tau-PET accumulation rate (SUVR/yr)")
a.set_title("A  Tau accumulation across clinical stages", loc="left", fontweight="bold")
a.text(0.98, 0.96, "Aβ+ median: 0.032 SUVR/yr\nAβ− median: 0.003 SUVR/yr",
       transform=a.transAxes, ha="right", va="top", fontsize=7.2, color="#333333")

# Panel B: Baseline tau level vs CDR-SB slope colored by stage
b = ax[0, 1]
for st in ("CN", "MCI", "Dementia"):
    sub = pos[pos.dx == st]
    b.scatter(sub["tau0"], sub["slope"], s=16, color=STAGE_COLORS[st], alpha=0.65, linewidth=0, label=STAGE_LABELS[st])
xs = np.linspace(pos["tau0"].min(), pos["tau0"].max(), 100)
beta_lvl = R["pooled_primary"]["M1_level"]["tau0"]["beta"]
icpt_lvl = pos["slope"].mean() - beta_lvl * pos["tau0"].mean()
b.plot(xs, icpt_lvl + beta_lvl * xs, color="black", lw=1.5, ls="-",
       label=r"Adjusted $\beta$ = %.2f (p < 10$^{-8}$)" % beta_lvl)
b.axhline(0, color="black", lw=0.6, ls=":")
b.set_xlabel("Baseline meta-temporal tau SUVR (state)")
b.set_ylabel("CDR-SB slope (points/yr)")
b.set_title("B  Baseline tau level predicts decline", loc="left", fontweight="bold")
b.legend(loc="upper left", handletextpad=0.4, borderaxespad=0.3)

# Panel C: Tau accumulation rate vs CDR-SB slope colored by stage
c = ax[1, 0]
lo_x, hi_x = np.percentile(pos["tau_slope"], [1, 99])
for st in ("CN", "MCI", "Dementia"):
    sub = pos[pos.dx == st]
    c.scatter(sub["tau_slope"], sub["slope"], s=16, color=STAGE_COLORS[st], alpha=0.65, linewidth=0)
xs_r = np.linspace(lo_x, hi_x, 100)
beta_rt = R["pooled_primary"]["M2_rate"]["tau_slope"]["beta"]
icpt_rt = pos["slope"].mean() - beta_rt * pos["tau_slope"].mean()
c.plot(xs_r, icpt_rt + beta_rt * xs_r, color="black", lw=1.5, ls="--",
       label=r"Pooled $\beta$ = %.2f (p = 0.10)" % beta_rt)
c.axhline(0, color="black", lw=0.6, ls=":")
c.set_xlim(lo_x - 0.01, hi_x + 0.01)
c.set_xlabel("Tau-PET accumulation rate (SUVR/yr; flux)")
c.set_ylabel("CDR-SB slope (points/yr)")
c.set_title("C  Rate effect varies by stage (p = 0.010)", loc="left", fontweight="bold")
c.legend(loc="upper left")
c.text(0.98, 0.04, "x-axis clipped to 1st–99th pct", transform=c.transAxes,
       ha="right", va="bottom", fontsize=7, color=GREY)

# Panel D: Incremental R2 over covariates + amyloid across stages
d_ax = ax[1, 1]
cats = ["All Aβ+\n(n=165)", "CU\n(n=72)", "MCI\n(n=67)", "Dementia\n(n=26)"]
lvl_dr2 = [
    R["pooled_primary"]["M1_level"]["dR2"],
    R["stratified"]["CU"]["M1_level"]["dR2"],
    R["stratified"]["MCI"]["M1_level"]["dR2"],
    R["stratified"]["Dementia"]["M1_level"]["dR2"],
]
rt_dr2 = [
    R["pooled_primary"]["M2_rate"]["dR2"],
    R["stratified"]["CU"]["M2_rate"]["dR2"],
    R["stratified"]["MCI"]["M2_rate"]["dR2"],
    R["stratified"]["Dementia"]["M2_rate"]["dR2"],
]
lvl_sig = ["***", "*", "***", "*"]
rt_sig = ["ns", "*", "***", "ns"]
x_idx = np.arange(len(cats))
w = 0.36
b1 = d_ax.bar(x_idx - w/2, lvl_dr2, width=w, color=BLUE, label="Baseline tau level")
b2 = d_ax.bar(x_idx + w/2, rt_dr2, width=w, color=GREY, label="Tau accumulation rate")
for bar, val, sig in zip(b1, lvl_dr2, lvl_sig):
    d_ax.text(bar.get_x() + bar.get_width()/2, val + 0.006, f"{val:.3f}\n{sig}",
              ha="center", va="bottom", fontsize=7, color=BLUE, fontweight="bold")
for bar, val, sig in zip(b2, rt_dr2, rt_sig):
    d_ax.text(bar.get_x() + bar.get_width()/2, val + 0.006, f"{val:.3f}\n{sig}",
              ha="center", va="bottom", fontsize=7, color="#444444")
d_ax.set_xticks(x_idx)
d_ax.set_xticklabels(cats)
d_ax.set_ylim(0, 0.34)
d_ax.set_ylabel(r"$\Delta R^2$ over covariates + amyloid")
d_ax.set_title("D  Incremental variance by stage", loc="left", fontweight="bold")
d_ax.legend(loc="upper left", fontsize=7.2)

fig.tight_layout(pad=1.2)
fig.savefig(os.path.join(OUT_DIR, "Fig1_stage_dissociation.png"), bbox_inches="tight")
plt.close(fig)

# ==================================================================== Fig 2
fig, ax = plt.subplots(1, 2, figsize=(7.6, 3.3))

# Panel A: Turnover inequality (total SUVR and pathological excess)
a = ax[0]
grid = R["turnover"]["grid"]
x_yr = np.array([g["half_life_d"] / 365.25 for g in grid])
m_stop_tot = np.array([g["m_stop_total"] for g in grid])
m_red_tot = np.array([g["m_red25_total"] for g in grid])
m_stop_exc = np.array([g["m_stop_excess"] for g in grid])
m_red_exc = np.array([g["m_red25_excess"] for g in grid])

a.loglog(x_yr, m_stop_tot, "-o", ms=3, lw=1.3, color=BLUE, label="Halt growth (total SUVR, g=2.4%/yr)")
a.loglog(x_yr, m_red_tot, "-s", ms=3, lw=1.3, color=RED, label="25% drop in 2 yr (total SUVR)")
a.loglog(x_yr, m_stop_exc, "--o", ms=2.5, lw=1.0, color=TEAL, alpha=0.85, label="Halt growth (excess tau, g=17.0%/yr)")
a.loglog(x_yr, m_red_exc, "--s", ms=2.5, lw=1.0, color=AMBER, alpha=0.85, label="25% drop in 2 yr (excess tau)")

a.axhline(3.0, color="black", lw=0.9, ls="--")
a.text(0.003, 3.3, "3× degrader threshold", fontsize=7.2, color="black")

# Mark human CSF tau half-life (23 days)
a.axvline(23.0 / 365.25, color="#555555", lw=0.8, ls=":")
a.annotate("Human CSF tau\n(~23 d; Sato 2018)", xy=(23.0 / 365.25, 1.03), xytext=(0.004, 1.55),
           fontsize=6.8, color="#444444", arrowprops=dict(arrowstyle="->", color="#555555", lw=0.6))

# Crossover annotations (cleanly separated)
a.annotate("4.4 yr", xy=(4.4, 3.0), xytext=(0.45, 7.0), fontsize=7.0, color=AMBER,
           arrowprops=dict(arrowstyle="->", color=AMBER, lw=0.6))
a.annotate("8.2 yr", xy=(8.2, 3.0), xytext=(1.5, 14.0), fontsize=7.0, color=RED,
           arrowprops=dict(arrowstyle="->", color=RED, lw=0.6))
a.annotate("56.9 yr", xy=(56.9, 3.0), xytext=(20.0, 1.25), fontsize=7.0, color=BLUE,
           arrowprops=dict(arrowstyle="->", color=BLUE, lw=0.6))

a.set_xlim(0.002, 130)
a.set_ylim(0.92, 60)
a.set_xlabel("Tau turnover half-life (years)")
a.set_ylabel("Required clearance multiplier (m)")
a.set_title("A  Potency threshold across turnover rates", loc="left", fontweight="bold")
a.legend(loc="upper left", fontsize=6.4, handlelength=1.8)

# Panel B: Reachability ceiling (no label overlap!)
b = ax[1]
ct = R["ceiling"]["total_suvr"]
f_vals = np.array([r["f"] for r in ct])
mo = np.array([r["mo_166"] for r in ct])
lo = np.array([r["mo_ci_lo"] for r in ct])
hi = np.array([r["mo_ci_hi"] for r in ct])

b.axhspan(4.1, 7.7, color=GREY, alpha=0.14, linewidth=0)
b.text(0.06, 7.45, "Amyloid plaque clearance benchmark (4.1–7.7 mo)", fontsize=6.8, color="#555555", va="top")

b.fill_between(f_vals, lo, hi, color=BLUE, alpha=0.18, linewidth=0, label="95% bootstrap CI")
b.plot(f_vals, mo, "-o", ms=3.8, lw=1.5, color=BLUE, label="Association upper bound (D = 1.66 pts/yr)")

# Place callouts cleanly BELOW the curve with arrows
for fv, txt_xy in [(0.10, (0.14, 0.8)), (0.20, (0.26, 2.2)), (0.30, (0.36, 4.3))]:
    mm = float(np.interp(fv, f_vals, mo))
    b.plot([fv], [mm], "o", ms=5, color=RED, zorder=5)
    b.annotate(f"f = {fv:.2f} → {mm:.1f} mo", xy=(fv, mm), xytext=txt_xy,
               fontsize=7.3, color=RED, fontweight="bold",
               arrowprops=dict(arrowstyle="->", color=RED, lw=0.7, shrinkA=1, shrinkB=3))

b.set_xlim(0.04, 0.52)
b.set_ylim(0, 15.5)
b.set_xlabel("Reachable (turnable) fraction of PET signal, f")
b.set_ylabel("Upper-bound delay over 18 mo (months)")
b.set_title("B  Clinical ceiling vs. reachable fraction", loc="left", fontweight="bold")
b.legend(loc="upper left", fontsize=7.0)

fig.tight_layout(pad=1.2)
fig.savefig(os.path.join(OUT_DIR, "Fig2_turnover_reachability.png"), bbox_inches="tight")
plt.close(fig)

# ==================================================================== Fig 3
fig, ax = plt.subplots(1, 2, figsize=(7.6, 3.2))
sd = R["power"]["sd_rate"]
z_sum = 1.959964 + 0.841621

# Panel A: Sample size per arm (analyzable vs +20% dropout)
a = ax[0]
delta = np.linspace(0.012, 0.085, 200)
n_ana = 2.0 * (z_sum * sd / delta) ** 2
n_enr = n_ana / 0.80
a.plot(delta, n_ana, lw=1.5, color=BLUE, label="Analyzable n/arm (80% power)")
a.plot(delta, n_enr, lw=1.2, ls="--", color=TEAL, label="Enrolled n/arm (+20% dropout)")
a.axhline(100, color=GREY, lw=0.8, ls=":")

pts = [
    (0.020, 288, (0.025, 420)),
    (0.030, 128, (0.036, 180)),
    (0.0415, 67, (0.048, 95)),
    (0.060, 32, (0.063, 46)),
]
for d0, nn, txy in pts:
    a.plot([d0], [nn], "o", ms=4.5, color=RED, zorder=5)
    a.annotate(f"{d0:.3f} → {nn}", xy=(d0, nn), xytext=txy, fontsize=7.2, color=RED,
               arrowprops=dict(arrowstyle="->", color=RED, lw=0.6))

a.set_yscale("log")
a.set_xlim(0.010, 0.088)
a.set_ylim(12, 1300)
a.set_xlabel("True reduction in tau accumulation rate (SUVR/yr)")
a.set_ylabel("Participants per arm (log scale)")
a.set_title("A  Rate endpoint: required sample size", loc="left", fontweight="bold")
a.legend(loc="lower left", fontsize=7.0)

# Panel B: MDE at fixed sample size (zero text collision!)
b = ax[1]
nn_arr = np.arange(20, 321, 5)
mde = np.sqrt(2.0 * (z_sum ** 2) * (sd ** 2) / nn_arr)
b.plot(nn_arr, mde, lw=1.6, color=BLUE, label="Rate endpoint MDE")
b.axhline(0.0415, color=RED, lw=1.0, ls="--", label="Observed Aβ+ mean rate (0.0415)")

# Place summary callout cleanly in upper-right below legend (completely empty area!)
b.text(0.97, 0.62,
       "Level endpoint (20–25% drop):\n"
       "• Total SUVR: 15–23 / arm (19–29 w/ dropout)\n"
       "• Excess tau: 193–301 / arm (change SD)",
       transform=b.transAxes, ha="right", va="top", fontsize=6.9, color="#333333",
       bbox=dict(boxstyle="round,pad=0.35", facecolor="#f7f7f7", edgecolor="#cccccc", lw=0.6))

b.set_xlim(15, 325)
b.set_ylim(0.012, 0.082)
b.set_xlabel("Analyzable participants per arm")
b.set_ylabel("Minimum detectable effect (SUVR/yr)")
b.set_title("B  Rate endpoint: MDE at fixed sample size", loc="left", fontweight="bold")
b.legend(loc="upper right", fontsize=7.0)

fig.tight_layout(pad=1.2)
fig.savefig(os.path.join(OUT_DIR, "Fig3_trial_power.png"), bbox_inches="tight")
plt.close(fig)

print("All 3 figures saved to:", OUT_DIR)

