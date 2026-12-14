"""Build the Paper 5 manuscript (.docx) in Neurobiology of Aging (Elsevier) format.

Elsevier author-date citations in text; reference list alphabetical, then
chronological, in "Authors. Title. J Abbr year;volume:pages. DOI" form;
declarations block and a separate generative-AI statement before References;
embedded tables and figures; page numbers, no line numbers.
Run: python manuscript/build_manuscript_noa.py
"""
import json, os, re, sys

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RES = os.path.join(ROOT, "results")
FIG = os.path.join(ROOT, "figures")
MS = HERE

REF = json.load(open(os.path.join(RES, "references.json"), encoding="utf-8"))["verified"]
BY_KEY = {r["key"]: r for r in REF}
TITLE_FIX = {
    "morris1993": "The Clinical Dementia Rating (CDR): current version and scoring rules",
}
J = json.load(open(os.path.join(RES, "v4_robustness.json"), encoding="utf-8"))

ABBREV = {
    "Acta Neuropathologica": "Acta Neuropathol.",
    "Nature": "Nature",
    "Cold Spring Harbor Perspectives in Medicine": "Cold Spring Harb. Perspect. Med.",
    "Nature Reviews Neurology": "Nat. Rev. Neurol.",
    "Cell": "Cell",
    "Proceedings of the National Academy of Sciences": "Proc. Natl. Acad. Sci. USA",
    "Nature Protocols": "Nat. Protoc.",
    "Neuron": "Neuron",
    "Brain": "Brain",
    "JAMA Neurology": "JAMA Neurol.",
    "Annals of Neurology": "Ann. Neurol.",
    "The Journal of Neuroscience": "J. Neurosci.",
    "New England Journal of Medicine": "N. Engl. J. Med.",
    "The Lancet Neurology": "Lancet Neurol.",
    "Science": "Science",
    "EMBO Molecular Medicine": "EMBO Mol. Med.",
    "Alzheimer's & Dementia": "Alzheimers Dement.",
    "Nature Reviews Disease Primers": "Nat. Rev. Dis. Primers",
    "JAMA": "JAMA",
    "The Journal of Prevention of Alzheimer's Disease": "J. Prev. Alzheimers Dis.",
    "Nature Reviews Drug Discovery": "Nat. Rev. Drug Discov.",
    "Science Translational Medicine": "Sci. Transl. Med.",
    "Archives of Neurology": "Arch. Neurol.",
    "Neurology": "Neurology",
    "American Journal of Epidemiology": "Am. J. Epidemiol.",
    "International Journal of Epidemiology": "Int. J. Epidemiol.",
    "American Sociological Review": "Am. Sociol. Rev.",
    "Nature Medicine": "Nat. Med.",
    "The Lancet Public Health": "Lancet Public Health",
    "Frontiers in Physiology": "Front. Physiol.",
    "Journal of the Mechanics and Physics of Solids": "J. Mech. Phys. Solids",
    "Frontiers in Neurology": "Front. Neurol.",
    "Cell Chemical Biology": "Cell Chem. Biol.",
}

def surname(name):
    toks = name.split()
    while toks and (re.fullmatch(r"[A-Z][A-Z\.\-]{0,3}", toks[-1]) or toks[-1] == "Jr"):
        toks.pop()
    return " ".join(toks)

def author_list(r):
    parts = [p.strip() for p in r["authors"].split(",")]
    etal = parts and parts[-1].endswith("et al.")
    if etal:
        parts = [p for p in parts if not p.endswith("et al.")]
    return [surname(p) for p in parts], etal

def cite_short(r):
    names, etal = author_list(r)
    if len(names) == 1:
        return names[0]
    if len(names) == 2:
        return "%s and %s" % (names[0], names[1])
    return "%s et al." % names[0]

def fmt_parenthetical(keys):
    rs = sorted([BY_KEY[k] for k in keys], key=lambda r: (cite_short(r), r["year"]))
    return "(" + "; ".join("%s %s" % (cite_short(r), r["year"]) for r in rs) + ")"

def fmt_narrative(key):
    r = BY_KEY[key]
    return "%s (%s)" % (cite_short(r), r["year"])

CIT_PAR = re.compile(r"\[\[([^\]]+)\]\]")
CIT_NAR = re.compile(r"\{\{([^\}]+)\}\}")

CITED = set()
def expand(text):
    def par(m):
        keys = [k.strip() for k in m.group(1).split(",")]
        CITED.update(keys)
        return fmt_parenthetical(keys)
    def nar(m):
        k = m.group(1).strip()
        CITED.add(k)
        return fmt_narrative(k)
    return CIT_NAR.sub(nar, CIT_PAR.sub(par, text))

def initials(g):
    return ".".join([c for c in re.findall(r"[A-Z]+", g)]) + "." if g else ""

def _given_initials(g):
    letters = re.findall(r"[A-Z]", g or "")
    return ".".join(letters) + "." if letters else ""

def ref_entry(r):
    """Elsevier NOA: Authors. Title. J Abbr year;volume:pages. doi link."""
    parts = [x.strip() for x in r["authors"].replace("et al.", "").split(",") if x.strip()]
    names = []
    for p in parts:
        toks = p.split()
        if len(toks) > 5 or "(" in p or "Initiative" in p or p.startswith("The "):
            continue
        fam = surname(p)
        giv = " ".join(toks[len(fam.split()):])
        ini = "".join(re.findall(r"[A-Z]", giv))
        names.append(("%s %s" % (fam, ini)).rstrip())
    auth = ", ".join(names)
    journal = ABBREV.get(r["journal"], r["journal"]).rstrip(".")
    title = TITLE_FIX.get(r["key"], r["title"].rstrip("."))
    where = ""
    if r["volume"] and r["pages"]:
        where = "%s:%s" % (r["volume"], r["pages"].replace("-", "\u2013"))
    elif r["volume"]:
        where = r["volume"]
    elif r["pages"]:
        where = r["pages"].replace("-", "\u2013")
    head = "%s. %s. %s %s" % (auth, title, journal, r["year"])
    if where:
        head += ";" + where
    return head + ". https://doi.org/%s" % r["doi"]

# ------------------------------------------------------------------ document
doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
for attr in ("left_margin", "right_margin"):
    setattr(sec, attr, Cm(2.5))
sec.top_margin = sec.bottom_margin = Cm(2.4)

st = doc.styles["Normal"]
st.font.name = "Times New Roman"
st.font.size = Pt(11.5)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
pf = st.paragraph_format
pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
pf.space_after = Pt(4)
pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

# no line numbers required by NOA author guidelines

def add_page_numbers():
    p = sec.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    for instr in ("begin", "PAGE", "end"):
        el = OxmlElement("w:fldChar") if instr != "PAGE" else OxmlElement("w:instrText")
        if instr == "PAGE":
            el.set(qn("xml:space"), "preserve")
            el.text = " PAGE "
        else:
            el.set(qn("w:fldCharType"), instr)
        run._r.append(el)
    run.font.size = Pt(9)

add_page_numbers()

BODY_WORDS = [0]

def h1(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.font.size = Pt(12.5)
    return p

def h2(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(9)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.bold = True
    r.italic = True
    r.font.size = Pt(11.5)
    return p

def para(text, count=True, size=None, align=None, italic=False):
    body = expand(text)
    p = doc.add_paragraph()
    if align:
        p.alignment = align
    r = p.add_run(body)
    if size:
        r.font.size = Pt(size)
    r.italic = italic
    if count:
        BODY_WORDS[0] += len(re.findall(r"\S+", body))
    return p

def equation(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    r.italic = True
    return p

def caption(text, size=9.5):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(expand(text))
    r.font.size = Pt(size)
    return p

def legend(text, size=9.0):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(10)
    r = p.add_run(expand(text))
    r.font.size = Pt(size)

def make_table(heads, rows, widths, size=8.5):
    t = doc.add_table(rows=1, cols=len(heads))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for i, w in enumerate(widths):
        for cell in t.columns[i].cells:
            cell.width = Cm(w)
    hdr = t.rows[0].cells
    for i, htxt in enumerate(heads):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        p.paragraph_format.space_after = Pt(1)
        r = p.add_run(expand(htxt))
        r.bold = True
        r.font.size = Pt(size)
    # repeat header row across pages
    trPr = t.rows[0]._tr.get_or_add_trPr()
    el = OxmlElement("w:tblHeader")
    el.set(qn("w:val"), "true")
    trPr.append(el)
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.paragraph_format.space_after = Pt(1)
            r = p.add_run(expand(str(val)))
            r.font.size = Pt(size)
    return t

def figure(path, width_cm=15.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(path, width=Cm(width_cm))

# ------------------------------------------------------------------ title block
tp = doc.add_paragraph()
tp.paragraph_format.space_after = Pt(10)
r = tp.add_run("State versus flux in longitudinal tau PET: baseline burden, "
               "soluble-pool reachability, and clinical-trial bounds in Alzheimer's disease")
r.bold = True
r.font.size = Pt(15)
tp.alignment = WD_ALIGN_PARAGRAPH.LEFT

au = doc.add_paragraph()
au.paragraph_format.space_after = Pt(2)
r = au.add_run("Benjamin Goodluck Otuya")
r.font.size = Pt(11.5)
af = doc.add_paragraph()
af.paragraph_format.space_after = Pt(2)
r = af.add_run("Department of Human Physiology, Ahmadu Bello University, Zaria, "
               "Kaduna State, Nigeria")
r.font.size = Pt(10.5)
r.italic = True
em = doc.add_paragraph()
em.paragraph_format.space_after = Pt(14)
r = em.add_run("Corresponding author: otuyabenjamin2000@gmail.com  \u00b7  ORCID 0009-0005-9583-6728")
r.font.size = Pt(10)

# ------------------------------------------------------------------ abstract
h1("Abstract")
ABSTRACT_TEXT = ("In 166 amyloid-positive participants from the Alzheimer's Disease "
 "Neuroimaging Initiative with serial tau PET, baseline tau level predicted the rate of "
 "CDR-SB decline, whereas the accumulation rate did not. Net accumulation was 2.4% per "
 "year (0.041 SUVR/yr); the level association was \u03b2 = 1.47 points/yr per SUVR "
 "(\u0394R\u00b2 = 0.222, F = 56.8), while the rate added \u0394R\u00b2 = 0.012 "
 "(F = 2.3). We calibrate what turnover clearance can and cannot buy: the multiplier "
 "required to halt accumulation lies just above unity, and a three-fold degrader exceeds "
 "it by two to four orders of magnitude. What binds is reachability, not potency: "
 "turnover cannot access filaments, so a perfect degrader of soluble tau lowers the PET "
 "signal by a fraction f and no more. At f = 0.2 the benefit is 4.6 months over 18 "
 "months (95% CI 3.2\u20136.5). Under a total-burden framing, a level endpoint needs "
 "15\u201322 participants per arm; a rate endpoint needs 67\u2013286. The question is "
 "which pool a molecule reaches, not how strong it is.")
print("abstract words:", len(re.findall(r"\S+", ABSTRACT_TEXT)))
assert len(re.findall(r"\S+", ABSTRACT_TEXT)) <= 170
para(ABSTRACT_TEXT, count=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY)

kw = doc.add_paragraph()
kw.paragraph_format.space_before = Pt(6)
r = kw.add_run("Keywords: ")
r.bold = True
r.font.size = Pt(10)
r2 = kw.add_run("tau; targeted protein degradation; clearance kinetics; Alzheimer's disease; "
                "tau PET; mathematical model")
r2.font.size = Pt(10)

# ------------------------------------------------------------------ 1 Introduction
h1("1. Introduction")
para("Alzheimer's disease has two protein pathologies, an estimated 57 million prevalent cases "
     "[[nichols2022]], and, for most of the last thirty years, one drug target. Plaque amyloid was the "
     "hypothesis [[hardy2002,selkoe2016]], the biomarker that defined the "
     "disease [[jack2018,sperling2011]], and the endpoint against which every programme was judged; the "
     "first agents to remove it have now done so, with clinical effects that are real and small "
     "[[van_dyck2023,sims2023,mintun2021,budd2022,bateman2023]]. Tau has moved from a staging marker "
     "[[braak1991]] to the next target [[masters2015]]. Antisense oligonucleotides lower MAPT expression [[devos2017]], "
     "peptide-directed ubiquitin adaptors and PROTACs remove the protein [[chu2016,sakamoto2001,bekes2022]], "
     "and the aggregate itself is a candidate for destabilisation [[congdon2018]].")

para("The vocabulary of these programmes is a vocabulary of strength. A degrader is characterised by the "
     "concentration at which it removes half the substrate, by the fraction it removes at saturation, and "
     "by the rate at which the substrate disappears; reviews of the field rank molecules by these numbers "
     "[[bekes2022]], and a compound that removes 90% of soluble tau at nanomolar concentration is regarded "
     "as more promising than one that removes 30% at micromolar concentration. Behind this ranking sits a "
     "model: the pathology is a stock, the drug empties the stock, and the rate of emptying is the "
     "rate-limiting step, so a stronger molecule should buy proportionally more.")

para("That model is arithmetically wrong for a protein whose turnover is fast and whose net accumulation is "
     "slow. Consider a turnable pool T with synthesis s and fractional turnover k0, so that dT/dt = s \u2212 "
     "k0T and the observed fractional net growth is g = s/T \u2212 k0. A treatment that multiplies turnover by "
     "m reverses the sign of the derivative when")
equation("m > 1 + g/k0")
para("Nothing else is required \u2014 not a particular potency, not a particular mechanism, not a particular "
     "schedule. With g = 0.024 per year, measured below, and k0 = 51 per year, the multiplier is 1.0005. The "
     "inequality does not ask for a strong molecule; it asks for a molecule that exists. What it does ask, "
     "and what potency screens cannot answer, is how much of the burden the molecule can reach.")

para("Tau in the Alzheimer brain is largely a \u03b2-sheet aggregate with a defined protofilament fold "
     "[[fitzpatrick2017]], assembled from a protein that in its aggregated form can persist for the life of "
     "the organism [[toyama2013]]; its biochemistry in neurofibrillary degeneration has been reviewed at "
     "length [[mandelkow2012]], and its growth is described by the nucleation and growth kinetics of "
     "aggregates rather than by the first-order turnover of monomers [[cohen2013,meisl2016]]. A clearance "
     "multiplier applies to the pool that is being turned over. If that pool is a fraction f of the "
     "PET-visible burden, an infinitely potent degrader lowers the signal by f and no more. Potency and "
     "reachability are different axes, and the field has been measuring the first while the second binds.")

para("Both can now be measured in people. Tau PET resolves the stock [[scholl2016,ossenkoppele2016,"
     "pontecorvo2017]] and repeated imaging resolves its rate [[jack2018brain,harrison2019]]; tau binding "
     "predicts decline and regional dysfunction in a way that amyloid burden alone does not "
     "[[hanseeuw2019,maass2018]], and fluid markers put the same pathology on a quantitative scale "
     "[[hansson2021]]. The pieces needed for a calibration therefore exist: a measured g, a measured "
     "relation between the stock and the clinical endpoint, and a stated assumption about the turnable "
     "fraction.")

para("The question is urgent because the amyloid side has delivered. Plaque removal slows decline by a "
     "fraction of a point on the CDR-SB over eighteen months, an effect bounded by what plaque removal can "
     "reach rather than by potency. Post-hoc analyses of plaque-clearing trials report that participants "
     "whose plaques were removed subsequently accumulated tau more slowly "
     "[[shcherbinin2022,lu2025]], which is the strongest current argument that tau lies downstream and is "
     "therefore worth attacking second. Against that argument stands the observation that amyloid burden "
     "and tau accumulation are only loosely coupled in observational cohorts [[villemagne2013,"
     "bateman2012]], and that the coupling may depend on the stage at which clearance occurs.")

para("Here we ask three questions in order. What multiplier does the arithmetic require, across the full "
     "range of turnover rates that could plausibly apply to tau? What fraction of the PET signal can any "
     "degrader reach? And what does the reachable fraction buy on the clinical endpoint? The answers are "
     "that the requirement is slack by two to four orders of magnitude for any half-life shorter than a "
     "decade; that the reachable fraction, not the multiplier, caps the observable effect; and that the cap "
     "is four to eleven months over eighteen months, the same order as plaque clearance and therefore not "
     "additive to it in any simple way. Section 4.2 states what would falsify each claim.")

# ------------------------------------------------------------------ 2 Methods
h1("2. Methods")
h2("2.1. The turnover inequality")
para("Let T be the pool of tau that undergoes turnover, s its rate of synthesis and k0 its fractional "
     "turnover rate. In the untreated state")
equation("dT/dt = s \u2212 k0 T,     g \u2261 s/T \u2212 k0")
para("where g is the fractional net growth measured as the ratio of the observed accumulation rate to the "
     "observed baseline burden. A treatment that multiplies k0 by m gives dT/dt = (g \u2212 (m \u2212 1)k0)T, "
     "so accumulation stops when m > 1 + g/k0. To reduce the pool by a fraction \u03b4 within t years the "
     "net decay rate must be r = \u2212ln(1 \u2212 \u03b4)/t, and the requirement becomes")
equation("m > 1 + (g + r)/k0")
para("Fractional turnover and half-life are related by k0 = ln2/h, with h in years. We evaluate the "
     "inequality on a grid of half-lives from one day to one hundred years, spanning the measured "
     "turnover of CSF tau in the human CNS (~23 days; [[sato2018]]), the faster turnover of tau in "
     "cultured neurons, and the much slower effective turnover of aggregated material. We report the "
     "multiplier required to halt growth, the multiplier required to "
     "remove a quarter of the pool within two years, and the two crossover half-lives at which a three-fold "
     "degrader only just satisfies each requirement.")

para("One design quantity follows from the same inequality. If a molecule multiplies clearance by P inside "
     "a cell and reaches a fraction \u03c6 of cells, the tissue-level multiplier is")
equation("m = 1 + \u03c6(P \u2212 1)")
para("so the coverage required to deliver a given m is \u03c6 = (m \u2212 1)/(P \u2212 1). Table 1 reports "
     "this coverage for P = 3; at P = 10 it falls by a factor of about four. Dosing schedules are not modelled "
     "here, because the coverage required is small enough that scheduling is not the question the arithmetic "
     "poses.")

h2("2.2. Reachability and the observable ceiling")
para("The PET signal is the sum of a turnable pool and an aggregated pool, B = T + A. Turnover acts on T "
     "only. As m grows without bound T tends to zero, so the largest reduction any degrader of the soluble "
     "pool can produce is")
equation("\u0394B = T = f B\u2080")
para("and the observable reduction is capped at f, independently of potency. This is the quantity the paper "
     "is about: f is not a property of the drug but of the pathology, and it is not measured by any "
     "potency assay. Two consequences follow. First, a trial that reports a reduction \u03c1 in tau PET "
     "identifies f \u2265 \u03c1, so observed reductions can be used to bound f from below. Second, because "
     "the clinical translation is linear in the change in burden, the benefit of a perfect degrader is "
     "linear in f:")
equation("\u0394slope = \u03b2 f B\u2080,     months = 12 \u0394slope \u00b7 t / D")
para("where \u03b2 is the association between baseline tau burden and the rate of CDR-SB change, t is the "
     "trial horizon in years and D is the trial-average untreated decline in CDR-SB points per year. We use "
     "D = 1.66 points/yr, the value used for the amyloid ceiling, and report the result at D = 1.29 and "
     "2.40 to show the sensitivity. All months are upper bounds on an association, not predictions of "
     "treatment effect.")

h2("2.3. Cohort and statistical models")
para("Data are from the Alzheimer's Disease Neuroimaging Initiative [[weiner2017]]. Tau burden is the "
     "meta-temporal SUVR from the UCBERKELEY_TAU_6MM table; amyloid status is defined by the Centiloid-scale "
     "UCBERKELEY_AMY_6MM measure, with amyloid positivity defined as a Centiloid value of at least 25. Of 545 "
     "participants with at least two tau PET scans, 442 also had at least two CDR-SB assessments from which "
     "an individual slope could be estimated by ordinary least squares against time; 166 of these were "
     "amyloid-positive and are the analytic sample, with 276 amyloid-negative participants providing the "
     "reference accumulation rate. Participants contributed a median of three tau PET scans (range 2\u20136) "
     "over a median follow-up of 3.1 years (mean 3.6 years). CDR-SB is scored under the standard CDR rules "
     "[[morris1993]] and its sum-of-boxes range is used as a continuous measure [[obryant2008]].")

para("The accumulation rate for each participant is the slope of tau SUVR on time; the fractional growth g "
     "is the ratio of the median slope to the median baseline, with the mean-to-mean ratio reported as a "
     "check. Three linear models are fitted on the amyloid-positive sample with the CDR-SB slope as "
     "outcome: amyloid alone (CL), amyloid plus baseline tau level, and amyloid plus tau accumulation rate. "
     "For each we report coefficients with t statistics, R\u00b2, the increment in R\u00b2 over the amyloid-only "
     "model, and a partial F test on one degree of freedom. Standardised coefficients are reported so that "
     "level and rate can be compared on the same scale. Because a between-person regression on a "
     "between-person slope is exposed to severity confounding and to ecological inference "
     "[[robinson1950,glymour2005]], we also fit the within-person version: the change in tau between the "
     "first and last scan against the change in CDR-SB over the same interval, first unadjusted and then "
     "with baseline level, amyloid and follow-up duration as covariates. Confidence intervals for \u03b2 come "
     "from 4,000 bootstrap resamples of participants; the seed is fixed in the script.")

para("Three limitations of the measurement are stated here rather than in the discussion because they "
     "condition every number that follows. Flortaucipir binding saturates at high densities of paired "
     "helical filament tau [[pontecorvo2017]], so accumulation rates in the most advanced participants are "
     "compressed. The meta-temporal region averages over Braak stages I\u2013IV [[braak1991]] and cannot "
     "resolve a change in one region against stability in another. And individual slopes estimated from two "
     "or three scans carry measurement error that biases slope-on-slope associations towards zero and "
     "produces the negative slopes seen in 10% of amyloid-positive participants [[barnett2005]].")

h2("2.4. Trial size")
para("Sample sizes assume a two-sample comparison, two-sided \u03b1 = 0.05, 80% power, with a 20% "
     "allowance for dropout. The rate endpoint uses the between-participant SD of the tau slope "
     "(0.0853 SUVR/yr). For the level endpoint we size the reduction under two spread assumptions: the "
     "cross-sectional baseline SD (0.338 SUVR), and the empirical first-to-last within-person change SD "
     "(0.213 SUVR) computed from the 166 amyloid-positive participants' first and last tau PET. The effect "
     "is a 20% or 25% reduction in burden, under two framings. In the total-burden framing the reduction is "
     "applied to baseline SUVR; in the pathological-excess framing it is applied to the SUVR above the "
     "amyloid-negative baseline (mean 1.185; excess 0.244 SUVR in this sample), because background tracer "
     "binding is not a drug-responsive signal. The change SD spans a median 3.1-year follow-up; a per-visit "
     "RDA or an 18-month change endpoint would refine it, and the baseline-SD estimates are conservative "
     "relative to the change-SD estimates.")

h2("2.5. Reproducibility")
para("All numbers in this paper are produced by scripts in the accompanying repository: one that fits "
     "the cohort models and evaluates the inequality, one that draws the figures from the resulting JSON, "
     "and one that resolves every reference against Crossref or PubMed. The scripts carry no manual "
     "constants other than those stated in the text, and the bootstrap is seeded. Participant-level ADNI "
     "records are not redistributed; the analysis script regenerates the derived table from ADNIMERGE2 for "
     "any holder of an ADNI data-use agreement.")

para("Supplementary material reports the full turnover grid behind Table 1 (Table S1), the bootstrap "
     "intervals and drift variants behind Fig. 2 (Table S2), the sample-size grid and minimum detectable "
     "effects (Table S3), the nested model comparison (Table S4), the data provenance and variable "
     "construction (Note S1), the falsification thresholds with the limits of what is claimed (Note S2), and "
     "the split-window regressions (Table S5), and the reference-verification protocol with the audit table "

     "that lists a DOI and match score for every "
     "citation (Note S3).")

# ------------------------------------------------------------------ 3 Results
h1("3. Results")

h2("3.1. The requirement is slack by two to four orders of magnitude")
para("Table 1 gives the multiplier required to halt tau accumulation and to remove a quarter of the pool "
     "within two years, across half-lives from one day to a century. At the turnover rates that apply to "
     "soluble cytosolic protein \u2014 half-lives of two to twenty days \u2014 halting accumulation requires "
     "1.0002 to 1.0019, and removing a quarter of the pool within two years requires 1.0013 to 1.0133. A "
     "three-fold degrader exceeds the first requirement by a factor of about 1,000 to 10,000 in the excess "
     "over unity, and the second by 150 to 1,500.")

para("Read as a design specification, the inequality asks how much tissue a compound must reach, not how "
     "strongly it must bind. A compound that multiplies clearance three-fold inside the cell it enters "
     "needs to reach 0.005% to 0.096% of neurons, depending on turnover; a ten-fold compound, 0.002% to "
     "0.021%. These are not demanding specifications: the requirement is met by any molecule that reaches "
     "a few ten-thousandths of the tissue, and it is not met by the absence of a molecule.")

para("The conclusion survives a wide range of turnover assumptions, and the crossing point is worth stating "
     "explicitly because it is what a critic will ask for. At a one-year half-life, which is slow for a "
     "soluble protein, the multiplier to halt growth is 1.035 and that to remove a quarter in two years is "
     "1.24; at five years, 1.17 and 2.21; at twenty years, 1.70 and 5.85. A three-fold degrader continues to "
     "halt accumulation until the half-life exceeds 57 years, and continues to remove a quarter of the pool "
     "within two years until it exceeds 8.3 years (Fig. 2A). Only a tau pool that turns over more slowly "
     "than the amyloid plaque itself, whose residence time is measured in decades, would make potency the "
     "binding constraint.")

caption("Table 1. The turnover inequality evaluated across half-lives. Coverage is computed for a "
        "compound with three-fold per-cell potency and a required tissue multiplier equal to that needed to "
        "halt accumulation.")
rows1 = []
for gd in J["crossover"]["grid"]:
    hl = gd["half_life_d"]
    lab = ("%g d" % hl) if hl < 365 else ("%g yr" % round(hl / 365.25))
    m = gd["m_stop"]
    phi = (m - 1) / 2.0
    cov = "not achievable" if phi > 1 else ("%.3f" % (100 * phi) if phi < 0.1 else "%.1f" % (100 * phi))
    rows1.append([lab, "%.3f" % gd["k0_per_yr"], "%.4f" % m, "%.4f" % gd["m_reduce25pct_2yr"], cov])
make_table(["Half-life", "k0 (per yr)", "m to halt", "m for 25% in 2 yr",
            "Coverage at 3\u00d7 (%)"],
           rows1, [2.2, 2.6, 3.0, 3.6, 3.6])
legend("m, clearance multiplier; k0, fractional turnover rate; coverage, fraction of neurons that must "
       "receive the compound to deliver the required tissue multiplier at three-fold potency "
       "(\u2018not achievable\u2019 where the requirement exceeds three-fold potency).")

h2("3.2. Measured accumulation: 2.4% per year, and flat without amyloid")
para("Among 166 amyloid-positive participants the tau signal rose by 0.0414 SUVR per year (median slope "
     "0.0316) from a mean baseline of 1.429, a fractional net growth of 2.43% per year; the mean-to-mean "
     "ratio is 2.90%. Among 276 amyloid-negative participants the rate was 0.0021 SUVR per year, or 0.17% "
     "per year, which is indistinguishable from zero at the precision of the measurement (Fig. 1A). Ten "
     "per cent of amyloid-positive participants had a non-positive estimated slope, consistent with "
     "measurement error on two- and three-point slopes rather than with true regression.")

para("The contrast matters for the model because it supplies the value of g that enters the inequality, "
     "and it supplies it in the one group where a clearance programme would be tested. It also fixes the "
     "scale of the problem in absolute terms: a participant entering a trial at 1.43 SUVR adds 0.04 SUVR "
     "per year, so an eighteen-month trial observes a change of about 0.06 SUVR against a between-person "
     "standard deviation of 0.34. The signal is small relative to the variance, which is why trial size "
     "matters \u2014 and, as Section 3.6 shows, why it does not matter much.")

h2("3.3. Level predicts decline; rate does not")
para("Amyloid burden alone explained 13.9% of the variance in CDR-SB slope (\u03b2 = 0.0104 points/yr per "
     "Centiloid, t = 5.15). Adding baseline tau level raised R\u00b2 to 0.361, an increment of 0.222 "
     "(F = 56.8 on 1 and 163 df), with \u03b2 = 1.47 points/yr per SUVR (t = 7.53; bootstrap 95% CI "
     "1.04\u20132.09) and a standardised coefficient of 0.53 (Table 2, Fig. 1B, 1D). With tau level in the "
     "model, amyloid fell to \u03b2 = 0.0035 and t = 1.81: the association carried by amyloid is largely "
     "carried by the tau burden that accompanies it.")

para("Adding the tau accumulation rate instead of the level raised R\u00b2 only to 0.151, an increment of "
     "0.012 (F = 2.31), with \u03b2 = 1.20 points/yr per SUVR/yr and t = 1.52 (Fig. 1C, 1D). Tau level "
     "alone, without amyloid, explained 34.9% of the variance. The two tau measures are therefore not "
     "interchangeable: the state predicts, the flux does not.")

para("The within-person analysis, which is the stricter test, gives a smaller but non-zero association. "
     "Change in tau between the first and last scan correlated with change in CDR-SB over the same interval "
     "at r = 0.209 (95% CI 0.058\u20130.350, n = 166), while the correlation between the accumulation rate "
     "and the CDR-SB slope, which are estimated over the same interval, was r = 0.128. In the adjusted "
     "within-person model, baseline level remained the only term that predicted change (t = 6.29) while "
     "the rate did not (t = 0.94). Both tests point the same way, and both are weaker than the "
     "between-person coefficient, which is the expected result when the exposure is measured with error and "
     "confounded by stage.")

para("We read this as a dissociation between state and flux rather than as evidence that tau causes "
     "decline. A brain that has more tau at baseline is a brain further along, and stage carries its own "
     "prognosis; the within-person correlation, at r = 0.21, is compatible with a modest causal contribution "
     "and with a substantial contribution from shared stage. What the data do rule out, for this cohort, is "
     "the reverse ordering: baseline amyloid did not predict the rate of tau accumulation (\u03b2 = 0.0001 "
     "per Centiloid, t = 0.63, R\u00b2 = 0.002), so the claim that clearing amyloid will lower the tau source "
     "term cannot be supported from these observational data, whatever trial-level analyses suggest "
     "[[shcherbinin2022,lu2025]].")

caption("Table 2. Models of CDR-SB slope in amyloid-positive participants (n = 166). Coefficients are "
        "points per year per unit of the predictor; t statistics in parentheses; \u0394R\u00b2 and F are "
        "relative to the amyloid-only model.")
make_table(["Model", "\u03b2 amyloid (t)", "\u03b2 tau (t)", "R\u00b2", "Adj. R\u00b2",
            "\u0394R\u00b2", "F (1,163)"],
           [["CDR-SB slope ~ amyloid", "0.0104 (5.15)", "\u2014", "0.139", "0.134", "\u2014", "\u2014"],
            ["+ tau level", "0.0035 (1.81)", "1.47 (7.53)", "0.361", "0.354", "0.222", "56.8"],
            ["+ tau rate", "0.0102 (5.09)", "1.20 (1.52)", "0.151", "0.141", "0.012", "2.3"],
            ["tau level only", "\u2014", "1.63 (9.37)", "0.349", "0.345", "\u2014", "\u2014"],
            ["within-person, adjusted", "0.013 (2.50)", "level 3.43 (6.29); rate 1.73 (0.94)", "0.324",
             "0.307", "\u2014", "\u2014"]],
           [3.3, 2.7, 4.3, 1.5, 1.6, 1.5, 1.6])
legend("Units: amyloid in Centiloid, tau level in SUVR, tau rate in SUVR/yr. Adjusted R\u00b2 uses "
       "n = 166 and the number of predictors in each model. The within-person row models "
       "the change in CDR-SB between the first and last scan, with follow-up duration as a covariate; its "
       "\u03b2 for level is therefore in points over the interval rather than points per year. Bootstrap "
       "95% CI for \u03b2 of tau level: 1.04\u20132.09.")

h2("3.4. A split-window test separates level from rate")
para("Two objections survive the statistics taken in isolation: that level and rate are the same quantity "
     "measured twice, and that the level association is regression to the mean. Both can be tested by "
     "measuring them in different windows. Among 97 amyloid-positive participants with at least three tau "
     "PET scans, the level at the first scan did not predict the accumulation estimated over the later "
     "scans (r = 0.05, p = 0.61, R\u00b2 = 0.003), and the slope fitted to the first two scans predicted the "
     "later slope weakly at best (r = 0.13, p = 0.21); in a joint model neither predictor survived "
     "(standardised \u03b2 0.03 and 0.06; t = 0.82 and 1.41). The clinical association with level is therefore "
     "not a proxy for accumulation: state and flux are separable within the same person, which is what "
     "allows one to predict decline while the other does not.")

para("In the 131 amyloid-negative participants the sign reverses: level did predict later accumulation "
     "(r = 0.37, p < 0.001) and the early slope did not. We read this as a floor effect rather than a "
     "biological one, because in that range the SUVR sits a few noise units above the tracer floor and "
     "both \u201clevel\u201d and \u201cslope\u201d are dominated by the same measurement error. It is reported "
     "because it is the one place in which these data say something other than the result we expected, and "
     "it does not affect the analytic sample, which is amyloid-positive by definition. Table S5 gives the "
     "regressions in full.")

h2("3.5. What clearance can buy is capped by the turnable fraction")
para("Because the observable reduction is capped at f, the clinical benefit is linear in f and independent "
     "of potency above the threshold set by the inequality. Table 3 and Fig. 2B give the CDR-SB benefit over "
     "eighteen months for turnable fractions from 0.05 to 0.50, computed from the measured association "
     "(\u03b2 = 1.47 points/yr per SUVR), the measured baseline burden (1.43 SUVR) and a trial-average "
     "untreated decline of 1.66 points/yr. At f = 0.1 the benefit is 2.3 months (95% CI 1.6\u20133.2); at "
     "f = 0.2 it is 4.6 months (3.2\u20136.5); at f = 0.3, 6.8 months (4.8\u20139.7); at f = 0.5, 11.4 "
     "months (8.1\u201316.2).")

para("The numbers move with the drift assumption but not enough to change the conclusion: at a slow "
     "untreated decline of 1.29 points/yr the f = 0.2 benefit is 5.9 months, and at a fast decline of 2.40 "
     "points/yr it is 3.2 months. They also move with the coefficient: the bootstrap interval on \u03b2 "
     "spans 1.04 to 2.09, so the f = 0.2 estimate ranges from 3.2 to 6.5 months on that axis alone. "
     "These months translate a cross-sectional, stage-confounded association; they do not imply that "
     "lowering SUVR in a late-stage participant would restore an early-stage cognitive velocity, and the "
     "coefficient mixes the effect of tau with that of disease stage. The honest summary is an order of "
     "magnitude \u2014 a few months, not a year \u2014 rather than a point "
     "estimate.")

para("Two features of this table deserve emphasis. First, the ceiling is not far from the amyloid ceiling. "
     "Removing plaque at the maximum rate a monoclonal antibody achieves buys 4.1 to 7.7 months over the "
     "same horizon; a tau degrader at f = 0.2 buys 4.6. The two effects are not additive, because tau level "
     "carries part of amyloid's association (the amyloid coefficient falls by two-thirds once tau level "
     "enters the model), so a programme that does both should expect the sum to be smaller than the "
     "arithmetic sum, and a trial powered on the sum will be underpowered. Second, the ceiling is identified "
     "from below by any trial that reports a reduction. A compound that lowers tau PET by 20% has "
     "demonstrated f \u2265 0.2 and therefore a benefit of at least 4.6 months; a compound that lowers it by "
     "40% has demonstrated f \u2265 0.4 and 9 months. This is the useful form of the result for trial "
     "interpretation, because it converts an imaging readout into a bound on clinical effect without any "
     "assumption about mechanism.")

caption("Table 3. CDR-SB benefit over 18 months as a function of the turnable fraction f. Months are "
        "computed from \u03b2 = 1.47 points/yr per SUVR, baseline burden 1.43 SUVR and an untreated decline "
        "of 1.66 points/yr; intervals are bootstrap 95% CIs on \u03b2.")
rows3 = []
_beta, _tau0 = J["inference"]["beta_level"], J["cohort"]["tau0_mean"]
for r in J["ceiling"]["rows"]:
    dslope = _beta * r["f"] * _tau0
    rows3.append(["%.2f" % r["f"], "%.3f" % r["delta_suvr"], "%.2f" % dslope,
                  "%.2f" % (dslope * 1.5), "%.1f (%.1f\u2013%.1f)" % (r["months"], r["months_ci"][0], r["months_ci"][1]),
                  "%.1f" % r["months_slow_drift"], "%.1f" % r["months_fast_drift"]])
make_table(["f", "\u0394 SUVR", "\u0394 slope (pts/yr)", "Points over 18 mo", "Months (95% CI)",
            "Months, slow drift", "Months, fast drift"],
           rows3, [1.4, 2.0, 2.8, 2.8, 3.4, 2.8, 2.8])
legend("f, fraction of the PET-visible burden in a pool that turnover can reach. Slow and fast drift "
       "correspond to untreated declines of 1.29 and 2.40 CDR-SB points per year. All values are "
       "association-based upper bounds on a perfect degrader of the turnable pool, not trial predictions.")

h2("3.6. Trial size is not the obstacle")
para("At the observed between-participant standard deviation of the tau slope (0.0853 SUVR/yr), a two-arm "
     "trial with 80% power requires 286 participants per arm to detect a 0.020 SUVR/yr difference in "
     "accumulation rate, 127 for 0.030, 67 for the full measured rate of 0.041, and 32 for 0.060 "
     "(Fig. 3A). These are ordinary sizes for a biomarker endpoint, and the largest of them corresponds to a "
     "compound that halves the accumulation rate, which is a modest degrader by the standards of the field.")

para("Read the other way, the minimum detectable effect at 100 participants per arm is 0.034 SUVR/yr, "
     "which is 82% of the measured accumulation rate; at 50 per arm it is 0.048, larger than the rate itself "
     "(Fig. 3B). The rate endpoint therefore has a floor: below about 100 per arm a trial cannot distinguish "
     "a halving of accumulation from no effect, and a compound that removes a quarter of the rate would need "
     "127 per arm to be seen.")

para("Under the baseline SD (0.338) the level endpoint is far cheaper, because the between-person variance in "
     "level is large relative to the effect being sought: 15 participants per arm detect a 25% reduction in "
     "baseline tau, and 22 detect a 20% reduction; sized on the empirical change SD (0.213) these fall to 6 "
     "and 9 per arm. Expressed on the pathological excess above the "
     "amyloid-negative baseline (0.244 SUVR), however, a 20\u201325% reduction corresponds to only "
     "0.049\u20130.061 SUVR; against the baseline SD the required sample rises to 484\u2013756 per arm, "
     "and against the change SD to 193\u2013301 per arm. The level endpoint still outperforms the rate "
     "endpoint under the total-burden framing, but its advantage shrinks substantially when the target is "
     "pathological excess rather than total signal. "
     "The practical consequence of Section 3.3 is endpoint selection rather than enrolment: if the state, "
     "not the flux, carries the clinical association, a trial should measure the state, and the level "
     "endpoint must be sized on the pathological excess it can actually move.")

# ------------------------------------------------------------------ 4 Discussion
h1("4. Discussion")

h2("4.1. Why the potency question is the wrong question")
para("Three separate reasons make potency a poor organising principle for tau clearance, and each is "
     "independent of the others. The first is arithmetic: net accumulation is a few per cent per year and "
     "turnover is tens per year, so the multiplier that stops accumulation is a thousandth above unity. Any "
     "molecule that clears the substrate at all clears it fast enough. The second is reachability: the "
     "observable reduction is capped by the fraction of the burden that sits in a turnable pool, and no "
     "increase in potency moves that cap. The third is endpoint: the clinical association attaches to the "
     "state, not to the flux, so a molecule that slows accumulation without lowering the level may satisfy "
     "the inequality and still not move the endpoint.")

para("The first reason explains why potency data and clinical failure can coexist without contradiction. A "
     "compound can be potent in a cell, satisfy the inequality in a brain, and produce a tau PET change too "
     "small to see, because the change it can produce is bounded by f. Nothing about the compound is wrong; "
     "the bound is a property of the pathology. The corollary for discovery is that potency screens should "
     "be read as go/no-go filters at the level of the inequality \u2014 is the molecule better than 1.001? "
     "\u2014 rather than as rankings, because above that threshold additional potency buys nothing that the "
     "biology can express.")

para("The second reason reframes what a successful molecule must do. A degrader of soluble tau and a "
     "molecule that destabilises filaments are not points on one potency scale; they act on different pools. "
     "The filamentous pool is stabilised by its own structure [[fitzpatrick2017]] and by the longevity of "
     "aggregated protein [[toyama2013]], and the kinetics that describe its growth are aggregate kinetics "
     "[[cohen2013,meisl2016]], so a molecule that binds the monomer or the soluble species has no purchase "
     "on it. This is also why the seed-based and propagation-based models that describe tau spread "
     "[[jucker2013,schafer2021,weickenmeier2019,carbonell2018]] are not in contradiction with the turnover "
     "arithmetic: they describe the growth of the aggregate, and the arithmetic describes the removal of the "
     "monomer.")

para("The third reason changes what trials should measure, and it is the most consequential of the three "
     "for a field that has already run several tau trials against a rate endpoint. If the state carries the "
     "association, then a rate endpoint asks a trial to detect a change in a quantity that does not predict "
     "decline, at a sample size set by a variance that is mostly measurement error. The result is a trial "
     "that is expensive relative to the question it answers, and a negative result that is uninformative "
     "about the molecule. The alternative is not exotic: baseline or endpoint tau level is measured by the "
     "same scan, has four times the standardised association with decline, and needs a far smaller sample "
     "under the total-burden framing (Section 3.6).")

h2("4.2. What would falsify the argument")
para("The claims in this paper are falsifiable in three specific ways, and a referee is entitled to ask for "
     "them in advance. First, if a degrader lowers tau PET by more than the largest plausible f \u2014 "
     "roughly half the burden within eighteen months \u2014 then turnover reaches aggregated material and the "
     "ceiling is not a ceiling. Second, if the tau accumulation rate acquires a substantial association with "
     "decline once measurement error is reduced \u2014 for example with four or more scans per participant, "
     "or with a repeat-scan reliability correction \u2014 then flux becomes the endpoint and the level-rate "
     "dissociation reported here is an artefact of noise. Third, if the turnover half-life of human brain tau "
     "proves to exceed 8.3 years, then a three-fold degrader no longer removes a quarter of the pool within "
     "two years, and potency becomes binding again. Each of these is a measurement, not an argument, and "

     "the margin on the third is wide: 8.3 years is 150 times the upper end of the measured range for "

     "soluble protein (20 days), and 57 years is about 1,000 times it, so turnover would have to be "

     "wrong by two to three orders of magnitude before the conclusion inverted.")

para("The third is the one the present cohort cannot settle and the one this paper is least able to defend "
     "against. Stable-isotope work has measured a human CNS CSF tau half-life of about 23 days [[sato2018]], "
     "but whether the filamentous pool in an older, heavily burdened brain turns over on the same timescale "
     "is not established. If tau in the adult brain turns over with a half-life of years, the inequality "
     "tightens and the conclusion moves from 'potency is slack' to 'potency is marginal'. The crossover at "
     "8.3 years is the quantitative form of that risk, and it is the reason the next section names the "
     "measurement that would close it.")

h2("4.3. Sequence, combination and what the cohort can and cannot say")
para("The most attractive clinical hypothesis to come out of this arithmetic is that clearance should be "
     "sequenced: remove plaque first, because plaque removal is achievable \u2014 although the rate at which "
     "it can be pushed is limited by amyloid-related imaging abnormalities [[sperling_aria2011]] \u2014 and "
     "because tau accumulation "
     "appears to slow afterwards in trial participants [[shcherbinin2022,lu2025]], then clear tau from a "
     "lower starting burden, where f operates on a smaller pool and the months bought per unit of f are "
     "unchanged but the absolute burden is smaller. The arithmetic supports the sequencing as a hypothesis, "
     "and it also bounds it: because the effects are not additive, the second step buys months, not years, "
     "and because f is a property of the pathology rather than of the drug, clearing earlier does not "
     "increase f.")

para("What the cohort cannot support is the causal premise of the sequence. In these observational data, "
     "baseline amyloid did not predict the rate of tau accumulation (R\u00b2 = 0.002), so the statement that "
     "amyloid drives tau accumulation is not derivable from this sample; the trial-level association between "
     "plaque removal and subsequent tau slowing is a within-person observation under treatment, and the two "
     "are not the same quantity. The honest position is that the sequence is plausible, supported by "
     "trial-level post-hoc analyses, and not supported by the observational coupling in this cohort. That "
     "is a reason to test it, not a reason to assume it.")

h2("4.4. Limitations")
para("Five limitations bound the numbers. First, flortaucipir saturates at high filament densities "
     "[[pontecorvo2017]], so the accumulation rate is compressed in the participants who matter most for a "
     "late-stage programme, and the true rate in those participants is higher than the 0.041 SUVR/yr "
     "reported here. Second, the meta-temporal region averages over several Braak stages [[braak1991]], so a "
     "drug that clears one region and not another would be read as a partial effect, which is exactly the "
     "pattern the f parameter is meant to describe but cannot resolve spatially.")

para("Third, the CDR-SB slopes are estimated from two or three assessments in most participants, which "
     "attenuates slope-on-slope associations and inflates the apparent proportion of non-progressors "
     "[[barnett2005]]; the within-person correlation of 0.21 is therefore a lower bound on the true "
     "association, and the rate-versus-level contrast should be read as 'level is clearly stronger' rather "
     "than 'rate is absent'. Fourth, the cohort is prevalent and untreated, so the measured association "
     "between tau level and decline mixes the effect of tau with the effect of stage, education and "
     "comorbidity; the standardised coefficient of 0.53 is an upper bound on the causal contribution "
     "[[glymour2005,robinson1950]].")

para("Fifth, the clinical translation uses a single drift constant, 1.66 CDR-SB points per year, borrowed "
     "from the trial-average decline of the amyloid programmes, and applies it to a cohort whose mean "
     "baseline is 1.43 SUVR. Different baselines and different stages will give different drift, and the "
     "slow and fast variants in Table 3 span about a factor of two, which is the honest width of that "
     "assumption. The months in Table 3 are not a prediction of any trial; they are the product of an "
     "association, a burden and an assumption, each stated so that a reader can replace it.")

h2("4.5. The measurement that would settle potency")
para("Stable-isotope labelling has already measured tau turnover in the human CNS: Sato et al. (2018) "
     "reported a CSF tau half-life of 23 \u00b1 6.4 days in cognitively normal and mild AD participants, with "
     "faster turnover in cultured neurons [[sato2018]]. What remains open is to separate the soluble and "
     "aggregated pools within the adult brain, and to measure turnover in the older, heavily burdened "
     "population that trials target; the CSF signal cannot by itself say how fast filamentous tau turns over. "
     "Until that separation is measured, the 2\u201320 day half-lives used here bracket the reported human "
     "CNS and cellular values, and the crossover at 8.3 years is the margin on that assumption.")

para("A second, cheaper measurement would bound f. Any degrader trial that reports a percentage reduction "
     "in tau PET identifies f from below, and the sequence of reductions across doses maps the reachable "
     "fraction directly. A programme that reports 10%, 25% and 45% reductions at escalating exposure has "
     "measured f, the ceiling, and the months bought, in one study, without a mechanistic assay. That is the "
     "trial this arithmetic argues for: a dose-ranging study with a level endpoint and a tau PET readout, "
     "sized at 22 participants per arm under the total-burden framing (the pathological-excess sizing is in "
     "Table S3), rather than a large trial against a rate endpoint sized at 127.")

# ------------------------------------------------------------------ 5 Conclusions
h1("5. Conclusions")
para("For tau, potency is not the binding constraint. Accumulation is 2.4% per year against a turnover of "
     "tens per year, so the multiplier that stops it is a thousandth above unity, and a three-fold degrader "
     "exceeds the requirement by two to four orders of magnitude across every half-life shorter than a "
     "decade. What binds is reachability: turnover cannot access the filament, so a perfect degrader of the "
     "soluble pool lowers the PET signal by a fraction f and no more. That fraction buys a few months of "
     "CDR-SB benefit over eighteen months, the same order as plaque clearance and not additive to it. The "
     "design question for the next generation of tau programmes is therefore which pool a molecule reaches "
     "and which endpoint a trial measures, not how strong the molecule is.")

# ------------------------------------------------------------------ declarations
h1("Declarations")
declarations = [
    ("Declaration of interest", "The author declares no competing financial or non-financial interests."),
    ("Funding", "This research did not receive any specific grant from funding agencies in the public, "
                "commercial, or not-for-profit sectors."),
    ("Ethics approval and consent to participate", "This study is a secondary analysis of de-identified, "
                "previously collected data from the Alzheimer's Disease Neuroimaging Initiative (ADNI). "
                "Under the US federal human-subjects regulations (45 CFR 46, the Common Rule), research using "
                "existing, de-identified information without interaction or intervention with living "
                "individuals does not constitute human-subjects research requiring institutional review "
                "board (IRB) review or approval, and the HIPAA Privacy Rule (45 CFR 164.514) treats such "
                "de-identified information as non-protected health information; consistent with these "
                "frameworks and the institutional guidelines governing secondary use of de-identified data, "
                "no additional ethics committee approval was required. The parent ADNI protocols were reviewed "
                "and approved by the IRBs of all participating sites, and written informed consent was "
                "obtained from all ADNI participants at enrollment. This analysis redistributes no "
                "participant-level records and preserves participants' privacy rights."),
    ("Data availability", "The analysis code, the summary result files and the figure scripts are available at "
                "https://github.com/Benjaminotuya1/tau-clearance-ceiling. Participant-level derived "
                "tables are not redistributed under the ADNI data-use agreement; the join table used "
                "here is available from the author on reasonable request, and every reported "
                "statistic is regenerated from it by the deposited scripts. Raw ADNI data are "
                "available to qualified investigators on application to the LONI Image and Data "
                "Archive (https://adni.loni.usc.edu)."),
    ("Author contributions", "Benjamin Goodluck Otuya: Conceptualization; Formal analysis; Methodology; "
                "Software; Validation; Visualization; Writing \u2013 original draft; Writing \u2013 review "
                "& editing."),
    ("Verification", "The author confirms that this manuscript has not been published previously, is not "
                "under consideration for publication elsewhere, and is approved by all authors; if accepted, "
                "it will not be published elsewhere in the same form, in English or any other language, "
                "without the written consent of the copyright holder."),
]
for label, text in declarations:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(label + ". ")
    r.bold = True
    p.add_run(text)

h1("Declaration of Generative AI and AI-assisted technologies in scientific writing")
para("During the preparation of this work the author used a large language model to assist with code "
     "generation and language editing. After using this tool/service, the author reviewed and edited the "
     "content as needed and takes full responsibility for the publication.", count=False)

# ------------------------------------------------------------------ references
h1("References")
BY_KEY["_"] = None
def sort_key(r):
    names, _ = author_list(r)
    return (names[0].lower() if names else "", r["year"], r["title"].lower())

for r in sorted(REF, key=sort_key):
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(0.6)
    p.paragraph_format.first_line_indent = Cm(-0.6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    rr = p.add_run(ref_entry(r))
    rr.font.size = Pt(9.5)

# ------------------------------------------------------------------ figures
h1("Figures")
figure(os.path.join(FIG, "Fig1_accumulation_dissociation.png"))
legend("Fig. 1. Measured tau accumulation and the dissociation between level and rate. (A) Individual "
       "accumulation rates in amyloid-positive (n = 166) and amyloid-negative (n = 276) participants; bars "
       "show interquartile ranges, ticks medians. (B) Baseline tau level against CDR-SB slope, with the "
       "fitted line (\u03b2 = 1.47 points/yr per SUVR). (C) Tau accumulation rate against CDR-SB slope, "
       "fitted line \u03b2 = 1.20, t = 1.52; the axis is clipped to the 1st\u201399th percentile. "
       "(D) Increment in R\u00b2 over amyloid alone for tau level and tau rate, with partial F statistics.")

figure(os.path.join(FIG, "Fig2_inequality_ceiling.png"))
legend("Fig. 2. Where potency binds, and what clearance buys. (A) Clearance multiplier required to halt "
       "accumulation (blue) and to remove 25% of the pool within two years (red), as a function of tau "
       "turnover half-life. The dashed line is a three-fold degrader; the vertical lines mark the "
       "half-lives at which the three-fold requirement is exhausted, 8.3 years for a 25% reduction and "
       "57 years for halting accumulation. (B) CDR-SB benefit over 18 months as a function of the turnable "
       "fraction f, with bootstrap 95% CI ribbon; the shaded band is the amyloid ceiling of 4.1\u20137.7 "
       "months.")

figure(os.path.join(FIG, "Fig3_power.png"))
legend("Fig. 3. Sample size for the two tau endpoints. (A) Participants per arm needed to detect a "
       "difference in accumulation rate at 80% power, with the observed standard deviation of 0.0853 "
       "SUVR/yr; labelled points correspond to 0.020, 0.030, 0.041 and 0.060 SUVR/yr. (B) Minimum "
       "detectable effect in accumulation rate at a fixed sample size; the dashed line is the measured "
       "accumulation rate. Under the total-burden framing the level endpoint requires 15\u201322 "
       "participants per arm for a 20\u201325% reduction; sizing on the pathological excess above the "
       "tracer floor is reported in Table S3.")

out = os.path.join(MS, "Manuscript_NOA.docx")
doc.save(out)

missing = [k for k in BY_KEY if k != "_" and k not in CITED]
print("body words: %d" % BODY_WORDS[0])
meta = {"body_words": BODY_WORDS[0], "n_refs": len(REF),
        "cited": len(CITED) if "CITED" in globals() else 0}
json.dump(meta, open(os.path.join(HERE, "manuscript_meta_noa.json"), "w"), indent=1)
print("references listed: %d, cited: %d" % (len(REF), len(CITED)))
print("uncited keys:", missing)
print("saved", out)
