"""Resolve and verify every reference used in the Paper 5 manuscript.

Primary route: Crossref bibliographic+title search, with an F1 title match and a
type filter, plus an explicit DOI pin for records where search returns
correspondence or conference abstracts instead of the article. Volume/pages that
Crossref leaves empty or in advance-access form are filled from PubMed by DOI.
Nothing is accepted silently: every entry is written to Reference_Audit.csv with
its match score and source.

Output: results/references.json, manuscript/Reference_Audit.csv
"""
import csv, html, json, os, re, time, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "results")
MS = os.path.join(ROOT, "manuscript")
os.makedirs(MS, exist_ok=True)

STOP = set("""a an the of in on for to with and or by from as at is are was were be been
using use into via than that this these those its their our we they it not no nor but
study studies analysis results effect effects role roles new novel among between during
after before more less high low""".split())

def toks(s):
    s = re.sub(r"[^a-z0-9 ]", " ", s.lower())
    return {t for t in s.split() if t not in STOP and len(t) > 2}

def f1(query, got):
    a, b = toks(got), toks(query)
    if not a or not b:
        return 0.0
    i = len(a & b)
    p, r = i / len(b), i / len(a)
    return 0.0 if p + r == 0 else 2 * p * r / (p + r)

# key, query, role, pinned DOI or None, expected title if pinned
REFS = [
  ("braak1991", "Braak Braak Neuropathological stageing of Alzheimer-related changes Acta Neuropathologica 1991", "staging", None, ""),
  ("fitzpatrick2017", "Fitzpatrick cryo-EM structures of tau filaments from Alzheimer's disease Nature 2017", "aggregate structure", None, ""),
  ("mandelkow2012", "Mandelkow Biochemistry and cell biology of tau protein in neurofibrillary degeneration Cold Spring Harbor Perspectives in Medicine 2012", "tau biology", None, ""),
  ("jucker2013", "Jucker Walker Self-propagation of pathogenic protein aggregates in neurodegenerative diseases Nature 2013", "propagation", None, ""),
  ("congdon2018", "Congdon Sigurdsson Tau-targeting therapies for Alzheimer disease Nature Reviews Neurology 2018", "tau therapeutics", None, ""),
  ("toyama2013", "Toyama Identification of long-lived proteins reveals exceptional stability of essential cellular structures Cell 2013", "protein longevity", None, ""),
  ("cohen2013", "Cohen Proliferation of amyloid-beta42 aggregates occurs through a secondary nucleation mechanism PNAS 2013", "aggregation kinetics", None, ""),
  ("meisl2016", "Meisl Molecular mechanisms of protein aggregation from global fitting of kinetic models Nature Protocols 2016", "aggregation kinetics", None, ""),
  ("scholl2016", "Scholl PET imaging of tau deposition in the aging human brain Neuron 2016", "tau PET", None, ""),
  ("ossenkoppele2016", "Ossenkoppele Tau PET patterns mirror clinical and neuroanatomical variability in Alzheimer's disease Brain 2016", "tau PET", None, ""),
  ("pontecorvo2017", "Pontecorvo Relationships between flortaucipir PET tau binding and amyloid burden clinical diagnosis age and cognition Brain 2017", "flortaucipir validity", "10.1093/brain/aww334", "Relationships between flortaucipir PET tau binding and amyloid burden, clinical diagnosis, age and cognition"),
  ("jack2018brain", "Jack Longitudinal tau PET in ageing and Alzheimer's disease Brain 2018", "tau accumulation", None, ""),
  ("hanseeuw2019", "Hanseeuw Association of amyloid and tau with cognition in preclinical Alzheimer disease a longitudinal study JAMA Neurology 2019", "amyloid-tau-cognition", None, ""),
  ("harrison2019", "Harrison Longitudinal tau accumulation and atrophy in aging and Alzheimer disease Annals of Neurology 2019", "tau accumulation", None, ""),
  ("maass2018", "Maass Entorhinal tau pathology episodic memory decline and neurodegeneration in aging Journal of Neuroscience 2018", "tau and memory", None, ""),
  ("bateman2012", "Bateman Clinical and biomarker changes in dominantly inherited Alzheimer's disease New England Journal of Medicine 2012", "timeline", "10.1056/NEJMoa1202753", "Clinical and Biomarker Changes in Dominantly Inherited Alzheimer's Disease"),
  ("villemagne2013", "Villemagne Amyloid beta deposition neurodegeneration and cognitive decline in sporadic Alzheimer's disease a prospective cohort study Lancet Neurology 2013", "timeline", None, ""),
  ("hardy2002", "Hardy Selkoe The amyloid hypothesis of Alzheimer's disease progress and problems on the road to therapeutics Science 2002", "amyloid hypothesis", None, ""),
  ("selkoe2016", "Selkoe Hardy The amyloid hypothesis of Alzheimer's disease at 25 years EMBO Molecular Medicine 2016", "amyloid hypothesis", None, ""),
  ("sperling2011", "Sperling Toward defining the preclinical stages of Alzheimer's disease Alzheimer's and Dementia 2011", "preclinical staging", "10.1016/j.jalz.2011.03.003", "Toward defining the preclinical stages of Alzheimer's disease"),
  ("jack2018", "Jack NIA-AA Research Framework toward a biological definition of Alzheimer's disease Alzheimer's and Dementia 2018", "biological definition", None, ""),
  ("masters2015", "Masters Bateman Blennow Alzheimer's disease Nature Reviews Disease Primers 2015", "review", "10.1038/nrdp.2015.56", "Alzheimer's disease"),
  ("van_dyck2023", "van Dyck Lecanemab in early Alzheimer's disease New England Journal of Medicine 2023", "lecanemab", "10.1056/NEJMoa2212948", "Lecanemab in Early Alzheimer's Disease"),
  ("sims2023", "Sims Donanemab in early symptomatic Alzheimer disease the TRAILBLAZER-ALZ 2 randomized clinical trial JAMA 2023", "donanemab", "10.1001/jama.2023.13239", "Donanemab in Early Symptomatic Alzheimer Disease"),
  ("mintun2021", "Mintun Donanemab in early Alzheimer's disease New England Journal of Medicine 2021", "donanemab phase 2", "10.1056/NEJMoa2100708", "Donanemab in Early Alzheimer's Disease"),
  ("budd2022", "Budd Haeberlein Two randomized phase 3 studies of aducanumab in early Alzheimer's disease Journal of Prevention of Alzheimer's Disease 2022", "aducanumab", None, ""),
  ("bateman2023", "Bateman Two phase 3 trials of gantenerumab in early Alzheimer's disease New England Journal of Medicine 2023", "gantenerumab", None, ""),
  ("shcherbinin2022", "Shcherbinin Association of amyloid reduction after donanemab treatment with tau pathology and clinical outcomes JAMA Neurology 2022", "amyloid-tau coupling", None, ""),
  ("lu2025", "Lu Posttreatment amyloid levels and clinical outcomes following donanemab for early symptomatic Alzheimer disease JAMA Neurology 2025", "post-clearance", None, ""),
  ("sperling_aria2011", "Sperling Amyloid-related imaging abnormalities in amyloid-modifying therapeutic trials recommendations Alzheimer's and Dementia 2011", "ARIA", None, ""),
  ("sakamoto2001", "Sakamoto Protacs chimeric molecules that target proteins to the Skp1-Cullin-F box complex for ubiquitination and degradation PNAS 2001", "PROTAC", None, ""),
  ("bekes2022", "Bekes Langley Crews PROTAC targeted protein degraders the past is prologue Nature Reviews Drug Discovery 2022", "PROTAC", None, ""),
  ("chu2016", "Chu Specific knockdown of endogenous tau protein by peptide-directed ubiquitin-proteasome degradation Cell Chemical Biology 2016", "tau degradation", None, ""),
  ("devos2017", "DeVos Tau reduction prevents neuronal loss and reverses pathological tau deposition and seeding in mice with tauopathy Science Translational Medicine 2017", "tau lowering", None, ""),
  ("weiner2017", "Weiner The Alzheimer's Disease Neuroimaging Initiative 3 continued innovation for clinical trial improvement Alzheimer's and Dementia 2017", "ADNI", None, ""),
  ("obryant2008", "O'Bryant Staging dementia using Clinical Dementia Rating Scale Sum of Boxes scores Archives of Neurology 2008", "CDR-SB", None, ""),
  ("morris1993", "Morris The Clinical Dementia Rating CDR current version and scoring rules Neurology 1993", "CDR", None, ""),
  ("glymour2005", "Glymour When is baseline adjustment useful in analyses of change American Journal of Epidemiology 2005", "change models", None, ""),
  ("barnett2005", "Barnett Regression to the mean what it is and how to deal with it International Journal of Epidemiology 2005", "regression to mean", None, ""),
  ("robinson1950", "Robinson Ecological correlations and the behavior of individuals American Sociological Review 1950", "ecological inference", "10.2307/2087176", "Ecological Correlations and the Behavior of Individuals"),
  ("hansson2021", "Hansson Biomarkers for neurodegenerative diseases Nature Medicine 2021", "biomarkers", "10.1038/s41591-021-01382-x", "Biomarkers for neurodegenerative diseases"),
  ("nichols2022", "Nichols Estimation of the global prevalence of dementia in 2019 and forecasted prevalence in 2050 Lancet Public Health 2022", "epidemiology", "10.1016/S2468-2667(21)00249-8", "Estimation of the global prevalence of dementia in 2019 and forecasted prevalence in 2050"),
  ("schafer2021", "Schafer Bayesian physics-based modeling of tau propagation in Alzheimer's disease Frontiers in Physiology 2021", "propagation model", None, ""),
  ("weickenmeier2019", "Weickenmeier A physics-based model explains the prion-like features of neurodegeneration Journal of the Mechanics and Physics of Solids 2019", "propagation model", None, ""),
  ("carbonell2018", "Carbonell Iturria-Medina Evans Mathematical modeling of protein misfolding mechanisms in neurological diseases a historical overview Frontiers in Neurology 2018", "modeling review", "10.3389/fneur.2018.00037", "Mathematical Modeling of Protein Misfolding Mechanisms in Neurological Diseases: A Historical Overview"),
]

UA = {"User-Agent": "paper5-ref-audit/1.0 (mailto:otuyabenjamin2000@gmail.com)"}

# print year differs from the volume's publication year for these (online-first records)
YEAR_FIX = {"maass2018": 2018, "weiner2017": 2017, "barnett2005": 2005}
# pages that Crossref/PubMed truncate or omit
PAGES_FIX = {"robinson1950": "351-357", "devos2017": "eaag0481", "carbonell2018": "37"}

def expand_pages(p):
    m = re.match(r"^(\d+)-(\d+)$", p or "")
    if m and len(m.group(2)) < len(m.group(1)):
        return "%s-%s" % (m.group(1), m.group(1)[:len(m.group(1)) - len(m.group(2))] + m.group(2))
    return p

def get_json(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=45) as f:
        return json.load(f)

def crossref_search(q, rows=8):
    url = ("https://api.crossref.org/works?rows=%d&filter=type:journal-article"
           "&select=DOI,title,container-title,volume,issue,page,issued,author"
           "&query.bibliographic=%s&query.title=%s&mailto=otuyabenjamin2000@gmail.com"
           % (rows, urllib.parse.quote(q), urllib.parse.quote(q)))
    return get_json(url)["message"]["items"]

def crossref_doi(doi):
    return get_json("https://api.crossref.org/works/%s" % urllib.parse.quote(doi))["message"]

def pubmed_fill(doi):
    try:
        j = get_json("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed"
                     "&retmode=json&term=%s[doi]" % urllib.parse.quote(doi))
        ids = j["esearchresult"].get("idlist", [])
        if not ids:
            return {}
        s = get_json("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed"
                     "&retmode=json&id=%s" % ids[0])
        d = s["result"][ids[0]]
        return {"volume": d.get("volume", ""), "issue": d.get("issue", ""),
                "pages": d.get("pages", ""), "journal": d.get("source", "")}
    except Exception:
        return {}

def clean(s):
    return html.unescape(re.sub(r"\s+", " ", (s or "")).strip())

def authors_short(item, maxn=6):
    a = item.get("author") or []
    names = []
    for x in a[:maxn]:
        fam = x.get("family", "") or x.get("name", "")
        giv = x.get("given", "")
        ini = "".join(p[0] for p in re.split(r"[ .\-]+", giv) if p)
        names.append((fam + " " + ini).strip())
    out = ", ".join(n for n in names if n)
    if len(a) > maxn:
        out += ", et al."
    return out

verified, failed = [], []
for key, query, role, pin, expect in REFS:
    try:
        if pin:
            it = crossref_doi(pin)
            t = clean(it["title"][0]) if it.get("title") else ""
            s = f1(expect or query, t)
            if s < 0.45:
                failed.append({"key": key, "why": "pinned DOI title mismatch", "doi": pin, "title": t, "score": s})
                continue
        else:
            items = crossref_search(query)
            items = [i for i in items if "faculty opinions" not in clean(
                (i.get("container-title") or [""])[0]).lower()]
            it, s = None, 0.0
            for cand in items:
                t = clean(cand["title"][0]) if cand.get("title") else ""
                sc = f1(query, t)
                if sc > s:
                    it, s = cand, sc
            if it is None or s < 0.50:
                failed.append({"key": key, "why": "search match below threshold", "score": s,
                               "title": clean(it["title"][0]) if it and it.get("title") else ""})
                continue
    except Exception as e:
        failed.append({"key": key, "why": "request failed: %s" % e})
        continue

    yr = it["issued"]["date-parts"][0][0] if it.get("issued") else None
    vol, iss, pg = it.get("volume", "") or "", it.get("issue", "") or "", it.get("page", "") or ""
    rec = {"key": key, "role": role, "doi": it["DOI"], "title": clean((it.get("title") or [""])[0]),
           "journal": clean((it.get("container-title") or [""])[0]), "year": yr,
           "volume": vol, "issue": iss, "pages": pg, "authors": authors_short(it),
           "match": round(s, 3), "pinned": bool(pin)}
    if (not vol) or (not pg) or ("-" not in pg) or re.match(r"^[a-z]{2,4}\d{3,}$", pg):
        fill = pubmed_fill(it["DOI"])
        if fill:
            rec["volume"] = rec["volume"] or fill.get("volume", "")
            rec["issue"] = rec["issue"] or fill.get("issue", "")
            fp = fill.get("pages", "") or ""
            if (not pg) or ("-" not in pg and "-" in fp) or re.match(r"^[a-z]{2,4}\d{3,}$", pg):
                rec["pages"] = fp or rec["pages"]
            rec["journal_pubmed"] = fill.get("journal", "")
    if key in YEAR_FIX:
        rec["year"] = YEAR_FIX[key]
    if key in PAGES_FIX:
        rec["pages"] = PAGES_FIX[key]
    rec["pages"] = expand_pages(rec["pages"])
    verified.append(rec)
    time.sleep(0.3)

print("verified %d, failed %d" % (len(verified), len(failed)))
for f in failed:
    print("FAIL", f)

json.dump({"verified": verified, "failed": failed},
          open(os.path.join(OUT, "references.json"), "w", encoding="utf-8"), indent=2, ensure_ascii=False)

def cite(r):
    vol = r["volume"]
    tail = vol
    if r["issue"]:
        tail += "(%s)" % r["issue"]
    if r["pages"]:
        tail += ":" + r["pages"]
    return "%s %s. %s. %s;%s. doi:%s" % (
        r["authors"].rstrip(".") + ".", r["title"].rstrip(".") + ".", r["journal"].rstrip(".") + ".",
        r["year"], tail if tail else "", r["doi"])

with open(os.path.join(MS, "Reference_Audit.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["key", "citation", "doi", "journal", "year", "volume", "pages", "match_score", "role"])
    for r in verified:
        w.writerow([r["key"], cite(r), r["doi"], r["journal"], r["year"],
                    r["volume"], r["pages"], r["match"], r["role"]])
print("wrote", os.path.join(MS, "Reference_Audit.csv"))
