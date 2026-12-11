# Paper 5 — v2: empirical calibration of the tau-clearance model

Status: the six closed-form tables of v1 are unchanged and correct as arithmetic. This file adds the
one thing v1 lacked — a measured accumulation rate from a real cohort — and records what that
measurement does to the R0 framing.

Data: ADNI `UCBERKELEY_TAU_6MM` (flortaucipir, 6 mm, meta-temporal SUVR), joined to the per-patient
CDR-SB slopes of Paper 4 (`Paper4_Ceiling/results/patient_tank.csv`). Code:
`analysis/tau_pet_models.py`; outputs: `results/tau_pet_slopes.csv`, `results/tau_cdrsb_join.csv`.

## 1. Cohort

| | |
|---|---|
| participants with >= 2 tau PET scans >= 0.5 yr apart | 545 |
| median scans per participant | 3 |
| median observation span | 4.0 yr |
| merged with an individually estimated CDR-SB slope | 442 |
| amyloid-positive (Centiloid >= 25) with both slopes | 166 |
| of those, also with CSF p-tau and WMH% | 45 |

## 2. Measured tau accumulation (meta-temporal SUVR, per year)

| group | n | mean | median | baseline SUVR | negative slopes |
|---|---|---|---|---|---|
| amyloid positive | 166 | +0.0414 | +0.0316 | 1.43 | 9.6% |
| amyloid negative | 276 | +0.0021 | +0.0026 | 1.19 | — |

So in amyloid-positive participants the tau signal grows about 2.2% per year (0.0316 on 1.43); in
amyloid-negative participants it is flat. Tau accumulation is not a fast process on the timescale of
a trial, which is the same conclusion the amyloid arithmetic reached from the other direction.

## 3. What tau does to decline

| model | n | R2 | coefficients |
|---|---|---|---|
| CDR-SB slope ~ amyloid CL + tau slope + log p-tau + WMH% | 45 | 0.152 | CL +0.0039 (t 1.6); tau slope +3.90 (t 2.1); p-tau -0.18 (t -1.1); WMH -0.04 (t -0.4) |
| CDR-SB slope ~ amyloid CL + tau slope | 166 | 0.151 | CL +0.0102 (t 5.1); tau slope +1.20 (t 1.5) |
| tau slope ~ amyloid CL | 166 | 0.002 | +0.0001 per CL (t 0.6) |
| tau slope ~ baseline tau + amyloid CL | 166 | 0.016 | baseline tau +0.034 (t 1.5); CL -0.0000 |

Rank correlation of tau slope with CDR-SB slope is +0.42; the correlation of *baseline* tau SUVR with
CDR-SB slope is +0.59, higher than that of tau growth. Level predicts decline better than rate.

## 4. The uncomfortable consequence for v1

v1 sweeps R0 = 1.2 to 3.0 and derives required potency and interval from it. That sweep is not
anchored in any measurement, and the measured growth rate does not support it.

- Fractional burden growth g = 0.022 yr^-1.
- If seeds reproduce with generation time tau_g, then per-generation growth is exp(g * tau_g), so
  R0 = exp(g * tau_g). For R0 = 1.6 this requires tau_g = ln(1.6)/0.022 = 21 years.
- Therefore an R0 of 1.4-2.0 implies a seed generation time of roughly 18-32 years, which is not what
  the tau-seeding literature describes at the level of aggregated seeds, and is not measurable in
  ADNI.

Two honest ways out, and a paper must choose one:

1. **Re-anchor the model on the measured rate.** Replace "required multiplier m > R0" with "required
   multiplier m > 1 + g/k0", where k0 is tau turnover. Every quantity in Tables B, C and F then
   carries a measured g = 0.022 yr^-1 instead of an invented R0, and the uncertainty moves to k0
   (still unmeasured, still the isotope-labelling gap).
2. **Keep R0 as a sensitivity axis, but state plainly that it is a hypothesis**, and report the
   measured g as the calibration constant that any claimed R0 must reproduce.

Option 1 is the stronger paper: it converts six tables of algebra into a model with one measured
constant and one clearly named unknown.

## 5. What this does to the Paper 5 headline

The "+0.9 to +3.2 months on top of amyloid's 5" survives, because it depends on tau's *share* of
residual decline, not on R0. But the share itself can now be estimated rather than assumed: tau
slope enters the CDR-SB model with a coefficient of about 1.2 points per SUVR unit per year
(t = 1.5, n = 166), and the share implied by the observed tau growth is therefore modest — consistent
with the one-to-three-months range at the low end.

## 6. Limits, to be stated in the paper

- Flortaucipir SUVR saturates in established tau; growth rates in a prevalent cohort understate
  growth in prodromal entrants.
- Only 45 amyloid-positive participants have tau slope, CDR-SB slope, p-tau and WMH% together; the
  four-covariate model is exploratory, not confirmatory.
- Tau PET and CDR-SB windows overlap only partly in time; slopes are estimated independently.
- Amyloid load does not predict tau accumulation rate here (R2 = 0.002), which contradicts a simple
  "amyloid drives tau" reading at the level of *rate*, while remaining consistent at the level of
  *level*. The paper must say which of the two it is claiming.
