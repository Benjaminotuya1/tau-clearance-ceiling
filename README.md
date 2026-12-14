# tau-clearance-ceiling

Reproducible arithmetic and analysis behind the manuscript *Potency is not the
binding constraint: a kinetic calibration of what tau-clearing modalities can and
cannot achieve* (Otuya, 2026; submitted to the *Bulletin of Mathematical Biology*,
Springer. An earlier version of the same work was prepared for the *Journal of
Theoretical Biology*; the analysis underneath both is identical.)

The repository contains no participant-level data. ADNI data are available to
qualified investigators from the LONI Image and Data Archive under its data-use
agreement and are **not** redistributed here. Two inputs are therefore supplied on
request rather than committed: `results/tau_cdrsb_join.csv`, the participant-level
join of tau-PET slopes with the amyloid-clearance table of the companion paper, and
the ADNIMERGE2 source tables themselves. With those two inputs in place,
`analysis/tau_kinetics_v4.py` regenerates every ADNI-derived number in the text,
and `analysis/tau_pet_models.py` rebuilds the join from UCBERKELEY_TAU_6MM.

Scripts take their input locations from the environment, so nothing in the
repository points at a particular machine:

```
ADNI_TAU_RDA      path to UCBERKELEY_TAU_6MM.rda or UCBERKELEY_TAUPVC_6MM.rda
PAPER4_TANK_CSV   path to the Paper 4 amyloid-clearance table (patient_tank.csv)
```

## The argument in one paragraph

A tau-clearing modality removes protein from a pool that physiological clearance
is already emptying and that aggregation is refilling. The observable
consequence - the change in tau PET - is therefore bounded by the fraction of the
pool the modality can actually reach, not by its binding affinity. Measured
against a cohort with serial tau PET, the measured rate of accumulation agrees
with the algebra, and the quantity that carries cognitive signal turns out to be
the tau *level*, not its *rate*; and the level at one scan does not predict the
slope over later scans in the same person, so the two quantities are separable
within an individual and not merely two views of one latent variable.

## The numbers

```
physiological k0             median 0.0243 per year (2.43% of the pool per year)
measured accumulation        0.0414 SUVR/yr (0.0316 median); amyloid-negative 0.0018/yr
crossover, m = 3x            half-life > 57.1 yr to merely halt growth
                             half-life > 8.25 yr for 25% reduction in 2 yr
required multiplier          m stays 1.0007-25.3 across half-lives of 1 d to 100 yr
level vs rate (n = 165, adjusted)  dR2 0.128 (F 39.5) vs 0.010 (F 2.53)
                             unadjusted comparison: 0.222 (F 56.8) vs 0.012 (F 2.31)
within person                dtau vs dCDR-SB r = 0.209 (0.058-0.350); rate r = 0.128 (-0.025-0.275)
                             adjusted within-person rate beta 1.88 (t 2.45, p = 0.015)
months of delay (f = 0.2)    3.9 months over 18 mo (95% CI 2.6-5.6)
power, rate endpoint         286/127/67/32/18 per arm at 0.02/0.03/0.0414/0.06/0.08
power, level endpoint        15-22 per arm for a 20-25% reduction
split-window (n = 228)       amyloid+: scan-1 level -> later slope r = 0.05 (p = 0.61)
                             amyloid+: early slope -> later slope r = 0.13 (p = 0.21)
```

## Revision of December 2026 (NBA-26-973)

Neurobiology of Aging returned the manuscript un-reviewed, objecting that the
hypotheses were not stated, the cohort was under-described, cognitive status was
missing from the models, and the prose did not meet the journal's standard. The
revision addresses each point and changes the numbers:

```
analysis/rev1_models.py            refits every model with age, sex, education, APOE,
                                   diagnosis and Centiloid; bootstrap of the level
                                   coefficient; recomputes the months table
analysis/make_figures_rev1.py      redraws Figures 1-3 from those coefficients
results/rev1_models.json           every quantity reported in the revision
figures/Fig*_rev1.png              the redrawn panels
```

The adjusted level coefficient is 1.26 points per year per SUVR (t = 6.29,
bootstrap 95% CI 0.845-1.814), delta R2 = 0.128 against 0.222 unadjusted; the
rate coefficient stays null (1.15, t = 1.59). Within person the rate is not
exactly zero (beta 1.88, t = 2.45), so the dissociation is between participants
rather than universal. The analysed sample is 165, not 166: one participant has
no APOE record. Run `python analysis/rev1_models.py` then
`FIG_REV1=figures python analysis/make_figures_rev1.py` to reproduce.

## Files

```
analysis/tau_kinetics_v4.py        inequality, crossover grid, ceiling calibration, bootstrap, power
analysis/make_figures.py           Figures 1-3
analysis/build_references.py       Crossref/PubMed resolution of all 45 references
analysis/build_package_docs.py     Word checklist, suggested reviewers, reference audit table
analysis/build_package_bmb.py      assembles manuscript/Submission_Package_BMB
analysis/v5_split_window.py        split-window test (level at scan 1 vs slope over later scans)
manuscript/build_manuscript.py     JTB body, three tables, embedded figures, reference list
manuscript/build_manuscript_bmb.py Springer body: 247-word abstract, author-date citations
                                   without commas, basic-style reference list, figures after references
manuscript/build_frontmatter.py    JTB title page and cover letter
manuscript/build_frontmatter_bmb.py Bulletin title page and cover letter
manuscript/build_supplementary.py  Tables S1-S5, Notes S1-S3
results/v4_robustness.json      every number quoted in the text
results/v4_tables.csv           Tables 1-3 in machine-readable form
results/v5_out_of_sample.json   split-window regressions (aggregate; participant-level table not distributed)
results/references.json         the 45 verified references, field by field
figures/                        Figures 1-3 (300 dpi PNG)
manuscript/                     Manuscript_BMB.docx (submitted), Manuscript_JTB.docx (earlier
                                version), title pages, cover letters, supplementary file,
                                Reference_Audit.csv (DOI, volume, pages, match score per entry),
                                Submission_Package/ (Word-only JTB package: 00-07, figures),
                                Submission_Package_BMB/ (Word-only Springer package: 00-07,
                                figures, Abstract_BMB.docx, Review_PDF_Manuscript_BMB.pdf),
                                PDF_exports/ (proofs of the same Word files, not part of the package)
```

## Reproduce

```
pip install -r requirements.txt
python analysis/tau_kinetics_v4.py           # writes results/v4_robustness.json, v4_tables.csv
python analysis/make_figures.py              # writes figures/Fig1-3
python analysis/build_references.py          # needs network; writes results/references.json
python manuscript/build_manuscript_bmb.py    # writes manuscript/Manuscript_BMB.docx
python manuscript/build_supplementary.py     # writes manuscript/Supplementary_Material_JTB.docx
python analysis/v5_split_window.py           # needs ADNI access; writes results/v5_out_of_sample.json
python manuscript/build_frontmatter_bmb.py   # writes Bulletin title page and cover letter
python analysis/build_package_bmb.py         # assembles manuscript/Submission_Package_BMB
python manuscript/build_manuscript.py        # optional: the earlier JTB version
python manuscript/build_frontmatter.py       # optional: the earlier JTB title page and cover letter
```

The Word files are built with python-docx and contain no macros, no tracked
changes and no external links other than the DOIs in the reference list, so they
open cleanly in Word, LibreOffice and the Editorial Manager PDF builder.

Only two steps are stochastic: the bootstrap (B = 4000, seed 20261211) and the
power grid (closed form, no sampling). Both are seeded and deterministic on
rerun.

## What is not claimed here

The paper does not predict trial outcomes, does not assert that any specific
modality will fail, and does not estimate a treatment effect. The months-of-delay
quantity is an association-based upper bound derived from a cross-sectional
CDR-SB-per-SUVR coefficient, reported with a bootstrap interval and with slow and
fast drift variants.

The work that precedes this and is cited rather than claimed includes:

- Weickenmeier J, Jucker M, Goriely A, Kuhl E. A physics-based model explains the
  prion-like features of neurodegeneration. J. Mech. Phys. Solids. 2019;124:264-281.
- Schafer A, Peirlinck M, Linka K, Kuhl E. Bayesian physics-based modeling of tau
  propagation. Front. Physiol. 2021;12:702975.
- Jack CR, et al. Longitudinal tau PET in ageing and Alzheimer's disease. Brain.
  2018;141(5):1517-1528.
- Hanseeuw BJ, et al. Association of amyloid and tau with cognition in preclinical
  Alzheimer disease. JAMA Neurol. 2019;76(8):915-924.
- Lu M, et al. Posttreatment amyloid levels and clinical outcomes following
  donanemab. JAMA Neurol. 2025;82(12):1251-1256.

What this repository adds: the clearance-side inequality stated as a falsifiable
bound, its calibration against measured accumulation, the level-versus-rate
dissociation, a split-window test showing that a participant's tau level does not
predict that same participant's later accumulation, and the conversion of both
into sample sizes.

## License

MIT. Cite the manuscript if you use the computations.
