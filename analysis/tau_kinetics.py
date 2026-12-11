"""Paper 5 core analysis: how much clearance, over what schedule, at what coverage.

Everything here is closed-form or a small deterministic simulation; no data are loaded.
Run:  python analysis/tau_kinetics.py
Writes: results/tau_kinetics_results.md and results/tables.csv
"""
import csv, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "results")
os.makedirs(OUT, exist_ok=True)

rows = []

def rec(table, quantity, value, note=""):
    rows.append({"table": table, "quantity": quantity, "value": value, "note": note})

# ---------------------------------------------------------------- model A
# Seed burden A* is proportional to the degradable pool T* = s/(m*k0).
# Reproduction number of seeding R = R0/m, so R<1 requires m > R0.
print("== A. clearance multiplier required to stop seeded growth ==")
for R0 in [1.2, 1.4, 1.6, 2.0, 3.0]:
    m_req = R0
    red = 1 - 1 / R0
    print(f"R0={R0:.1f}  required m>{m_req:.2f}x  required pool reduction {100*red:.1f}%")
    rec("A", f"R0={R0:.1f}", f"m>{m_req:.2f}", f"pool reduction {100*red:.1f}%")

# ---------------------------------------------------------------- model B
# m = 1 + phi*(P-1) with phi the fraction of neurons expressing the degrader.
print("\n== B. fraction of neurons that must express the degrader ==")
for R0 in [1.4, 1.6, 2.0]:
    for P in [3.0, 9.0]:          # total clearance multiplier inside a transduced cell
        phi = (R0 - 1) / (P - 1)
        print(f"R0={R0:.1f} P={P:.0f}x -> phi_min={100*phi:.1f}%")
        rec("B", f"R0={R0:.1f}, P={P:.0f}x", f"phi={100*phi:.1f}%")

# ---------------------------------------------------------------- model C
# Pulsed mRNA: duty = W/I. Mean multiplier m = 1 + duty*(P-1).
# Longest admissible interval for a given potency.
print("\n== C. dosing interval for a transient degrader (72 h expression) ==")
W = 72.0
for R0 in [1.4, 1.6, 2.0]:
    for P in [4.0, 10.0]:
        I = W * (P - 1) / (R0 - 1)
        print(f"R0={R0:.1f} P={P:.0f}x -> interval <= {I/24:.1f} d ({I:.0f} h)")
        rec("C", f"R0={R0:.1f}, P={P:.0f}x", f"I<={I/24:.1f} d")

# ---------------------------------------------------------------- model D
# Time to 95% of the new steady state.
print("\n== D. time to 95% of the new steady state, in tau half-lives ==")
t_clear = math.log(20) / (4.0 * math.log(2))   # clearance quadrupled
t_syn = math.log(20) / math.log(2)             # synthesis halved
print(f"clearance x4: {t_clear:.2f} half-lives;  synthesis halved: {t_syn:.2f} half-lives")
rec("D", "clearance x4", f"{t_clear:.2f} t1/2", f"{t_syn:.2f} t1/2 for synthesis halving")

for hl in [2, 5, 10, 20]:
    print(f"  tau t1/2 {hl:>2} d -> clearance {t_clear*hl:>4.1f} d, synthesis {t_syn*hl:>5.1f} d")
    rec("D", f"tau t1/2 {hl} d", f"{t_clear*hl:.1f} / {t_syn*hl:.1f} d")

# ---------------------------------------------------------------- model E
# What the tau arm can add on top of the amyloid ceiling of 0.55 points/yr.
print("\n== E. months added by a tau arm, on top of 0.55 points/yr from amyloid ==")
drift = 1.66
residual = 1.11
for f_tau in [0.4, 0.6, 0.8]:
    for R0 in [1.4, 2.0]:
        r_max = 1 - 1 / R0
        gain = f_tau * r_max * residual
        months = gain / drift * 12
        total = 0.55 + gain
        print(f"tau share {f_tau:.1f}, R0 {R0:.1f}: +{gain:.2f} pts/yr, +{months:.1f} mo, total {total:.2f}")
        rec("E", f"tau share {f_tau:.1f}, R0 {R0:.1f}", f"+{months:.1f} mo", f"total {total:.2f} pts/yr")

# ---------------------------------------------------------------- model F
# Minimum trial size for a tau-directed add-on, two-year tau PET endpoint.
print("\n== F. sample size per arm, 80% power, alpha 0.05 ==")
z_a, z_b = 1.96, 0.84
for delta, sd in [(0.55, 1.20), (0.35, 1.20), (0.35, 1.60)]:
    n = 2 * ((z_a + z_b) * sd / delta) ** 2
    print(f"delta {delta}, sd {sd} -> n = {math.ceil(n)}/arm (dropout 20%: {math.ceil(n/0.8)})")
    rec("F", f"delta {delta}, sd {sd}", f"n={math.ceil(n)}/arm", f"with 20% dropout {math.ceil(n/0.8)}")

with open(os.path.join(OUT, "tables.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["table", "quantity", "value", "note"]); w.writeheader(); w.writerows(rows)
print("\nwrote", os.path.join(OUT, "tables.csv"), len(rows), "rows")
