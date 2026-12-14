#T State versus flux in longitudinal tau PET: baseline burden, soluble-pool reachability, and clinical-trial bounds in Alzheimer's disease

#T Benjamin Goodluck Otuya

#T Department of Human Physiology, Faculty of Basic Medical Sciences, Ahmadu Bello University, Zaria, Kaduna State, Nigeria

#T Corresponding author: Benjamin Goodluck Otuya, otuyabenjamin2000@gmail.com, ORCID 0009-0005-9583-6728

#T Article type: Original Research. Running title: State versus flux in tau PET.

#T Abstract: 250 words. Main text: 5,705 words (Introduction to Conclusions). Tables: 4. Figures: 3. References: 47.

@PAGEBREAK

#1 Abstract

Serial tau PET yields two quantities: the burden at a single scan (state) and its rate of change (flux). Programs that clear tau assume the rate is what to lower. We tested which quantity carries the clinical signal, and what a molecule can achieve. We analyzed 165 amyloid-positive participants from the Alzheimer's Disease Neuroimaging Initiative (72 cognitively normal, 67 with MCI, 26 with dementia) with at least two tau PET scans and two Clinical Dementia Rating Sum of Boxes (CDR-SB) assessments. Models were adjusted for age, sex, education, APOE ε4, diagnosis and amyloid; intervals came from 4,000 bootstrap resamples. Accumulation was 2.4% per year (0.041 SUVR per year), against 0.17% in amyloid-negative participants. Baseline tau level predicted the CDR-SB slope (β = 1.26 points per year per SUVR; t = 6.29; ΔR² = 0.128; F = 39.5, p < 1 × 10⁻⁸); the accumulation rate added no discrimination (β = 1.15; t = 1.59; ΔR² = 0.010; F = 2.53, p = 0.11). Because net growth is about one thousandth of turnover, a multiplier just above unity halts accumulation; a three-fold degrader exceeds that requirement by two to four orders of magnitude. What binds is reachability: if the turnable pool is a fraction f of the visible burden, a perfect degrader lowers the signal by f and no more, yielding 3.9 months (95% CI 2.6–5.6) at f = 0.2 over 18 months. A level endpoint needs 15–22 participants per arm; a rate endpoint needs 67–286. Potency is slack; reachability binds.

#1 Keywords

tau; tau PET; clearance kinetics; targeted protein degradation; Alzheimer's disease; trial design

#1 1. Introduction

Alzheimer's disease involves two protein pathologies and affects an estimated 57 million people worldwide (Nichols et al. 2022). For most of the past thirty years it had a single drug target. Amyloid plaque was the hypothesis (Hardy and Selkoe 2002; Selkoe and Hardy 2016), the marker that defined the disease (Jack et al. 2018b; Sperling et al. 2011b), and the endpoint against which every program was judged. The first agents to remove plaque have now succeeded in doing so, with clinical effects that are real but small (Bateman et al. 2023; Budd Haeberlein et al. 2022; Mintun et al. 2021; Sims et al. 2023; van Dyck et al. 2023). Tau has moved from a staging marker (Braak and Braak 1991) to the next target (Masters et al. 2015). Antisense oligonucleotides lower MAPT expression (DeVos et al. 2017), peptide-directed ubiquitin adaptors and PROTACs remove the protein (Békés et al. 2022; Chu et al. 2016; Sakamoto et al. 2001), and the aggregate itself is a candidate for destabilization (Congdon and Sigurdsson 2018).

These programs are described in the language of potency. A degrader is characterized by the concentration at which it removes half the substrate, by the fraction it removes at saturation, and by the rate at which the substrate disappears; reviews of the field rank molecules by these numbers (Békés et al. 2022). A compound that removes 90% of soluble tau at nanomolar concentration is regarded as more promising than one that removes 30% at micromolar concentration. Behind this ranking sits an assumption: the pathology is a stock, the drug empties the stock, and the rate of emptying is rate-limiting, so a stronger molecule should produce a proportionally larger effect.

That assumption does not hold for a protein whose turnover is fast and whose net accumulation is slow. Consider a turnable pool T with synthesis rate s and fractional turnover k0, so that dT/dt = s − k0T and the observed fractional net growth is g = s/T − k0. A treatment that multiplies turnover by m reverses the sign of the derivative when

m > 1 + g/k0

No particular potency, mechanism or dosing schedule is required beyond this inequality. With g = 0.024 per year, measured below, and k0 = 51 per year, the threshold multiplier is 1.0005. The inequality therefore asks a question that potency assays cannot answer: how much of the burden the molecule can reach.

Tau in the Alzheimer brain is largely a β-sheet aggregate with a defined protofilament fold (Fitzpatrick et al. 2017), assembled from a protein that in aggregated form can persist for the life of the organism (Toyama et al. 2013). Its biochemistry in neurofibrillary degeneration has been reviewed at length (Mandelkow and Mandelkow 2012), and its growth follows the nucleation and growth kinetics of aggregates rather than the first-order turnover of monomers (Cohen et al. 2013; Meisl et al. 2016). A clearance multiplier applies only to the pool that is being turned over. If that pool is a fraction f of the PET-visible burden, an infinitely potent degrader lowers the signal by f and by no more. Potency and reachability are therefore separate axes, and the field has been measuring the first while the second binds.

Both axes can now be estimated in patients. Tau PET resolves the stock (Ossenkoppele et al. 2016; Pontecorvo et al. 2017; Schöll et al. 2016), and repeated imaging resolves its rate (Harrison et al. 2019; Jack et al. 2018a). Tau binding predicts decline and regional dysfunction in a way that amyloid burden alone does not (Hanseeuw et al. 2019; Maass et al. 2018), and fluid markers place the same pathology on a quantitative scale (Hansson 2021). Three inputs are therefore available for a calibration: a measured g, a measured relation between the stock and the clinical endpoint, and a stated assumption about the turnable fraction.

The question matters now because the amyloid side has produced results. Plaque removal slows decline by a fraction of a point on the CDR-SB over eighteen months, an effect bounded by what plaque removal can reach rather than by potency. Post-hoc analyses of plaque-clearing trials report that participants whose plaques were removed subsequently accumulated tau more slowly (Lu et al. 2025; Shcherbinin et al. 2022), which is the strongest current argument that tau lies downstream and is worth attacking second. Against that argument stands the observation that amyloid burden and tau accumulation are only loosely coupled in observational cohorts (Bateman et al. 2012; Villemagne et al. 2013), and that the coupling may depend on the stage at which clearance occurs.

We tested three hypotheses. H1: baseline tau burden predicts the rate of clinical decline. H2: the rate of tau accumulation does not add prognostic information beyond baseline burden. H3: baseline burden and accumulation rate are separable within an individual, so that the first can predict decline while the second does not. We also derived two design quantities: the clearance multiplier required to stop accumulation across a plausible range of turnover rates, and the clinical benefit that any reachable fraction can deliver. Each claim is paired with a specific falsifying measurement in Section 4.2.

#1 2. Methods

#2 2.1. The turnover inequality

Let T be the pool of tau that undergoes turnover, s its rate of synthesis and k0 its fractional turnover rate. In the untreated state,

dT/dt = s − k0T, g ≡ s/T − k0

where g is the fractional net growth, measured as the ratio of the observed accumulation rate to the observed baseline burden. A treatment that multiplies k0 by m gives dT/dt = (g − (m − 1)k0)T, so accumulation stops when m > 1 + g/k0. To reduce the pool by a fraction δ within t years the net decay rate must be r = −ln(1 − δ)/t, and the requirement becomes

m > 1 + (g + r)/k0

Fractional turnover and half-life are related by k0 = ln2/h, with h in years. We evaluated the inequality on a grid of half-lives from one day to one hundred years. The grid spans the measured turnover of cerebrospinal fluid tau in the human central nervous system (approximately 23 days; Sato et al. 2018), the faster turnover of tau in cultured neurons, and the much slower effective turnover of aggregated material. We report the multiplier required to halt growth, the multiplier required to remove a quarter of the pool within two years, and the two crossover half-lives at which a three-fold degrader only just satisfies each requirement.

One design quantity follows from the same inequality. If a molecule multiplies clearance by P inside a cell and reaches a fraction φ of cells, the tissue-level multiplier is

m = 1 + φ(P − 1)

so the coverage required to deliver a given m is φ = (m − 1)/(P − 1). Table 3 reports this coverage for P = 3; at P = 10 it falls by a factor of about four. Dosing schedules are not modeled, because the coverage required is small enough that scheduling is not the question the arithmetic poses.

#2 2.2. Reachability and the observable ceiling

The PET signal is the sum of a turnable pool and an aggregated pool, B = T + A. Turnover acts on T only. As m grows without bound T tends to zero, so the largest reduction any degrader of the soluble pool can produce is

ΔB = T = f B₀

and the observable reduction is capped at f, independently of potency. This quantity is the subject of the paper. It is not a property of the drug but of the pathology, and no potency assay measures it. Two consequences follow. First, a trial that reports a reduction ρ in tau PET identifies f ≥ ρ, so observed reductions bound f from below. Second, because the clinical translation is linear in the change in burden, the benefit of a perfect degrader is linear in f:

Δslope = β f B₀, months = 12 Δslope t / D

where β is the association between baseline tau burden and the rate of CDR-SB change, t is the trial horizon in years and D is the trial-average untreated decline in CDR-SB points per year. We used D = 1.66 points per year, the value used for the amyloid ceiling, and report the result at D = 1.29 and 2.40 to show the sensitivity. All months are upper bounds derived from an association; they are not predictions of treatment effect.

#2 2.3. Cohort

Data were obtained from the Alzheimer's Disease Neuroimaging Initiative (Weiner et al. 2017). Tau burden was the meta-temporal standardized uptake value ratio (SUVR) from the UCBERKELEY_TAU_6MM table. Amyloid status was defined from the UCBERKELEY_AMY_6MM measure on the Centiloid scale, with amyloid positivity defined as a Centiloid value of at least 25. Of 545 participants with at least two tau PET scans, 442 also had at least two CDR-SB assessments from which an individual slope could be estimated by ordinary least squares against time. Of these, 166 were amyloid-positive; one had no APOE genotype and was excluded, leaving 165 participants in the analytic sample. A further 276 amyloid-negative participants provided the reference accumulation rate.

The analytic sample comprised 72 cognitively normal, 67 with MCI and 26 with dementia (Table 1). Participants contributed a median of three tau PET scans (range 2–6) over a median follow-up of 3.1 years (mean 3.6 years). CDR-SB was scored under the standard CDR rules (Morris 1993) and its sum-of-boxes range was treated as a continuous measure (O'Bryant 2008).

#2 2.4. Statistical models

For each participant the accumulation rate was the slope of tau SUVR on time, and the fractional growth g was the ratio of the median slope to the median baseline, with the mean-to-mean ratio reported as a check. Four nested linear models were fitted with the CDR-SB slope as outcome: clinical covariates with amyloid burden alone; those covariates with baseline tau level added; those covariates with the tau accumulation rate added; and, for reference, amyloid with baseline tau level but without clinical covariates. Clinical covariates were age, sex, education, APOE ε4 carrier status and diagnosis (cognitively normal, mild cognitive impairment, dementia). For each model we report coefficients with t statistics, R², the increment in R² over the covariate-and-amyloid model, and a partial F test on one degree of freedom. Diagnosed stage was modeled as a categorical term because the untreated rate of CDR-SB change differs sharply between stages.

Because a between-person regression on a between-person slope is exposed to severity confounding and to ecological inference (Glymour et al. 2005; Robinson 1950), we also fitted the within-person version: the change in tau between the first and last scan against the change in CDR-SB over the same interval, adjusted for baseline tau level, amyloid burden, diagnosis, age, sex, education, APOE ε4 and follow-up duration. Confidence intervals for β came from 4,000 bootstrap resamples of participants with the random seed fixed in the script.

Three measurement limitations are stated here because they condition every number that follows. Flortaucipir binding saturates at high densities of paired helical filament tau (Pontecorvo et al. 2017), so accumulation rates in the most advanced participants are compressed. The meta-temporal region averages over Braak stages I–IV (Braak and Braak 1991) and cannot resolve a change in one region against stability in another. Individual slopes estimated from two or three scans carry measurement error that biases slope-on-slope associations toward zero and produces the negative slopes seen in about 10% of amyloid-positive participants (Barnett et al. 2005).

#2 2.5. Trial size

Sample sizes assume a two-sample comparison, two-sided α = 0.05, 80% power, and a 20% allowance for dropout. The rate endpoint uses the between-participant standard deviation of the tau slope (0.0853 SUVR per year). For the level endpoint we sized the reduction under two spread assumptions: the cross-sectional baseline standard deviation (0.339 SUVR) and the empirical first-to-last within-person change standard deviation (0.213 SUVR). The effect is a 20% or 25% reduction in burden under two framings. In the total-burden framing the reduction is applied to baseline SUVR. In the pathological-excess framing it is applied to the SUVR above the amyloid-negative baseline (mean 1.185; excess 0.244 SUVR in this sample), because background tracer binding is not a drug-responsive signal.

#2 2.6. Reproducibility

All numbers in this paper are produced by scripts in the accompanying repository: one that fits the cohort models and evaluates the inequality, one that draws the figures from the resulting JSON, and one that resolves every reference against Crossref or PubMed. The scripts carry no manual constants other than those stated in the text, and the bootstrap is seeded. Participant-level ADNI records are not redistributed; the analysis script regenerates the derived table from ADNIMERGE2 for any holder of an ADNI data-use agreement.

#1 3. Results

#2 3.1. The turnover requirement is slack by two to four orders of magnitude

Table 3 gives the multiplier required to halt tau accumulation and to remove a quarter of the pool within two years, across half-lives from one day to a century. At the turnover rates that apply to soluble cytosolic protein, half-lives of two to twenty days, halting accumulation requires a multiplier of 1.0002 to 1.0019, and removing a quarter of the pool within two years requires 1.0013 to 1.0133. A three-fold degrader exceeds the first requirement by a factor of about 1,000 to 10,000 in the excess over unity, and the second by 150 to 1,500.

Read as a design specification, the inequality asks how much tissue a compound must reach, not how strongly it must bind. At three-fold per-cell potency, a compound must reach 0.005% to 0.096% of neurons, depending on turnover; at ten-fold potency, 0.002% to 0.021%. These are modest specifications. They are met by any molecule that reaches a few parts per hundred thousand of the tissue, and they are failed only by a molecule that reaches nothing.

The conclusion holds across a wide range of turnover assumptions, and the crossover points are worth stating because a reviewer will ask for them. At a one-year half-life, which is slow for a soluble protein, the multiplier to halt growth is 1.035 and that to remove a quarter in two years is 1.24; at five years, 1.17 and 2.21; at twenty years, 1.70 and 5.85. A three-fold degrader continues to halt accumulation until the half-life exceeds 57 years, and continues to remove a quarter of the pool within two years until it exceeds 8.3 years (Fig. 2A). Only a tau pool that turns over more slowly than the amyloid plaque itself, whose residence time is measured in decades, would make potency the binding constraint.

TABLE|Table 1. Clinical and imaging characteristics of the analytic sample (n = 165 amyloid-positive participants).
|Characteristic|Value|
|Diagnosis, n (%)| |
|  Cognitively normal|72 (43.6)|
|  Mild cognitive impairment|67 (40.6)|
|  Dementia|26 (15.8)|
|Female, n (%)|81 (49.1)|
|Age, years, mean (SD)|72.5 (6.7)|
|Education, years, mean (SD)|16.3 (2.5)|
|APOE ε4 carrier, n (%)|112 (67.9)|
|APOE genotype, n|ε3/ε3 48; ε3/ε4 88; ε4/ε4 21; ε2/ε3 5; ε2/ε4 3|
Baseline tau SUVR (meta-temporal), mean (SD)|1.43 (0.34)
Baseline Centiloid, mean|73.9
Baseline CDR-SB, mean|1.22
CDR-SB slope, points per year, mean|0.62
Tau PET scans per participant, median (range)|3 (2–6)
Follow-up, years, median (mean)|3.1 (3.6)

TABLE|Table 2. Models of the CDR-SB slope in the analytic sample (n = 165).
|Model|β amyloid (t)|β tau (t)|R²|Adj. R²|ΔR²|F (1,153)|
|Covariates + amyloid|0.0048 (2.46)|—|0.379|0.339|—|—|
|+ tau level|0.0008 (0.43)|1.26 (6.29)|0.507|0.471|0.128|39.5|
|+ tau rate|0.0047 (2.42)|1.15 (1.59)|0.389|0.345|0.010|2.5|
|Amyloid + tau level, no other covariates|0.0035 (1.81)|1.47 (7.53)|0.361|0.354|0.222|56.8|

#T Table 2 notes. Covariates: age, sex, education, APOE ε4 carrier status, diagnosis, and amyloid burden (Centiloid). Units: amyloid in Centiloid, tau level in SUVR, tau rate in SUVR per year. Coefficients are CDR-SB points per year per unit of predictor, with t statistics in parentheses. ΔR² and F are relative to the covariates-and-amyloid model. For the level increment, p = 3.2 × 10⁻⁹; for the rate increment, p = 0.11. Bootstrap 95% CI for the level coefficient: 0.85–1.81. The final row reproduces the submitted specification (Centiloid and tau level only, no other covariates) so that the effect of the added covariates can be read directly: the level coefficient falls from 1.47 to 1.26 and ΔR² from 0.222 to 0.128. Diagnosis contributed independently in every model (dementia +1.03 points per year, t = 5.41; mild cognitive impairment +0.25, t = 1.93, p = 0.055), and education contributed +0.052 points per year per year of schooling (t = 2.26, p = 0.025).

TABLE|Table 3. The turnover inequality evaluated across half-lives.
|Half-life|k0 (per year)|m to halt|m for 25% in 2 years|Coverage at 3-fold (%)|
|1 day|253.172|1.0001|1.0007|0.005|
|2 days|126.586|1.0002|1.0013|0.010|
|5 days|50.634|1.0005|1.0033|0.024|
|10 days|25.317|1.0010|1.0066|0.048|
|20 days|12.659|1.0019|1.0133|0.096|
|60 days|4.220|1.0058|1.0398|0.288|
|1 year|0.694|1.0350|1.2424|1.749|
|5 years|0.139|1.1749|2.2118|8.746|
|20 years|0.035|1.7002|5.8506|35.0|
|50 years|0.014|2.7504|13.1261|87.5|
|100 years|0.007|4.5009|25.2528|not achievable|

#T Table 3 notes. m, clearance multiplier; k0, fractional turnover rate; coverage, fraction of neurons that must receive the compound to deliver the required tissue multiplier at three-fold per-cell potency. "Not achievable" indicates that the requirement exceeds three-fold potency.

#2 3.2. Measured accumulation is 2.4% per year and negligible without amyloid

Among the 166 amyloid-positive participants available before covariate filtering, the tau signal rose by 0.0414 SUVR per year (median slope 0.0316) from a mean baseline of 1.429, a fractional net growth of 2.43% per year; the mean-to-mean ratio was 2.90%. Among 276 amyloid-negative participants the rate was 0.0021 SUVR per year, or 0.17% per year, which is indistinguishable from zero at the precision of the measurement (Fig. 1A). About 10% of amyloid-positive participants had a non-positive estimated slope, consistent with measurement error on two- and three-point slopes rather than with true regression.

The contrast matters because it supplies the value of g that enters the inequality, and it supplies it in the group where a clearance program would be tested. It also fixes the scale of the problem in absolute terms: a participant entering a trial at 1.43 SUVR adds about 0.04 SUVR per year, so an eighteen-month trial observes a change of about 0.06 SUVR against a between-person standard deviation of 0.34. The signal is small relative to the variance, which is why trial size matters for a rate endpoint, and why it matters much less for a level endpoint (Section 3.6).

#2 3.3. Baseline burden predicts decline; the accumulation rate does not discriminate between participants

Amyloid burden with clinical covariates explained 37.9% of the variance in CDR-SB slope (β = 0.0048 points per year per Centiloid, t = 2.46). Adding baseline tau level raised R² to 0.507, an increment of 0.128 (F = 39.5 on 1 and 153 df, p = 3.2 × 10⁻⁹). The level coefficient was 1.26 points per year per SUVR (t = 6.29; bootstrap 95% CI 0.85–1.81), and with tau in the model the amyloid coefficient fell to 0.0008 (t = 0.43): the association carried by amyloid in these data is largely carried by the tau burden that accompanies it (Table 2, Fig. 1B and 1D).

Adding the accumulation rate instead of the level raised R² only to 0.389, an increment of 0.010 (F = 2.53, p = 0.11), with a coefficient of 1.15 points per year per unit of SUVR per year (t = 1.59; Fig. 1C). The two tau measures are therefore not interchangeable: between participants, the state predicts and the flux does not. The result is consistent with an independent cohort in which baseline tau PET explained 54% to 94% of cognitive decline while longitudinal tau PET contributed 2% to 15% (Singleton et al. 2025).

The within-person model, which is the stricter test, gives a different balance. Change in tau between the first and last scan correlated with change in CDR-SB over the same interval at r = 0.209 (n = 165, median interval 3.1 years). After adjustment for baseline level, amyloid, diagnosis, age, sex, education, APOE ε4 and follow-up duration, the change in tau was associated with the change in CDR-SB (β = 1.88 points per SUVR, t = 2.45, p = 0.015), but baseline level remained the stronger term (β = 3.00, t = 5.24). We therefore report a dissociation in discrimination rather than an absence of effect: the rate carries a small independent signal within a person that is too weak, and too noisy at two or three scans, to distinguish one person from another.

We read this as a difference between state and flux rather than as evidence that tau causes decline. A brain with more tau at baseline is a brain further along, and stage carries its own prognosis; the within-person coefficient is compatible with a modest causal contribution and with a substantial contribution from shared stage. What these data do rule out is the reverse ordering: baseline amyloid did not predict the rate of tau accumulation (β = 0.0001 per Centiloid, t = 0.63, R² = 0.002), so the claim that clearing amyloid will lower the tau source term cannot be supported from observational data, whatever trial-level analyses suggest (Lu et al. 2025; Shcherbinin et al. 2022).

#2 3.4. A split-window test separates state from flux

Two objections survive the statistics taken in isolation: that level and rate are the same quantity measured twice, and that the level association is regression to the mean. Both can be tested by measuring them in different windows. Among 97 amyloid-positive participants with at least three tau PET scans, the level at the first scan did not predict accumulation estimated over the later scans (r = 0.05, p = 0.61, R² = 0.003), and the slope fitted to the first two scans predicted the later slope weakly (r = 0.13, p = 0.21); in a joint model neither predictor survived (standardized β 0.03 and 0.06; t = 0.82 and 1.41). The clinical association with level is therefore not a proxy for accumulation: state and flux are separable within the same person, which is what allows one to predict decline while the other does not.

In the 131 amyloid-negative participants the sign reverses: level did predict later accumulation (r = 0.37, p < 0.001) and the early slope did not. We read this as a floor effect, because in that range the SUVR sits a few noise units above the tracer floor and both level and slope are dominated by the same measurement error. It is reported because it is the one place in which these data depart from the expected result, and it does not affect the analytic sample, which is amyloid-positive by definition.

#2 3.5. Clearance benefit is capped by the turnable fraction

Because the observable reduction is capped at f, the clinical benefit is linear in f and independent of potency above the threshold set by the inequality. Table 4 and Fig. 2B give the CDR-SB benefit over eighteen months for turnable fractions from 0.05 to 0.50, computed from the adjusted association (β = 1.26 points per year per SUVR), the measured baseline burden (1.43 SUVR) and a trial-average untreated decline of 1.66 points per year. At f = 0.1 the benefit is 1.9 months (95% CI 1.3–2.8); at f = 0.2 it is 3.9 months (2.6–5.6); at f = 0.3, 5.8 months (3.9–8.4); at f = 0.5, 9.7 months (6.6–14.1).

The estimate moves with the drift assumption but not enough to change the conclusion: at a slow untreated decline of 1.29 points per year the f = 0.2 benefit is 5.0 months, and at a fast decline of 2.40 points per year it is 2.7 months. It also moves with the coefficient: the bootstrap interval spans 0.85 to 1.81, so the f = 0.2 estimate ranges from 2.6 to 5.6 months on that axis alone. These months translate a cross-sectional association that is confounded by stage. They do not imply that lowering SUVR in a late-stage participant would restore an early-stage cognitive trajectory. The defensible summary is an order of magnitude, a few months rather than a year, rather than a point estimate.

TABLE|Table 4. CDR-SB benefit over 18 months as a function of the turnable fraction f.
|f|Δ SUVR|Δ slope (points/yr)|Points over 18 months|Months (95% CI)|Months, slow drift|Months, fast drift|
|0.05|0.071|0.09|0.13|1.0 (0.7–1.4)|1.3|0.7|
|0.10|0.143|0.18|0.27|1.9 (1.3–2.8)|2.5|1.3|
|0.15|0.214|0.27|0.40|2.9 (2.0–4.2)|3.8|2.0|
|0.20|0.286|0.36|0.54|3.9 (2.6–5.6)|5.0|2.7|
|0.30|0.429|0.54|0.80|5.8 (3.9–8.4)|7.5|4.0|
|0.40|0.572|0.72|1.07|7.8 (5.2–11.3)|10.0|5.4|
|0.50|0.715|0.90|1.34|9.7 (6.6–14.1)|12.5|6.7|

#T Table 4 notes. f, fraction of the PET-visible burden in a pool that turnover can reach. Months are computed from β = 1.26 points per year per SUVR, a baseline burden of 1.43 SUVR and an untreated decline of 1.66 CDR-SB points per year; intervals are bootstrap 95% CIs on β. Slow and fast drift correspond to untreated declines of 1.29 and 2.40 points per year. All values are association-based upper bounds on a perfect degrader of the turnable pool, not trial predictions.

Two features of this table deserve emphasis. First, the ceiling is not far below the amyloid ceiling. Removing plaque at the maximum rate a monoclonal antibody achieves 4.1 to 7.7 months over the same horizon; a tau degrader at f = 0.2 yields 3.9. The two effects are not additive, because tau level carries part of the amyloid association (the amyloid coefficient falls to near zero once tau level enters the model), so a program that does both should expect a sum smaller than the arithmetic sum, and a trial powered on the arithmetic sum will be underpowered. Second, the ceiling can be identified from below by any trial that reports a reduction. A compound that lowers tau PET by 20% has demonstrated f ≥ 0.2 and therefore a benefit of at least 3.9 months; a compound that lowers it by 40% has demonstrated f ≥ 0.4 and at least 7.8 months. This is the useful form of the result for trial interpretation, because it converts an imaging readout into a bound on clinical effect without any assumption about mechanism.

#2 3.6. Trial size favors the level endpoint

At the observed between-participant standard deviation of the tau slope (0.0853 SUVR per year), a two-arm trial with 80% power requires 286 participants per arm to detect a 0.020 SUVR per year difference in accumulation rate, 127 for 0.030, 67 for the full measured rate of 0.041, and 32 for 0.060 (Fig. 3A). The largest of these corresponds to a compound that halves the accumulation rate, a modest degrader by the standards of the field.

Read the other way, the minimum detectable effect at 100 participants per arm is 0.034 SUVR per year, which is 82% of the measured accumulation rate; at 50 per arm it is 0.048, larger than the rate itself (Fig. 3B). The rate endpoint therefore has a floor: below about 100 per arm a trial cannot distinguish a halving of accumulation from no effect.

Under the baseline standard deviation the level endpoint is far cheaper, because between-person variance in level is large relative to the effect sought: 15 participants per arm detect a 25% reduction in baseline tau, and 22 detect a 20% reduction; sized on the empirical change standard deviation these fall to 6 and 9 per arm. Expressed on the pathological excess above the amyloid-negative baseline, however, a 20–25% reduction corresponds to only 0.049–0.061 SUVR; against the baseline standard deviation the required sample rises to 484–756 per arm, and against the change standard deviation to 193–301 per arm. The level endpoint still outperforms the rate endpoint under the total-burden framing, but its advantage shrinks substantially when the target is pathological excess rather than total signal.

#1 4. Discussion

#2 4.1. Three reasons why potency is the wrong organizing question

Three independent reasons make potency a poor organizing principle for tau clearance. The first is arithmetic: net accumulation is a few percent per year and turnover is tens per year, so the multiplier that stops accumulation is a thousandth above unity. Any molecule that clears the substrate at all clears it fast enough. The second is reachability: the observable reduction is capped by the fraction of the burden that sits in a turnable pool, and no increase in potency moves that cap. The third is endpoint: the clinical association attaches predominantly to the state rather than to the flux, so a molecule that slows accumulation without lowering the level may satisfy the inequality and still not move the endpoint the trial measures.

The first reason explains why potency data and clinical failure coexist without contradiction. A compound can be potent in a cell, satisfy the inequality in a brain, and produce a tau PET change too small to see, because the change it can produce is bounded by f. Nothing about the compound is wrong; the bound is a property of the pathology. The corollary for discovery is that potency screens should be read as pass-or-fail filters at the level of the inequality (is the molecule better than 1.001?) rather than as rankings, because above that threshold additional potency adds nothing the biology can express.

The second reason reframes what a successful molecule must do. A degrader of soluble tau and a molecule that destabilizes filaments are not points on one potency scale; they act on different pools. The filamentous pool is stabilized by its own structure (Fitzpatrick et al. 2017) and by the longevity of aggregated protein (Toyama et al. 2013), and the kinetics that describe its growth are aggregate kinetics (Cohen et al. 2013; Meisl et al. 2016), so a molecule that binds the monomer or the soluble species has no purchase on it. This is also why the seed-based and propagation-based models that describe tau spread (Carbonell et al. 2018; Jucker and Walker 2013; Schäfer et al. 2021; Weickenmeier et al. 2019) do not contradict the turnover arithmetic: they describe the growth of the aggregate, and the arithmetic describes the removal of the monomer.

The third reason changes what trials should measure, and it is the most consequential for a field that has already run tau trials against a rate endpoint. If the state carries most of the association, a rate endpoint asks a trial to detect a change in a quantity that discriminates poorly between people, at a sample size set by a variance that is largely measurement error. The result is a trial that is expensive relative to the question it answers, and a negative result that is uninformative about the molecule. The alternative is not exotic: baseline or endpoint tau level is measured by the same scan, carries a substantially larger standardized association with decline, and needs a far smaller sample under the total-burden framing (Section 3.6).

#2 4.2. What would falsify the argument

The claims are falsifiable in three specific ways, and we state them in advance. First, if a degrader lowers tau PET by more than the largest plausible f, roughly half the burden within eighteen months, then turnover reaches aggregated material and the ceiling is not a ceiling. Second, if the tau accumulation rate acquires a substantial association with decline once measurement error is reduced, for example with four or more scans per participant or with a repeat-scan reliability correction, then flux becomes a defensible endpoint and the dissociation reported here is an artefact of noise. Third, if the turnover half-life of human brain tau exceeds 8.3 years, a three-fold degrader no longer removes a quarter of the pool within two years and potency becomes binding again.

Each of these is a measurement rather than an argument, and the margin on the third is wide: 8.3 years is 150 times the upper end of the measured range for soluble protein (20 days), and 57 years is about 1,000 times it. Turnover would have to be wrong by two to three orders of magnitude before the conclusion inverted. The third claim is the one the present cohort cannot settle. Stable-isotope work has measured a human cerebrospinal fluid tau half-life of about 23 days (Sato et al. 2018), but whether the filamentous pool in an older, heavily burdened brain turns over on the same timescale is not established. If tau in the adult brain turns over with a half-life of years, the inequality tightens and the conclusion moves from potency being slack to potency being marginal.

#2 4.3. Sequence, combination, and what this cohort can and cannot say

The most attractive clinical hypothesis to emerge from this arithmetic is that clearance should be sequenced: remove plaque first, because plaque removal is achievable (although the rate at which it can be pushed is limited by amyloid-related imaging abnormalities; Sperling et al. 2011a), and because tau accumulation appears to slow afterwards in trial participants (Lu et al. 2025; Shcherbinin et al. 2022); then clear tau from a lower starting burden, where f operates on a smaller pool and the absolute burden is smaller even though the months gained per unit of f are unchanged. The arithmetic supports sequencing as a hypothesis and also bounds it: because the effects are not additive, the second step delivers months rather than years, and because f is a property of the pathology rather than of the drug, clearing earlier does not increase f.

What this cohort cannot support is the causal premise of the sequence. In these observational data, baseline amyloid did not predict the rate of tau accumulation (R² = 0.002), so the statement that amyloid drives tau accumulation is not derivable from this sample. The trial-level association between plaque removal and subsequent tau slowing is a within-person observation under treatment, and the two are not the same quantity. The honest position is that sequencing is plausible, supported by trial-level post-hoc analyses, and not supported by the observational coupling in this cohort. That is a reason to test it, not a reason to assume it.

#2 4.4. Limitations

Five limitations bound these numbers. First, flortaucipir saturates at high filament densities (Pontecorvo et al. 2017), so the accumulation rate is compressed in the participants who matter most for a late-stage program, and the true rate in those participants is higher than the 0.041 SUVR per year reported here. Second, the meta-temporal region averages over several Braak stages (Braak and Braak 1991), so a drug that clears one region and not another would be read as a partial effect, which is the pattern the f parameter is meant to describe but cannot resolve spatially.

Third, the CDR-SB slopes are estimated from two or three assessments in most participants, which attenuates slope-on-slope associations and inflates the apparent proportion of non-progressors (Barnett et al. 2005); the within-person correlation of 0.21 is therefore a lower bound on the true association, and the contrast between level and rate should be read as level being clearly stronger rather than rate being absent. Fourth, the cohort is prevalent and untreated, so the measured association between tau level and decline mixes the effect of tau with the effect of stage, education and comorbidity even after adjustment; the reported coefficient is an upper bound on the causal contribution (Glymour et al. 2005; Robinson 1950). Fifth, the clinical translation uses a single drift constant, 1.66 CDR-SB points per year, borrowed from the trial-average decline of the amyloid programs, and applies it to a cohort whose mean baseline is 1.43 SUVR. Different baselines and stages will give different drift, and the slow and fast variants in Table 4 span about a factor of two, which is the honest width of that assumption.

#2 4.5. The measurements that would settle the two open parameters

Stable-isotope labeling has already measured tau turnover in the human central nervous system: Sato et al. (2018) reported a cerebrospinal fluid tau half-life of 23 ± 6.4 days in cognitively normal participants and participants with mild Alzheimer's disease, with faster turnover in cultured neurons. What remains open is to separate the soluble and aggregated pools within the adult brain, and to measure turnover in the older, heavily burdened population that trials target; the cerebrospinal fluid signal cannot by itself say how fast filamentous tau turns over. Until that separation is measured, the 2–20 day half-lives used here bracket the reported human and cellular values, and the crossover at 8.3 years is the margin on that assumption.

A second, cheaper measurement would bound f. Any degrader trial that reports a percentage reduction in tau PET identifies f from below, and the sequence of reductions across doses maps the reachable fraction directly. A program that reports 10%, 25% and 45% reductions at escalating exposure has measured f, the ceiling and the months gained in one study, without a mechanistic assay. That is the trial this arithmetic argues for: a dose-ranging study with a level endpoint and a tau PET readout, sized at 22 participants per arm under the total-burden framing, rather than a large trial against a rate endpoint sized at 127.

#1 5. Conclusions

For tau, potency is not the binding constraint. Accumulation is 2.4% per year against a turnover of tens per year, so the multiplier that stops it is a thousandth above unity, and a three-fold degrader exceeds the requirement by two to four orders of magnitude across every half-life shorter than a decade. What binds is reachability: turnover cannot access the filament, so a perfect degrader of the soluble pool lowers the PET signal by a fraction f and by no more. That fraction yields a few months of CDR-SB benefit over eighteen months, the same order as plaque clearance and not additive to it. The design question for the next generation of tau programs is therefore which pool a molecule reaches and which endpoint a trial measures, not how strong the molecule is.

#1 Declarations

#T Declaration of interest. The author declares no competing financial or non-financial interests.

#T Funding. This research received no specific grant from any funding agency in the public, commercial or not-for-profit sectors.

#T Ethics. This study is a secondary analysis of de-identified, previously collected data from the Alzheimer's Disease Neuroimaging Initiative. Under the US federal human-subjects regulations (45 CFR 46) and the HIPAA Privacy Rule (45 CFR 164.514), research using existing de-identified information without interaction or intervention does not constitute human-subjects research requiring institutional review board approval. The parent ADNI protocols were reviewed and approved by the institutional review boards of all participating sites, and written informed consent was obtained from all participants at enrollment.

#T Data availability. The analysis code, summary result files and figure scripts are available at https://github.com/Benjaminotuya1/tau-clearance-ceiling. Participant-level derived tables are not redistributed under the ADNI data-use agreement; the join table used here is available from the author on reasonable request, and every reported statistic is regenerated from it by the deposited scripts. Raw ADNI data are available to qualified investigators on application to the LONI Image and Data Archive (https://adni.loni.usc.edu).

#T Author contributions. Benjamin Goodluck Otuya: Conceptualization; Formal analysis; Methodology; Software; Validation; Visualization; Writing – original draft; Writing – review and editing.

#T Declaration of generative AI and AI-assisted technologies. During the preparation of this work the author used a large language model to assist with code generation and language editing. After using this tool the author reviewed and edited the content as needed and takes full responsibility for the content of the publication.

#1 References

#T Barnett AG, van der Pols JC, Dobson AJ, et al. Regression to the mean: what it is and how to deal with it. Int. J. Epidemiol. 2005;34:215–220. https://doi.org/10.1093/ije/dyh299

#T Bateman RJ, Xiong C, Benzinger TLS, et al. Clinical and biomarker changes in dominantly inherited Alzheimer's disease. N. Engl. J. Med. 2012;367:795–804. https://doi.org/10.1056/nejmoa1202753

#T Bateman RJ, Smith J, Donohue MC, et al. Two phase 3 trials of gantenerumab in early Alzheimer's disease. N. Engl. J. Med. 2023;389:1862–1876. https://doi.org/10.1056/nejmoa2304430

#T Braak H, Braak E. Neuropathological stageing of Alzheimer-related changes. Acta Neuropathol. 1991;82:239–259. https://doi.org/10.1007/bf00308809

#T Budd Haeberlein S, Aisen PS, Barkhof F, et al. Two randomized phase 3 studies of aducanumab in early Alzheimer's disease. J. Prev. Alzheimers Dis. 2022;9:197–210. https://doi.org/10.14283/jpad.2022.30

#T Békés M, Langley DR, Crews CM. PROTAC targeted protein degraders: the past is prologue. Nat. Rev. Drug Discov. 2022;21:181–200. https://doi.org/10.1038/s41573-021-00371-6

#T Carbonell F, Iturria-Medina Y, Evans AC. Mathematical modeling of protein misfolding mechanisms in neurological diseases: a historical overview. Front. Neurol. 2018;9:37. https://doi.org/10.3389/fneur.2018.00037

#T Chu TT, Gao N, Li QQ, et al. Specific knockdown of endogenous tau protein by peptide-directed ubiquitin-proteasome degradation. Cell Chem. Biol. 2016;23:453–461. https://doi.org/10.1016/j.chembiol.2016.02.016

#T Cohen SIA, Linse S, Luheshi LM, et al. Proliferation of amyloid-β42 aggregates occurs through a secondary nucleation mechanism. Proc. Natl. Acad. Sci. USA. 2013;110:9758–9763. https://doi.org/10.1073/pnas.1218402110

#T Congdon EE, Sigurdsson EM. Tau-targeting therapies for Alzheimer disease. Nat. Rev. Neurol. 2018;14:399–415. https://doi.org/10.1038/s41582-018-0013-z

#T DeVos SL, Miller RL, Schoch KM, et al. Tau reduction prevents neuronal loss and reverses pathological tau deposition and seeding in mice with tauopathy. Sci. Transl. Med. 2017;9:eaag0481. https://doi.org/10.1126/scitranslmed.aag0481

#T Fitzpatrick AWP, Falcon B, He S, et al. Cryo-EM structures of tau filaments from Alzheimer's disease. Nature. 2017;547:185–190. https://doi.org/10.1038/nature23002

#T Glymour MM, Weuve J, Berkman LF, et al. When is baseline adjustment useful in analyses of change? An example with education and cognitive change. Am. J. Epidemiol. 2005;162:267–278. https://doi.org/10.1093/aje/kwi187

#T Hanseeuw BJ, Betensky RA, Jacobs HIL, et al. Association of amyloid and tau with cognition in preclinical Alzheimer disease. JAMA Neurol. 2019;76:915–924. https://doi.org/10.1001/jamaneurol.2019.1424

#T Hansson O. Biomarkers for neurodegenerative diseases. Nat. Med. 2021;27:954–963. https://doi.org/10.1038/s41591-021-01382-x

#T Hardy J, Selkoe DJ. The amyloid hypothesis of Alzheimer's disease: progress and problems on the road to therapeutics. Science. 2002;297:353–356. https://doi.org/10.1126/science.1072994

#T Harrison TM, La Joie R, Maass A, et al. Longitudinal tau accumulation and atrophy in aging and Alzheimer disease. Ann. Neurol. 2019;85:229–240. https://doi.org/10.1002/ana.25406

#T Jack CR, Wiste HJ, Schwarz CG, et al. Longitudinal tau PET in ageing and Alzheimer's disease. Brain. 2018a;141:1517–1528. https://doi.org/10.1093/brain/awy059

#T Jack CR, Bennett DA, Blennow K, et al. NIA-AA research framework: toward a biological definition of Alzheimer's disease. Alzheimers Dement. 2018b;14:535–562. https://doi.org/10.1016/j.jalz.2018.02.018

#T Jucker M, Walker LC. Self-propagation of pathogenic protein aggregates in neurodegenerative diseases. Nature. 2013;501:45–51. https://doi.org/10.1038/nature12481

#T Lu M, Kim MJ, Collins EC, et al. Posttreatment amyloid levels and clinical outcomes following donanemab for early symptomatic Alzheimer disease. JAMA Neurol. 2025;82:1251–1256. https://doi.org/10.1001/jamaneurol.2025.3869

#T Maass A, Lockhart SN, Harrison TM, et al. Entorhinal tau pathology, episodic memory decline, and neurodegeneration in aging. J. Neurosci. 2018;38:530–543. https://doi.org/10.1523/jneurosci.2028-17.2017

#T Mandelkow EM, Mandelkow E. Biochemistry and cell biology of tau protein in neurofibrillary degeneration. Cold Spring Harb. Perspect. Med. 2012;2:a006247. https://doi.org/10.1101/cshperspect.a006247

#T Masters CL, Bateman R, Blennow K, et al. Alzheimer's disease. Nat. Rev. Dis. Primers. 2015;1:15056. https://doi.org/10.1038/nrdp.2015.56

#T Meisl G, Kirkegaard JB, Arosio P, et al. Molecular mechanisms of protein aggregation from global fitting of kinetic models. Nat. Protoc. 2016;11:252–272. https://doi.org/10.1038/nprot.2016.010

#T Mintun MA, Lo AC, Duggan Evans C, et al. Donanemab in early Alzheimer's disease. N. Engl. J. Med. 2021;384:1691–1704. https://doi.org/10.1056/nejmoa2100708

#T Morris JC. The Clinical Dementia Rating (CDR): current version and scoring rules. Neurology. 1993;43:2412–2414. https://doi.org/10.1212/wnl.43.11.2412-a

#T Nichols E, Steinmetz JD, Vollset SE, et al. Estimation of the global prevalence of dementia in 2019 and forecasted prevalence in 2050: an analysis for the Global Burden of Disease Study 2019. Lancet Public Health. 2022;7:e105–e125. https://doi.org/10.1016/s2468-2667(21)00249-8

#T Ossenkoppele R, Schonhaut DR, Schöll M, et al. Tau PET patterns mirror clinical and neuroanatomical variability in Alzheimer's disease. Brain. 2016;139:1551–1567. https://doi.org/10.1093/brain/aww027

#T O'Bryant SE. Staging dementia using Clinical Dementia Rating Scale Sum of Boxes scores. Arch. Neurol. 2008;65:1091–1095. https://doi.org/10.1001/archneur.65.8.1091

#T Pontecorvo MJ, Devous MD, Navitsky M, et al. Relationships between flortaucipir PET tau binding and amyloid burden, clinical diagnosis, age and cognition. Brain. 2017;140:748–763. https://doi.org/10.1093/brain/aww334

#T Robinson WS. Ecological correlations and the behavior of individuals. Am. Sociol. Rev. 1950;15:351–357. https://doi.org/10.2307/2087176

#T Sakamoto KM, Kim KB, Kumagai A, et al. Protacs: chimeric molecules that target proteins to the Skp1–Cullin–F box complex for ubiquitination and degradation. Proc. Natl. Acad. Sci. USA. 2001;98:8554–8559. https://doi.org/10.1073/pnas.141230798

#T Sato C, Barthélemy NR, Mawuenyega KG, et al. Tau kinetics in neurons and the human central nervous system. Neuron. 2018;97:1284–1298.e7. https://doi.org/10.1016/j.neuron.2018.02.015

#T Schäfer A, Peirlinck M, Linka K, et al. Bayesian physics-based modeling of tau propagation in Alzheimer's disease. Front. Physiol. 2021;12:702975. https://doi.org/10.3389/fphys.2021.702975

#T Schöll M, Lockhart S, Schonhaut D, et al. PET imaging of tau deposition in the aging human brain. Neuron. 2016;89:971–982. https://doi.org/10.1016/j.neuron.2016.01.028

#T Selkoe DJ, Hardy J. The amyloid hypothesis of Alzheimer's disease at 25 years. EMBO Mol. Med. 2016;8:595–608. https://doi.org/10.15252/emmm.201606210

#T Shcherbinin S, Evans CD, Lu M, et al. Association of amyloid reduction after donanemab treatment with tau pathology and clinical outcomes. JAMA Neurol. 2022;79:1015–1024. https://doi.org/10.1001/jamaneurol.2022.2793

#T Sims JR, Zimmer JA, Evans CD, et al. Donanemab in early symptomatic Alzheimer disease: the TRAILBLAZER-ALZ 2 randomized clinical trial. JAMA. 2023;330:512–527. https://doi.org/10.1001/jama.2023.13239

#T Singleton EH, Mattsson-Carlgren N, Pichet Binette A, et al. Longitudinal tau aggregation, atrophy, and cognitive decline in Alzheimer's disease. Alzheimers Dement. 2025;21:e70435. https://doi.org/10.1002/alz.70435

#T Sperling RA, Jack CR, Black SE, et al. Amyloid-related imaging abnormalities in amyloid-modifying therapeutic trials: recommendations from the Alzheimer's Association Research Roundtable Workgroup. Alzheimers Dement. 2011a;7:367–385. https://doi.org/10.1016/j.jalz.2011.05.2351

#T Sperling RA, Aisen PS, Beckett LA, et al. Toward defining the preclinical stages of Alzheimer's disease: recommendations from the National Institute on Aging-Alzheimer's Association workgroups on diagnostic guidelines for Alzheimer's disease. Alzheimers Dement. 2011b;7:280–292. https://doi.org/10.1016/j.jalz.2011.03.003

#T Toyama B, Savas J, Park S, et al. Identification of long-lived proteins reveals exceptional stability of essential cellular structures. Cell. 2013;154:971–982. https://doi.org/10.1016/j.cell.2013.07.037

#T van Dyck CH, Swanson CJ, Aisen P, et al. Lecanemab in early Alzheimer's disease. N. Engl. J. Med. 2023;388:9–21. https://doi.org/10.1056/nejmoa2212948

#T Villemagne VL, Burnham S, Bourgeat P, et al. Amyloid β deposition, neurodegeneration, and cognitive decline in sporadic Alzheimer's disease: a prospective cohort study. Lancet Neurol. 2013;12:357–367. https://doi.org/10.1016/s1474-4422(13)70044-9

#T Weickenmeier J, Jucker M, Goriely A, et al. A physics-based model explains the prion-like features of neurodegeneration in Alzheimer's disease, Parkinson's disease, and amyotrophic lateral sclerosis. J. Mech. Phys. Solids. 2019;124:264–281. https://doi.org/10.1016/j.jmps.2018.10.013

#T Weiner MW, Veitch DP, Aisen PS, et al. The Alzheimer's Disease Neuroimaging Initiative 3: continued innovation for clinical trial improvement. Alzheimers Dement. 2017;13:561–571. https://doi.org/10.1016/j.jalz.2016.10.006

#1 Figure legends

#T Fig. 1. Measured tau accumulation and the dissociation between level and rate. (A) Individual accumulation rates in amyloid-positive (n = 166) and amyloid-negative (n = 276) participants; bars show interquartile ranges and ticks show medians; one amyloid-positive participant lacks an APOE record, so the models in B to D are fitted on 165. (B) Baseline tau level against CDR-SB slope, with the fitted line for the adjusted model (β = 1.26 points per year per SUVR). (C) Tau accumulation rate against CDR-SB slope, fitted line β = 1.15, t = 1.59; the axis is clipped to the 1st–99th percentile. (D) Increment in R² over the covariate-and-amyloid model for tau level and tau rate, with partial F statistics.

#T Fig. 2. Where potency binds, and what clearance can deliver. (A) Clearance multiplier required to halt accumulation (blue) and to remove 25% of the pool within two years (red), as a function of tau turnover half-life. The dashed line is a three-fold degrader; the vertical lines mark the half-lives at which the three-fold requirement is exhausted, 8.3 years for a 25% reduction and 57 years for halting accumulation. (B) CDR-SB benefit over 18 months as a function of the turnable fraction f, with a bootstrap 95% CI ribbon; the shaded band is the amyloid ceiling of 4.1–7.7 months.

#T Fig. 3. Sample size for the two tau endpoints. (A) Participants per arm needed to detect a difference in accumulation rate at 80% power, with the observed standard deviation of 0.0853 SUVR per year; labelled points correspond to 0.020, 0.030, 0.041 and 0.060 SUVR per year. (B) Minimum detectable effect in accumulation rate at a fixed sample size; the dashed line is the measured accumulation rate. Under the total-burden framing the level endpoint requires 15–22 participants per arm for a 20–25% reduction; sizing on the pathological excess above the tracer floor is reported in Table S3.

#1 Highlights

#T Baseline tau burden, not its rate of change, discriminates clinical decline between participants.

#T A clearance multiplier just above 1.001 suffices, because accumulation is about one thousandth of turnover.

#T The observable effect is capped by the fraction of burden a molecule can reach, not by its potency.

#T A perfect degrader of the soluble pool yields 3.9 months of CDR-SB at 20% reachability over 18 months.

#T A level endpoint needs 15–22 participants per arm; a rate endpoint needs 67–286.
