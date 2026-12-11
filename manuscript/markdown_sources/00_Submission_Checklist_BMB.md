# Submission checklist — Bulletin of Mathematical Biology (Springer)

Manuscript: *Potency is not the binding constraint: a kinetic calibration of what
tau-clearing modalities can and cannot achieve*
Author: Benjamin Goodluck Otuya (sole author), Ahmadu Bello University, Zaria
Date prepared: 11 December 2026
Route: subscription (Springer hybrid; no article processing charge)
Article type: Original Research
Peer review: single-blind, editorial board evaluates all submissions

## 1. Files in this package

All text files are editable Word documents, as Springer's submission system expects.
Figures are separate image files at 300 dpi and are also embedded in the manuscript
so that a reviewer reading the single PDF sees them in place.

| File | Format | Purpose | Status |
| --- | --- | --- | --- |
| `01_Cover_Letter_BMB.docx` | Word | letter to the Editor-in-Chief, ready to paste or upload | complete |
| `02_Title_Page_BMB.docx` | Word | title, author, affiliation, metrics, statements | complete |
| `03_Manuscript_BMB.docx` | Word | main document, abstract 247 words, no line numbers | complete |
| `04_Figures/Fig1-3.png` | PNG 300 dpi | figures, uploaded separately and embedded in the manuscript | complete |
| `05_Reference_Audit.docx` | Word | the 45 entries with DOI, volume, pages, match score and role | complete |
| `05_Reference_Audit.csv` | CSV | the same table as data, for filtering or scripting | complete |
| `06_Suggested_Reviewers.docx` | Word | five names with rationale and conflict statement | complete |
| `07_Supplementary_Material_BMB.docx` | Word | Tables S1-S5, Notes S1-S3 | complete |

Upload order suggested by Springer's workflow: cover letter, manuscript (which
carries the title page), figures as separate "Figure" items, supplementary file,
then the audit table and reviewer suggestions as "Supplementary/Other".

## 2. Conformance to the Bulletin's author guidelines

- [x] Abstract 247 words, unstructured, within the 150-250 word range.
- [x] Six keywords, lowercase, semicolon-separated, as the journal prints them.
- [x] Author-date citations in the text: (Nichols et al. 2022), (Braak and Braak 1991), with no comma before the year.
- [x] Reference list alphabetical, Springer basic format: "Barnett AG, van der Pols JC, Dobson AJ (2005) Regression to the mean: what it is and how to deal with it. Int J Epidemiol 34:215-220. https://doi.org/10.1093/ije/dyh299" — initials without periods, no issue number, en-dash page ranges, DOI as a full link.
- [x] All 45 references cited at least once; no entry cited that is absent from the list; no uncited entries.
- [x] "Statements and Declarations" block present, in the order the guidelines list: competing interests, funding, ethics approval, consent to participate, consent for publication, data availability, code availability, author contributions, use of artificial intelligence.
- [x] No line numbers (Springer does not request them); page numbers in the footer for review convenience.
- [x] Three main-text tables and five supplementary tables, all called out in the text (Table 1 four times, Table 2 twice, Table 3 four times, Tables S1-S4 once each, Table S5 twice).
- [x] Three figures, each called out (Fig. 1 four times, Fig. 2 four times, Fig. 3 three times), captions self-contained and placed after the reference list.
- [x] Main text 5,493 words from Introduction to Conclusions; IMRaD order, sections 1-5.
- [x] No claim of a treatment effect; the months-bought quantity is labelled an association-based upper bound wherever it appears, and the falsification conditions are stated in Section 4.2.

## 3. Changes made specifically for this journal

1. Abstract cut from 272 to 247 words to meet the 150-250 word limit; the split-window result replaced the redundant cohort sentence.
2. In-text citations restyled from "Smith, 2019" to "Smith 2019", as Springer's author-date style requires.
3. Reference list regenerated from `results/references.json` in Springer basic format rather than restyled by hand, so the 45 entries cannot drift from the verified records.
4. Elsevier's "Declarations" heading replaced by "Statements and Declarations", with the sub-headings in the order Springer lists them.
5. Continuous line numbers removed; figures moved after the reference list, following Springer's layout.
6. One reference corrected during the audit: Barnett 2005 was stored with a single author and now carries all three (Barnett AG, van der Pols JC, Dobson AJ), confirmed against PubMed record 15333621.

## 4. Reference verification

`05_Reference_Audit.docx` records, for each of the 45 entries, the resolved DOI,
journal, year, volume, pages, the title match score against the live record, and
the role the citation plays in the argument. Titles were matched against Crossref
by token overlap (threshold 0.50); eleven entries were pinned to an explicit DOI
because a title search returned a conference abstract or a corrigendum. Volume,
issue and page fields missing from the resolver were back-filled from PubMed by
DOI. A second pass before this package was assembled confirmed 45 of 45 titles and
checked author counts against Crossref where the resolver returned a full author
list.

## 5. Statements the editor will look for

- Single author, no co-authors, no funding, no competing interests, subscription route requested so that no APC is incurred.
- Data: ADNI, adni.loni.usc.edu, accessed under its Data Use Agreement; no participant-level record redistributed.
- Code: https://github.com/Benjaminotuya1/tau-clearance-ceiling (public, MIT licence, CITATION.cff included).
- Not published and no preprint posted. This package is a contingency: it may be submitted only after the Journal of Theoretical Biology submission is declined or formally withdrawn, and the cover letter should say so if that has happened.
- AI use disclosed in the Statements and Declarations block.

## 6. What the author must still do in the submission system

1. Sign in to Springer Nature's submission portal (Editorial Manager for this journal) and link the ORCID iD 0009-0005-9583-6728.
2. Select the journal *Bulletin of Mathematical Biology*, article type "Original Research".
3. Upload `03_Manuscript_BMB.docx`, the three figure files, and `07_Supplementary_Material_BMB.docx`; Springer will build the review PDF.
4. Paste the cover letter text, or upload `01_Cover_Letter_BMB.docx` if the field does not accept a paste.
5. Enter the five suggested reviewers, marking that none is a collaborator or from the author's institution, and disclosing the two who are cited authors.
6. Choose the subscription publishing route when prompted for the open-access decision, so that no APC attaches.
7. Check the generated PDF: abstract and keywords on page 1, tables intact, figures legible, reference list unbroken.
8. Approve and keep the confirmation.

## 7. Known limits, stated rather than hidden

- The paper uses elementary mathematics (a two-pool inequality, a bootstrap, a closed-form power grid). A Bulletin referee may ask for more analysis; the answer is that the contribution is the calibration against cohort data and the falsifiable bound, not new analysis, and the text says so in Section 4.2.
- Figure 2B depends on a cross-sectional CDR-SB-per-SUVR coefficient; the bootstrap ribbon and the slow/fast drift columns exist to show its size.
- The split-window test (Section 3.4, Table S5) returns a null for amyloid-positive participants and a reversed association for amyloid-negative ones; both are reported, the second attributed to tracer-floor measurement error.
- Turnover half-lives of 2-20 days are imported from soluble cytosolic protein, not measured in human brain tau; the 8.3-year crossover is stated as the margin on that assumption.
