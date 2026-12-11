# Data dictionary

`results/v4_robustness.json` holds every number quoted in the manuscript. The
keys are grouped by the section of the paper that uses them.

## cohort

Cohort description for the ADNI participants with at least two tau PET scans.

| key | meaning |
| --- | --- |
| `n_with_both_slopes` | participants with >= 2 tau PET and >= 2 CDR-SB assessments (n = 442) |
| `n_positive`, `n_negative` | amyloid-positive (CL >= 25) and amyloid-negative participants |
| `tau0_mean`, `tau0_sd` | mean and SD of the first-scan tau SUVR (level) |
| `g_mean`, `g_median` | annual fractional accumulation rate (per year) |
| `g_negative` | accumulation rate in amyloid-negative participants |
| `frac_negative_slope` | fraction of participants with a negative tau slope |

## crossover

The inequality m*(k0) >= ... solved for the half-life at which a three-fold
modality stops sufficing.

| key | meaning |
| --- | --- |
| `half_life_for_stop_at_3x_yr` | 57.1 yr: above this, 3x cannot halt growth |
| `half_life_for_shrink25pct_at_3x_yr` | 8.25 yr: above this, 3x cannot cut 25% in 2 yr |
| `grid[]` | one row per half-life: `half_life_d`, `k0_per_yr`, `m_stop`, `m_reduce25pct_2yr` |

## models

OLS models of the CDR-SB slope on centiloids (CL) and one tau term.

| key | meaning |
| --- | --- |
| `cdrsb_on_CL` | CL only: `beta`, `t`, `R2` |
| `cdrsb_on_CL_level` | CL + tau level: `beta_CL`, `t_CL`, `beta_tau`, `t_tau`, `R2` |
| `cdrsb_on_CL_rate` | CL + tau rate: same fields |
| `cdrsb_on_level_only` | tau level only |

## inference

The nested comparison that carries the paper's third claim.

| key | meaning |
| --- | --- |
| `deltaR2_level`, `deltaR2_rate` | increment in R2 over CL only |
| `F_level`, `F_rate`, `df` | partial F and its denominator degrees of freedom |
| `std_beta_level`, `std_beta_rate` | standardized coefficients |
| `beta_level_ci` | bootstrap percentile interval for the level coefficient |

## within_person

Change-on-change checks: does the level association survive when both sides are
differences?

| key | meaning |
| --- | --- |
| `r`, `r_ci` | correlation of delta-tau with delta-CDR-SB, and its interval |
| `r_rate`, `r_rate_ci` | correlation of the tau rate with the CDR-SB slope |
| `adjusted` | both tau terms in one model: rate and level coefficients, t values, R2 |
| `mean_dtau`, `mean_dcdr` | mean change in each quantity over the follow-up window |

## ceiling

The calibrated ceiling, in months of CDR-SB benefit over 18 months, as a function
of the degradable fraction f.

| key | meaning |
| --- | --- |
| `rows[]` | `f`, `delta_suvr`, `months`, `months_ci`, `months_slow_drift`, `months_fast_drift` |
| `obs_implied[]` | months implied by an observed PET reduction (10/20/30/50%) |

## power

Two-arm sample sizes at 80% power for a rate-based endpoint.

| key | meaning |
| --- | --- |
| `by_effect[]` | `delta`, `n`, `n_dropout` at each effect size |
| `by_n[]` | minimum detectable effect at fixed n |
| `sd_rate`, `sd_level` | SD of the slope and of the level |
| `n_level_25pct`, `n_level_20pct` | participants per arm for a level endpoint |

## coherence

Consistency with the companion amyloid paper (Paper 4), and the reason the two
quantities are not additive.

`results/v4_tables.csv` contains Tables 1-3 in machine-readable form:
`table,row,label,value_a,value_b,value_c,value_d`.

`results/references.json` holds the 45 references with `key`, `role`, `doi`,
`title`, `journal`, `year`, `volume`, `issue`, `pages`, `authors`, `match`,
`pinned`. `manuscript/Reference_Audit.csv` is the same information flattened for
review.
