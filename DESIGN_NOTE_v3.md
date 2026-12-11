# Paper 5 — design note after calibration (v3)

Title (working): *Potency is not the constraint: what a tau-clearing modality can and cannot do, calibrated to measured tau accumulation*

Status: model re-anchored. Supersedes the R0 sweep of v1 (RESULTS_v1.md) and implements option 1 of RESULTS_v2_calibration.md.

---

## 1. What the paper is

A design paper, not a drug paper. It asks a single question in three forms: given that tau accumulates at a measured rate, and given that a degrader (PROTAC, mRNA-encoded degrader, antisense) can only multiply the clearance of the *turnable* pool, what must such a modality achieve, and what is the ceiling on what it can buy on top of amyloid removal?

The answer has three parts.

1. **The potency arithmetic is slack.** Net accumulation is 2.4% per year (ADNI, n = 166 amyloid-positive). Because fractional net growth `g` is tiny relative to turnover `k0`, growth stops when `m > 1 + g/k0`, i.e. at a multiplier of 1.0002–1.0019 for tau half-lives of 2–20 days. To remove 25% of the pool in two years the multiplier is 1.0013–1.0133. A 3× degrader is 200–15 000× more than the inequality requires. Coverage and dosing interval follow from the same inequality and are equally slack: 0.002–0.024% of neurons, intervals of months to years.
2. **The binding constraint is what is turnable.** Turnover cannot reach filamentous, aggregated tau. A perfect degrader of the soluble pool therefore removes only a fraction `f` of the PET-visible signal, and the observable reduction is capped at `f`, not by potency. This is the sentence v1 got wrong: it assumed the seed burden is proportional to the degradable pool.
3. **What that buys clinically is small and bounded.** Using the measured association between baseline tau SUVR and CDR-SB slope (β = 1.47 points/yr per SUVR, t = 7.5, R² = 0.361 with amyloid in the model), a perfect soluble-pool degrader buys 2.3, 4.6, 6.8 and 9.1 months over 18 months for turnable fractions of 0.1, 0.2, 0.3 and 0.4. That is the same order as amyloid's 4–8 months, and it is an association-based upper bound, not a trial prediction.

## 2. The empirical results the paper rests on

Cohort: 545 ADNI participants with ≥2 tau PET scans; 442 also with an individually estimated CDR-SB slope; 166 amyloid-positive with both; 45 with four covariates.

| quantity | value | comment |
|---|---|---|
| tau accumulation, amyloid-positive | +0.0414 SUVR/yr (median +0.0316) | 2.4–2.9% of baseline per year |
| tau accumulation, amyloid-negative | +0.0021 SUVR/yr | flat, 0.18%/yr |
| fractional growth used in the model | g = 0.0243 /yr | median slope over median baseline |
| CDR-SB slope ~ CL + tau **level** | β_tau = 1.47 (t 7.5), β_CL = 0.0075, R² = 0.361 | level predicts decline |
| CDR-SB slope ~ CL + tau **rate** | β_tau = 1.20 (t 1.5), β_CL = 0.0102 (t 5.1), R² = 0.151 | rate adds nothing |
| tau rate ~ CL | slope +0.0001 per CL (t 0.6), R² = 0.002 | amyloid does not set the rate |
| tau-PET slope SD | 0.0853 SUVR/yr | sets trial size |

Three consequences, each of which the paper must state plainly:

- **State versus flux.** Baseline tau level carries the association with decline; tau growth rate does not. A therapy that lowers the level is therefore better placed than one that only slows growth, and a tau-PET *slope* endpoint is the weaker of the two endpoints.
- **Amyloid is not driving tau accumulation in this cohort.** R² = 0.002. The paper cannot claim that clearing amyloid first will lower the tau source term; that inference belongs to network models, not to these data.
- **Trial size is not the obstacle either.** At the measured growth rate (0.0414 SUVR/yr, SD 0.085), 67 per arm detects a full-rate difference at 80% power; 127 per arm detects the 0.03 difference a partial degrader might produce.

## 3. Structure (IMRaD, ~5,000 words, 3 figures, 3 tables)

1. Introduction — the potency question as it is currently posed; why the arithmetic is the wrong place to look.
2. Methods — 2.1 turnover inequality; 2.2 turnable fraction and the observable ceiling; 2.3 ADNI cohort and regressions; 2.4 trial-size calculation.
3. Results — 3.1 the inequality is slack by orders of magnitude (Table 1); 3.2 measured accumulation and the level/rate dissociation (Table 2, Fig 1); 3.3 the turnable ceiling in months (Table 3, Fig 2); 3.4 trial size (Fig 3).
4. Discussion — 4.1 why potency talk misleads; 4.2 what would falsify this (a degrader that lowers tau PET by more than f, or a tau-rate effect on decline); 4.3 combination sequence, stated as a hypothesis not a result; 4.4 limits (flortaucipir saturation, prevalent cohort, association not causation, k0 unmeasured); 4.5 the one measurement that would settle it (human tau turnover by isotope labelling).
5. Declarations; References (target ≥ 35, all DOI-verified).

## 4. What is deliberately not claimed

- Not that tau clearance is useless: the ceiling is 2–9 months, which is a real effect.
- Not that any particular modality works, or that a given potency is achievable in human neurons.
- Not that the regression coefficient is a treatment effect. It is an association, and the paper labels it as an upper bound.
- Not that amyloid and tau are independent; only that, in this cohort, amyloid load does not predict the rate of tau accumulation.

## 5. Journal

First choice **Journal of Theoretical Biology** (Elsevier, hybrid; subscription route carries no APC; median first decision ~6 days; the same venue already targeted for the ARIA paper, and the same arithmetic-design idiom fits its scope). Fallback: **Bulletin of Mathematical Biology** (Springer, hybrid, no APC on the subscription route).

## 6. Next actions

1. Figures: Fig 1 measured accumulation and level/rate dissociation; Fig 2 months bought versus turnable fraction; Fig 3 power curves against SUVR-slope difference.
2. Draft body with numbered citations; verify ≥ 35 references by Crossref before submission.
3. Repository `tau-clearance-ceiling` mirroring the Paper 4 layout (analysis, results, figures, manuscript, README, CITATION).
4. Then submission package: title page, cover letter, checklist, reference audit.
