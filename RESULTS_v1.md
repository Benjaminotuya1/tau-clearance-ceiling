# Paper 5 — first analysis pass

Target: a quantitative statement of what any intracellular tau-clearing modality must achieve, and what it can add on top of the amyloid ceiling of Paper 4.

All numbers below are produced by `analysis/tau_kinetics.py` and stored in `results/tables.csv`. Nothing is loaded from a dataset: every quantity is closed-form, with the assumptions written next to it.

---

## 1. The model in one paragraph

Tau in a neuron is a pool with a source and a sink. Let `s` be synthesis, `k0` the baseline clearance rate, `T` the degradable pool, and `m` the factor by which a degrader multiplies clearance while it is expressed. Then

```
dT/dt = s - m·k0·T          =>      T* = s / (m·k0)
```

If the burden of seeds is proportional to the pool, and seeds reproduce with a number `R0` at baseline, then the effective reproduction number under treatment is

```
R = R0 / m
```

Growth stops when `R < 1`, which happens exactly when **m > R0**.

That one line is the paper's spine: *the fold-increase in clearance you need is numerically equal to the baseline reproductive number of the pathology.* It is not a free parameter to be tuned by potency; it is set by the disease.

---

## 2. What that implies (Table A)

| baseline R0 | clearance multiplier required | pool reduction required |
|---|---|---|
| 1.2 | >1.20× | 16.7% |
| 1.4 | >1.40× | 28.6% |
| 1.6 | >1.60× | 37.5% |
| 2.0 | >2.00× | 50.0% |
| 3.0 | >3.00× | 66.7% |

Two readings follow. A modest degrader (1.5×) is enough only if tau's own seeding is barely supercritical. A strong one (3×) is required if seeding is vigorous — which is what the tau-PET growth curves in prodromal disease suggest. The paper should say that the required potency is a *disease* property, and the honest position is that nobody has measured R0 for human tau.

## 3. Coverage is the real constraint (Table B)

A degrader only works in the cells that received the mRNA. If a fraction `φ` of neurons express it, and each transduced cell gets a multiplier `P`, the tissue-level multiplier is

```
m = 1 + φ·(P - 1)      =>      φ_min = (R0 - 1)/(P - 1)
```

| R0 | P = 3× (weak) | P = 9× (strong) |
|---|---|---|
| 1.4 | φ ≥ 20% | φ ≥ 5% |
| 1.6 | φ ≥ 30% | φ ≥ 7.5% |
| 2.0 | φ ≥ 50% | φ ≥ 12.5% |

This is the number a formulation paper never reports and a reviewer will ask for: **potency and coverage trade against each other along a hyperbola**, and the product `φ·(P−1)` must exceed `R0−1`. An LNP that transduces 10% of neurons is sufficient only if the degrader achieves roughly 5× inside those cells.

## 4. The schedule rule (Table C)

mRNA expression is transient: detectable within an hour, gone by about 72 hours in the published systems. With a duty cycle `W/I` (window over interval), the mean multiplier is `1 + (W/I)(P−1)`, so the longest admissible interval is

```
I_max = W·(P - 1)/(R0 - 1)
```

| R0 | P = 4× | P = 10× |
|---|---|---|
| 1.4 | ≤ 22.5 d | ≤ 67.5 d |
| 1.6 | ≤ 15.0 d | ≤ 45.0 d |
| 2.0 | ≤ 9.0 d | ≤ 27.0 d |

A monthly infusion of a 4× degrader fails at R0 = 2 by a factor of three. A quarterly schedule is reachable only with a degrader an order of magnitude stronger. **Potency buys interval, not depth** — the opposite of the intuition that a stronger drug lets you dose less often *and* achieve more.

## 5. Clearance beats synthesis-lowering in time, not in depth (Table D)

Both routes converge on the same steady state. They differ in how fast:

| tau t½ | clearance ×4 to 95% | synthesis halved to 95% |
|---|---|---|
| 2 d | 2.2 d | 8.6 d |
| 5 d | 5.4 d | 21.6 d |
| 10 d | 10.8 d | 43.2 d |
| 20 d | 21.6 d | 86.4 d |

Exactly 4.0-fold, independent of everything except the multiplier. For a disease in which the harmful pool keeps growing while you wait, that is the argument for degradation over antisense — and the argument is arithmetic, not rhetorical.

## 6. What tau can add to the amyloid ceiling (Table E)

Paper 4 fixes amyloid at 0.55 points/year, leaving 1.11 points/year of residual decline at a drift of 1.66. If tau carries a share of that residual and is suppressed to the level implied by R0:

| tau share of residual | R0 = 1.4 | R0 = 2.0 |
|---|---|---|
| 0.4 | +0.9 months | +1.6 months |
| 0.6 | +1.4 months | +2.4 months |
| 0.8 | +1.8 months | +3.2 months |

So the honest headline for a tau arm is **one to three additional months**, not a cure — consistent with Paper 4's arithmetic and with the trial results to date. Anyone claiming more is claiming either a larger tau share or a lower R0 than the literature supports.

## 7. Trial size implied (Table F)

For a two-year study with Δ = 0.35 points/year and SD 1.2, 185 per arm (231 with 20% attrition). With SD 1.6 it is 328 per arm. This is the number that disciplines claims about "tau clearance will show benefit": a tau add-on needs a larger trial than the amyloid programme it is added to.

---

## 8. What else this paper can carry (ideas, not yet written)

1. **The invariant.** `φ·(P−1) > R0−1` as a single design equation covering potency, coverage and schedule. Nobody states it in this form.
2. **Why order matters.** If amyloid drives tau production (the published network models infer exactly this), then clearing amyloid first lowers the target's source term, and tau clearance afterwards needs a smaller `m`. That gives a combination sequence with a computed rationale.
3. **Extracellular escape.** Intracellular degradation cannot stop seeds released by dying cells; the model should carry a leakage term, and the paper should say how much of the benefit that leakage removes.
4. **Reversibility as a feature.** A degrader is titratable; a CRISPR knockout is not; an antisense drug sits in between. Tau-null mice are viable, which bounds the safety question but does not answer it for adult humans.
5. **The missing measurement.** Tau's turnover half-life in human neurons. Every interval in Table C scales linearly in it, so one isotope-labelling study would collapse most of the uncertainty.
6. **A falsifiable prediction.** If R0 for human tau is at the low end (1.2–1.4), then a 1.5× degrader with 20% coverage should hold seed burden flat, and a tau-PET trial of 185 per arm should separate within 24 months. If it is at the high end, no single-modality degrader will work and the field should stop trying alone.

---

## 9. Honest position on novelty

Taken: tau PROTACs in mice (C004019, C8, D9); lesion-targeted PROTAC nanoparticles (JACS 2026); mRNA-encoded degraders for oncology targets; mRNA-delivered phosphatase acting on tau (Nat Commun 2026); MAPT antisense in the clinic.

Not taken: the design invariant above, the schedule rule for a transient degrader, the coverage–potency hyperbola, and the tau-on-top-of-amyloid arithmetic. Those four are the paper. The first three are computations; the fourth ties it to Paper 4.
