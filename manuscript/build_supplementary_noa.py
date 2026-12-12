"""Build the supplementary material (.docx) for the Neurobiology of Aging submission.

Applied against the BMB version:
- Table S4 caption denominator corrected to n = 166 (analytic A beta-positive cohort, df 1,163).
- Table S2 second-column header aligned with main Table 3 ("Delta SUVR").
- ADNI source table names unified with main text Section 2.3; split-window source named separately.
"""
import json, os

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RES = os.path.join(ROOT, "results")

J = json.load(open(os.path.join(RES, "v4_robustness.json"), encoding="utf-8"))
REF = json.load(open(os.path.join(RES, "references.json"), encoding="utf-8"))["verified"]


def base_doc():
    d = Document()
    s = d.sections[0]
    s.page_height, s.page_width = Cm(29.7), Cm(21.0)
    for a in ("top_margin", "bottom_margin", "left_margin", "right_margin"):
        setattr(s, a, Cm(2.2))
    st = d.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(11)
    st.paragraph_format.line_spacing = 1.25
    st.paragraph_format.space_after = Pt(6)
    return d


def para(doc, text, size=11, bold=False, italic=False, align="left", before=0, after=6):
    p = doc.add_paragraph()
    r = p.add_run(text)
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    p.alignment = {"left": WD_ALIGN_PARAGRAPH.LEFT,
                   "justify": WD_ALIGN_PARAGRAPH.JUSTIFY}[align]
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    return p


def table(doc, caption, header, rows, widths=None, note=None):
    para(doc, caption, 10.5, bold=True, before=8, after=3)
    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.autofit = True
    hdr = t.rows[0].cells
    for i, h in enumerate(header):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(9.5)
        p.paragraph_format.space_after = Pt(0)
    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            r = p.add_run(str(v))
            r.font.size = Pt(9.5)
            p.paragraph_format.space_after = Pt(0)
    if widths:
        for r_ in t.rows:
            for i, w in enumerate(widths):
                r_.cells[i].width = Cm(w)
    if note:
        para(doc, note, 9.5, italic=True, before=2, after=10)


def main():
    d = base_doc()
    p = para(d, "Supplementary Material", 14, bold=True, after=2)
    para(d, "Potency is not the binding constraint: a kinetic calibration of what "
            "tau-clearing modalities can and cannot achieve", 11.5, italic=True, after=2)
    para(d, "Benjamin Goodluck Otuya, Department of Human Physiology, Ahmadu Bello "
            "University, Zaria, Kaduna State, Nigeria", 10.5, after=2)
    para(d, "Neurobiology of Aging \u2014 revised manuscript, 12 December 2026", 10.5, after=14)

    # ---------------------------------------------------------------- Note S1
    para(d, "Note S1. Data provenance and variable construction", 11.5, bold=True, before=6)
    for t in [
        "All participant data are from the Alzheimer's Disease Neuroimaging Initiative "
        "(ADNI), obtained under the ADNI Data Use Agreement and accessed through "
        "ADNIMERGE2. The participant-level join used four tables: ADNIMERGE (diagnosis, "
        "age, sex, APOE, CDR-SB at each visit), UCBERKELEY_TAU_6MM (meta-temporal ROI "
        "tau PET), UCBERKELEY_AMY_6MM (Centiloid-scale amyloid PET), and UCSFFSX / "
        "UPENN plasma (for the covariates used in sensitivity models). The split-window "
        "robustness check (Table S5) was computed separately from UCBERKELEY_TAUPVC_6MM "
        "in participants with at least three tau PET scans.",
        "For each participant with at least two tau PET scans, the tau slope was "
        "estimated by ordinary least squares of global cortical SUVR on scan date, "
        "with at least 180 days between the first and last scan. The CDR-SB slope was "
        "estimated the same way over the concurrent interval. Only participants with "
        "at least two CDR-SB assessments spanning at least 180 days enter the "
        "cognition models (n = 442 of 545).",
        "Tau level is the model-predicted SUVR at the first scan (tau0 in the released "
        "derived table); tau rate is the fitted slope in SUVR per year. Amyloid status "
        "is the ADNI centiloid threshold (>= 25 CL positive; 166 positive, 276 "
        "negative). No imputation was used. All derived quantities, including the "
        "per-participant table underlying every model, are released in the code "
        "repository (analysis/tau_kinetics_v4.py, which regenerates the per-participant "
        "table from ADNIMERGE2 for any holder of an ADNI Data Use Agreement). No "
        "participant-level record is redistributed here, in keeping with that agreement.",
        "Because the analysis is a secondary analysis of de-identified public data, no "
        "ethics approval or consent procedure was required; the original ADNI consent "
        "covers secondary analysis of this kind.",
    ]:
        para(d, t, 10.5, align="justify")

    # ---------------------------------------------------------------- Table S1
    grid = J["crossover"]["grid"]
    rows = []
    for g in grid:
        hl = g["half_life_d"]
        label = ("%g d" % hl) if hl < 360 else ("%.0f yr" % (hl / 365.25))
        rows.append([label, "%.3g" % g["k0_per_yr"], "%.4f" % g["m_stop"],
                     "%.4f" % g["m_reduce25pct_2yr"]])
    table(d, "Table S1. Required potency multiplier across the turnover grid.",
          ["Physiological half-life", "k0 (yr\u207b\u00b9)", "m required to halt growth",
           "m required for 25% reduction in 2 yr"], rows,
          widths=[3.6, 3.0, 5.0, 5.6],
          note="m is the factor by which a modality must exceed physiological clearance. "
               "A value of 1.00 means physiological clearance alone would suffice; every "
               "value above 1 marks a ceiling that binding affinity cannot cross. The two "
               "crossover half-lives implied by m = 3 are 57.1 yr (halt growth) and "
               "8.25 yr (25% reduction over 2 yr).")

    # ---------------------------------------------------------------- Table S2
    rows = []
    for r in J["ceiling"]["rows"]:
        ci = r["months_ci"]
        rows.append(["%.2f" % r["f"], "%.3f" % r["delta_suvr"], "%.2f" % r["months"],
                     "%.2f\u2013%.2f" % (ci[0], ci[1]),
                     "%.2f" % r["months_slow_drift"], "%.2f" % r["months_fast_drift"]])
    table(d, "Table S2. Calibrated CDR-SB benefit over 18 months as a function of the "
             "degradable fraction f.",
          ["f (degradable fraction)", "\u0394 SUVR", "Months bought",
           "95% CI", "Slow drift", "Fast drift"], rows,
          widths=[3.8, 2.8, 2.8, 3.2, 2.6, 2.6],
          note="Months bought = \u0394SUVR / (CDR-SB points per SUVR) / (CDR-SB points per "
               "month). The bracket is a bootstrap percentile interval (B = 4000). "
               "Slow and fast drift are \u00b125% perturbations of the CDR-SB-per-SUVR "
               "coefficient. Values are association-based upper bounds, not trial "
               "outcomes.")

    # ---------------------------------------------------------------- Table S3
    rows = []
    for b in J["power"]["by_effect"]:
        rows.append(["rate: %.4f" % b["delta"], b["n"], b["n_dropout"]])
    for b in J["power"]["by_n"]:
        rows.append(["rate: fixed n = %d" % b["n"], "MDE %.4f" % b["mde_rate"], ""])
    # level endpoint: total-burden vs pathological excess above the N baseline,
    # sized under the baseline cross-sectional SD and the empirical first-last change SD.
    import math as _math
    b0 = J["cohort"]["tau0_mean"]
    exc = b0 - J["cohort"]["tau0_neg_mean"]
    sd_change = J["power"]["sd_change"]
    base = {r["pct"]: r for r in J["power"]["level_by_baseline"]}
    chg = {r["pct"]: r for r in J["power"]["level_by_change"]}
    def _drop(n):
        return _math.ceil(n / 0.8)
    level_rows = [
        ("level: 20% total SUVR (baseline SD)", base[0.20]["n_total"]),
        ("level: 25% total SUVR (baseline SD)", base[0.25]["n_total"]),
        ("level: 20% total SUVR (change SD)", chg[0.20]["n_total"]),
        ("level: 25% total SUVR (change SD)", chg[0.25]["n_total"]),
        ("level: 20% excess tau (baseline SD)", base[0.20]["n_excess"]),
        ("level: 25% excess tau (baseline SD)", base[0.25]["n_excess"]),
        ("level: 20% excess tau (change SD)", chg[0.20]["n_excess"]),
        ("level: 25% excess tau (change SD)", chg[0.25]["n_excess"]),
    ]
    for lab, n in level_rows:
        rows.append([lab, n, _drop(n)])
    table(d, "Table S3. Sample size for a two-arm rate-based endpoint, minimum "
             "detectable effect at fixed n, and the level-endpoint sensitivity.",
          ["Endpoint and effect", "n per arm (80% power)", "n per arm (+20% dropout)"],
          rows, widths=[7.2, 4.0, 4.0],
          note="SD of the tau slope is %.4f SUVR/yr at 80%% power. The first five rows are the effect "
               "sizes 0.02-0.08; the fixed-n rows invert the same calculation. Level-endpoint rows use "
               "either the between-person baseline SD of %.3f SUVR or the empirical first-last within-person "
               "change SD of %.3f SUVR. In the total-burden framing the reduction "
               "is applied to baseline SUVR (mean %.3f); in the pathological-excess framing it is applied "
               "to the SUVR above the amyloid-negative baseline (mean %.3f; excess %.3f SUVR). The change "
               "SD spans a median 3.1-year follow-up; a per-visit RDA or an 18-month change endpoint would "
               "refine it."
               % (J["power"]["sd_rate"], J["power"]["sd_level"], sd_change, b0,
                  J["cohort"]["tau0_neg_mean"], exc))

    # ---------------------------------------------------------------- Table S4
    M = J["models"]
    inf = J["inference"]
    wp = J["within_person"]
    rows = [
        ["CDR-SB slope ~ CL only", "%.3f" % M["cdrsb_on_CL"]["R2"], "baseline",
         "\u2014", "\u2014"],
        ["+ tau level", "%.3f" % M["cdrsb_on_CL_level"]["R2"],
         "%.3f" % inf["deltaR2_level"], "%.1f" % inf["F_level"],
         "%.3f" % inf["std_beta_level"]],
        ["+ tau rate", "%.3f" % M["cdrsb_on_CL_rate"]["R2"],
         "%.3f" % inf["deltaR2_rate"], "%.1f" % inf["F_rate"],
         "%.3f" % inf["std_beta_rate"]],
        ["tau level only", "%.3f" % M["cdrsb_on_level_only"]["R2"], "baseline",
         "\u2014", "\u2014"],
    ]
    table(d, "Table S4. Nested model comparison for the level-versus-rate contrast "
             "(n = 166, amyloid-positive).",
          ["Model", "R\u00b2", "\u0394R\u00b2 vs CL only", "Partial F", "Standardized \u03b2"],
          rows, widths=[5.6, 2.4, 3.6, 2.6, 3.4],
          note="Partial F has df = 1, %d in every case. Within person, \u0394tau correlates "
               "with \u0394CDR-SB at r = %.3f (95%% CI %.3f to %.3f), whereas the tau rate "
               "correlates at r = %.3f (CI %.3f to %.3f); in the adjusted model the rate "
               "coefficient is t = %.2f and the level coefficient t = %.2f."
               % (inf["df"], wp["r"], wp["r_ci"][0], wp["r_ci"][1], wp["r_rate"],
                  wp["r_rate_ci"][0], wp["r_rate_ci"][1],
                  wp["adjusted"]["t_rate"], wp["adjusted"]["t_level"]))

    # ---------------------------------------------------------------- Table S5
    O = json.load(open(os.path.join(RES, "v5_out_of_sample.json"), encoding="utf-8"))

    def prow(label, d):
        r = "%.3f" % d["r"]
        if r.startswith("-"):
            r = "\u2212" + r[1:]
        pv = "< 0.001" if d["p"] < 0.001 else "%.3f" % d["p"]
        return [label, r, pv, "%.3f" % d["r2"], d["n"]]

    rows = []
    for lab, key in [("All participants", "all"),
                     ("Amyloid-positive", "amyloid_pos"),
                     ("Amyloid-negative", "amyloid_neg")]:
        if key not in O:
            continue
        rows.append(prow(lab + ": tau level at scan 1", O[key]["level_to_late"]))
        rows.append(prow(lab + ": slope from scans 1-2", O[key]["early_to_late"]))
    j = O["joint_pos"]
    rows.append(["Amyloid-positive, joint model", "\u2014", "\u2014", "%.3f" % j["r2"], j["n"]])
    rows.append(["  level (standardised)", "\u03b2 %.3f, t %.2f" % (j["beta_level"], j["t_level"]),
                 "\u2014", "\u2014", ""])
    rows.append(["  early slope (standardised)", "\u03b2 %.3f, t %.2f" % (j["beta_early"], j["t_early"]),
                 "\u2014", "\u2014", ""])
    table(d, "Table S5. Split-window test: does the level at scan 1 predict the slope measured over later scans?",
          ["Group and predictor", "r (or standardised \u03b2)", "p", "R\u00b2", "n"], rows,
          widths=[6.2, 4.2, 2.6, 2.4, 1.6],
          note="Level is the meta-temporal SUVR at the first scan; the outcome is the slope fitted to scans 2..n "
               "(at least two later scans spanning at least 0.5 yr, and at least 0.4 yr between the first two "
               "scans). Amyloid-positive participants: level does not predict later accumulation and the early "
               "slope does so only marginally. Amyloid-negative participants show the opposite pattern, which "
               "we attribute to shared measurement error at the tracer floor rather than to a biological "
               "signal.")

    # ---------------------------------------------------------------- Note S2
    para(d, "Note S2. Falsification thresholds and the limits of what is claimed",
         11.5, bold=True, before=10)
    for t in [
        "The model is exposed to three refutations, stated before any data are shown. "
        "(i) If a tau-clearing modality produces a PET reduction larger than the "
        "degradable fraction f, the algebra is wrong; because f is bounded above by "
        "roughly 50% in the aggregate (the fibrillar pool is not fully accessible), a "
        "reduction beyond about 50% would refute the ceiling. (ii) If, after "
        "denoising, the tau rate acquires an association with cognitive change "
        "comparable to the level association (\u0394R\u00b2 > 0.10, partial F > 20), the "
        "core claim of the paper fails. (iii) If direct measurement establishes a "
        "human brain tau turnover half-life longer than 8.3 years, the crossover logic "
        "is void and biological clearance alone would suffice. The margin on the third is wide: 8.3 years "
        "is about 150 times the upper end of the measured range for soluble protein (20 days), and 57 "
        "years about 1,000 times it, so turnover would have to be wrong by two to three orders of "
        "magnitude before the conclusion inverted.",
        "What is not claimed: the paper does not predict trial outcomes, does not "
        "assert that any specific modality will fail, and does not estimate a "
        "treatment effect. The months-bought quantity is an association-based upper "
        "bound derived from a cross-sectional CDR-SB-per-SUVR coefficient; it is "
        "reported with a bootstrap interval and with slow and fast drift variants "
        "precisely to keep that status visible. The two-arm sample sizes assume the "
        "observed slope SD and no correlated noise between arms; both are conservative "
        "in the sense that they make the rate endpoint look better than it is.",
    ]:
        para(d, t, 10.5, align="justify")

    # ---------------------------------------------------------------- Note S3
    para(d, "Note S3. Reference verification protocol", 11.5, bold=True, before=10)
    pinned = [r for r in REF if r.get("pinned")]
    para(d, "Every one of the %d reference entries was resolved against a live "
            "bibliographic record before inclusion. Titles were matched by Crossref "
            "bibliographic query with a token-overlap F1 score (threshold 0.50); %d "
            "entries that attracted conference abstracts or corrigenda instead of the "
            "intended article were pinned to an explicit DOI, and missing volume, issue "
            "or page fields were back-filled from PubMed by DOI. The audit table "
            "(Reference_Audit.csv, supplied with this submission) lists, for each entry, "
            "the DOI, journal, year, volume, pages, match score and the role the "
            "citation plays in the argument, so that a reviewer can verify any entry "
            "without re-searching. No entry is cited that does not appear at least once "
            "in the main text, and no cited key lacks an audit row." % (len(REF), len(pinned)),
         10.5, align="justify")

    out = os.path.join(HERE, "Supplementary_Material_NOA.docx")
    d.save(out)
    print("saved", out, "refs", len(REF), "pinned", len(pinned))


if __name__ == "__main__":
    main()
