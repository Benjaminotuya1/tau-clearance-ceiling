"""Empirical within-person change-from-baseline SD from first/last tau SUVR.

Reads results/tau_cdrsb_join.csv (tau0, tau_end) and reports, by amyloid stratum:
n, mean change, SD of change (sample), baseline SD, median follow-up.
No per-visit RDA is required for this first-last change estimate.
"""
import csv, os, statistics, json

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
rows = list(csv.DictReader(open(os.path.join(ROOT, "results", "tau_cdrsb_join.csv"), encoding="utf-8")))

def stats(sub):
    tau0 = [float(r["tau0"]) for r in sub]
    dt = [float(r["tau_end"]) - float(r["tau0"]) for r in sub]
    span = [float(r["span_yr"]) for r in sub]
    return {
        "n": len(sub),
        "tau0_mean": round(statistics.mean(tau0), 4),
        "tau0_sd": round(statistics.stdev(tau0), 4),
        "d_suvr_mean": round(statistics.mean(dt), 4),
        "d_suvr_sd": round(statistics.stdev(dt), 4),
        "d_suvr_min": round(min(dt), 4),
        "d_suvr_max": round(max(dt), 4),
        "span_median": round(statistics.median(span), 2),
        "span_mean": round(statistics.mean(span), 2),
    }

for label, pred in [("positive", lambda r: r["amyloid_pos"] == "1.0"),
                    ("negative", lambda r: r["amyloid_pos"] == "0.0")]:
    sub = [r for r in rows if pred(r)]
    print(label, json.dumps(stats(sub), ensure_ascii=False))

allsub = rows
print("all", json.dumps(stats(allsub), ensure_ascii=False))
