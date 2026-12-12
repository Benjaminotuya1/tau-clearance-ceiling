# Submission checklist — Neurobiology of Aging (Elsevier)

Manuscript: *State versus flux in longitudinal tau PET: baseline burden, soluble-pool
reachability, and clinical-trial bounds in Alzheimer's disease*
Author: Benjamin Goodluck Otuya (sole author), Ahmadu Bello University, Zaria
Date prepared: 13 December 2026
Route: subscription (Elsevier hybrid; no article processing charge on acceptance)
Article type: Original Research
Peer review: single-blind, editorial board evaluates all submissions

## 1. Files in this package

All text files are editable Word documents, as the Elsevier submission system expects.
Figures are separate image files at 300 dpi and are also embedded in the manuscript
so that a reviewer reading the single PDF sees them in place.

| File | Format | Purpose | Status |
| --- | --- | --- | --- |
| `01_Cover_Letter_NOA.docx` | Word | letter to the Editor-in-Chief, ready to paste or upload | complete |
| `02_Title_Page_NOA.docx` | Word | title, author, affiliation, metrics, declarations | complete |
| `03_Manuscript_NOA.docx` | Word | main document, abstract 168 words, no line numbers | complete |
| `04_Figures/Fig1-3.png` | PNG 300 dpi | figures, uploaded separately and embedded in the manuscript | complete |
| `05_Reference_Audit.docx` | Word | the 46 entries with DOI, volume, pages, match score and role | complete |
| `05_Reference_Audit.csv` | CSV | the same table as data, for filtering or scripting | complete |
| `06_Suggested_Reviewers.docx` | Word | six names with rationale and conflict statement | complete |
| `07_Supplementary_Material_NOA.docx` | Word | Tables S1-S5, Notes S1-S3 | complete |
| `08_Highlights.docx` | Word | five highlight bullets, separate editable file | complete |

Upload order suggested by Elsevier's workflow: manuscript (which carries the title
block), figures as separate "Figure" items, highlights, supplementary file, cover
letter, then the audit table and reviewer suggestions as "Supplementary/Other".

## 2. Conformance to the journal's author guidelines

- [x] Abstract 168 words, unstructured, within the 170-word limit; no references in the abstract.
- [x] Six keywords, semicolon-separated, specific rather than general.
- [x] Author-date citations in the text: (Nichols et al. 2022), (Braak and Braak 1991).
- [x] Reference list alphabetical, Elsevier NOA format: "Sato C, Barthélemy NR, Mawuenyega KG, et al. Tau Kinetics in Neurons and the Human Central Nervous System. Neuron 2018;97(6):1284-1298.e7. https://doi.org/10.1016/j.neuron.2018.02.015" — journal abbreviation, year before volume, en-dash page ranges, DOI as a full link.
- [x] All 46 references cited at least once; no entry cited that is absent from the list; no uncited entries.
- [x] Declarations block present: declaration of interest (none), funding, ethics approval and consent, data availability, author contributions (CRediT roles), and a Verification statement.
- [x] Separate "Declaration of Generative AI and AI-assisted technologies in scientific writing" section, placed before the References.
- [x] Highlights: five bullets, each under 85 characters, supplied as a separate editable file.
- [x] Numbered sections 1–5; subsections numbered 2.1, 3.1, and so on.
- [x] Three main-text tables and five supplementary tables, all called out in the text.
- [x] Three figures, each called out; captions self-contained and placed after the reference list.
- [x] Main text 5,734 words from Introduction to Conclusions; IMRaD order.
- [x] No claim of a treatment effect; the months-bought quantity is labelled an association-based upper bound wherever it appears, and the falsification conditions are stated in Section 4.2.

## 3. Changes made for this submission

1. Title and abstract reframed to lead with the longitudinal ADNI state-versus-flux finding; the turnover reachability bound is presented second.
2. Reference list restyled to the Elsevier NOA alphabetical format (Authors. Title. J Abbr year;volume:pages. DOI), generated from `results/references.json` so the 46 entries cannot drift from the verified records.
3. Declarations restructured to the Elsevier order, with the generative-AI disclosure split out into its own section before References and an explicit Verification statement.
4. Table 2 adjusted R² recomputed from the reported R², n = 166 and the predictor count per model.
5. Methods 2.3 states the number of scans per participant and the follow-up span.
6. Figure 2B in-figure band label corrected from an unresolved "Paper 4" reference to "amyloid ceiling (4.1–7.7 mo)".
7. Supplementary Table S4 denominator corrected to n = 166; Table S2 second-column header aligned with main Table 3; ADNI source table names unified between main text and Note S1.
8. Table 2 adjusted R² recomputed; the amyloid-positive threshold in Section 2.3 stated explicitly as Centiloid ≥ 25 to match the data and Note S1; amyloid-negative net growth corrected to 0.17%.
9. A direct human CNS tau turnover measurement (Sato et al. 2018, CSF tau half-life 23 ± 6.4 days) added to ground the turnover assumption; Section 4.5 distinguishes this measured CSF value from the unmeasured soluble/aggregated split in the older, heavily burdened brain.
10. Level-endpoint sample size reported under two spread assumptions (cross-sectional baseline SD 0.338; empirical first-last change SD 0.213) and two burden framings (total SUVR; pathological excess above the amyloid-negative baseline, mean 1.185; excess 0.244 SUVR). Baseline-SD excess requirement 484–756/arm; change-SD excess 193–301/arm; the change SD spans a median 3.1-year follow-up and a per-visit RDA would refine it (Section 2.4, Section 3.6, Table S3).
11. Section 3.5 wording tightened so the months are read as a cross-sectional, stage-confounded association, not as a prediction that lowering SUVR restores early-stage cognitive velocity.
12. Cover-letter claim count corrected to two main claims; the three falsification observations are listed separately.

## 4. Reference verification

`05_Reference_Audit.docx` records, for each of the 46 entries, the resolved DOI,
journal, year, volume, pages, the title match score against the live record, and the
role the citation plays in the argument. Titles were matched against Crossref by
token overlap (threshold 0.50); twelve entries were pinned to an explicit DOI because a
title search returned a conference abstract or a corrigendum. Volume, issue and page
fields missing from the resolver were back-filled from PubMed by DOI. The Sato 2018
entry was resolved directly against Crossref DOI 10.1016/j.neuron.2018.02.015.

## 5. Statements the editor will look for

- Single author, no co-authors, no funding, declaration of interest: none; subscription route requested so that no APC is incurred.
- Data: ADNI, adni.loni.usc.edu, accessed under its Data Use Agreement; no participant-level record redistributed.
- Code: https://github.com/Benjaminotuya1/tau-clearance-ceiling (public, CITATION.cff included).
- Not published and no preprint posted; Verification statement confirms no concurrent submission.
- AI use disclosed in the standalone generative-AI statement.

## 6. What the author must still do in the submission system

1. Sign in to the Elsevier Editorial Manager portal (editorialmanager.com/nba) and link the ORCID iD 0009-0005-9583-6728.
2. Select the journal *Neurobiology of Aging*, article type "Original Research".
3. Upload `03_Manuscript_NOA.docx`, the three figure files, `08_Highlights.docx`, and `07_Supplementary_Material_NOA.docx`; the portal will build the review PDF.
4. Upload `01_Cover_Letter_NOA.docx`, or paste the cover letter text into the letter field.
5. Enter the six suggested reviewers, marking that none is a collaborator or from the author's institution, and disclosing the two who are cited authors.
6. Choose the subscription publishing route when prompted for the open-access decision, so that no APC attaches.
7. Check the generated PDF: abstract and keywords on page 1, tables intact, figures legible, reference list unbroken.
8. Approve and keep the confirmation.

## 7. Known limits, stated rather than hidden

- The paper uses elementary mathematics (a two-pool inequality, a bootstrap, a closed-form power grid). The contribution is the calibration against cohort data and the falsifiable bound, not new analysis; the text says so in Section 4.2.
- Figure 2B depends on a cross-sectional CDR-SB-per-SUVR coefficient; the bootstrap ribbon and the slow/fast drift columns exist to show its size.
- The split-window test (Section 3.4, Table S5) returns a null for amyloid-positive participants and a reversed association for amyloid-negative ones; both are reported, the second attributed to tracer-floor measurement error.
- Human CNS tau turnover has been measured in CSF (~23 days, Sato et al. 2018), but the soluble versus aggregated pool split in an older, heavily burdened brain is not measured; the 8.3-year crossover is the margin on that assumption.
- An LME random-slope model and an independent validation cohort would need per-visit ADNI data not available in this analysis; the ≥3-scan split-window check in Table S5 is the offline robustness test, and this gap is stated in the limitations. The level-endpoint change SD is a first-to-last estimate over a median 3.1-year follow-up, not a per-visit mixed-model residual.
- Single ADNI cohort, n = 166 amyloid-positive; no independent validation cohort is available in this analysis.
