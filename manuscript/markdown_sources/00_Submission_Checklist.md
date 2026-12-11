# Submission checklist — Journal of Theoretical Biology

Manuscript: *Potency is not the binding constraint: a kinetic calibration of what
tau-clearing modalities can and cannot achieve*
Author: Benjamin Goodluck Otuya (sole author), Ahmadu Bello University, Zaria
Submission date: 11 December 2026
Route: subscription (no article processing charge)

## 1. Files in this package

Every submission file is an editable Word document, as Editorial Manager requires
for a Word-based submission. Figures stay as image files because they are
uploaded separately and must remain at 300 dpi.

| File | Format | Purpose | Status |
| --- | --- | --- | --- |
| `01_Cover_Letter_JTB.docx` | Word | letter to the Editor-in-Chief, ready to upload or to paste | complete |
| `02_Title_Page_JTB.docx` | Word | title, author, affiliation, corresponding details, metrics, declarations | complete |
| `03_Manuscript_JTB.docx` | Word | main document, 18 pp, continuous line numbers | complete |
| `04_Figures/Fig1-3.png` | PNG 300 dpi | figures, embedded in the manuscript and uploaded separately | complete |
| `05_Reference_Audit.docx` | Word | table of the 45 entries: DOI, journal, year, volume, pages, match score, role | complete |
| `05_Reference_Audit.csv` | CSV | the same table as data, for a reviewer who wants to filter or script it | complete |
| `06_Suggested_Reviewers.docx` | Word | five names with rationale and conflict statement | complete |
| `07_Supplementary_Material_JTB.docx` | Word | Tables S1-S5, Notes S1-S3 | complete |

Order of upload in Editorial Manager: cover letter, title page, manuscript,
figures (separately, marked "Figure"), supplementary, reference audit and
suggested reviewers (as "other"). The CSV is optional; upload it only if the
editor asks for the machine-readable version.

## 2. Manuscript contents

- [x] Title, author, affiliation (Ahmadu Bello University), corresponding e-mail, ORCID on title page.
- [x] Abstract, 272 words, unstructured, no citations.
- [x] Six keywords, identical on the title page and in the manuscript.
- [x] Main text 5,489 words from Introduction to Conclusions, IMRaD order with numbered sections 1-5.
- [x] Continuous line numbers in the margin of the main document.
- [x] Page numbers in the footer.
- [x] Eight reporting units: three main-text tables and five supplementary tables, each called out in the text (Table 1 four times, Table 2 twice, Table 3 four times, Tables S1-S4 once each, Table S5 twice).
- [x] Three figures, each called out in the text (Fig. 1 four times, Fig. 2 four times, Fig. 3 three times), with captions that state what is plotted and what the reader should see.
- [x] Every table and figure caption self-contained; no caption refers to text not present.
- [x] 45 references, all cited in the text at least once, none cited that is absent from the list, no uncited entries.
- [x] Author-date citation style, alphabetical reference list, DOIs given as resolvable https links.
- [x] Declarations: funding, competing interests, ethics, consent, data availability, code availability, author contributions, use of AI, ORCID.
- [x] Supplementary material cross-referenced from Methods 2.5, with Tables S1-S5 and Notes S1-S3 mapped to the sections they support.
- [x] No claim of a treatment effect; the months-bought quantity is labelled an association-based upper bound wherever it appears.
- [x] Falsification conditions stated in the text (Section 4.2) and repeated in Note S2, with the numerical margin attached.

## 3. Reference verification

`05_Reference_Audit.docx` (and its CSV twin) records, for each of the 45 entries,
the DOI that was resolved, the journal, year, volume, pages, the title match
score against the live record, whether the record had to be pinned to an explicit
DOI, and the role the citation plays in the argument. Every entry was re-checked
a second time immediately before this package was built: 45 of 45 titles matched
at similarity 1.00. Eleven entries were pinned because a title search returned a
conference abstract or a corrigendum instead of the article; missing volume,
issue or page fields were back-filled from PubMed by DOI. Nothing in the list
depends on a citation that could not be resolved.

## 4. Statements the editor will look for

- Single author, no co-authors, no funding, no competing interests, no APC requested.
- Data: ADNI, adni.loni.usc.edu, accessed under its Data Use Agreement; no participant-level record redistributed.
- Code: https://github.com/Benjaminotuya1/tau-clearance-ceiling (public, MIT licence, CITATION.cff included).
- Not under consideration elsewhere, not published in any form, no preprint posted.
- AI assistance disclosed: language editing and code scaffolding only; all scientific claims, analyses and interpretations are the author's.

## 5. What the author must still do in the submission system

1. Create or sign in to the Elsevier Editorial Manager account and link the ORCID iD 0009-0005-9583-6728.
2. Select article type "Research article", journal *Journal of Theoretical Biology*.
3. Upload the `.docx` files in the order given in Section 1, marking the figure files as "Figure" and `07_Supplementary_Material_JTB.docx` as "Supplementary material".
4. Paste the cover letter text into the cover-letter field; the Word file is the record of that text.
5. Enter the five suggested reviewers from `06_Suggested_Reviewers.docx`, marking that none is a collaborator or from the same institution.
6. Confirm the subscription route at the APC step, so that no charge is attached.
7. Let Editorial Manager build its PDF proof and check that line numbers, tables, figures and the reference list survived the conversion. A PDF exported from the same Word file sits in `manuscript/PDF_exports/` and shows what the proof should look like, but it is not part of this package.
8. Approve the submission and keep the confirmation e-mail.

## 6. Known limits, stated rather than hidden

- The abstract is 272 words, within Elsevier's usual 300-word guidance; if the
  journal's system enforces a lower limit, Section 2 of the abstract (the cohort
  description) is the paragraph to compress first.
- Author-date style is used because that is the journal's convention; if the
  production office asks for numbered citations, the conversion is mechanical
  because the source file is generated by `analysis/build_manuscript.py`.
- Figure 2B depends on a cross-sectional CDR-SB-per-SUVR coefficient. The
  uncertainty in that coefficient, not the tau algebra, is the weakest link in the
  paper, and the bootstrap ribbon and the slow/fast drift columns exist to show
  its size.
- The split-window test (Section 3.4, Table S5) returns a null for
  amyloid-positive participants and a reversed association for amyloid-negative
  ones. Both are reported; the second is attributed to tracer-floor measurement
  error. A reviewer may prefer a larger replication cohort, which is not
  available in this dataset.
