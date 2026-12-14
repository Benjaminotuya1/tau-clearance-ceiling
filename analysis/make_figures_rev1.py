"""Paper 5 figures, revision build (post NBA-26-973 desk decision).
Reads results/rev1_models.json for every coefficient and inference quantity,
so the panels match the revised text. FIG_REV1 sets the output directory.
Original unadjusted build: make_figures.py. Reads results/v4_robustness.json and results/tau_cdrsb_join.csv,
writes figures/Fig1_accumulation_dissociation.png, Fig2_inequality_ceiling.png,
Fig3_power.png at 300 dpi.
"""
import csv, json, math, os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RES = os.path.join(ROOT, "results")
FIG = os.environ.get("FIG_REV1", os.path.join(ROOT, "figures"))
os.makedirs(FIG, exist_ok=True)

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.titlesize": 10,
    "axes.labelsize": 9, "axes.linewidth": 0.8, "xtick.labelsize": 8,
    "ytick.labelsize": 8, "legend.fontsize": 8, "legend.frameon": False,
    "axes.spines.top": False, "axes.spines.right": False, "savefig.dpi": 300,
    "figure.dpi": 300,
})
BLUE, RED, GREY = "#1f4e79", "#b02418", "#7f7f7f"

J = json.load(open(os.path.join(RES, "v4_robustness.json"), encoding="utf-8"))
R = json.load(open(os.environ.get("REV1_IN", os.path.join(RES, "rev1_models.json")), encoding="utf-8"))
rows = list(csv.DictReader(open(os.path.join(RES, "tau_cdrsb_join.csv"), encoding="utf-8")))
pos = [r for r in rows if float(r["amyloid_pos"]) == 1.0]
neg = [r for r in rows if float(r["amyloid_pos"]) == 0.0]
def arr(rs, k): return np.array([float(r[k]) for r in rs])

# ---------------------------------------------------------------- Fig 1
fig, ax = plt.subplots(2, 2, figsize=(7.0, 5.6))

a = ax[0, 0]
groups = [(arr(pos, "tau_slope"), BLUE, "amyloid-positive\n(n = %d)" % len(pos), 0),
          (arr(neg, "tau_slope"), GREY, "amyloid-negative\n(n = %d)" % len(neg), 1)]
rng = np.random.default_rng(7)
for s, c, lab, ypos in groups:
    jitter = rng.normal(ypos, 0.055, len(s))
    a.scatter(s, jitter, s=3, color=c, alpha=0.45, linewidth=0)
    q1, med, q3 = np.percentile(s, [25, 50, 75])
    a.plot([q1, q3], [ypos, ypos], color="black", lw=1.2)
    a.plot([med], [ypos], "|", color="black", ms=14, mew=1.6)
a.set_yticks([0, 1])
a.set_yticklabels([g[2] for g in groups])
a.axvline(0, color="black", lw=0.7, ls=":")
a.set_xlim(-0.06, 0.14)
a.set_xlabel("tau-PET accumulation rate (SUVR/yr)")
a.set_title("A  Measured accumulation", loc="left", fontweight="bold")
a.text(0.985, 0.97, "g = %.3f/yr vs %.3f/yr" % (J["cohort"]["g_median"], J["cohort"]["g_negative"]),
       transform=a.transAxes, ha="right", va="top", fontsize=7.5, color="black")

b = ax[0, 1]
tau0, y = arr(pos, "tau0"), arr(pos, "slope")
b.scatter(tau0, y, s=14, color=BLUE, alpha=0.55, linewidth=0)
xs = np.linspace(tau0.min(), tau0.max(), 100)
for (beta, t, col, lab, off) in [(R["beta_tau"], R["coefs"]["M1_tau"][1], RED,
                                 r"level: $\beta$ = %.2f (t %.1f)" % (R["beta_tau"], R["coefs"]["M1_tau"][1]), 0.0)]:
    icpt = np.mean(y) - beta * tau0.mean()
    b.plot(xs, icpt + beta * xs, color=col, lw=1.4, label=lab)
b.set_xlabel("baseline tau SUVR (level)")
b.set_ylabel("CDR-SB slope (points/yr)")
b.set_title("B  Level predicts decline", loc="left", fontweight="bold")
b.legend(loc="upper left")

c = ax[1, 0]
rate = arr(pos, "tau_slope")
c.scatter(rate, y, s=14, color=GREY, alpha=0.55, linewidth=0)
b2 = R["coefs"]["M2_rate"][0]
xs = np.linspace(rate.min(), rate.max(), 100)
c.plot(xs, np.mean(y) - b2 * rate.mean() + b2 * xs, color=RED, lw=1.4,
       label=r"rate: $\beta$ = %.2f (t %.1f)" % (b2, R["coefs"]["M2_rate"][1]))
c.axhline(0, color="black", lw=0.6, ls=":")
c.set_xlabel("tau accumulation rate (SUVR/yr)")
c.set_ylabel("CDR-SB slope (points/yr)")
c.set_title("C  Rate does not", loc="left", fontweight="bold")
c.legend(loc="upper left")
c.set_xlim(*np.percentile(rate, [1, 99]))
c.text(0.03, 0.03, "axis clipped to 1st\u201399th percentile", transform=c.transAxes,
       fontsize=7, color=GREY)

d = ax[1, 1]
vals = [R["dR2"]["level"], R["dR2"]["rate"]]
bars = d.bar(["tau level", "tau rate"], vals, color=[BLUE, GREY], width=0.55)
for bar, val, f in zip(bars, vals, [R["F_level"][0], R["F_rate"][0]]):
    d.text(bar.get_x() + bar.get_width() / 2, val + 0.008, "%.3f\nF = %.1f" % (val, f),
           ha="center", va="bottom", fontsize=8)
d.set_ylabel(r"$\Delta R^2$ over amyloid alone")
d.set_ylim(0, 0.17)
d.set_title("D  Incremental variance", loc="left", fontweight="bold")
d.text(0.98, 0.62, "n = %d, amyloid-positive\npartial F(1, %d)" % (R["n"], R["df_resid"]), transform=d.transAxes,
       ha="right", fontsize=7.5, color=GREY)

fig.tight_layout()
fig.savefig(os.path.join(FIG, "Fig1_accumulation_dissociation_rev1.png"), bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------- Fig 2
fig, ax = plt.subplots(1, 2, figsize=(7.0, 3.0))

a = ax[0]
hl = np.array([r["half_life_d"] for r in J["crossover"]["grid"]], dtype=float)
m_stop = np.array([r["m_stop"] for r in J["crossover"]["grid"]])
m_red = np.array([r["m_reduce25pct_2yr"] for r in J["crossover"]["grid"]])
x = hl / 365.25
a.loglog(x, m_stop, "-o", ms=3, lw=1.2, color=BLUE, label="halt growth")
a.loglog(x, m_red, "-s", ms=3, lw=1.2, color=RED, label="remove 25% in 2 yr")
a.axhline(3, color="black", lw=0.9, ls="--")
a.text(0.02, 3.25, "3\u00d7 degrader", fontsize=7.5)
a.axvline(J["crossover"]["half_life_for_shrink25pct_at_3x_yr"], color=RED, lw=0.6, ls=":")
a.axvline(J["crossover"]["half_life_for_stop_at_3x_yr"], color=BLUE, lw=0.6, ls=":")
a.set_xlabel("tau turnover half-life (years)")
a.set_ylabel("required clearance multiplier")
a.set_title("A  Where potency would bind", loc="left", fontweight="bold")
a.legend(loc="upper left")
a.annotate("8.3 yr", xy=(J["crossover"]["half_life_for_shrink25pct_at_3x_yr"], 2.0),
           xytext=(3.0, 1.55), fontsize=7.5, color=RED,
           arrowprops=dict(arrowstyle="-", color=RED, lw=0.6))
a.annotate("57 yr", xy=(J["crossover"]["half_life_for_stop_at_3x_yr"], 2.0),
           xytext=(14.0, 1.15), fontsize=7.5, color=BLUE,
           arrowprops=dict(arrowstyle="-", color=BLUE, lw=0.6))
a.set_xlim(0.002, 120)
a.set_ylim(0.9, 40)

b = ax[1]
f = np.array([r[0] for r in R["months"]])
mo = np.array([r[3] for r in R["months"]])
lo = np.array([r[4][0] for r in R["months"]])
hi = np.array([r[4][1] for r in R["months"]])
b.fill_between(f, lo, hi, color=BLUE, alpha=0.18, linewidth=0)
b.plot(f, mo, "-o", ms=3.5, lw=1.4, color=BLUE)
for fv, lab, dy, dx in [(0.10, "0.10 \u2192 %.1f mo" % float(np.interp(0.10, f, mo)), 1.1, 0.01),
                        (0.20, "0.20 \u2192 %.1f mo" % float(np.interp(0.20, f, mo)), 1.1, 0.01),
                        (0.30, "0.30 \u2192 %.1f mo" % float(np.interp(0.30, f, mo)), 1.1, 0.01)]:
    mm = float(np.interp(fv, f, mo))
    b.plot([fv], [mm], "o", ms=5, color=RED, zorder=5)
    b.annotate(lab, xy=(fv, mm), xytext=(fv + dx, mm + dy), fontsize=7.5, color=RED)
b.axhspan(*J["coherence"]["paper4_months_18mo"], color=GREY, alpha=0.13, linewidth=0)
b.text(0.495, 3.0, "amyloid ceiling\n(4.1\u20137.7 mo)", fontsize=7, color=GREY, ha="right")
b.set_xlabel("turnable fraction of the PET signal, f")
b.set_ylabel("benefit over 18 months (months)")
b.set_title("B  What clearance can deliver", loc="left", fontweight="bold")
b.set_ylim(0, 16)

fig.tight_layout()
fig.savefig(os.path.join(FIG, "Fig2_inequality_ceiling_rev1.png"), bbox_inches="tight")
plt.close(fig)

# ---------------------------------------------------------------- Fig 3
fig, ax = plt.subplots(1, 2, figsize=(7.0, 3.0))
sd = J["power"]["sd_rate"]
a = ax[0]
delta = np.linspace(0.01, 0.09, 200)
n = 2 * ((1.96 + 0.84) * sd / delta) ** 2
a.plot(delta, n, lw=1.4, color=BLUE)
for d0, lab in [(0.02, "0.020"), (0.03, "0.030"), (0.0414, "0.041"), (0.06, "0.060")]:
    nn = 2 * ((1.96 + 0.84) * sd / d0) ** 2
    a.plot([d0], [nn], "o", ms=4, color=RED, zorder=5)
    a.annotate("%s \u2192 %d" % (lab, math.ceil(nn)), xy=(d0, nn), xytext=(d0 - 0.004, nn * 1.6),
               fontsize=7.5, color=RED)
a.axhline(100, color=GREY, lw=0.8, ls=":")
a.set_yscale("log")
a.set_xlabel("true reduction in tau accumulation rate (SUVR/yr)")
a.set_ylabel("n per arm (80% power)")
a.set_title("A  Rate endpoint: sample size", loc="left", fontweight="bold")

b = ax[1]
nn = np.arange(20, 321, 5)
mde = np.sqrt(2 * (1.96 + 0.84) ** 2 * sd ** 2 / nn)
b.plot(nn, mde, lw=1.4, color=BLUE, label="rate endpoint")
b.axhline(0.0414, color=RED, lw=1.0, ls="--")
b.text(310, 0.0445, "measured growth 0.041", fontsize=7.5, color=RED, ha="right")
b.set_xlabel("n per arm")
b.set_ylabel("minimum detectable effect\n(SUVR/yr)", fontsize=8.5)
b.set_title("B  Rate endpoint: MDE at fixed size", loc="left", fontweight="bold")
b.text(0.03, 0.06, "level endpoint needs only\n15\u201322 per arm for a 20\u201325% reduction",
       transform=b.transAxes, fontsize=7.5, color=GREY)
b.legend(loc="upper right")

fig.tight_layout()
fig.savefig(os.path.join(FIG, "Fig3_power_rev1.png"), bbox_inches="tight")
plt.close(fig)
print("figures written to", FIG)
