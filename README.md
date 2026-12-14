# tau-clearance-ceiling

Reproducible statistical analysis, kinetic modeling, and figure-generation code for:

> **State Versus Flux in Longitudinal Tau PET Across Alzheimer's Disease Stages: Baseline Burden, Soluble-Pool Reachability, and Clinical-Trial Bounds**  
> Benjamin Goodluck Otuya — Department of Human Physiology, Ahmadu Bello University, Zaria, Nigeria

## Overview

This repository implements a two-compartment mass-balance clearance model calibrated against longitudinal `[18F]flortaucipir` tau PET, amyloid PET (Centiloid), structural MRI (hippocampal volume, white matter hyperintensities), soluble CSF p-tau181, and Clinical Dementia Rating Sum of Boxes (CDR-SB) trajectories from the Alzheimer's Disease Neuroimaging Initiative (ADNI).

### Key Empirical & Kinetic Findings

| Quantity | Value |
|---|---|
| Analytic cohort (Aβ+, Centiloid ≥ 25) | *n* = 165 (72 CU, 67 MCI, 26 AD dementia) |
| Reference cohort (Aβ−, Centiloid < 25) | *n* = 276 (accumulation 0.0021 SUVR/yr, 0.17%/yr) |
| Aβ+ tau accumulation rate | 0.0415 SUVR/yr mean (0.0317 median); *g*_total = 2.44%/yr, *g*_excess = 16.97%/yr |
| Pooled baseline tau level (adjusted) | β = 1.26 pts/yr/SUVR (95% CI 0.85–1.80), Δ*R*² = 0.129, *p* = 1.9×10⁻⁹ |
| AT(N)+V sensitivity (+hippocampus, WMH%, *n* = 162) | β = 1.22, Δ*R*² = 0.119, *p* = 5.3×10⁻⁹ (HC3 *p* = 2.1×10⁻⁶) |
| Stage interaction (`level × dx` vs. `rate × dx`) | Level *p* = 0.616 (stage-invariant) vs. Rate *F* = 4.77, *p* = 0.0098 |
| Stage-stratified Δ*R*² (level vs. rate) | CU: 0.084 vs. 0.055 \| MCI: 0.249 vs. 0.149 \| Dementia: 0.205 vs. 0.001 |
| Soluble CSF p-tau181 (*n* = 45) | *r*(p-tau, flux) = 0.478 vs. *r*(p-tau, state) = 0.106; PET Δ*R*² = 0.306 |
| 3× degrader potency crossover half-life | 56.9 yr (halt) / 8.2 yr (25% in 2 yr) [total]; 8.2 yr / 4.4 yr [excess] |
| Reachability upper bound (*f* = 0.20, 18 mo) | 3.9 months (95% CI 2.6–5.6) [total SUVR]; 0.7 months [excess tau] |
| Two-arm sample size (80% power, α = 0.05) | Rate: 67–288 analyzable (84–360 enrolled) \| Level (total): 15–23 (19–29 enrolled) |

## Repository Structure

```
analysis/
  run_stage_models.py       # Primary pooled, stage-stratified, AT(N)+V, CSF p-tau,
                            # outlier-robust (winsorized & Huber RLM), turnover, ceiling & power
  make_figures_stage.py     # Generates publication-ready 300-dpi Figures 1–3
  v5_split_window.py        # Non-overlapping split-window independence check (≥3 scans)
results/
  stage_models_results.json # Complete aggregate statistics reported in the manuscript
  v5_out_of_sample.json     # Aggregate split-window validation results
  references.json           # Verified DOI bibliographic metadata
figures/
  Fig1_stage_dissociation.png
  Fig2_turnover_reachability.png
  Fig3_trial_power.png
```

## Data Privacy & Reproducibility

Participant-level ADNI records are **not** redistributed in this repository, in compliance with the ADNI Data Use Agreement. Qualified investigators can obtain raw data from the LONI Image and Data Archive (https://adni.loni.usc.edu).

To reproduce all models and figures once the derived per-participant join table and baseline covariate table are placed locally:

```bash
pip install -r requirements.txt
export TAU_JOIN=results/tau_cdrsb_join.csv
export ADNI_COV=/path/to/adni_baseline_merged.csv
python analysis/run_stage_models.py
python analysis/make_figures_stage.py
```

All stochastic procedures (4,000-resample participant bootstrap) use a fixed random seed (`20261214`) for exact reproducibility.

## License

MIT License. Please cite the accompanying manuscript if you use this code or derived summary tables.
