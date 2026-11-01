# Displaced from AI-exposed jobs: re-employment and earnings recovery before and after generative AI

*Paper 3 of the AI labor program. First full draft, 2026-10-28. Working paper; not peer reviewed.*

> **Not for publication until Michael Webb's permission.** Section 5.2 (other exposure
> measures), the Webb-robots row of the placebo treatments (section 4.1), the Webb sentences of the
> abstract and discussion, Table A3 and Figure 4 use Webb's patent-based exposure scores, which carry
> no licence (docs/permissions.md). The author is asking Webb for permission (decision of
> 2026-10-28). Until then those results may be shared for review but must not be published, nor
> the draft published with them. Every Webb-based passage carries the marker
> **[Webb: not for publication until permission]**.

Every number below is read from the committed outputs of the preregistered analysis
(`papers/p3_worker_race/analysis/`: `findings.yaml` for the frozen run, `findings_corrected.yaml`
for the author-approved corrections run, RESULTS.md, METHODS.md, FIGURES.md) and the frozen
preregistration (`preregistration/p3_worker_race.md`, tag `prereg-p3-v1`). Appendix M also reads
the dry-run outputs (`analysis/dryrun/`), the simulated-data test files, the decision log and the
commit history, each cited where used. Nothing was re-estimated for this draft. The power report
added after the freeze (the last part of section 9 and Appendix M.10) reads `analysis/power/`,
which is computed from the stored dry-run replications and the stored standard errors only. Units are percentage points (pp) per standard deviation (sd) of the
lost occupation's AI exposure unless stated.

---

## Abstract

Do workers who lose jobs in occupations exposed to generative AI find their way back as well as
other displaced workers, and did that change after ChatGPT? We use the CPS Displaced Worker
Supplements of 2018–2026 (5,961 displaced workers from 398 lost occupations; losses in 2015–2019
against 2023–2025) and a preregistered difference-in-differences in exposure intensity, frozen
before any outcome was read. Per standard deviation of exposure, the post-2022 change in the share
re-employed at survey is −1.5 pp (95% CI −5.0 to +1.9), in the share re-employed at or above
their lost real weekly wage −1.1 pp (−5.2 to +3.0), and in the share with a jobless spell over 26
weeks +1.5 pp (−3.2 to +6.1); Romano–Wolf p-values are 0.67–0.70. All three are *inconclusive*
under the preregistered rule: each interval contains zero and also reaches past the preregistered
margin of ±3 pp. The design could detect changes of about 5–9 pp with 80% power (5–7 pp at the
precision the data delivered), so the data rule out large changes in either direction but cannot
tell a 3 pp worsening from none. The
acceleration test (does the gap widen from one post-2022 loss cohort to the next?) is likewise
uninformative relative to ±3 pp per year. Robustness checks, alternative O\*NET-based exposure
measures, heterogeneity by age, education, sex and tenure, earnings quantiles and hazard models
point the same way. A patent-based exposure measure gives larger, negative estimates for
re-employment than the primary measure **[Webb: not for publication until permission]**. The causal reading rests on parallel
trends; allowing post-period departures as large as the largest pre-period one, the intervals
widen to about ±17–28 pp.

---

## 1. Introduction

**Question.** Generative AI arrived as a general-purpose technology whose capabilities improve
quickly. Whatever it does to the number of jobs, a central question for workers is whether those
who lose a job in an exposed occupation can get back to work, and back to their previous earning
power, as well as other displaced workers. This paper asks whether the recovery of displaced
workers from AI-exposed occupations changed after the release of ChatGPT on 30 November 2022, and
whether any change grows from one loss cohort to the next.

**Design.** We compare the exposure gradient of displaced workers' outcomes for job losses in
2015–2019 with the same gradient for losses in 2023–2025, within lost occupation and within
industry by loss year, in the CPS Displaced Worker Supplements (DWS) of January 2018 to January
2026. Exposure is Eloundou et al.'s human-rated β score for the lost occupation, fixed from task
content rated in 2023 and never updated with labour-market outcomes. The three confirmatory
outcomes are re-employment at the survey, the program's race outcome ρ (re-employed at or above
the worker's own real weekly earnings at the lost job) and a long jobless spell (not re-employed,
or re-employed only after more than 26 weeks). The sample, estimator, standard errors,
multiple-testing family, margin Δ = 3 pp and decision rule were frozen under a git tag before any
outcome was read; the code that reads outcomes refuses to run unless the frozen files are
unchanged.

**Results in one paragraph.** Per sd of exposure, the post-2022 change is −1.5 pp in
re-employment (90% CI −4.5 to +1.4; 95% −5.0 to +1.9; p 0.38; Romano–Wolf p 0.67), −1.1 pp in ρ
(90% −4.6 to +2.3; 95% −5.2 to +3.0; p 0.59; RW p 0.70) and +1.5 pp in long spells (90% −2.4 to
+5.4; 95% −3.2 to +6.1; p 0.53; RW p 0.70). In plain terms: for every 100 displaced workers, a
lost occupation one sd more exposed is associated after 2022 with 1.5 fewer re-employed, 1.1
fewer back at their old real wage, and 1.5 more with long spells, relative to the same gradient
before 2022, with 95% intervals that allow anything from about 5 fewer to 2 more re-employed. The
preregistered label is *inconclusive* for all three: no interval excludes zero after adjustment,
and none lies inside ±3 pp. The minimum detectable effects at 80% power were 5.1–5.4, 5.9–6.2 and
8.2–8.9 pp, stated before the run, so this was the expected outcome if the true change is small.
The pre-trend tests (p 0.89, 0.65, 0.48), placebo date and placebo treatments give no sign of a
differential trend, but the honest (Rambachan–Roth) intervals at the preregistered sensitivity
M̄ = 1 are wide (about −17 to +16 pp for re-employment). Among the secondary analyses, a
competing-risks model added in the corrections run, with no multiplicity family, suggests that
re-employed workers from more exposed occupations returned more often to their own occupation
(section 5.9).

**Contribution and relation to the literature.** The job-loss literature established that
displacement is costly and lasting: high-tenure workers who separate from distressed firms lose
earnings that "average 25 percent per year" for years (Jacobson, LaLonde and Sullivan 1993); for
men displaced in mass layoffs, the present value of the loss (5% discount rate, 20 years) is 1.4
years of pre-displacement earnings when unemployment is below 6% and 2.8 years above 8% (Davis and
von Wachter 2011); <!-- citation fix (author decision 2026-10-28, prior-art audit) --> losses come mostly through lower wages rather than
hours (Lachowska, Mas and Woodbury 2020) and nearly double in downturns (Schmieder, von Wachter and
Heining 2023); and the DWS itself shows low re-employment rates for displaced workers (Farber
2017). The early literature on generative AI asks about employment and earnings of workers who
*stay* in exposed jobs or enter them: young workers in the most exposed occupations lag their
counterfactual in payroll data (Brynjolfsson, Chandar and Chen, "Canaries in the Coal Mine?"),
while Danish administrative data rule out earnings and hours effects of chatbot adoption larger
than a few percent (Humlum and Vestergaard), and occupation-level CPS comparisons show no clear
disruption (Gimbel et al. 2025, Yale Budget Lab; Chen et al. 2025). The closest paper studies whether
AI-exposed displaced workers benefit from retraining (Hyman, Lahey, Ni and Pilossoph 2025), in
WIOA trainees with a selection-on-observables design. <!-- added (author decision 2026-10-28, follow-up search) --> Before generative AI, exposure to
technology already went with losses for incumbent workers: automation at Dutch firms raised
incumbents' separations, with a five-year loss of about 9% of one year's earnings, mainly through
fewer days worked (Bessen, Goos, Salomons and van den Berge 2025); exposure to labour-saving
technology, measured from patent text, lowered exposed workers' earnings, for "both blue- and
white-collar workers" (Kogan, Papanikolaou, Schmidt and Seegmiller 2023); and US workers who
started in an occupation that later shrank by at least 25% earned about 5% less over their careers
(Barth, Hoen, Kerr and Kerr 2026). Our question is whether the gradient by exposure *changed*
after 2022. As of 2026-10-28, we found no study that compares re-employment or earnings recovery
of displaced workers by AI exposure across the ChatGPT break (search record:
docs/research_notes/prior_art_followup_search.md, section 3). The closest planned work, a
California Policy Lab project on unemployment insurance claimants (Hyman, von Wachter, Moghadam
and Motghare), will "compare outcomes for unemployment insurance claimants from high AI exposure
occupations" with similar low-exposure claimants; its results are listed as forthcoming.

This paper contributes three things. (i) It measures the *recovery* of displaced workers, the
margin on which the job-loss literature finds the costs, against AI exposure fixed before 2022,
with the national DWS through the January 2026 wave. (ii) It is preregistered and frozen before
any outcome was read, with a stated margin, design-based power, and every preregistered result
reported, including the 18 corrections that brought the run back to its text; it therefore
reports an interval, not a search. (iii) It compares ten exposure measures in one family and
reports how far the answer depends on the measure. The headline is an interval, and its message
is what it rules out: after 2022, the recovery gap by exposure did not move by more than about
5 pp per sd of exposure in re-employment or keeping pace, in either direction.

**How to read this paper.** Every method in the preregistered analysis was fixed, and its code run
end to end on simulated data with a known truth (five analyses that had no code yet are the
exception; section 3.5), and the whole was then frozen under a git tag
(`prereg-p3-v1`, commit f42aef1, 2026-10-25), before any outcome in the real data was computed or
seen. This was done to prevent data torture: if methods are chosen after looking at results, the
choice can steer the findings toward whatever the analyst hoped or feared, and the reported
intervals no longer mean what they say. Three things came later and are labelled as such where
they appear: deviation 1 and the 18 post-run corrections (section 7), which bring the code back to
the frozen text and change no design; and the exploratory checks of section 6, which were designed
and tested on simulated data before their own runs but after the preregistered results had been
seen. Section 3.5 says, for each choice tested on simulated data, which candidates were tried,
the criterion fixed in advance, what was chosen and what failed or was dropped. **Appendix M**
holds the full record of that search: when each design and criterion was committed (with commit
hashes), the simulation settings (data-generating processes, replications, seeds), the results of
every scenario and candidate, passed or failed, with Monte Carlo spreads and run times; the first
dry run with the original H3 and why that H3 was replaced; the power calculation; the approaches
dropped; what the dry run did not catch; the simulated-data tests behind the two exploratory
checks of section 6.2; a list of what the rule asks for but the repository does not record; and
(M.10, added after the freeze and supplementary) the power report that the program's later rules
require, computed from the stored dry-run replications, the real standard errors and changes of
known size planted in the real outcomes.

---

## 2. Data

**Source.** IPUMS CPS January basic files with the Displaced Worker Supplement, waves 2018, 2020,
2022, 2024 and 2026 (IPUMS CPS v13.0, extract 2). The DWS asks people whether they lost a job in
the previous three calendar years, why, and about the lost job and what followed. It is a set of
repeated cross-sections, not a panel. IPUMS stores the January 2024 lost-job weekly earnings as
0.00 for everyone; they were taken from the Census public-use file and linked on household and
line identifiers (3,470 of 3,484 job losers link; decision of 2026-10-24).

**Sample.** BLS-defined displaced workers (`DWSTAT` 1: plant closing or move, insufficient work, or
position or shift abolished), age 20–64, a wage or salary lost job, loss year known and in
2015–2019 (pre) or 2023–2025 (post), lost occupation mapped to OCC2010 and scored by the primary
exposure measure. Losses in 2020–2021 (COVID) and 2022 (the survey does not give the month, and
ChatGPT was released on 30 November) are excluded from the primary sample and enter robustness
checks. The primary sample has **5,961 displaced workers in 398 lost occupations: 3,962 pre and
1,999 post.** Post-period losses come from the 2024 wave (2023 losses) and the 2026 wave
(2023–2025). After pyfixest's standard removal of singleton fixed-effect observations, the
estimation samples are 5,902 people in 340 occupations (re-employment), 4,623 in 318 (ρ) and 2,933
in 280 (long spell).

**Exposure.** The primary measure is Eloundou et al.'s human-rated β (GPTs-are-GPTs, commit
0471612), mapped from SOC to OCC2010 by OEWS May 2021 employment weights, and standardised to mean
0 and sd 1 across OCC2010 cells weighted by that employment, so the scale does not depend on who
is displaced. Eloundou et al.'s ratings describe what tasks involve and use no wage or employment
data; 98.9% of the rated task statements are word-for-word the same in O\*NET 26.1 (November 2021),
and the score recomputed on those tasks alone ranks occupations the same (Spearman ≥ 0.999).
Ten measures are compared (section 5.2): five other Eloundou variants and the pre-2022-task
recomputation; Felten–Raj–Seamans AIOE; the Brynjolfsson–Mitchell–Rock suitability for machine
learning (SML); and Webb's patent-based AI scores (v0.2 percentiles and v0.1)
**[Webb: not for publication until permission]**. Webb robot exposure, Autor–Dorn routine task intensity (RTI) and
AIOE serve as placebo treatments.

**Outcomes.** Earnings are deflated by CPI-U (NSA): lost-job earnings by the loss year's average,
current earnings by January of the survey year; both are capped at the lowest common nominal
top-code (2,884.61) before deflating.

| Outcome | Definition | Role |
|---|---|---|
| Employed at survey | `EMPSTAT` ∈ {10, 12} | H1 |
| ρ, kept pace | employed and real current weekly earnings ≥ real lost-job weekly earnings; 0 if not employed; missing if lost-job earnings are missing (21% of the sample) | H2 |
| Long jobless spell | 1 if not employed and never re-employed since the loss, or re-employed after more than 26 weeks; 0 if re-employed within 26 weeks; losses at least two calendar years before the survey only | H3 |
| Log replacement | log real current − log real lost weekly earnings, re-employed only | secondary |
| Re-employed full time | employed and usual hours ≥ 35 | secondary |
| Same occupation | employed and current OCC2010 = lost OCC2010 | secondary |
| Weeks without work | weeks, capped at 52, asked only of people re-employed since the loss | secondary |

Because H3 requires a loss at least two years before the survey, it has no 2025 cohort; its
post-period rests on 2023 and 2024 losses.

**Validation of the exposure measure.** Before any outcome was read, the author rated 150 O\*NET
tasks (two from each of 75 lost occupations, 25 per exposure tercile) blind to the scores, with
Eloundou et al.'s rubric. Agreement with the GPT-4 labels was 56.7% (Cohen's κ 0.27) and with the
human labels 60.7% (κ 0.36); for reference, Eloundou et al.'s own GPT-4 and human labels agree 64%
on the same items (κ 0.41). Across the 75 occupations, the author's β-equivalent has Spearman 0.56
with the primary score. Most disagreement lies between the rubric's E1 (the chatbot alone halves
the time) and E2 (software built on it would); the E0 boundary agrees closely.

---

## 3. Design and preregistration

### 3.1 Estimating equation

For displaced worker *i*, lost occupation *o*, loss year ℓ, lost major industry *k*, years since
loss *s* and state *r*:

```math
Y_i = \beta \,\bigl(E_{o(i)} \times \text{Post}_{\ell(i)}\bigr) + \alpha_{o(i)} + \gamma_{k(i)\,\ell(i)} + \delta_{s(i)} + \eta_{r(i)} + X_i'\theta + \varepsilon_i
```

with Post<sub>ℓ</sub> = 1[ℓ ≥ 2023], E<sub>o</sub> the standardised exposure of the lost occupation,
and X<sub>i</sub> pre-determined covariates entered as fixed effects (5-year age bins, sex, race
and Hispanic origin, four education groups, marital status, tenure bins at the lost job,
full-time at the lost job). Lost-occupation fixed effects absorb the exposure main effect;
industry × loss-year effects absorb industry shocks, including the 2022–23 rate rise and tech
layoffs. Binary outcomes use linear probability models, weighted by the DWS supplement weight.

**Estimand.** β is the change, from pre-2022 to post-2022 losses, in the gradient of displaced
workers' outcomes with respect to the exposure of the lost occupation. It is a difference in
exposure gradients among displaced workers. It is not the effect of being displaced, and not the
effect of AI on who is displaced.

**Identifying assumption.** Absent generative AI, the exposure gradient would have followed its
pre-2022 path within occupation and industry-by-year (parallel trends in exposure intensity). With
a continuous treatment and a common date, a causal-response reading of β also needs that workers at
different exposure levels do not select on gains (Callaway, Goodman-Bacon and Sant'Anna 2024); the
preregistration therefore asks for level effects by exposure tercile beside β.

### 3.2 Inference

Standard errors are CR3, clustered by lost occupation (treatment varies at that level); CR1 is
reported. Intervals and p-values use t(G − 1), with G the number of lost occupations after the
singleton drop (340, 318, 280). The wild cluster bootstrap was required only below 50 clusters;
the smallest cluster count in any estimate is 119 (a heterogeneity cell), so it never applied. R
`fixest` reproduces all three β to 10<sup>−12</sup> and the CR1 SEs
(`tests/crosscheck/test_p3_fixest.py`).

### 3.3 Hypotheses, margin, decision rule and multiple testing

All tests are two-sided; a gradient that worsens, improves or does not change is equally
reportable. For each of H1–H3, the preregistered rule (section 2 of the preregistration) is:

- *change detected* if the Romano–Wolf adjusted p < 0.05;
- *no change of practical size* if the 90% interval lies inside (−Δ, +Δ);
- *inconclusive* otherwise, "reported as such, not as 'no effect'".

**The margin Δ = 3 pp per sd** for all three outcomes (decision A2, kept by D1 when the dry run
showed MDEs of 5–6 pp; D3 for H3). The preregistration gives no external source for 3 pp; it is
the author's judgement of a practically meaningful change, fixed before any outcome was seen. The
same margin, per loss year, is the guard for the acceleration test.

**Families.** H1–H3 form the confirmatory family (Romano–Wolf step-down, 999 wild cluster
bootstrap draws on the weighted Frisch–Waugh–Lovell transform). Secondary families, each
Benjamini–Hochberg at 10%: the four secondary outcomes; heterogeneity (nine groups per outcome);
the exposure-measure comparison (10 measures × 3 outcomes); and acceleration (κ for the three
outcomes; author decision 2026-10-28). Analyses not in the preregistration are labelled
exploratory.

**Power, stated before the run** (preregistration section 12, from 501 simulated replications on
the real covariates, exposure, weights and missingness):

| Outcome | Δ | MDE at 80% power (simulated sd / worst-case sd) | Power at Δ | Power at 2Δ |
|---|---|---|---|---|
| H1 employed | 3 pp | 5.1 / 5.4 pp | 36–38% | 93% |
| H2 ρ | 3 pp | 5.9 / 6.2 pp | 25–31% | 81% |
| H3 long spell | 3 pp | 8.2 / 8.9 pp | 17% | 56% |
| κ (per loss year) | 3 pp | 5.0 (H1), 6.9 (H2), 15.6 (H3) pp | | |

The preregistration said in advance that, when the true change is zero, *no change of practical
size* was reached in 6% (H1) and 0% (H2, H3) of simulated samples, so *inconclusive* is the
expected label of a true null. **This design has low power at Δ.** It can rule out large changes,
not small ones.

### 3.4 Freezing and the two records

The preregistration, configuration and analysis code were tagged `prereg-p3-v1` (commit f42aef1)
on 2026-10-25 and run the same day; the outcome-reading loader and the runner refuse to run
without the tag and with any frozen file changed. Two records exist: the **frozen run** of
2026-10-25 (`findings.yaml`, with deviation 1 in `findings_deviation1.yaml`) and the
**corrections run** of 2026-10-28 (`findings_corrected.yaml`), which implements 18 places where the
frozen code departed from the frozen text, each as the text says (section 7). Results below come
from the corrections run; where the two differ, both are shown.

### 3.5 How the methods were chosen: what was tried on simulated data

**Fixed before the real data.** Every estimator, interval, check and decision rule of the
preregistered analysis was chosen, and its code run on outcomes simulated with a known truth,
before the preregistration was frozen under the tag `prereg-p3-v1` (commit f42aef1, 2026-10-25)
and before any real outcome was computed or seen. The exceptions are five preregistered analyses
that had no code at the freeze (Fine–Gray, upper-end censoring, Anderson–Rubin sets, Manski bounds
for log replacement, the A9 split): their text was fixed in advance, but their code and its
simulated-data tests were written in the corrections run, after the real data were seen
(Appendix M.6). The loader that reads outcomes refuses to run
without the tag. The point is to keep the findings from steering the methods (no data torture).
What was decided after the real data were seen is labelled: deviation 1 and the 18 corrections
(section 7) and the exploratory checks (section 6).

**The dry run.** The preregistration's pass criteria were committed before any simulation was run
(commit 721e11a, 2026-10-24): estimates recover the known β "within simulation error"; 95%
intervals cover within 93–97% over at least 500 replications; permuted exposure rejects at about
the nominal rate. Outcomes were simulated on the real sample's covariates, exposure, weights,
clusters and missingness, with true β of 0, ±Δ and +2Δ (the preregistration also lists −2Δ, which was not run before the
freeze; it was run late, on 2026-10-29, after the real data were seen, and gave coverage of
95.8–96.4%; Appendix M.2, late check L2) and with exposure permuted across
occupations (501 replications each), and later under two stress scenarios with shocks the fixed
effects do not absorb (504 each). The estimates recovered the known β, permuted exposure rejected
at 4.4–5.0%, and coverage was 95.0–97.6%; three of the 21 coverage cells (one standard, two stress)
lie slightly above the 97% bound, on the conservative side (Appendix M.2). The choices it informed:

| Choice | Candidates tried | Criterion fixed in advance | Chosen, and why | Failed or dropped |
|---|---|---|---|---|
| Standard errors of β | pyfixest CR3 (leave-one-cluster-out refits); a faster closed-form CR3 with the fixed effects partialled out once; CR1 alongside | 95% coverage 93–97% (§13, commit 721e11a) | pyfixest CR3: coverage 95.0–97.4% in the 15 standard cells and 95.2–97.6% under stress, slightly conservative | Closed-form CR3 dropped: its SEs were 12–17% below pyfixest's CR3, which re-absorbs the other fixed effects in each leave-one-out fit. Its coverage was not recorded. |
| Romano–Wolf with survey weights | pyfixest's wild bootstrap as is; the same on the weighted Frisch–Waugh–Lovell transform | the transform must reproduce the weighted β (estimator test) | the weighted FWL transform: β equal to the weighted fixed-effects β to 10<sup>−6</sup>, SEs within 5% | pyfixest's wild bootstrap does not take weights, so it could not be used directly |
| H3, the third confirmatory outcome | weeks without work (Δ = 2 weeks); a long-jobless-spell indicator (Δ = 3 pp) | none for this choice; D3 was decided on what the survey asks, not on the simulation | the long-jobless-spell indicator (D3), because the weeks question is asked only of people who worked again, so weeks measure a selected group | weeks without work, although its simulated power at its Δ was 93–94% against 17% for the new H3; kept as a secondary outcome with Lee-type bounds |
| Outcome variance for power | published BLS aggregates (planned in commit 721e11a); the simulated sd; the worst-case sd 0.5 | MDE at 80% power, 5% two-sided, without outcome data (§0, §12) | MDEs at the simulated and at the worst-case sd; the worst case needs no outside number and can only overstate the MDE | the BLS-aggregate variances |
| The margin Δ, once the MDEs were known | keep 3 pp; raise Δ to the MDE | what counts as practically meaningful is not set by the sample size (D1) | keep 3 pp and state in advance that a true null will usually be labelled inconclusive | raising Δ |
| Dependence the fixed effects miss | the five standard scenarios only; two stress scenarios added (occupation × post and occupation × loss-year shocks) | the same §13 criteria (the stress scenarios have no criterion of their own) | CR3 by lost occupation kept: null rejection 3.0–4.8% under stress | none failed |
| Lee-type bounds | Semenova's general routines; her `basic_lee_bound` within covariate cells with the project's own aggregation and cluster bootstrap | estimator tests with known effects | `basic_lee_bound` by cell: the bounds collapse to the truth without differential selection and bracket it with | the general routines, which drop the weights in the first stage and stop on a failed bootstrap draw |
| Duration model | sector × loss-year cells and occupation dummies; sector, loss-year and years-since dummies with SEs clustered by occupation | not recorded | the separate dummies | cells with no exit cause separation; the record does not say whether this was seen in the simulated run |

The Python–R cross-checks were also run on simulated outcomes: fixest reproduced β to six
decimals and the R occupation-frailty duration model agreed with the cloglog model.

**What still fails, stated plainly.** The design has 17–38% power at Δ and MDEs of 5–9 pp
(section 3.3): the simulation showed this before the freeze, and the margin was kept anyway. CR3
is slightly conservative: coverage reaches 97.6%, above the preregistered 93–97% band in three of
21 cells, and the null is rejected in 2.6–4.6% of samples (3.0–4.8% under stress). The simulated ρ
has a small bias of about −0.001 (4% of Δ), from clipping simulated probabilities. And the dry
run did not catch everything: its simulated ρ had no missing values, so the bug behind
deviation 1 passed, and the 18 departures of section 7 were found by a documentation pass after
the frozen run, not by the simulation.

**The exploratory checks of section 6.2** were designed and tested on simulated data before their
own runs, with planted problems of known size, but they were designed after the preregistered
results had been seen; that is why they are exploratory.

Appendix M gives the full record: the committed designs and criteria with their commits, the
data-generating processes, replications and seeds, every scenario's and candidate's results, run
times, and what is not recorded. Every method in the preregistered analysis was fixed before any
real outcome was read; what came after is labelled.

---

## 4. Results: confirmatory (H1–H3)

**Table 1. Confirmatory estimates (Romano–Wolf family).** β in pp per sd of exposure; CR3 SEs by
lost occupation; t(G − 1). Frozen and corrected runs agree to machine precision.

| Outcome | β | 90% CI | 95% CI | p | Romano–Wolf p | N | G | 90% CI vs ±Δ (3 pp) | MDE | Preregistered label |
|---|---|---|---|---|---|---|---|---|---|---|
| H1 employed at survey | −1.5 | [−4.5, 1.4] | [−5.0, 1.9] | 0.38 | 0.67 | 5,902 | 340 | contains 0; reaches below −3 | 5.1–5.4 | inconclusive |
| H2 ρ, kept pace with lost wage | −1.1 | [−4.6, 2.3] | [−5.2, 3.0] | 0.59 | 0.70 | 4,623 | 318 | contains 0; reaches below −3 | 5.9–6.2 | inconclusive |
| H3 long jobless spell | +1.5 | [−2.4, 5.4] | [−3.2, 6.1] | 0.53 | 0.70 | 2,933 | 280 | contains 0; reaches above +3 | 8.2–8.9 | inconclusive |

CR1 SEs are 10–13% smaller than CR3.

![Figure 1. H1–H3 and acceleration (κ − λ) with 50/90/95% intervals against ±3 pp.](../figures/p3_headline_margin-light.png)

*Figure 1 (`p3_headline_margin`).* Point estimates with nested 50/90/95% intervals; the grey band
is ±Δ. For κ − λ, the band is ±3 pp per loss year.

**What the intervals allow and rule out.** The signs point toward slightly worse outcomes for
workers from more exposed occupations after 2022 (fewer re-employed, fewer keeping pace, more long
spells), but each interval contains zero and each sign could be reversed within it.

- *Re-employment.* Per 100 displaced workers, a lost occupation one sd more exposed goes with 1.5
  fewer re-employed at the survey after 2022, relative to before. At 95%, the data allow from 5.0
  fewer to 1.9 more. A post-2022 penalty larger than about 5 per 100 per sd, or an advantage
  larger than about 2, is ruled out at that level; a penalty of 3 (Δ) is not.
- *Keeping pace (ρ).* 1.1 fewer per 100 back at or above their old real wage, 95% from 5.2 fewer
  to 3.0 more.
- *Long spells.* 1.5 more per 100 with spells over 26 weeks or no return, 95% from 3.2 fewer to
  6.1 more.

One sd is a large difference in exposure. Robustness item 9 measures the top against the bottom
exposure tercile directly: −4.8 pp in re-employment (95% −12.4 to +2.8), −0.5 pp in ρ (−10.5 to
+9.5) and +5.7 pp in long spells (−6.7 to +18.0). Between the least and the most exposed third of
lost occupations, then, the data allow anything from a 12-point fall to a 3-point rise in
re-employment per 100 workers.

**Labels.** All three are *inconclusive*. No interval lies inside ±3 pp, so none is labelled *no
change of practical size*; no Romano–Wolf p is below 0.05. As the preregistration states,
*inconclusive* is not evidence of no change: the intervals are the result.

### 4.1 Design checks

**Pre-trends.** The joint test of the four pre-period event-study terms (2015–2018, reference
2019) gives F = 0.28, 0.62 and 0.88 with p = 0.89, 0.65 and 0.48 (df (4, 339), (4, 317),
(4, 279); the frozen run used the pre-singleton counts, df (4, 397), (4, 380), (4, 354), with the
same p to two decimals). The preregistered gate (a pre-trend rejection at 5% together with an
M̄ = 1 interval that contains zero would make H1–H3 descriptive) was not triggered. Pre-trend
tests have low power and conditioning on passing them biases estimates (Roth 2022), so we do not
read the gate as confirming parallel trends; its power at this sample was not measured.

**Event study.** Post-period coefficients for re-employment alternate in sign: 2023 −3.7 (90% CI
−7.5 to +0.1; p 0.11), 2024 +7.9 (+2.8 to +12.9; p 0.01), 2025 −6.2 (−11.5 to −0.9; p 0.06). For ρ
and long spells no cohort has p < 0.1 (ρ: −4.5, +3.5, −2.8; long spell: +6.4, +0.8). Pre-period
coefficients range from −1.8 to +1.6 (re-employment), −3.4 to +2.3 (ρ) and −0.9 to +6.6 (long
spell). Table A1 lists them all. Single-cohort estimates are noisy (SEs of 2–5 pp per sd) and are
not tested as a family; the swing between 2024 and 2025 for re-employment is a feature to watch
in the next wave, not a finding.

![Figure 2. Event-study coefficients by loss year.](../figures/p3_event_study-light.png)

*Figure 2 (`p3_event_study`).* Reference year 2019; 2020–22 not in the sample; no 2025 term for
long spells.

**Honest intervals (Rambachan–Roth, relative magnitudes).** Target: the equal-weight average of
the post-period event-study coefficients (not β itself); 95% intervals, the level HonestDiD stores.

| M̄ | employed | ρ | long spell |
|---|---|---|---|
| original (exact parallel trends) | [−4.7, 3.4] | [−6.3, 3.8] | [−3.7, 10.8] |
| 0.5 | [−9.6, 8.4] | [−15.4, 12.0] | [−9.4, 18.3] |
| **1 (preregistered primary)** | **[−17.2, 16.1]** | **[−27.5, 23.8]** | **[−18.1, 27.9]** |
| 2 | [−33.0, 31.9] | [−51.7, 48.6] | [−37.2, 48.1] |

Under exact parallel trends the post-period average is compatible with changes of about −5 to +3
(re-employment), −6 to +4 (ρ) and −4 to +11 pp (long spell). If post-period departures from trend
can be as large as the largest pre-period one (M̄ = 1), the data are compatible with changes of
roughly ±17 to ±28 pp, many times Δ. The labels do not change (β's own interval already straddles
±3 pp), but the causal reading rests on parallel trends, and this is the robust companion the
economics standards require beside it (rule 3a: the pretest gate does not change the numbers, but
the causal reading depends on it).

![Figure 3. Rambachan–Roth 95% intervals by M̄.](../figures/p3_honestdid-light.png)

*Figure 3 (`p3_honestdid`).* 95% only; 50% and 90% would need a re-run (proposed, section 10).

**Placebo date.** A fake break at 2018 inside 2015–2019 gives −1.0 pp (95% −4.6 to +2.6; p 0.58),
−0.4 (−4.9 to +4.1; p 0.87) and +4.4 (−1.6 to +10.4; p 0.15).

**Placebo treatments** (no reason for a 2022 break in their gradient). **[Webb: not for
publication]** for the Webb robot rows.

| Placebo exposure | employed | ρ | long spell |
|---|---|---|---|
| Webb robots (v0.2 percentiles) **[Webb: until permission]** | +0.1 [−3.7, 4.0], p 0.94 | +1.4 [−2.5, 5.4], p 0.48 | −0.1 [−5.4, 5.2], p 0.97 |
| Autor–Dorn RTI | −1.0 [−4.8, 2.8], p 0.60 | −0.0 [−3.8, 3.8], p 0.99 | −1.7 [−9.5, 6.1], p 0.67 |
| Felten AIOE | −2.6 [−5.6, 0.5], p 0.11 | −2.0 [−6.0, 1.9], p 0.31 | +2.4 [−2.8, 7.6], p 0.37 |

(95% CIs.) AIOE correlates 0.88 with the primary measure across occupations, so it is a weak
placebo: its estimates resemble the primary ones, as expected of a measure that shares most of its
variation.

---

## 5. Results: secondary

### 5.1 Acceleration (A11; BH family over κ for the three outcomes)

If capability compounds faster than workers adjust, the exposure gap should widen from one
post-2022 loss cohort to the next. κ is the change in the gap per post-2022 loss year; λ is the
same slope within 2015–2019 and serves as its placebo; the preregistration reads κ as acceleration
only relative to λ. By author decision (2026-10-28) the BH family is κ, as frozen section 11 says;
κ − λ q-values are secondary numbers.

**Table 2. Acceleration, pp per loss year.**

| Outcome | κ | κ 90% CI | κ 95% CI | κ p | BH q (κ; family) | λ | κ − λ | κ − λ 90% CI | κ − λ 95% CI | κ − λ p | BH q (κ − λ) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| employed | +0.1 | [−2.8, 3.0] | [−3.4, 3.6] | 0.96 | 0.96 | +0.6 | −0.6 | [−3.8, 2.7] | [−4.5, 3.3] | 0.78 | 0.78 |
| ρ | +1.8 | [−1.2, 4.8] | [−1.8, 5.4] | 0.33 | 0.49 | +0.4 | +1.4 | [−2.0, 4.8] | [−2.6, 5.4] | 0.49 | 0.74 |
| long spell | −6.9 | [−15.9, 2.1] | [−17.7, 3.8] | 0.21 | 0.49 | +0.3 | −7.2 | [−16.0, 1.7] | [−17.7, 3.4] | 0.18 | 0.54 |

MDEs (design): 5.0, 6.9 and 15.6 pp per loss year. The long-spell κ rests on two cohorts (2023,
2024).

**Reading against the preregistered guard.** The guard says a κ whose test does not reject is not evidence
of no acceleration unless its interval lies inside ±Δ per year. The 90% interval of κ for
re-employment, [−2.83, 3.00], lies just inside ±3 pp per loss year (upper end 2.997); κ − λ, the
quantity the preregistration reads as acceleration, does not ([−3.8, 2.7]). None of the other
intervals lies inside ±3. So the data do not show the gap widening across post-2022 cohorts, and
they cannot exclude widening of 3 pp per year in ρ or in long spells. The point estimate for long
spells runs the other way (−7.2 pp per year: the gap in long spells narrowing), with an interval
from −16.0 to +1.7. The frozen record's text "no acceleration detected" was not a preregistered
label and is withdrawn.

### 5.2 Other exposure measures (BH family of 10 measures × 3 outcomes) — **[Webb: not for publication until permission]**

Preregistration section 8 asks for every measure in one table and one figure, and treats the
spread across measures as a finding. The frozen record called this family "not adjusted"; that was
wrong (section 7 makes it a BH family at 10%), and the corrections run adds the q-values. The
estimates are unchanged.

![Figure 4. Post-2022 change by exposure measure and placebo treatment.](../figures/p3_exposure_measures-light.png)

*Figure 4 (`p3_exposure_measures`).* **[Webb: not for publication until permission]** Includes Webb AI v0.2 and
v0.1 and Webb robots.

The six Eloundou variants (human and GPT-4 α, β, γ, and the pre-2022-task recomputation), AIOE
and SML agree with the primary measure: re-employment estimates from −0.4 to −2.9 pp, ρ from −2.0
to +0.6, long spell from −2.4 to +2.4, all with q ≥ 0.45 (Table A3). The pre-2022-task
recomputation, which uses only task text unchanged since 2021, gives −1.4, −1.2 and +1.5,
practically the primary estimates.

**Webb's patent-based AI scores give larger estimates** **[Webb: not for publication until permission]**:

| Measure | Outcome | β | 90% CI | 95% CI | p | BH q |
|---|---|---|---|---|---|---|
| Webb AI v0.2 (percentiles; Webb primary) | employed | −4.2 | [−7.2, −1.3] | [−7.8, −0.7] | 0.019 | 0.17 |
| | ρ | −4.2 | [−7.6, −0.8] | [−8.3, −0.2] | 0.041 | 0.25 |
| | long spell | +4.8 | [−0.3, 9.8] | [−1.3, 10.8] | 0.12 | 0.46 |
| Webb AI v0.1 | employed | −4.8 | [−7.3, −2.2] | [−7.8, −1.7] | 0.002 | 0.064 |
| | ρ | −4.3 | [−7.4, −1.2] | [−8.0, −0.6] | 0.022 | 0.17 |
| | long spell | +7.2 | [2.8, 11.5] | [2.0, 12.3] | 0.007 | 0.10 |

Per 100 displaced workers, a lost occupation one sd higher on Webb's v0.2 score goes with about 4
fewer re-employed and 4 fewer keeping pace after 2022; the 95% intervals exclude zero for both
(raw p), and reach from about −8 to −0.2 pp. After the preregistered BH adjustment across the 30
measure × outcome estimates, the q-values are 0.064–0.25 for the Webb rows with raw p < 0.05; the
only q below the family's 10% level is Webb v0.1 for re-employment (0.064), and v0.1 is the
version the preregistration reports beside the primary v0.2. Webb's AI score is almost uncorrelated
with the others on OCC2010 (Spearman 0.08 with Eloundou), which is why the preregistration treats
it as a separate construct rather than another measurement of the same exposure (section 9 reads
what that means).

### 5.3 Secondary outcomes (BH family of four)

| Outcome | β | 90% CI | 95% CI | p | BH q | N | G |
|---|---|---|---|---|---|---|---|
| log replacement (×100, ≈ %) | −0.5 | [−5.4, 4.4] | [−6.3, 5.3] | 0.87 | 0.87 | 3,288 | 280 |
| re-employed full time (pp) | −2.6 | [−6.2, 1.0] | [−6.9, 1.7] | 0.23 | 0.51 | 2,714 | 248 |
| same occupation (pp) | +1.5 | [−1.3, 4.3] | [−1.8, 4.9] | 0.37 | 0.51 | 5,902 | 340 |
| weeks without work (weeks) | +0.5 | [−0.5, 1.5] | [−0.6, 1.7] | 0.38 | 0.51 | 4,181 | 307 |

Among the re-employed, the post-2022 change in the exposure gradient of earnings replacement is
−0.5% per sd, with a 95% interval from about −6% to +5%: a post-2022 earnings penalty for
re-employed workers from more exposed occupations larger than about 6% per sd is ruled out at that
level, conditional on the selection discussed in section 5.7. Weeks without work among the
re-employed change by half a week per sd (95% −0.6 to +1.7 weeks). Unconditional quantile (RIF)
regressions of log replacement at the 25th, 50th and 75th percentiles give +0.2, +0.1 and +0.5
(95% CIs within ±7.0), so the distribution of replacement does not shift visibly at any of the
three points.

### 5.4 Level effects by exposure tercile and doubly robust contrasts

**Level effects** (tercile × post, equation (1) with T2 × Post and T3 × Post; bottom tercile the
reference; pp, 95% CIs): middle vs bottom +0.8 (−8.4 to +10.0) for re-employment, +0.9 (−9.7 to
+11.6) for ρ and −4.0 (−18.4 to +10.5) for long spells; top vs bottom −4.8 (−12.4 to +2.8), −0.5
(−10.5 to +9.5) and +5.7 (−6.7 to +18.0) (Table A4). These are the "level effects by bin" the continuous-treatment literature asks for; they
neither contradict the linear gradient nor test it sharply, given intervals of ±10 pp.

**DRDID (Sant'Anna–Zhao), tercile contrasts.** Section 5 of the preregistration names doubly
robust DiD on tercile contrasts as the secondary answer to compositional change. Covariates are
age, female, college and married (as run; author decision 2026-10-28); SEs are clustered by lost
occupation from the influence function. The top-vs-bottom contrast is in the frozen run (with only
DRDID's analytic SE); **the middle-vs-bottom contrast and the clustered SEs entered through the
corrections run** (section 7, correction 6).

| Contrast | Outcome | ATT (pp) | SE clustered (analytic) | 90% CI | 95% CI | p | N | G |
|---|---|---|---|---|---|---|---|---|
| middle vs bottom (corrections run) | employed | +9.6 | 4.2 (4.4) | [2.7, 16.6] | [1.3, 18.0] | 0.023 | 3,607 | 261 |
| | ρ | +5.0 | 5.5 (5.6) | [−4.1, 14.2] | [−5.9, 15.9] | 0.37 | 2,776 | 248 |
| | long spell | −7.4 | 7.4 (6.8) | [−19.6, 4.7] | [−21.9, 7.1] | 0.31 | 1,807 | 230 |
| top vs bottom | employed | +7.1 | 4.5 (5.0) | [−0.4, 14.5] | [−1.8, 16.0] | 0.12 | 4,376 | 292 |
| | ρ | +0.3 | 6.2 (6.3) | [−9.9, 10.5] | [−11.8, 12.4] | 0.96 | 3,435 | 278 |
| | long spell | −11.4 | 7.7 (7.5) | [−24.1, 1.4] | [−26.6, 3.8] | 0.14 | 2,176 | 256 |

**The DRDID contrasts point the other way from the fixed-effects tercile contrasts.** For
re-employment, top vs bottom is −4.8 pp with equation (1) and +7.1 pp with DRDID; middle vs bottom
is +0.8 and +9.6. The two estimators are not the same specification: equation (1) has lost-occupation,
industry × loss-year, years-since and state fixed effects and the full covariate set; DRDID, as
preregistered and run, conditions only on four covariates and has no occupation or industry-year
adjustment. The difference between the two is not itself estimated, and its intervals overlap
widely (top vs bottom: [−12.4, 2.8] and [−1.8, 16.0]). An exploratory check (section 6.2) finds that most of the
gap is already there between DRDID and a regression DiD with DRDID's own covariates on the same
sample (employment, top vs bottom: +7.1 against −4.2), and that the occupation and industry ×
loss-year effects move the regression estimate by about 1 pp more. A further exploratory
diagnostic (section 6.2) finds DRDID's sign already in its outcome-regression part. That part lets
the bottom tercile's college–non-college employment gap change between periods: among
bottom-tercile college graduates, employment fell 14 pp more than among non-graduates. We read the gap as a sign that
the tercile contrasts are sensitive to what is held fixed — consistent with the compositional change in
section 5.5 — and not as evidence for either sign. The middle-vs-bottom DRDID estimate for
re-employment is the only one of the six with a 95% interval excluding zero (p 0.023); it is one
of six contrasts in a secondary analysis with no preregistered multiplicity family.

### 5.5 Balance by exposure tercile × period

Who is displaced could change with exposure. By author decision (2026-10-28), the regression
contrasts (tercile × post, with the design's fixed effects except the covariate effects, weighted,
CR3) are primary and the weighted means table is beside them (Table A5).

| Covariate | middle vs bottom × post | p | top vs bottom × post | 90% CI (top) | p |
|---|---|---|---|---|---|
| age (years) | −0.61 | 0.59 | **−2.14** | [−3.82, −0.46] | 0.036 |
| female (pp) | +0.9 | 0.85 | +1.2 | [−5.9, 8.3] | 0.78 |
| college (pp) | −1.9 | 0.66 | −2.8 | [−9.2, 3.6] | 0.48 |
| married (pp) | +3.7 | 0.46 | −2.8 | [−10.1, 4.6] | 0.54 |
| tenure (years) | +0.46 | 0.45 | −0.41 | [−1.47, 0.64] | 0.52 |
| full-time at lost job (pp) | +6.1 | 0.09 | +3.6 | [−2.4, 9.7] | 0.32 |
| lost wage missing (pp) | −5.2 | 0.19 | −0.8 | [−7.9, 6.3] | 0.85 |

**Age.** Displaced workers from the most exposed third of lost occupations were about two years
younger after 2022, relative to the least exposed (−2.14 years; 90% CI −3.82 to −0.46). The
weighted mean age in the top tercile fell from 43.4 to 41.5, while it was 39.6 → 39.0 in the
bottom and 39.4 → 40.5 in the middle. The frozen run's continuous version gave −0.77 years per sd
(p 0.08). Age enters equation (1) through 5-year bins, so the main estimates adjust for it, but a
shift in who is displaced along unobserved lines that go with age (career stage, firm type) would
not be adjusted for. Younger displaced workers are re-employed at higher rates (long-tenured
displaced workers in January 2026: 72.9% at ages 25–54, 57.3% at 55–64; BLS USDL-26-1423), partly
because older workers leave the labour force; so residual age-related composition would push H1 and H3 toward better outcomes for the exposed after 2022, not worse; the direction of
any residual bias is not known. This is a limitation (section 8).

### 5.6 Heterogeneity (BH per outcome over nine groups; differences descriptive)

Within-group estimates (equation (1) in each group) for age 20–34, 35–54, 55–64; college, no
college; female, male; tenure ≥ 3, < 3. All BH q per outcome are ≥ 0.51 (across all 27, ≥ 0.99).
The largest within-group estimates are for ρ: ages 20–34 −6.6 pp (90% −13.5 to +0.3; 95% −14.8 to
+1.6; p 0.11; q 0.51), and tenure under 3 years −5.2 (90% −10.2 to −0.2; 95% −11.2 to +0.8; p 0.09;
q 0.51). Every within-group estimate is in Table A6.

Between-group differences are shown as **descriptive** (author decision 2026-10-28): five per
outcome (35–54 and 55–64 vs 20–34, college vs not, female vs male, tenure 3+ vs < 3). All 15 have
p ≥ 0.28 and BH q ≥ 0.93; the joint age tests give p 0.84, 0.81 and 0.56; the largest is long
spell, 55–64 vs 20–34, −7.7 pp (90% −19.6 to +4.1). The data therefore do not show the post-2022
gradient differing by age, education, sex or tenure, with intervals for the differences of about
±5 to ±12 pp.

### 5.7 Measurement error

**ORIV** (obviously related instrumental variables; Eloundou human β and SML instrument each
other). The two measures correlate 0.53, 0.52 and 0.53 across people in the three ORIV samples
(unweighted, as run; the DWSUPPWT-weighted correlations are 0.53, 0.52 and 0.53, differing in the
third decimal). First-stage F 76, 69, 72.

| Outcome | ORIV β (SE) | Anderson–Rubin 90% | Anderson–Rubin 95% |
|---|---|---|---|
| employed | −4.4 (2.6) | [−8.8, −0.1] | [−9.7, 0.8] |
| ρ | −0.9 (2.9) | [−5.7, 4.0] | [−6.6, 5.0] |
| long spell | −1.0 (3.6) | [−7.1, 5.0] | [−8.3, 6.1] |

If the two measures' errors are classical and independent, the ORIV estimate corrects β for
attenuation. For re-employment, that roughly triples it (−1.5 to −4.4; implied reliability 0.36);
for ρ and long spell the implied reliabilities fall outside [0, 1], which says the classical-error
model does not fit those outcomes. The AR sets are cluster-robust and bounded. The frozen run's
"correlation" (0.52) was of the measures × Post (zero in the pre-period) and is corrected.

**Tercile misclassification bounds** (Kane, Rouse and Staiger 1999; Black, Berger and Scott 2000; SML tercile as the
second report). For re-employment: OLS on one report −5.2 pp, OLS among the 58% whose two reports
agree −10.4, IV −12.9 (SE 9.5; first-stage F 20), so the bounds are [−12.9, −10.4] for the top-vs-
bottom contrast. ρ: [−5.6, −5.0]. Long spell: OLS and IV signs differ, so no bound is reported.
These bounds hold only if the two reports' errors are independent of each other and of the
outcome, and they carry the IV estimate's large sampling error (SE 9.5 pp), which the bounds
themselves do not show.

### 5.8 Selection on re-employment: Lee and Manski bounds

Earnings are observed only for the re-employed, so a change in who is re-employed can move
conditional earnings. **Lee-type bounds** (Semenova's generalised version with conditional
monotonicity on age × college cells; top vs bottom tercile; change post minus pre) cover only the
always-re-employed:

| Outcome | Bounds on the change | 95% confidence region |
|---|---|---|
| log replacement | [−0.27, 0.22] | [−0.37, 0.34] |
| weeks among the re-employed | [−1.3, 2.5] weeks | [−3.2, 4.4] |

For the always-re-employed, the post-2022 top-vs-bottom change in log replacement lies between
about −27% and +22%: wide, and centred near zero. The weeks bounds drop 247 people with a missing
selection indicator (section 8). <!-- added (author decision 2026-10-28, follow-up search) --> Lee-type bounds identify a total effect: Kroft, Mourifié and
Vayalinkal (2024) show that canonical Lee bounds combine "the within-layer causal effect of
treatment" with "a sorting effect reflecting outcome differences across layers". Semenova's
generalised bounds, used here, trim in the same way, so we read them the same way. For the
earnings part of ρ, re-employment in the own occupation or in another one is such a layer, and
exposed workers returned more often to their own occupation after 2022 (section 5.9). Part of any
change in these bounds may therefore be sorting across those layers. We did not compute
within-layer bounds.

**Manski worst-case bounds for log replacement** (corrections run; the frozen code computed
unweighted bounds on ρ instead, which are not preregistered). Weighted, on the Lee-bound sample (N
3,735, G 282), with the support of log replacement taken as its observed range, [−10.4, 6.4], and
Imbens–Manski intervals from 999 cluster-bootstrap draws. **The preregistration specified neither
the support nor the interval method**; both were accepted by the author on 2026-10-28. Top minus
bottom tercile: pre [−5.50, 5.63], post [−6.93, 6.91]; change [−12.55, 12.41] log points,
Imbens–Manski 95% [−13.1, 13.0]. Without assumptions about the non-re-employed, the bounds are
uninformative.

### 5.9 Duration and competing risks

**Grouped-duration hazard of re-employment** (complementary log-log on 4-week intervals up to 52
weeks; censoring at the lower end of the time since loss, as preregistered): coefficient on
E × Post −0.000 (90% −0.055 to +0.054; 95% −0.065 to +0.064; p 0.99; N 4,708; G 382); hazard ratio
1.00 (95% 0.94–1.07). The R frailty model with an occupation random intercept gives the same
(+0.001, SE 0.033). **Upper-end censoring** (preregistered sensitivity; corrections run): −0.026
(95% −0.094 to +0.042; p 0.45; N 5,700; G 394), hazard ratio 0.97 (0.91–1.04). The speed of return
to work does not change with exposure after 2022 by more than about 6–9% per sd in either
direction.

**Competing risks: same vs different occupation (Fine–Gray).** Preregistered in section 11, but the
frozen code had none; **it entered through the corrections run** (section 7, correction 2). Cause
is the OCC2010 of the current job, or of the last job for people not employed now; the 88
re-employed people with no recorded occupation (OCC2010 9999) are a third competing event (author
decision 2026-10-28). SEs clustered by lost occupation; the preregistration sets no multiplicity
family and no margin for these.

| Censoring | Cause | coef on E × Post | SHR | 90% CI (SHR) | 95% CI (SHR) | p | events |
|---|---|---|---|---|---|---|---|
| lower (preregistered) | same occupation | +0.185 | 1.20 | 1.07–1.35 | 1.05–1.38 | 0.008 | 1,203 |
| lower | different occupation | −0.123 | 0.88 | 0.82–0.96 | 0.80–0.97 | 0.012 | 2,728 |
| upper (sensitivity) | same occupation | +0.157 | 1.17 | 1.04–1.32 | 1.01–1.35 | 0.034 | 1,203 |
| upper | different occupation | −0.136 | 0.87 | 0.82–0.93 | 0.80–0.95 | 0.001 | 2,728 |

(SHR = subdistribution hazard ratio per sd of exposure; intervals are exp of the coefficient's
interval. N 4,708 lower, 5,700 upper; G 382, 394.)

After 2022, displaced workers from occupations one sd more exposed returned to their *own*
occupation at a subdistribution hazard about 20% higher (95% 5–38%) and moved to a *different*
occupation at one about 12% lower (3–20%), relative to the same gradient before 2022. The total
hazard of re-employment does not change (cloglog above), so this is a shift in where people go
back to work, not in whether or how fast. The secondary outcome "same occupation at survey" points
the same way (+1.5 pp; 95% −1.8 to +4.9). This is the clearest pattern in the secondary results;
it is one of several secondary estimates without a multiplicity correction, and it was computed
only in the corrections run, three days after the frozen run was seen, from code written to the
frozen text.

---

## 6. Results: exploratory

### 6.1 Automation vs augmentation (A9; exploratory only)

No pre-2022 measure separates automation from augmentation, so the preregistration made a split by
Eloundou et al.'s GPT-4 automation rubric (T0–T4, rated in 2023) exploratory. The code was written
in the corrections run. Lost occupations are split at the employment-weighted median of the
rubric (1.45), and equation (1) is estimated with E × Post × High.

| Outcome | β, low automation | β, high automation | high − low (90% CI; 95% CI; p) | N low / high | G |
|---|---|---|---|---|---|
| employed | +0.8 [−5.4, 7.0] | −3.3 [−10.3, 3.6] | −4.2 ([−15.9, 7.5]; [−18.1, 9.8]; 0.56) | 2,691 / 3,196 | 336 |
| ρ | −2.0 [−9.3, 5.3] | −0.1 [−6.6, 6.4] | +1.9 ([−10.0, 13.8]; [−12.3, 16.1]; 0.79) | 2,062 / 2,570 | 315 |
| long spell | −3.7 [−13.6, 6.3] | +6.0 [−3.6, 15.5] | +9.6 ([−8.2, 27.5]; [−11.6, 30.9]; 0.37) | 1,352 / 1,630 | 276 |

(Within-split β with 90% CIs.) The signs are those an automation story would predict for
re-employment and long spells (worse in high-automation occupations), but the differences have
95% intervals of ±14 to ±21 pp and say nothing at the scale of Δ.

### 6.2 Why do the DRDID and fixed-effects tercile contrasts differ? (exploratory)

Added by author decision of 2026-10-28 after the first draft, so it is **exploratory**: not
preregistered, and never a replacement for either preregistered estimate. The question is whether
the opposite signs in section 5.4 come from the lost-occupation and industry × loss-year
adjustment that only the fixed-effects version has.

**Design (fixed and tested on simulated data before the real run).** On DRDID's own samples
(terciles 1 and k, outcome observed; the same N and G as DRDID), weighted regression DiDs add
adjustment step by step:

- S0: no covariates;
- S1: DRDID's four covariates (age, female, college, married), the regression analogue of DRDID's
  adjustment;
- S2: S1 plus lost-occupation fixed effects;
- S3: S1 plus industry × loss-year fixed effects instead;
- S4: both;
- S5: the full fixed effects of equation (1).

All use CR3 by lost occupation and t(G − 1), with G after singletons. Code:
`src/ailabor/analysis/p3_explore_drdid.py` (tests: `tests/estimators/test_p3_explore_drdid.py`).
Run on 2026-10-28 at 22:01 UTC on one core in 165 s; output
`analysis/exploratory_drdid_fe.yaml` and `_meta.json`. The meta file records commit 2509204, whose
analysis code is identical to main's. Every row is reported. No difference between specifications
is tested, and none carries a verdict.

**Table 3. Exploratory: tercile contrasts by adjustment, against DRDID.** pp; β [90% CI].

| Contrast | Outcome | S0 none | S1 DRDID covariates | S2 + occupation FE | S3 + industry × year FE | S4 both | S5 equation (1) FE | DRDID ATT (stored) |
|---|---|---|---|---|---|---|---|---|
| middle vs bottom | employed | +4.2 [−2.0, 10.4] | +4.2 [−2.2, 10.5] | +0.4 [−6.3, 7.1] | +3.7 [−3.8, 11.2] | +1.3 [−6.8, 9.5] | +0.2 [−7.7, 8.1] | +9.6 [2.7, 16.6] |
| | ρ | +1.4 [−6.4, 9.2] | +2.3 [−5.2, 9.8] | +1.0 [−7.4, 9.5] | +1.2 [−7.3, 9.7] | +0.0 [−9.3, 9.4] | +1.1 [−8.7, 11.0] | +5.0 [−4.1, 14.2] |
| | long spell | −1.8 [−11.8, 8.2] | −2.9 [−13.0, 7.1] | −0.6 [−11.7, 10.5] | +0.0 [−11.7, 11.7] | −1.0 [−13.3, 11.4] | −3.3 [−16.5, 9.8] | −7.4 [−19.6, 4.7] |
| top vs bottom | employed | −3.3 [−8.3, 1.7] | −4.2 [−9.3, 0.8] | −5.8 [−10.8, −0.8] | −4.3 [−10.5, 2.0] | −5.0 [−11.6, 1.6] | −5.2 [−12.3, 1.8] | +7.1 [−0.4, 14.5] |
| | ρ | −1.7 [−8.5, 5.2] | −2.5 [−9.2, 4.2] | −4.0 [−11.4, 3.3] | −0.0 [−8.1, 8.1] | −2.0 [−10.3, 6.3] | −2.1 [−10.7, 6.6] | +0.3 [−9.9, 10.5] |
| | long spell | +3.0 [−6.2, 12.3] | +3.5 [−5.8, 12.9] | +6.3 [−3.5, 16.1] | +5.8 [−5.0, 16.6] | +6.2 [−4.9, 17.4] | +7.6 [−4.6, 19.8] | −11.4 [−24.1, 1.4] |

N by contrast and outcome (S0, S1, DRDID): 3,607, 2,776 and 1,807 (middle vs bottom), and 4,376,
3,435 and 2,176 (top vs bottom). The fixed-effect specifications lose a few dozen singleton
observations. All p-values and 95% intervals are in the yaml. S5 is estimated on the two-tercile
sample, so it is close to, but not the same as, the preregistered level effects, which are
estimated jointly on the full sample (top vs bottom −4.8, middle vs bottom +0.8 for employment).

**What the table shows (descriptive).**

- *Most of the gap is already there without the fixed effects.* For employment, top vs bottom,
  DRDID gives +7.1. The plain regression DiD gives −3.3, and adding DRDID's own covariates gives
  −4.2. That is a gap of about 11 pp, nearly four times Δ, between DRDID and a covariate-adjusted
  regression DiD on the same sample and covariates. Adding occupation and industry × loss-year
  effects then moves the estimate by about 1 pp (S1 −4.2 to S5 −5.2).
- *Long spells look the same.* Top vs bottom: DRDID −11.4, S1 +3.5, S5 +7.6. That is about 15 pp
  between DRDID and S1, and about 4 pp from S1 to S5.
- *Middle vs bottom employment is the one place both steps matter.* DRDID +9.6, S1 +4.2 (about
  5 pp apart), and the fixed effects then move S1 to S5 by another 4 pp (+0.2), mostly through the
  occupation effects (S2 +0.4).
- *ρ is close throughout.* DRDID differs from S1 by about 3 pp in both contrasts, and the fixed
  effects move S1 by about 1 pp or less.

The DRDID–S1 gap is larger than Δ in four of the six cells. The S1–S5 step is larger than Δ in two
(middle vs bottom employment, top vs bottom long spell). In this exploratory check, then, the sign
clash for employment and long spells comes mostly from the step between DRDID and a regression DiD
with the same covariates, not from the occupation or industry × loss-year adjustment. That points to
something in the DRDID estimator as run: its propensity-score reweighting and overlap across the
four groups of a repeated cross-section, or its outcome-regression component. This is a description
of where the numbers move. It is not a test, and it does not say which estimate is closer to the
truth.

**Diagnostic of DRDID's propensity scores, weights and components (exploratory, run).** The author
approved this next step on 2026-10-28. It measures; it adds no effect estimate beyond DRDID's own
estimators and the leave-out reruns below, and it reaches no verdict.

*Method.* The input is DRDID's own sample file (sha256 `0ecc268c…f818f5`), with DRDID's covariates,
survey weights and specification as run. Repeated cross-sections are used with the "improved"
estimator, whose propensity score comes from inverse probability tilting; controls with a score of
0.995 or more are trimmed. For each contrast and outcome the diagnostic records:

- propensity scores by group × period;
- control weights, survey weight × p/(1 − p), with their Kish effective sample size, (Σw)²/Σw²;
- DRDID's seven estimators for repeated cross-sections, side by side;
- the outcome-regression coefficients that DRDID fits in each group × period cell;
- DRDID reruns without the 1% and 5% of control observations that have the largest weight relative
  to their cell mean, and without each lost occupation in turn.

The code first reproduced all six stored DRDID ATTs exactly (difference 0), with the same N and G.
It was tested on simulated data with planted extreme weights, a planted occupation and a known
effect. Code: `R/p3_drdid_diagnostic.R`, runner `ailabor.analysis.p3_drdid_diag`, tests
`tests/estimators/test_p3_drdid_diagnostic.py`. Run on 2026-10-28 at commit 774b3e8, on one core in
92 s. Output: `analysis/exploratory_drdid_diagnostic.yaml` and `_meta.json`.

**Table 4. Exploratory: DRDID's estimators side by side, with S1.** ATT in pp (SE clustered by
lost occupation). "OR only" is the outcome regression with no propensity weights. "Not loc. eff."
is the variant without the local-efficiency terms. S1 is the regression DiD with DRDID's covariates
from Table 3.

| Contrast | Outcome | OR only | IPW normalized | IPW Horvitz–Thompson | DR trad. | DR trad. (not loc. eff.) | DR improved (as run) | DR improved (not loc. eff.) | S1 regression |
|---|---|---|---|---|---|---|---|---|---|
| middle vs bottom | employed | +9.4 (4.1) | +8.8 (4.5) | −8.9 (10.0) | +8.9 (4.3) | +8.8 (4.2) | +9.6 (4.2) | +9.7 (4.2) | +4.2 |
| | ρ | +5.2 (5.1) | +4.0 (5.9) | −0.7 (7.5) | +4.2 (5.3) | +4.2 (5.6) | +5.0 (5.5) | +4.8 (5.6) | +2.3 |
| | long spell | −5.0 (7.1) | −8.2 (8.6) | −14.3 (10.3) | −7.6 (7.5) | −8.5 (7.8) | −7.4 (7.4) | −7.9 (7.4) | −2.9 |
| top vs bottom | employed | +5.8 (4.3) | +10.2 (6.0) | −8.2 (11.7) | +8.2 (5.2) | +8.2 (5.3) | +7.1 (4.5) | +5.9 (4.5) | −4.2 |
| | ρ | +4.6 (6.0) | +0.2 (7.1) | −6.6 (9.1) | −2.3 (6.2) | −0.9 (6.4) | +0.3 (6.2) | +1.3 (6.2) | −2.5 |
| | long spell | −4.9 (7.5) | −18.3 (11.4) | −35.9 (21.0) | −15.9 (9.1) | −14.7 (9.6) | −11.4 (7.7) | −7.6 (7.7) | +3.5 |

**Table 5. Exploratory: overlap, weights and leave-out reruns of DRDID as run.** Scores are the
"improved" estimator's. ESS is the Kish effective sample size of the comparison (bottom-tercile)
cells, with survey weights × p/(1 − p); in brackets, with the survey weights alone. Reruns give
DRDID's ATT in pp.

| Contrast | Outcome | Score range | Share < 0.05 / > 0.95 | Control ESS pre / post | Max weight / cell mean (controls) | ATT without top 1% / 5% of control weights | Leave-one-occupation-out range (sign flips / G) |
|---|---|---|---|---|---|---|---|
| middle vs bottom | employed | 0.26–0.83 | 0 / 0 | 508 of 1,375 (1,021) / 184 of 647 (460) | 18 | +9.9 / +8.2 | +8.6 to +11.2 (0 / 261) |
| | ρ | 0.27–0.84 | 0 / 0 | 383 of 1,043 (771) / 131 of 480 (348) | 16 | +5.8 / +4.6 | +3.3 to +6.4 (0 / 248) |
| | long spell | 0.28–0.84 | 0 / 0 | 280 of 760 (562) / 56 of 212 (140) | 15 | −6.2 / +7.5 | −10.0 to −5.1 (0 / 230) |
| top vs bottom | employed | 0.19–0.94 | 0 / 0 | 266 of 1,375 (1,021) / 105 of 647 (460) | 24 | +0.9 / −2.3 | +5.6 to +8.7 (0 / 292) |
| | ρ | 0.20–0.95 | 0 / 0 | 190 of 1,043 (771) / 74 of 480 (348) | 23 | +4.6 / +2.7 | −1.4 to +2.2 (25 / 278) |
| | long spell | 0.21–0.95 | 0 / 0 | 153 of 760 (562) / 33 of 212 (140) | 21 | −2.9 / +13.8 | −14.0 to −9.5 (0 / 256) |

**What the diagnostic shows (descriptive).**

- *There are no extreme scores.* Every propensity score lies between 0.19 and 0.95, and none is
  trimmed. The four covariates separate the terciles only moderately.
- *The comparison group is heavily reweighted all the same.* The reweighting has to turn a
  comparison group that is 9–14% college graduates into one that looks like the top tercile, which
  is 56–65% college graduates. In the top-vs-bottom contrast this cuts the comparison cells' Kish
  ESS to 15–20% of their N, against 66–74% with the survey weights alone. In the post period
  that leaves 105 (employed), 74 (ρ) and 33 (long spell).
- *The sign is already in the outcome-regression part.* The outcome-regression-only estimator uses
  no propensity weights, yet it has DRDID's sign in all six cells (top vs bottom: employed +5.8,
  long spell −4.9, against S1's −4.2 and +3.5). Every doubly robust variant and the normalized IPW
  estimator share that sign for employment and long spells. The Horvitz–Thompson IPW estimator,
  whose weights are not normalized, has the opposite sign in both employment contrasts, with SEs of
  10–12 pp.
- *The outcome regression lets covariate effects change between periods; S1 does not.* DRDID fits
  the comparison group's outcome separately before and after 2022. Among bottom-tercile displaced
  workers, college graduates' employment fell 14.2 pp more than non-graduates' between the periods
  (post − pre coefficient −0.142, from 125 and 80 college-educated comparison workers). Their share
  of long spells rose 15.1 pp more. Evaluated at the top tercile's covariates, the fitted comparison
  change in employment is about −17 pp, against −3 pp at the comparison group's own covariates. S1
  holds each covariate's coefficient fixed across periods and groups, so this college-specific
  change does not enter it.
- *A few dozen heavily weighted comparison workers matter.* These workers are all college graduates;
  in the top 1%, nearly all are women. Dropping the top 1% of comparison weights (21 people) moves
  top-vs-bottom employment from +7.1 to +0.9, and dropping the top 5% (102 people) moves it to −2.3.
  For long spells the reruns give −2.9 and +13.8. In the middle-vs-bottom contrast, employment
  barely moves (+9.9, +8.2).
- *No single occupation drives the employment or long-spell estimates.* Leaving out one lost
  occupation at a time never changes their sign. Top-vs-bottom employment ranges from +5.6 to +8.7.
  ρ, whose ATT is +0.3, changes sign in 25 of 278 reruns.

Taken together, the opposite signs line up with how each estimator handles the college-educated
minority of the bottom tercile. DRDID assumes trends are parallel within covariate cells, and it
leans on these workers, through both its outcome regression and its weights, to stand in for the
mostly college-educated top tercile. Their employment fell more between the periods. S1 assumes one
common trend. This describes where the estimates differ. It does not test either assumption, and it
does not say which estimate is closer to the truth. The rows behind these statements are small: 80
college-educated comparison workers in the post period for employment, and 28 for long spells.

---

## 7. Deviations and corrections

**Deviation 1 (2026-10-25).** On reading the frozen output, robustness item 11 (bounds for the 21%
with no lost-job wage) turned out to have run on the rows with ρ observed, so it had nothing to fill
and repeated the main estimate. The code was fixed to use the whole primary sample, as the text
says. Frozen: −1.1 (both fills; a repeat of H2). Deviation 1 and corrections run: lower fill −1.0
(95% −4.3 to +2.3), upper fill −1.8 (−5.2 to +1.6), N 5,902.

**The 18 post-run corrections (2026-10-28, author-approved).** A documentation pass (METHODS.md
section 17) found 18 places where the frozen code, the records or the reports departed from the
frozen text. The author decided to correct the analysis **to the text**: each item implemented as
the text says, nothing else changed, the tag not moved and the frozen record kept. Full list:
METHODS.md sections 17–18; decisions in docs/decisions.md ("Paper 3, post-run corrections to the
preregistration", and the next entry, "author decisions on the corrections run's open questions").
Where the corrections change a reported number or add one:

| Item | Frozen run | Corrections run |
|---|---|---|
| H1–H3 | as Table 1 | identical to machine precision |
| BH families (secondary outcomes, measures, acceleration) | not computed; text said "not adjusted" | q-values computed (sections 5.1–5.3) |
| Cluster count for event-study F and κ − λ | pre-singleton G (398, 381, 355) | post-singleton G (340, 318, 280); p equal to two decimals |
| Acceleration label | "no acceleration detected" (text, not a preregistered label) | withdrawn; intervals, p, q stored |
| Robustness 1 (COVID years) | one pooled E × 2020–21 term: −1.3 / −1.4 / +1.2 | one term per year: −1.3 / −1.4 / +1.2 (differs in the second decimal) |
| Robustness 11 | repeat of H2 (bug) | as deviation 1 |
| DRDID | top vs bottom only, analytic SE; described as "top vs rest" | middle vs bottom added; SE clustered by occupation |
| ORIV | no Anderson–Rubin sets; "correlation" of measures × Post (0.52) | AR sets added; correlation of measures 0.53 / 0.52 / 0.53 |
| Balance | continuous E × Post (age −0.77 per sd, p 0.08) | tercile × post contrasts and means |
| Heterogeneity | within-group, BH per outcome | unchanged; differences added (descriptive) |
| Duration | lower-end censoring only | upper-end censoring and Fine–Gray added |
| Manski | unweighted bounds on ρ (not preregistered) | weighted bounds on log replacement |
| A9 automation split | no code | run, exploratory |
| Validation, tests, runner guard | statistics partly outside code; missing tests; guard did not cover build code | reproduced by code; tests added; guard extended |

**Author decisions on the open questions (2026-10-28).** Where the text was ambiguous, the
corrections run computed every version; the author then chose: the acceleration family is κ (κ − λ
secondary); heterogeneity as run (within-group, BH per outcome; differences descriptive; RIF on the
whole sample); balance contrasts primary, means beside; ORIV correlation unweighted; Manski support
and Imbens–Manski intervals accepted (not preregistered); DRDID as run; Fine–Gray with the 88
unrecorded occupations as a third event; the Lee-bounds gap and the missing nonlinear checks left as
run and disclosed (section 8).

**Errata.** The frozen preregistration still opens with "Status: approved text, not yet frozen", and
the decision log's A2 entry gives Δ for H3 as "2 weeks", which D3 replaced with 3 pp before the
freeze (E1, E2).

**Dry-run shortfalls and late checks.** These are not errata (errata are slips of text). Four
entries were recorded on 2026-10-29 by author decision on PR #84:

- **L1, coverage.** The dry-run record lists coverage under the 93–97% criterion without comment, but
  3 of 21 cells lie above the band: 0.9741 (null × long spell), 0.9702 (stress × ρ) and 0.9762
  (stress_plus × ρ), all on the conservative side (Appendix M.2).
- **L2, −2Δ.** Section 13 lists ±2Δ; only +2Δ was run before the freeze. −2Δ was run late, on
  2026-10-29, after the real data were seen, on simulated outcomes only: mean β̂ −0.0603, −0.0596 and
  −0.0609 against a truth of −0.06 (employed, ρ, long spell); coverage 0.9601, 0.9641 and 0.9581
  (Monte Carlo SEs 0.0087, 0.0083, 0.0090); rejection 0.9202, 0.8044 and 0.5649, beside +2Δ's
  0.9281, 0.8124 and 0.5589 (Appendix M.2). It changes no estimate.
- **L3, analyses coded after the freeze.** Fine–Gray competing risks, the upper-end censoring
  sensitivity, the Anderson–Rubin sets, the Manski bounds for log replacement and the A9 split had
  no code at the freeze; they were coded and tested on simulated data in the corrections run, after
  the real data were seen (Appendix M.6).
- **L4, DRDID diagnostic (exploratory).** Its outcome-regression coefficients and dropped-row
  profiles were added after an earlier, discarded real-data run of the diagnostic (Appendix M.8).

None changes the design or any preregistered result. They are listed in
`preregistration/errata/p3_worker_race.md`, in a section separate from the errata; the frozen file
is not edited.

**Reporting change.** Under the program's "size before significance" standard of 2026-10-26 (after
the freeze), results lead with estimates and intervals and the preregistered label is a column. No
frozen number or label changed.

---

## 8. Limitations

- **Power.** The design has 17–38% power at Δ = 3 pp and MDEs of 5–9 pp per sd (section 3.3); at
  the precision the data delivered, 25–40% and 5.0–6.6 pp (section 9, added after the freeze). It
  can rule out large changes; it cannot distinguish a change of Δ from none. Every confirmatory
  result is *inconclusive*, as the preregistration said a true null usually would be. The
  acceleration test has MDEs of 5–16 pp per loss year and rests, for long spells, on two cohorts.
- **Parallel trends.** The pre-trend tests have unknown, probably low, power at this sample. The
  Rambachan–Roth intervals at M̄ = 1 are ±17–28 pp; any causal reading depends on parallel trends.
- **Age imbalance.** Relative to the least exposed tercile, displaced workers from the most
  exposed tercile were about 2.1 years younger after 2022 (90% CI −3.8 to −0.5; section 5.5). Age
  is adjusted for in bins, but the shift signals that the displaced pool changed with exposure, and
  the DiD assumes a stable pool. The DRDID contrasts, which reweight on covariates, differ in sign
  from the fixed-effects tercile contrasts (section 5.4). An exploratory check (section 6.2)
  finds most of that gap between DRDID and a regression DiD with the same four covariates, not in
  the occupation or industry × loss-year adjustment. A diagnostic of DRDID (also exploratory,
  section 6.2) finds no extreme propensity scores. DRDID's sign is already in its
  outcome-regression part, which lets the comparison group's college–non-college gap change
  between periods. Its estimate leans on a few dozen heavily weighted college-educated comparison
  workers: without the top 5% of comparison weights, top-vs-bottom employment is −2.3 instead of
  +7.1.
- **Lee bounds for weeks drop 247 people.** The selection indicator for weeks among the re-employed
  (worked since the loss) is missing for 247 people who worked since the loss but are not employed
  now, so they are dropped from those bounds. Left as run (author decision 2026-10-28). The bounds
  for log replacement are not affected.
- **No nonlinear checks.** Section 5 of the preregistration allows nonlinear models with average
  marginal effects "only as secondary checks". No code was written and they are not reported (left
  as run, author decision 2026-10-28). With outcome shares away from 0 and 1 and a small β, linear
  probability and average marginal effects usually agree closely, but this is not shown here.
- **Manski bounds' support** is the observed range of log replacement in the sample, [−10.4, 6.4],
  which includes extreme ratios; the preregistration did not specify it. The bounds would be
  uninformative under any plausible support.
- **Exposure is measured with error.** The blinded validation gives κ 0.27–0.36 against the
  rubric's labels (64% raw agreement, κ 0.41, between Eloundou et al.'s own two label sets), and the
  measures disagree in what they say (section 5.2). ORIV suggests attenuation for re-employment, but
  the classical-error model fails for the other two outcomes.
- **Short post-period.** Losses through 2025, observed one to three years later. Effects that take
  longer, or that arrive with later capability, are outside this sample.
- **Labour-market tightness.** <!-- added (author decision 2026-10-28, follow-up search) --> In the DWS from 1990 to 2022, "a 1.0 percentage point increase
  in the mean annual unemployment rate at the time of displacement" raises the mean earnings loss
  of displaced workers "by about 1.4 percentage points" (Guo, Krolikowski and Yang 2023). For
  workers displaced in 2020 and re-employed by January 2022, the loss was 2.8% (standard error
  2.7%), which the authors relate to the tight recovery. The primary sample leaves out 2020–2022
  losses, and robustness item 1 gives the 2020–21 losses their own exposure × year terms, so those
  cohorts do not load onto β. But the pre-period (2015–2019 losses, some of them observed in the
  January 2022 wave) and the post-period (2023–2025 losses) can still differ in tightness at loss
  and at survey. Industry × loss-year effects absorb level shifts by industry, not an exposure
  gradient that varies with tightness. If the exposure gradient depends on tightness, that
  interaction loads onto E × Post. We have not estimated it: the results are already seen, and an
  added specification would be a forking path.
- **The estimand is narrow.** β is a difference in exposure gradients among the displaced. It does
  not measure whether AI raised or lowered displacement itself, and composition can move with
  exposure.
- **The secondary findings with small p** (Fine–Gray, DRDID middle vs bottom, Webb measures) come
  from analyses with no multiplicity family (Fine–Gray, DRDID) or with q-values mostly above 0.10
  (Webb), and two of them entered only through the corrections run.
- **Licensing.** The Webb-based results cannot be published without Webb's permission.

---


## 9. Discussion

Interpretation is written once, here, after all results. Each statement carries the
preregistered label where one exists, and uses Δ = 3 pp per sd as the yardstick of practical
size. *Inconclusive* is never read as "no effect".

**Confirmatory (labels: inconclusive, inconclusive, inconclusive).** Through 2025 job losses, the
recovery of displaced workers from AI-exposed occupations, relative to other displaced workers,
moved by an amount the data cannot distinguish from zero or from Δ. The intervals rule out a
post-2022 penalty larger than about 5 pp per sd in re-employment and ρ, and larger than about 6 pp
in long spells (95%); they rule out an advantage larger than about 2–3 pp in re-employment and ρ.
A worsening of Δ is inside every interval. The point estimates lean toward slightly worse
outcomes for the exposed, but a lean that size is what sampling noise produces routinely at these
SEs. Set against what the study could detect (the last part of this section), the three
*inconclusive* labels are what a change of Δ or less would usually produce here: at the precision
the data delivered, a true change of 3 pp per sd would have been flagged in only 25–40% of samples.

*Agrees and differs.* The aggregate DWS shows a large fall in earnings recovery between the
January 2024 and January 2026 waves: about 49% of re-employed full-time workers earned as much as
at the lost job, down from about 62% (BLS USDL-26-1423). Our estimate is consistent with that fall
**not being concentrated in AI-exposed occupations**: β for ρ is −1.1 pp per sd with a 95% upper
bound on the penalty of about 5 pp, small against a 13-point aggregate change. The comparison is
loose (BLS's measure is for full-time re-employed workers and its aggregate absorbs all industries
and the business cycle, which equation (1) removes through industry × loss-year effects), so this
is a statement about where the fall is not visibly located, not a decomposition. Relative to the
job-loss literature, which measures the cost of displacement itself in earnings (about 25% a year
for high-tenure workers, Jacobson, LaLonde and Sullivan 1993; 1.4 to 2.8 years of earnings for men displaced in mass layoffs, Davis
and von Wachter 2011), our estimand is different in kind: not the cost of losing a job but whether
that cost changed after 2022 with the exposure of the lost occupation. Among the re-employed, the
change in log replacement is −0.5% per sd (95% −6.3% to +5.3%), small next to those losses; the
units and samples differ, so this is post hoc context, not a test or a margin. The direction and size agree with
studies of incumbent workers that find small or no effects to date (Humlum and Vestergaard; the
Yale Budget Lab tracker; Chen et al. 2025, who find no detectable unemployment effect in CPS
occupation data). They differ in emphasis from the "canaries" evidence (Brynjolfsson, Chandar and
Chen), which finds employment of 22–25-year-olds in the most exposed occupations about 19% below
its counterfactual by mid-2026 (descriptive, not causal, by the authors' account). The two are not
in conflict: that paper measures entry and employment of young workers in exposed jobs; ours
measures the recovery of people already displaced, mostly older (mean age about 39–43). Our
within-group estimate for ages 20–34 is in that direction for ρ (−6.6 pp; 95% −14.8 to +1.6) but
the age differences are descriptive and the joint age test gives p 0.81 for ρ.

**Acceleration (secondary; no label).** The data do not show the gap widening from one post-2022
cohort to the next, and they cannot exclude widening of Δ per year in ρ or long spells; only κ for
re-employment has a 90% interval inside ±3 pp per year, and κ − λ does not. Program decision A11
framed this as the test of whether capability compounds faster than workers adjust. Three cohorts
observed one to three years after loss are not enough to answer it; the next DWS waves are. At the
precision achieved, the test could pick up a widening of about 4.5 pp per loss year in
re-employment or ρ, but in long spells only one of about 14 pp per year (the last part of this
section).

**Where workers go back to (secondary, corrections run).** The clearest secondary pattern is the
competing-risks result: after 2022, more exposed displaced workers who found work did so more
often in their old occupation (SHR 1.20 per sd, 95% 1.05–1.38) and less often in a new one (0.88,
0.80–0.97), with no change in the overall hazard. This differs from what a simple displacement
story predicts (exposed workers pushed out of their occupation) and from the finding of Hyman,
Lahey, Ni and Pilossoph that the post-2020 rise in training returns for high-exposure workers
comes mostly from moves into less exposed occupations; their sample is trainees, who choose to
retrain, while ours is all displaced workers. One reading is that exposed occupations still had
openings after 2022 and displaced workers returned to them; another is that switching became
harder. The design does not separate these, the result has no preregistered multiplicity family,
and it was computed three days after the frozen results were seen (though from code written to
the frozen text). Its occupational-mobility reading connects to the literature on occupation-specific
human capital (Kambourov and Manovskii 2009; Gathmann and Schönberg 2010), which implies that
staying in the occupation preserves earnings; the log-replacement estimate (−0.5% per sd, 95% −6.3%
to +5.3%) is consistent with that, but does not test it.

**Measures disagree (secondary).** **[Webb: not for publication until permission]** The six Eloundou variants,
AIOE and SML agree with the primary measure. Webb's patent-based AI scores give penalties of about
4–5 pp per sd in re-employment and ρ, with raw p from 0.002 to 0.04 and BH q from 0.064 to 0.25.
Webb's score is almost uncorrelated with Eloundou's (Spearman 0.08), measures exposure to AI as
patented before 2020 rather than to language models, and so is a different construct. The
literature has found that exposure measures built from different sources rank occupations
differently (Felten, Raj and Seamans 2021; Webb 2020; Brynjolfsson, Mitchell and Rock 2018;
Eloundou et al.); here that disagreement shows up in outcomes. We do not choose between them after
the fact: the primary measure was fixed in advance, and the Webb rows are secondary. ORIV, which
corrects for classical error using SML, roughly triples the primary re-employment estimate (−4.4,
AR 95% −9.7 to +0.8), which says measurement error could hide a penalty of Δ or more in
re-employment; but the classical-error model fails for ρ and long spells, so this is not a
general correction.

**Composition (secondary).** The displaced pool from the most exposed tercile got younger after
2022 relative to the least exposed (−2.1 years), and the DRDID contrasts, which reweight on four
covariates without occupation or industry-year effects, have the opposite sign from the
fixed-effects tercile contrasts for re-employment (+7.1 and +9.6 against −4.8 and +0.8). The
exploratory check of section 6.2 places most of that gap between DRDID and a covariate-adjusted
regression DiD on the same sample, not in the fixed effects. The exploratory diagnostic there
traces it to how the estimators treat the bottom tercile's small college-educated group, whose
employment fell more after 2022. DRDID lets that change stand in for the mostly college-educated
top tercile; the regression assumes one common trend. Equation
(1)'s fixed effects are the preregistered primary adjustment; the DRDID numbers say the tercile
comparisons are sensitive to what is held fixed, and the composition of the displaced pool is the
main threat to reading β causally (econometric standards, "repeated cross-section composition").

**What would change these conclusions.** More post-2022 cohorts (later DWS waves, under the
program's revisit policy with its fixed number of looks) would narrow the intervals and give the
acceleration test more than three cohorts; a design with administrative earnings would remove the
selection problem the bounds show to be large. Both are outside this preregistration.

### What size of change could this study have detected?

*Added after the freeze; supplementary.* The program adopted its power rules (econometric
standards, rules 9 and 10) on 2026-10-29, four days after the frozen run, so this part changes no
estimate, interval or label (docs/decisions.md, 2026-10-31). Every power number below comes from
standard errors (of the dry run or of the real data) or from effects planted in the real data, and
never from the study's own point estimates: power computed at the estimate itself ("observed
power") is not reported, because it adds nothing to the p-value. Appendix M.10 has the tables, and
Figure 6 the curves.

The study could detect changes of about 5 to 7 pp per sd of exposure, not changes of 3. From the
real standard errors alone, a two-sided test at 5% would have caught a true post-2022 change, four
times in five, if it were at least 5.0 pp in re-employment, 5.9 pp in keeping pace (ρ) and 6.6 pp
in long spells: 1.65, 1.96 and 2.21 times the margin Δ. That ignores the Romano–Wolf adjustment of
the test of record; at its strictest step (5%/3) the thresholds are 5.7, 6.8 and 7.7 pp. A true change of
exactly Δ would have been flagged in 40%, 30% and 25% of samples at 5% per test, and in 24%, 17%
and 13% at the strictest step. A true change of 2Δ would have been flagged in 92%, 82% and 72%. So
the three *inconclusive* labels do not mean that the gap held still. They mean that a change of about
5–7 pp or more would probably have been flagged, while a change of 3 pp could easily have been
missed; the 90% confidence intervals already say the same directly.

The other label, *no change of practical size*, was out of reach. It needs the whole 90%
confidence interval inside ±3 pp, a zone 2Δ wide, and the real 90% intervals are 1.94Δ, 2.30Δ and
2.59Δ wide. Even if the true change were exactly zero, re-employment would have earned that label
in about 4% of samples, and ρ and long spells never. To make the label likely (80%) under a true
zero, each standard error would have to be about 1.0 pp. If the variance falls in proportion to
1/N (an approximation), that takes roughly 3, 4 and 5 times as many displaced workers, spread
across periods and occupations like the current sample. Later DWS waves add only post-2022 losses, so they cannot get there on their own: the program's revisit
policy finds the label "not reachable" at the 2028 look as well (docs/revisit_policy.md).

The data were a little more precise than the frozen design assumed. The dry run's simulated
standard errors were 1.83, 2.12 and 2.91 pp, against 1.76, 2.09 and 2.36 pp in the real data, so
the achieved MDEs sit at or below the preregistered 5.1–5.4, 5.9–6.2 and 8.2–8.9 pp. The gain is
largest for long spells, where the simulated outcome was noisier than the real one.

A result that clears the bar at this precision tends to overstate the truth. If the true change
were Δ, the estimates that reached p < 0.05 would on average be 1.6, 1.8 and 2.0 times too large
(the exaggeration ratio of Gelman and Carlin 2014, from the real standard errors), and the dry run
gives the same picture (median ratios of 1.5, 1.7 and 2.1–2.3 among its detections at ±Δ). The risk of
a detected estimate having the wrong sign is small at Δ (under 1%) and grows to 2–5% at ½Δ. This
is a general caution for any estimate in this paper that stands out at this precision, secondary
ones included.

*Agrees and differs.* Ioannidis, Stanley and Doucouliagos (2017) survey 159 empirical economics
literatures and find a median statistical power of 18% or less, with significant results
"typically" exaggerated by a factor of two. Our power at Δ, 25–40%, is above that median but far
from the conventional 80%, and our exaggeration ratios at Δ (1.6–2.0) agree with their factor of
two. The yardsticks differ: they measure power against a meta-analytic estimate of the true
effect in each literature, while ours is set against a margin fixed before any outcome was seen.

The secondary tests have the same limits, and some much tighter ones. The acceleration test (κ,
Benjamini–Hochberg family at 10%) could detect a widening of 4.4 pp per loss year in
re-employment and 4.6 pp in ρ (1.47Δ and 1.53Δ per year), but only one of 13.6 pp in long spells
(4.5Δ), which rest on two post-2022 cohorts; κ − λ, the contrast the preregistration reads, needs 4.9, 5.1 and
13.3 pp. Among the four secondary outcomes, the MDEs at 10% per test are 7.4 log points for log
replacement, 5.5 pp for full-time re-employment, 4.2 pp for returning to the same occupation and
1.5 weeks for weeks without work; the preregistration gives these outcomes no margin. Within the
nine heterogeneity groups the MDEs run from 5.2 to 12.8 pp in re-employment, 6.1 to 14.0 pp in ρ
and 10.2 to 29.8 pp in long spells. The largest group estimate, −6.6 pp in ρ for ages 20–34,
lies well below that group's MDE of 10.4 pp: the group could reliably detect only changes about
1.6 times as large. For the eight other Eloundou-rubric, AIOE and SML exposure measures, the MDEs are 3.9–4.9 pp per sd
of the measure in re-employment, 4.5–5.3 pp in ρ and 6.0–9.5 pp in long spells.

Planting changes of known size in the real outcomes gives the same picture. In 500 draws,
exposure was shuffled across lost occupations, which sets the true change to zero while keeping
the real outcomes, missingness, weights and clusters; a change of known size was then planted by
flipping outcomes at random, and the frozen method was run on the result (design fixed by the
author on 2026-10-31 before the run; Appendix M.10). With nothing planted, the test flagged a
change in 4.0%, 3.2% and 4.2% of draws, close to its nominal 5%, so in the data's own noise and
dependence false alarms run at about the promised rate. A planted change of Δ was flagged in 42%,
39% and 20% of draws, and one of 2Δ in 97%, 93% and 63%. On average the estimates moved by the
planted amount (to within 0.06 pp), and the flagged estimates at Δ overstated the change by a
median factor of 1.4, 1.5 and 2.2. These rates sit near the curves from the real standard errors:
above them for re-employment and ρ and below for long spells, because with shuffled exposure the
standard errors were 1.58, 1.80 and 2.72 pp instead of 1.76, 2.09 and 2.36. The label *no change of
practical size* came up at a true zero in 20% of draws for re-employment, 3% for ρ and none for long
spells. Either way, a true change of Δ was more likely to go unflagged than flagged.

Two other parts of the rule need no new computation. The sensitivity analysis is the frozen
Rambachan–Roth grid of section 4.1. For any statement relative to ±3 pp its breakdown point is
already M̄ = 0, because even under exact parallel trends the 95% confidence interval for the average
post-period effect crosses −Δ or +Δ. And the chance that all three confirmatory tests flag a change
of Δ together is at most the smallest single-test power, 25% (13% at the strictest Romano–Wolf
step), so the family had little power at Δ; it was not computed further.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="../figures/p3_power-dark.png">
  <img alt="Figure 6. Probability of detecting a true post-2022 change, by size, from the real standard errors, with the dry run's detection rates and the rates for effects planted in the real data" src="../figures/p3_power-light.png" width="800">
</picture>

*Figure 6 (`p3_power`; added after the freeze, supplementary).* Probability that the two-sided
test flags a true change of a given size, from each confirmatory estimate's real CR3 standard error
and t(G − 1); strong line at 5% per test, faint line at 5%/3, the strictest Romano–Wolf step.
Circles: share of the stored dry-run replications with p < 0.05 at true changes of 0, ±Δ and ±2Δ,
with 95% Monte Carlo intervals; their standard errors were simulated. Diamonds (shifted right):
share of 500 draws with p < 0.05 when a change of 0, ½Δ, Δ, 1½Δ or 2Δ is planted in the real
outcomes with exposure shuffled across occupations. Dashed line: 80%; vertical line: MDE. Grey:
changes smaller than Δ = 3 pp.

---

## 10. Conclusion

Through 2025 job losses, workers displaced from occupations exposed to generative AI did not
recover visibly worse or better, relative to other displaced workers, than before 2022: per sd of
exposure, the change is −1.5 pp in re-employment, −1.1 pp in keeping pace with the lost wage and
+1.5 pp in long spells, all *inconclusive* under the preregistered rule. The intervals rule out
changes beyond about 5–6 pp in either direction but not a change of the 3 pp the preregistration
called practically meaningful, and the design had said in advance it would rarely be able to. The
gap shows no sign of widening across post-2022 cohorts at the scale the data can detect. Among
secondary results, exposed workers who returned to work did so more often in their own occupation,
and a patent-based exposure measure suggests larger penalties than the language-model measure the
analysis was built on **[Webb: not for publication until permission]**. The answer to "are displaced workers losing the race against AI?" is, for
now, that the national survey of displaced workers cannot see them losing by more than about five
points per sd of exposure, and cannot yet rule out that they are losing by three.

---

## References

Checked 2026-10-28 against primary sources (publisher or DOI landing pages via Crossref, NBER,
IDEAS/RePEc, BLS, the Budget Lab page), or, where noted, against the verified research notes in
docs/research_notes. Items marked [cite?] still need checking, with the reason given.

- Abadie, Alberto (2005). Semiparametric difference-in-differences estimators. *Review of Economic Studies* 72(1): 1–19. doi:10.1111/0034-6527.00321
- Autor, David H., and David Dorn (2013). The growth of low-skill service jobs and the polarization of the US labor market. *American Economic Review* 103(5): 1553–1597. doi:10.1257/aer.103.5.1553 (source of the task measures, ddorn.net file B1; the occ1990dd crosswalk A8 used for Webb's scores is credited on ddorn.net to Autor (2015, *JEP*) [cite?: not checked])
- Barth, Erling, Maria Forthun Hoen, Sari Pekkala Kerr, and William R. Kerr (2026). Declining occupations and career outcomes in the United States. NBER WP 35614, August 2026. <!-- added (author decision 2026-10-28, follow-up search) -->
- Benjamini, Yoav, and Yosef Hochberg (1995). Controlling the false discovery rate: a practical and powerful approach to multiple testing. *Journal of the Royal Statistical Society, Series B* 57(1): 289–300. doi:10.1111/j.2517-6161.1995.tb02031.x
- Bessen, James, Maarten Goos, Anna Salomons, and Wiljan van den Berge (2025). What happens to workers at firms that automate? *Review of Economics and Statistics* 107(1): 125–141. doi:10.1162/rest_a_01284 <!-- added (author decision 2026-10-28, follow-up search) -->
- Black, Dan A., Mark C. Berger, and Frank A. Scott (2000). Bounding parameter estimates with nonclassical measurement error. *Journal of the American Statistical Association* 95(451): 739–748. doi:10.1080/01621459.2000.10474262
- Brynjolfsson, Chandar and Chen. Canaries in the coal mine? Stanford Digital Economy Lab (Aug 2025, revised 12 Aug 2026). Figures cited with their basis: 19% below counterfactual (June 2026 data, descriptive), 15% at the July 2025 vintage. (research notes, [V-primary])
- Brynjolfsson, Mitchell and Rock (2018). *AEA Papers and Proceedings* 108: 43–47. (research notes)
- Bureau of Labor Statistics (2024). Worker Displacement: 2021–2023. USDL-24-1777, 29 August 2024.
- Bureau of Labor Statistics (2026). Worker Displacement: 2023–25. USDL-26-1423, 27 August 2026.
- Callaway, Goodman-Bacon and Sant'Anna (2024). Difference-in-differences with a continuous treatment. NBER WP 32117 (not yet in a journal, checked 2026-10-28; research notes).
- Chen, Kane, Kozlowski, Kunievsky and Evans (2025). The (short-term) effects of large language models on unemployment and earnings. arXiv 2509.15510. (research notes)
- Davis, Steven J., and Till von Wachter (2011). Recessions and the costs of job loss. *Brookings Papers on Economic Activity* 2011(2): 1–72. doi:10.1353/eca.2011.0016
- Eloundou, Tyna, Sam Manning, Pamela Mishkin, and Daniel Rock (2024). GPTs are GPTs: labor market impact potential of LLMs. *Science* 384(6702): 1306–1308. doi:10.1126/science.adj0998. Working version: GPTs are GPTs: an early look at the labor market impact potential of large language models, arXiv 2303.10130 (2023; rubric from v5).
- Farber, Henry S. (2017). Employment, hours, and earnings consequences of job loss: US evidence from the Displaced Workers Survey. *Journal of Labor Economics* 35(S1): S235–S272. doi:10.1086/692353
- Felten, Raj and Seamans (2021). Occupational, industry, and geographic exposure to artificial intelligence. *Strategic Management Journal* 42(12): 2195–2217. (research notes)
- Fine, Jason P., and Robert J. Gray (1999). A proportional hazards model for the subdistribution of a competing risk. *Journal of the American Statistical Association* 94(446): 496–509. doi:10.1080/01621459.1999.10474144
- Firpo, Sergio, Nicole M. Fortin, and Thomas Lemieux (2009). Unconditional quantile regressions. *Econometrica* 77(3): 953–973. doi:10.3982/ECTA6822
- Gathmann, Christina, and Uta Schönberg (2010). How general is human capital? A task-based approach. *Journal of Labor Economics* 28(1): 1–49. doi:10.1086/649786
- Gelman, Andrew, and John Carlin (2014). Beyond power calculations: assessing type S (sign) and type M (magnitude) errors. *Perspectives on Psychological Science* 9(6): 641–651. doi:10.1177/1745691614551642 <!-- added 2026-10-31 (post-freeze power report); checked on Crossref -->
- Gillen, Ben, Erik Snowberg, and Leeat Yariv (2019). Experimenting with measurement error: techniques with applications to the Caltech Cohort Study. *Journal of Political Economy* 127(4): 1826–1863. doi:10.1086/701681
- Gimbel, Martha, Molly Kinder, Joshua Kendall, and Maddie Lee (2025). Evaluating the impact of AI on the labor market: current state of affairs. The Budget Lab at Yale, 1 October 2025.
- Guo, Angela W., Pawel M. Krolikowski, and Meifeng Yang (2023). Job loss consequences and the pandemic recession. Federal Reserve Bank of Cleveland *Economic Commentary* 2023-02, 3 February 2023. doi:10.26509/frbc-ec-202302 <!-- added (author decision 2026-10-28, follow-up search) -->
- Humlum, Anders, and Emilie Vestergaard (2025). NBER WP 33777 (May 2025); first circulated as "Large language models, small labor market effects" (BFI WP 2025-56), now titled "Still waters, rapid currents: early labor market transformation under generative AI" on the NBER page. Magnitudes cited by version: effects above 1–2% ruled out (2025 version), about 2% (2026 version). [cite?: the 2026 version's magnitude rests on the research notes]
- Hyman, Benjamin G., Benjamin Lahey, Karen Ni, and Laura Pilossoph (2025). How retrainable are AI-exposed workers? NBER WP 34174, August 2025, revised August 2026. <!-- citation fix (author decision 2026-10-28, prior-art audit) -->
- Hyman, Benjamin, Till von Wachter, Roozbeh Moghadam, and Swapnil Motghare. AI and the future of work: the labor market impacts of AI. California Policy Lab research project; results "Forthcoming" (project page read 2026-10-28): https://capolicylab.org/topics/labor/ai-and-the-future-of-work-the-labor-market-impacts-of-ai/ <!-- added (author decision 2026-10-28, follow-up search) -->
- Imbens, Guido W., and Charles F. Manski (2004). Confidence intervals for partially identified parameters. *Econometrica* 72(6): 1845–1857. doi:10.1111/j.1468-0262.2004.00555.x
- Ioannidis, John P. A., T. D. Stanley, and Hristos Doucouliagos (2017). The power of bias in economics research. *Economic Journal* 127(605): F236–F265. doi:10.1111/ecoj.12461 <!-- added 2026-10-31 (post-freeze power report); checked on Crossref, abstract on OpenAlex -->
- Jacobson, Louis S., Robert J. LaLonde, and Daniel G. Sullivan (1993). Earnings losses of displaced workers. *American Economic Review* 83(4): 685–709.
- Kambourov, Gueorgui, and Iourii Manovskii (2009). Occupational specificity of human capital. *International Economic Review* 50(1): 63–115. doi:10.1111/j.1468-2354.2008.00524.x
- Kane, Thomas J., Cecilia Elena Rouse, and Douglas Staiger (1999). Estimating returns to schooling when schooling is misreported. NBER WP 7235. doi:10.3386/w7235
- Kogan, Leonid, Dimitris Papanikolaou, Lawrence D. W. Schmidt, and Bryan Seegmiller (2023). Technology and labor displacement: evidence from linking patents with worker-level data. NBER WP 31846, November 2023. doi:10.3386/w31846. Previously circulated as "Technology, vintage-specific human capital, and labor displacement: evidence from linking patents with occupations", NBER WP 29552 (2021). <!-- added (author decision 2026-10-28, follow-up search) -->
- Kroft, Kory, Ismael Mourifié, and Atom Vayalinkal (2024). Horowitz-Manski-Lee bounds with multilayered sample selection. NBER WP 32952, September 2024. <!-- added (author decision 2026-10-28, follow-up search) -->
- Lachowska, Mas and Woodbury (2020). Sources of displaced workers' long-term earnings losses. *American Economic Review* 110(10): 3231–66. doi:10.1257/aer.20180652 (research notes)
- Lee, David S. (2009). Training, wages, and sample selection: estimating sharp bounds on treatment effects. *Review of Economic Studies* 76(3): 1071–1102. doi:10.1111/j.1467-937x.2009.00536.x
- Manski, Charles F. (1990). Nonparametric bounds on treatment effects. *American Economic Review* 80(2): 319–323. [cite?: the "Papers and Proceedings" label could not be confirmed; JSTOR blocked]
- Prentice, R. L., and L. A. Gloeckler (1978). Regression analysis of grouped survival data with application to breast cancer data. *Biometrics* 34(1): 57–. doi:10.2307/2529588 [cite?: last page not confirmed from a primary source]
- Rambachan, Ashesh, and Jonathan Roth (2023). A more credible approach to parallel trends. *Review of Economic Studies* 90(5): 2555–2591. doi:10.1093/restud/rdad018
- Romano, Joseph P., and Michael Wolf (2005a). Stepwise multiple testing as formalized data snooping. *Econometrica* 73(4): 1237–1282. doi:10.1111/j.1468-0262.2005.00615.x
- Romano, Joseph P., and Michael Wolf (2005b). Exact and approximate stepdown methods for multiple hypothesis testing. *Journal of the American Statistical Association* 100(469): 94–108. doi:10.1198/016214504000000539
- Roth, Jonathan (2022). Pretest with caution: event-study estimates after testing for parallel trends. *American Economic Review: Insights* 4(3): 305–322. doi:10.1257/aeri.20210236
- Sant'Anna, Pedro H. C., and Jun Zhao (2020). Doubly robust difference-in-differences estimators. *Journal of Econometrics* 219(1): 101–122. doi:10.1016/j.jeconom.2020.06.003
- Schmieder, von Wachter and Heining (2023). *American Economic Review* 113(5): 1208–54. doi:10.1257/aer.20200252 (research notes)
- Semenova (2025). Generalized Lee bounds. *Journal of Econometrics* 251: 106055. (research notes)
- Webb, Michael (2020). The impact of artificial intelligence on the labor market. SSRN 3482150. (research notes)

---

## Appendix tables

All from `findings_corrected.yaml`; pp per sd unless stated; CR3 SEs by lost occupation; t(G − 1).

**Table A1. Event-study coefficients (reference loss year 2019).** β [95% CI], p.

| Loss year | employed | ρ | long spell |
|---|---|---|---|
| 2015 | +0.1 [−5.9, 6.2], 0.96 | +2.3 [−5.3, 9.8], 0.55 | +2.7 [−5.3, 10.7], 0.51 |
| 2016 | +1.6 [−4.3, 7.5], 0.59 | −3.4 [−11.6, 4.8], 0.41 | −0.9 [−9.4, 7.5], 0.83 |
| 2017 | −0.9 [−6.1, 4.4], 0.75 | −1.5 [−6.6, 3.6], 0.57 | +0.7 [−7.8, 9.1], 0.88 |
| 2018 | −1.8 [−6.9, 3.4], 0.50 | −3.2 [−11.0, 4.5], 0.41 | +6.6 [−1.8, 14.9], 0.12 |
| 2023 | −3.7 [−8.2, 0.9], 0.11 | −4.5 [−10.7, 1.8], 0.16 | +6.4 [−3.9, 16.7], 0.22 |
| 2024 | +7.9 [1.8, 13.9], 0.01 | +3.5 [−4.0, 11.0], 0.36 | +0.8 [−7.0, 8.5], 0.85 |
| 2025 | −6.2 [−12.5, 0.1], 0.06 | −2.8 [−9.8, 4.1], 0.42 | (no cohort) |
| Pre-trend F (df), p | 0.28 (4, 339), 0.89 | 0.62 (4, 317), 0.65 | 0.88 (4, 279), 0.48 |

**Table A2. Robustness (preregistration section 10).** β [95% CI], p; N.

| Item | employed | ρ | long spell |
|---|---|---|---|
| Main | −1.5 [−5.0, 1.9], 0.38; 5,902 | −1.1 [−5.2, 3.0], 0.59; 4,623 | +1.5 [−3.2, 6.1], 0.53; 2,933 |
| 1 COVID years in (own terms) | −1.3 [−4.6, 2.1], 0.46; 7,654 | −1.4 [−5.5, 2.6], 0.49; 5,959 | +1.2 [−3.3, 5.7], 0.60; 4,141 |
| 2 2022 losses in pre | −1.5 [−4.9, 1.8], 0.36; 6,244 | −0.6 [−4.7, 3.5], 0.77; 4,889 | +1.5 [−2.7, 5.8], 0.47; 3,263 |
| 3 no tech industries | −1.2 [−4.5, 2.0], 0.46; 5,518 | −0.7 [−4.7, 3.3], 0.72; 4,308 | +1.3 [−3.9, 6.6], 0.62; 2,742 |
| 4 detailed industry × post | +0.5 [−4.2, 5.2], 0.85; 5,852 | −0.3 [−5.2, 4.5], 0.89; 4,568 | −4.1 [−10.6, 2.3], 0.21; 2,857 |
| 5 E × years since loss | −0.5 [−3.8, 2.8], 0.76; 5,902 | −0.5 [−4.8, 3.8], 0.81; 4,623 | +1.6 [−3.2, 6.4], 0.51; 2,933 |
| 6 unweighted | +0.0 [−2.8, 2.9], 0.99; 5,902 | −0.5 [−4.5, 3.5], 0.81; 4,623 | +2.4 [−2.0, 6.9], 0.29; 2,933 |
| 7 drop top-coded pairs (ρ) | | −1.6 [−5.9, 2.7], 0.47; 4,211 | |
| 8 tenure ≥ 3 years | −0.2 [−6.4, 5.9], 0.94; 2,546 | +2.5 [−4.2, 9.3], 0.46; 2,049 | −0.0 [−9.1, 9.0], 0.99; 1,320 |
| 9 top vs bottom tercile (not per sd) | −4.8 [−12.4, 2.8], 0.22; 5,902 | −0.5 [−10.5, 9.5], 0.92; 4,623 | +5.7 [−6.7, 18.0], 0.37; 2,933 |
| 10 no 2022 wave | −1.3 [−4.6, 2.1], 0.47; 5,495 | −0.7 [−5.2, 3.8], 0.76; 4,317 | +1.0 [−4.1, 6.1], 0.69; 2,546 |
| 11 missing wage, lower fill (ρ) | | −1.0 [−4.3, 2.3], 0.56; 5,902 | |
| 11 missing wage, upper fill (ρ) | | −1.8 [−5.2, 1.6], 0.31; 5,902 | |
| Placebo date (break at 2018) | −1.0 [−4.6, 2.6], 0.58; 3,883 | −0.4 [−4.9, 4.1], 0.87; 3,018 | +4.4 [−1.6, 10.4], 0.15; 2,197 |

![Figure 5. Robustness items and placebo date against ±3 pp.](../figures/p3_robustness-light.png)

*Figure 5 (`p3_robustness`).*

**Table A3. All exposure measures (BH family of 30).** **[Webb: not for publication until permission]** β [95% CI],
p, q.

| Measure | employed | ρ | long spell |
|---|---|---|---|
| Eloundou human β (primary; not in the family) | −1.5 [−5.0, 1.9], 0.38 | −1.1 [−5.2, 3.0], 0.59 | +1.5 [−3.2, 6.1], 0.53 |
| Eloundou GPT-4 β | −2.0 [−5.5, 1.4], 0.24, q 0.70 | −1.1 [−5.2, 3.0], 0.59, q 0.80 | −0.4 [−6.0, 5.2], 0.89, q 0.97 |
| Eloundou human α | −0.4 [−4.3, 3.5], 0.85, q 0.97 | +0.6 [−3.3, 4.6], 0.75, q 0.97 | −0.1 [−5.1, 4.9], 0.96, q 0.97 |
| Eloundou GPT-4 α | −1.5 [−4.8, 1.8], 0.38, q 0.70 | +0.1 [−3.8, 4.0], 0.96, q 0.97 | −0.6 [−8.2, 6.9], 0.87, q 0.97 |
| Eloundou human γ | −1.9 [−5.0, 1.2], 0.24, q 0.70 | −1.8 [−5.8, 2.2], 0.37, q 0.70 | +2.0 [−2.9, 6.8], 0.42, q 0.70 |
| Eloundou GPT-4 γ | −1.8 [−5.0, 1.5], 0.29, q 0.70 | −1.5 [−5.6, 2.6], 0.47, q 0.74 | −0.1 [−5.6, 5.4], 0.97, q 0.97 |
| Eloundou human β, pre-2022 tasks | −1.4 [−4.9, 2.0], 0.41, q 0.70 | −1.2 [−5.4, 3.0], 0.58, q 0.80 | +1.5 [−3.2, 6.2], 0.52, q 0.78 |
| Felten AIOE | −2.6 [−5.6, 0.5], 0.11, q 0.45 | −2.0 [−6.0, 1.9], 0.31, q 0.70 | +2.4 [−2.8, 7.6], 0.37, q 0.70 |
| BMR SML | −2.9 [−6.5, 0.6], 0.10, q 0.45 | +0.2 [−3.4, 3.7], 0.92, q 0.97 | −2.4 [−7.7, 2.8], 0.36, q 0.70 |
| Webb AI v0.2 **[Webb: until permission]** | −4.2 [−7.8, −0.7], 0.019, q 0.16 | −4.2 [−8.3, −0.2], 0.041, q 0.25 | +4.8 [−1.3, 10.8], 0.12, q 0.46 |
| Webb AI v0.1 **[Webb: until permission]** | −4.8 [−7.8, −1.7], 0.002, q 0.064 | −4.3 [−8.0, −0.6], 0.022, q 0.16 | +7.2 [2.0, 12.3], 0.007, q 0.10 |

**Table A4. Level effects by exposure tercile (tercile × post; bottom tercile reference).** β
[95% CI], p.

| Contrast | employed | ρ | long spell |
|---|---|---|---|
| middle vs bottom | +0.8 [−8.4, 10.0], 0.86 | +0.9 [−9.7, 11.6], 0.87 | −4.0 [−18.4, 10.5], 0.59 |
| top vs bottom | −4.8 [−12.4, 2.8], 0.22 | −0.5 [−10.5, 9.5], 0.92 | +5.7 [−6.7, 18.0], 0.37 |

**Table A5. Weighted covariate means by exposure tercile and period (beside the primary
contrasts of section 5.5).** Pre → post.

| Covariate | bottom | middle | top |
|---|---|---|---|
| age (years) | 39.6 → 39.0 | 39.4 → 40.5 | 43.4 → 41.5 |
| female | 0.28 → 0.27 | 0.51 → 0.53 | 0.52 → 0.52 |
| college | 0.09 → 0.14 | 0.35 → 0.46 | 0.56 → 0.65 |
| married | 0.44 → 0.39 | 0.42 → 0.45 | 0.56 → 0.50 |
| tenure (years) | 3.9 → 3.7 | 4.3 → 4.9 | 5.6 → 5.0 |
| full-time at lost job | 0.75 → 0.75 | 0.68 → 0.76 | 0.89 → 0.92 |
| lost wage missing | 0.26 → 0.26 | 0.23 → 0.16 | 0.20 → 0.20 |
| N (pre / post) | 1,375 / 647 | 1,078 / 507 | 1,509 / 845 |

**Table A6. Heterogeneity: within-group estimates (BH family per outcome).** β [95% CI], p, q.

| Group | employed | ρ | long spell |
|---|---|---|---|
| age 20–34 | −2.6 [−8.5, 3.2], 0.38, q 0.98 | −6.6 [−14.8, 1.6], 0.11, q 0.51 | +7.5 [−6.9, 21.9], 0.30, q 0.99 |
| age 35–54 | −2.0 [−8.7, 4.8], 0.57, q 0.98 | +1.4 [−5.9, 8.8], 0.70, q 0.86 | +0.8 [−8.4, 9.9], 0.87, q 0.99 |
| age 55–64 | +1.3 [−8.9, 11.4], 0.81, q 0.98 | +1.5 [−9.2, 12.3], 0.78, q 0.86 | −4.0 [−27.6, 19.6], 0.74, q 0.99 |
| college | +2.1 [−6.0, 10.3], 0.61, q 0.98 | +1.6 [−9.4, 12.7], 0.77, q 0.86 | +1.6 [−15.0, 18.2], 0.85, q 0.99 |
| no college | −0.4 [−4.5, 3.7], 0.84, q 0.98 | +0.7 [−4.2, 5.5], 0.79, q 0.86 | +0.1 [−7.9, 8.2], 0.98, q 0.99 |
| female | +0.1 [−5.9, 6.1], 0.98, q 0.98 | −2.1 [−9.8, 5.6], 0.59, q 0.86 | +2.5 [−6.6, 11.7], 0.59, q 0.99 |
| male | −1.6 [−6.1, 2.9], 0.49, q 0.98 | −0.6 [−6.7, 5.6], 0.86, q 0.86 | +0.1 [−9.1, 9.3], 0.99, q 0.99 |
| tenure ≥ 3 | −0.2 [−6.4, 5.9], 0.94, q 0.98 | +2.5 [−4.2, 9.3], 0.46, q 0.86 | −0.0 [−9.1, 9.0], 0.99, q 0.99 |
| tenure < 3 | −3.1 [−7.8, 1.7], 0.20, q 0.98 | −5.2 [−11.2, 0.8], 0.09, q 0.51 | +1.7 [−7.5, 10.8], 0.72, q 0.99 |

---

## Appendix M: Methods search and simulation checks

Every method of the preregistered analysis was fixed, and its code run on simulated outcomes with a
known truth (except five analyses that had no code at the freeze; M.6), before the preregistration, configuration and analysis code were frozen under the tag
`prereg-p3-v1` (commit f42aef1, 2026-10-25 07:45 −0700) and before any real outcome was computed or
seen. Real outcomes were first read by the frozen run at 2026-10-25T15:00:43Z (METHODS.md
section 1). The guarded loader refuses outcome columns without the tag (METHODS.md section 1). This
was done so that the findings could not steer the methods. Sections M.6 to M.8 cover what came after
the real data were seen; each is labelled.

This appendix copies numbers from the files cited; nothing in it was re-estimated or recomputed,
except M.10 (added after the freeze), which computes power from stored outputs as it describes.
Paths are relative to the repository root; `analysis/` is `papers/p3_worker_race/analysis/`. Commit
times are as git records them (−0700 unless marked Z for UTC). Raw outputs: `analysis/dryrun/`
(README.md, `mc_summary.csv`, `mde.csv`, `report_simulated.json`) and METHODS.md sections 13, 15
and 19.

### M.1 Timeline: designs, criteria and runs

| When | Commit | What was committed or run | Source |
|---|---|---|---|
| 2026-10-24 17:00 | 721e11a | Preregistration first draft: section 0 (code run end to end on simulated and permuted outcomes before freezing), section 12 (MDEs from BLS aggregate variances, planned), section 13 (dry-run design and pass criteria) | `git show 721e11a:preregistration/p3_worker_race.md` |
| 2026-10-24 17:05 | b035ffd | Author's decisions A1–A10 | git log; docs/decisions.md 2026-10-24 |
| 2026-10-24 19:14 | 6e29b88 | Analysis code; first dry run (five scenarios × 501 replications; H3 then weeks without work); Romano–Wolf on the weighted FWL transform with an estimator test; MDEs in section 12; acceleration test (A11) | commit message; `dryrun/` at 6e29b88 |
| 2026-10-24 19:17 | c5479ea | D1 (keep Δ = 3 pp), D2 (bounds for the missing pre-shock wage) | git log; docs/decisions.md "power and missing pre-shock wage (D1, D2)" |
| 2026-10-24 21:35 | d3d2453 | D3 (H3 redefined); H3 Monte Carlo re-run; stress scenarios; secondary analyses run on simulated outcomes; closed-form CR3 tried and rejected | commit message; `dryrun/README.md` at d3d2453 |
| 2026-10-24 22:22 | 46cff87 | Lee-type bounds with estimator tests of known effects; validation subsample design | commit message |
| 2026-10-24 23:38 | 77b6f65 | One analysis function (`run_all`) for the dry run and the real run; misclassification bounds; final full simulated pass | commit message; `dryrun/README.md` |
| 2026-10-25 07:45 | f42aef1 | Freeze: tag `prereg-p3-v1`; sha256 of the preregistration `7e566c12…9eeae19` | docs/decisions.md "Paper 3 preregistration frozen" |
| 2026-10-25 15:00Z | f42aef1 | Frozen run on real outcomes | METHODS.md section 1 |
| 2026-10-28 | 8376b70 | Corrections run (post-run, author-approved; section 7) | `findings_corrected_meta.json`; METHODS.md section 18 |
| 2026-10-28 21:57Z | b9e270e | Exploratory S0–S5 check: design, code and simulated-data tests, not run (M.7) | commit message; docs/decisions.md "author decisions on the first draft", item 3 |
| 2026-10-28 22:01Z | 2509204 | S0–S5 run on real outcomes, 165 s | `analysis/exploratory_drdid_fe_meta.json` |
| 2026-10-28 22:26Z | 3b6a0e0 | DRDID diagnostic: code and simulated-data tests, not run (M.8) | commit message |
| 2026-10-28 22:30Z | 774b3e8 | Diagnostic gains outcome-regression coefficients and dropped-row profiles | commit message; METHODS.md section 19.1 |
| 2026-10-28 22:31Z | 774b3e8 | DRDID diagnostic run on real outcomes, 92 s | `analysis/exploratory_drdid_diagnostic_meta.json` |
| 2026-10-29 20:29Z | 225e7a4 | Late −2Δ scenario: design note and driver committed before the run (13:29 −0700); timing probe | `analysis/dryrun/minus2_late.md`, `minus2_late_probe.json` |
| 2026-10-29 20:31–21:40Z | 225e7a4 | Late −2Δ run, simulated outcomes only, 4,130 s wall (M.2) | `analysis/dryrun/minus2_late_run.json` |
| 2026-10-31 | af5cde3 | After the freeze, supplementary: author decisions D1–D5 and the planted-effect design committed before the run (M.10) | docs/decisions.md 2026-10-31; METHODS.md section 21 |
| 2026-10-31 20:35–22:19Z | 2a9d976 | Planted effects in the real data, 500 draws (M.10, Table M10.4) | `analysis/power/rule10_planted.json`; `logs/p3_planted_run.log` |

### M.2 Dry run of the confirmatory estimator (section 13 of the preregistration)

**Design and criteria as committed before the run** (commit 721e11a, unchanged at the freeze
f42aef1): "The full analysis runs on outcomes simulated on the real covariates and exposure with
known β (zero, ±Δ, ±2Δ), and on permuted exposure. Pass criteria: estimates recover the known β
within simulation error; nominal coverage of 95% intervals within 93–97% over at least 500
replications; permuted runs reject at about the nominal rate." Section 0, step 2 adds that code for
every pre-specified estimate is run end to end on simulated and permuted outcomes. No number was
fixed for "within simulation error" or "about the nominal rate". The scenario list says ±2Δ; the
runs used +2Δ only (`mc_summary.csv`).

**Data-generating process** (`dryrun/README.md`; METHODS.md section 15). Sample, exposure, weights,
clusters and missingness are real. Each binary outcome is Bernoulli with probability

```math
\pi_i = \text{clip}_{[0.01,\,0.99]}\bigl(b_y + m\,\Delta_y\, EP_i + u_{o(i)} + v_{k(i)\ell(i)}\bigr), \quad u \sim N(0, 0.05^2),\ v \sim N(0, 0.03^2)
```

with base rates b = 0.65 (employed), 0.35 (ρ), 0.30 (long spell), which only set the noise scale,
and m ∈ {0, 1, −1, 2}. "perm" shuffles exposure across occupations before estimation. "stress" adds
occupation × post (sd 0.05) and occupation × loss-year (sd 0.03) shocks that the fixed effects do
not absorb. ρ is missing where the lost-job wage is; the long spell is missing for losses under two
years before the survey.

**Replications and seeds** (METHODS.md section 15). 501 replications per standard scenario, 504 per
stress scenario. Seeds as run: 11–13 (H1, H2), 21–23 (H3 after D3), 31–36 (stress); the documented
command splits a scenario into runs such as `--seed 11 --reps 167`. Which seed went with which
scenario is not recorded beyond this. One full pass of every estimate (`report_simulated.json`):
seed 1, 199 Lee-bound bootstrap draws.

**Results, all scenarios** (`dryrun/mc_summary.csv`, copied as stored). `true` and `mean_beta` in
outcome units (0.03 = 3 pp); `bias_over_mcse` is the bias divided by its Monte Carlo SE; `sd_beta`
is the spread of β̂ across replications; `mean_se` the mean CR3 SE; `cover95` the share of 95%
intervals covering the truth; `reject05` the share with raw p < 0.05; `share_no_change` the share
labelled "no change of practical size".

| scenario | outcome | reps | true | mean_beta | bias_over_mcse | sd_beta | mean_se | cover95 | reject05 | share_no_change |
|---|---|---|---|---|---|---|---|---|---|---|
| minus | employed | 501 | −0.03 | −0.03 | −0.0474 | 0.0175 | 0.0183 | 0.9621 | 0.3752 | 0.016 |
| minus | long_spell | 501 | −0.03 | −0.0301 | −0.0749 | 0.0265 | 0.029 | 0.9621 | 0.1677 | 0.0 |
| minus | rho | 501 | −0.03 | −0.0312 | −1.3288 | 0.0195 | 0.0211 | 0.9601 | 0.3074 | 0.0 |
| null | employed | 501 | 0.0 | −0.0003 | −0.4049 | 0.0174 | 0.0183 | 0.9621 | 0.0379 | 0.0599 |
| null | long_spell | 501 | 0.0 | −0.0001 | −0.0555 | 0.0262 | 0.0291 | 0.9741 | 0.0259 | 0.0 |
| null | rho | 501 | 0.0 | −0.0013 | −1.5033 | 0.0197 | 0.0212 | 0.9541 | 0.0459 | 0.0 |
| perm | employed | 501 | 0.0 | 0.0006 | 0.8347 | 0.0156 | 0.0167 | 0.9541 | 0.0459 | 0.1617 |
| perm | long_spell | 501 | 0.0 | 0.0004 | 0.4015 | 0.0247 | 0.0262 | 0.9501 | 0.0499 | 0.0 |
| perm | rho | 501 | 0.0 | −0.0016 | −2.0235 | 0.0177 | 0.0191 | 0.9561 | 0.0439 | 0.0339 |
| plus | employed | 501 | 0.03 | 0.0294 | −0.7853 | 0.0173 | 0.0183 | 0.9541 | 0.3633 | 0.016 |
| plus | long_spell | 501 | 0.03 | 0.03 | −0.0348 | 0.0259 | 0.0289 | 0.9561 | 0.1657 | 0.0 |
| plus | rho | 501 | 0.03 | 0.0287 | −1.427 | 0.0198 | 0.0211 | 0.9541 | 0.2515 | 0.002 |
| plus2 | employed | 501 | 0.06 | 0.0598 | −0.2048 | 0.0172 | 0.0182 | 0.9561 | 0.9281 | 0.0 |
| plus2 | long_spell | 501 | 0.06 | 0.0592 | −0.6559 | 0.026 | 0.0286 | 0.9521 | 0.5589 | 0.0 |
| plus2 | rho | 501 | 0.06 | 0.059 | −1.1184 | 0.0194 | 0.0211 | 0.9621 | 0.8124 | 0.0 |
| stress | employed | 504 | 0.0 | −0.0005 | −0.5629 | 0.0196 | 0.02 | 0.9524 | 0.0476 | 0.0198 |
| stress | long_spell | 504 | 0.0 | −0.0013 | −1.0547 | 0.0272 | 0.0302 | 0.9603 | 0.0397 | 0.0 |
| stress | rho | 504 | 0.0 | −0.0005 | −0.5524 | 0.0208 | 0.0226 | 0.9702 | 0.0298 | 0.0 |
| stress_plus | employed | 504 | 0.03 | 0.0297 | −0.2949 | 0.0191 | 0.0199 | 0.9603 | 0.3056 | 0.004 |
| stress_plus | long_spell | 504 | 0.03 | 0.0285 | −1.2623 | 0.0266 | 0.0303 | 0.9663 | 0.131 | 0.0 |
| stress_plus | rho | 504 | 0.03 | 0.0297 | −0.2959 | 0.0206 | 0.0226 | 0.9762 | 0.2579 | 0.0 |

**Against the criteria** (`dryrun/README.md`):

Pre-freeze runs only (the late −2Δ run follows below).

| Criterion | Result | Met? |
|---|---|---|
| Estimates recover the known β | Mean β̂ within 0.0015 of the truth in all 21 cells; the README gives absolute bias ≤ 2.0 Monte Carlo SEs (the largest stored ratio is −2.0235, perm × ρ). The ρ bias of about −0.001 (4% of Δ) comes from clipping simulated probabilities to [0.01, 0.99]. | yes, as the README reads "within simulation error" (no threshold was fixed) |
| 95% coverage within 93–97% | 95.0–97.4% in the 15 standard cells; 95.2–97.6% under stress. CR3 is slightly conservative. | standard cells: one cell (null × long spell, 0.9741) is above 97%; stress: two cells (0.9702, 0.9762) are above 97% |
| Permuted exposure rejects at about the nominal rate | 4.4–5.0% | yes |
| β = 0 rejects at about 5% (in the README, not in section 13) | 2.6–4.6% (standard), 3.0–4.8% (stress) | not a preregistered criterion |
| Every pre-specified estimate runs end to end (section 0) | `run_all`, the same function the real run calls, for all three outcomes; fixest cross-check β equal to 6 decimals; R occupation-frailty duration model agrees with the cloglog model | yes |

The README lists the coverage ranges under the criterion without comment. Read cell by cell, three
of the 21 cells (one standard, two stress) lie above 97.0%, all on the conservative side (intervals
too wide, not too narrow). The record contains no decision about them. They are recorded as
late check L1 (`preregistration/errata/p3_worker_race.md`, section "Dry-run shortfalls and late checks"; section 7).

**The −2Δ scenario, run late (2026-10-29).** Section 13 lists ±2Δ; before the freeze only +2Δ was
run. By author decision on PR #84, −2Δ was run on 2026-10-29, **after the real data were seen**, on
simulated outcomes only. It changes no estimate, label or design. Design note committed before the
run: `analysis/dryrun/minus2_late.md` (commit 225e7a4). Settings exactly as for +2Δ with the sign
changed (true β = −0.06); the three outcomes fitted together in each replication; 501 replications;
new seeds 41 (101 replications) and 42–45 (100 each); a 2-replication timing probe at seed 40 was
discarded. Criteria: the preregistered ones of section 13. Output `analysis/dryrun/minus2_late_summary.csv`
(Monte Carlo SEs in brackets: of the mean for β̂, √(p(1 − p)/n) for rates); the +2Δ row is from
`mc_summary.csv`, which stores no Monte Carlo SE of rates.

| scenario | outcome | reps | true | mean β̂ | bias / MCSE | sd β̂ | mean SE | cover95 | reject05 | share no change |
|---|---|---|---|---|---|---|---|---|---|---|
| +2Δ | employed | 501 | 0.06 | 0.0598 | −0.2048 | 0.0172 | 0.0182 | 0.9561 | 0.9281 | 0.0 |
| −2Δ (late) | employed | 501 | −0.06 | −0.0603 (0.0007) | −0.3920 | 0.0167 | 0.0183 | 0.9601 (0.0087) | 0.9202 (0.0121) | 0.0 (0.0) |
| +2Δ | ρ | 501 | 0.06 | 0.059 | −1.1184 | 0.0194 | 0.0211 | 0.9621 | 0.8124 | 0.0 |
| −2Δ (late) | ρ | 501 | −0.06 | −0.0596 (0.0009) | 0.4593 | 0.0197 | 0.0210 | 0.9641 (0.0083) | 0.8044 (0.0177) | 0.0 (0.0) |
| +2Δ | long spell | 501 | 0.06 | 0.0592 | −0.6559 | 0.026 | 0.0286 | 0.9521 | 0.5589 | 0.0 |
| −2Δ (late) | long spell | 501 | −0.06 | −0.0609 (0.0012) | −0.7752 | 0.0264 | 0.0290 | 0.9581 (0.0090) | 0.5649 (0.0221) | 0.0 (0.0) |

Read against the preregistered criteria: mean β̂ lies within 0.0009 of the truth (|bias| ≤ 0.78
Monte Carlo SEs), and coverage is 95.8–96.4%, inside 93–97%. Rejection rates at −2Δ (0.92, 0.80,
0.56) are close to those at +2Δ (0.93, 0.81, 0.56). Run time: projected at most 61 min from the
probe (2 replications in 72.5 s on one core, including loading); actual wall time 4,130 s
(68.8 min) on five cores (2, 3, 4, 10, 11), single-threaded, chunks 3,601–4,107 s
(`analysis/dryrun/minus2_late_probe.json`, `minus2_late_run.json`; logs in `logs/`). Recorded as
late check L2 and in section 7.

**Monte Carlo SEs.** For the runs before the freeze, the stored Monte Carlo SE of the mean estimate
enters only as the ratio `bias_over_mcse`; it is not stored as its own column. Monte Carlo SEs of
coverage, rejection rates and `share_no_change` are not recorded for those runs. The late −2Δ run
stores all of them (above).

**Run times** (`dryrun/README.md`; METHODS.md section 17, item 18). About 40 s per replication under
full load (CR3 refits leave-one-cluster-out); 1 h 25 min on 15 processes for the first run; the H3
re-run 20 min; the stress scenarios 33 min; one full pass of every estimate about 13 minutes. The
docstring of `p3_dryrun.py` says about 12 s per replication; METHODS.md says both timings stand for
their loads.

### M.3 The first dry run and the original H3 (commit 6e29b88)

H3 was first weeks without work, with Δ = 2 weeks (docs/decisions.md, A2 entry; errata E2). The
first dry run (five scenarios × three outcomes, 501 replications each; weeks simulated with base
20 ± 15) gave, for the weeks outcome (`dryrun/mc_summary.csv` at
commit 6e29b88):

| scenario | outcome | reps | true | mean_beta | bias_over_mcse | sd_beta | mean_se | cover95 | reject05 | share_no_change |
|---|---|---|---|---|---|---|---|---|---|---|
| minus | weeks | 501 | −2.0 | −1.9914 | 0.3571 | 0.5405 | 0.5807 | 0.9661 | 0.9381 | 0.0259 |
| null | weeks | 501 | 0.0 | 0.0086 | 0.3571 | 0.5405 | 0.5807 | 0.9661 | 0.0339 | 0.9202 |
| perm | weeks | 501 | 0.0 | −0.0181 | −0.8238 | 0.4908 | 0.5234 | 0.9581 | 0.0419 | 0.9501 |
| plus | weeks | 501 | 2.0 | 2.0086 | 0.3571 | 0.5405 | 0.5807 | 0.9661 | 0.9301 | 0.0359 |
| plus2 | weeks | 501 | 4.0 | 4.0086 | 0.3571 | 0.5405 | 0.5807 | 0.9661 | 1.0 | 0.0 |

The employment and ρ rows of that run are identical to the current file. Its README summary:
coverage 95.4–96.6% in all 15 cells; permuted exposure rejected 4.2–4.6%; β = 0 rejected 3.4–4.6%;
mean β̂ within 0.001 (binary) and 0.01 weeks of the truth; ρ bias about −0.001 (1.1–2.0 Monte Carlo
SEs). MDE for weeks: 1.6 weeks (simulated sd) and 2.8 weeks (worst-case sd 26 weeks)
(`dryrun/mde.csv` at 6e29b88). The weeks outcome passed every criterion and had power 93–94% at its
Δ (preregistration section 12 at 6e29b88).

**Replaced (D3), for a reason the simulation could not show.** While the secondary analyses were
being specified, the Census universe of the weeks question was found to be people who have worked
since the loss, so weeks were conditional on re-employment and selected (docs/decisions.md, "H3
redefined (D3)"). The author replaced H3 with the long-jobless-spell indicator (Δ = 3 pp, losses
at least two calendar years before the survey) before any outcome was seen, and the dry run was
re-run for it (commit d3d2453, 20 min). The new H3 has far lower power (17% at Δ). Weeks among the
re-employed stay as a secondary outcome with Lee-type bounds.

### M.4 Power and minimum detectable effects (section 12)

**Rule.** Planned in commit 721e11a: outcome variances from published BLS DWS aggregates. Replaced
before the freeze (commit 6e29b88) by the dry run's SE of β scaled to the worst-case outcome sd
(0.5 for a binary outcome), "because it needs no outside number and can only overstate the MDE"
(preregistration section 12). MDE = (t<sub>0.975, 397</sub> + t<sub>0.80, 397</sub>) × mean CR3 SE
under the null scenario, with G = 398 hard-coded (METHODS.md section 13).

**Results** (`dryrun/mde.csv`, copied as stored):

| outcome | mean_se_sim | mde_sim | sd_sim | sd_max | mde_at_sd_max |
|---|---|---|---|---|---|
| employed | 0.0183 | 0.0513 | 0.477 | 0.5 | 0.0538 |
| long_spell | 0.0291 | 0.0816 | 0.4583 | 0.5 | 0.089 |
| rho | 0.0212 | 0.0594 | 0.477 | 0.5 | 0.0623 |

Power at Δ and 2Δ is `reject05` of the ±Δ and +2Δ scenarios in M.2 (preregistration section 12:
36–38%, 25–31%, 17% at Δ; 93%, 81%, 56% at 2Δ). The κ MDEs (5.0, 6.9, 15.6 pp per loss year) come
from one replication of `report_simulated.json` and equal about 2.8 × κ's SE; no committed function
computes them (METHODS.md section 13). At commit 6e29b88 they were 5.0 pp, 7.0 pp and 1.5 weeks
(weeks H3). After the singleton drop the real samples had 340, 318 and 280 clusters, not 398; the
design MDE was not changed (docs/decisions.md, post-run corrections, item 4).

**Margin (D1).** With MDEs of 5–6 pp for H1 and H2, the author kept Δ = 3 pp rather than raising
it to the MDE: "What counts as practically meaningful is not set by the sample size"
(docs/decisions.md, D1, commit c5479ea).

### M.5 Candidates dropped before the freeze

| Candidate | Why dropped | Evidence and numbers | Source |
|---|---|---|---|
| Closed-form CR3 with the fixed effects partialled out once (to speed up the Monte Carlo) | Its SEs were 12–17% below pyfixest's CR3, which re-absorbs the other fixed effects in each leave-one-out fit | Comparison criterion, replications, seeds, coverage and run time not recorded | `dryrun/README.md` (from d3d2453); the 6e29b88 README had planned it for later runs |
| Romano–Wolf wild bootstrap on the weighted model directly | pyfixest's wild bootstrap does not take weights | Replaced by the weighted FWL transform; test: FWL β equals weighted fixed-effects β to 10<sup>−6</sup>, SEs within 5% | preregistration section 7; METHODS.md section 6; `tests/estimators/test_p3_fwl_weighted.py`; commit 6e29b88 |
| Outcome variances from BLS aggregates for the MDE | Needs an outside number; the worst case can only overstate the MDE | — | preregistration section 12 |
| Weeks without work as H3 | Selected (asked only of people who worked again) | M.3 | docs/decisions.md, D3 |
| Semenova's general Lee-bound routines | They drop the weights in the first stage and stop on a failed bootstrap draw | Replaced by `basic_lee_bound` by covariate cell; tests: bounds collapse to the truth without differential selection and bracket it with; DGP, seeds and numerical results of these tests are in the test file and not in the record | preregistration section 11; METHODS.md section 11; `tests/estimators/test_p3_leebounds.py`; commit 46cff87 |
| Sector × loss-year cells and occupation dummies in the cloglog duration model | Cells with no exit cause separation | Added to the preregistration with the simulated run of the secondary analyses; whether the separation was observed in that run is not recorded | preregistration section 11; commit d3d2453 |

No rule fixed for the dry run was itself found faulty and replaced before the freeze; the stress
scenarios were added after the first run, without a criterion of their own, and were read against
the section 13 criteria.

### M.6 What the dry run did not catch (after the freeze; section 7)

- **Deviation 1** (docs/decisions.md, 2026-10-25). Robustness check 11 ran on the rows with ρ
  observed, so it had nothing to fill. "The dry run did not catch it because the simulated ρ had no
  missing values." A unit test fails on the frozen code and passes on the fix
  (`test_p3_analysis.py::test_robustness_item11_fills_missing_rho`). Section 7 reports both ways.
- **The 18 post-run corrections** (section 7; METHODS.md sections 17–18). Found by a documentation
  pass after the frozen run, not by the dry run, which checks that the code runs and recovers β,
  not that each code path matches the text. Several preregistered analyses had no code at the freeze
  (Fine–Gray, upper-end censoring, Anderson–Rubin sets, Manski bounds for log replacement, the A9
  split) and were therefore not tested on simulated data before the real data were seen. Their
  simulated-data tests were written on 2026-10-28 with the corrections
  (`tests/estimators/test_p3_corrections.py`, `test_p3_corrections_r.py`,
  `tests/crosscheck/test_p3_fixest.py`); these are pass/fail tests, and their numerical results,
  seeds and run times are not recorded outside the test files. The dry-run simulator gained a
  simulated occupation-since-loss column so that the corrected `run_all` still runs on simulated
  outcomes (docs/decisions.md, post-run corrections, item 8); no new Monte Carlo was run.

### M.7 Exploratory: DRDID vs fixed-effects tercile contrasts (section 6.2, Table 3)

Labelled exploratory: designed on 2026-10-28, after the preregistered results (including the
opposite signs of DRDID and the fixed-effects tercile contrasts) had been seen.

**Design and criterion as committed before the run.** Commit b9e270e (docs/decisions.md, "author
decisions on the first draft (PR #67)", item 3; METHODS.md section 19): weighted regression DiDs
S0–S5 on DRDID's own samples, CR3 by lost occupation, t(G − 1); "no test of the difference and no
verdict". The real run used commit 2509204, whose analysis code is identical to b9e270e.

**Simulated-data tests** (`tests/estimators/test_p3_explore_drdid.py`, committed in b9e270e). DGP:
3,000 people, 120 occupations (half in tercile 1, half in tercile 3), occupation effects N(0, 0.15²),
true effect τ = 0.05 on treated × post. With confounding, post-period treated-tercile losses come
more often from low-effect occupations, and a −0.08 sector × post shock hits the treated tercile's
sectors. Criteria as coded: with confounding (seeds 1 and 2), S4 lies within 3 SEs of τ and its 95%
interval covers τ, and S1 lies below τ − 0.04; without confounding (seed 3), S0–S4 each lie within
3.5 SEs of τ. One replication per seed. S5 is not tested (it needs equation (1)'s columns). The
tests pass; the estimates they produced, their Monte Carlo spread and their run time are not
recorded.

**Real run.** 2026-10-28T22:01:48Z, one core, single thread, 165.2 s
(`analysis/exploratory_drdid_fe_meta.json`); all 36 rows in Table 3.

### M.8 Exploratory: diagnostic of DRDID's scores, weights and components (section 6.2, Tables 4–5)

Labelled exploratory: approved by the author on 2026-10-28 after M.7's results; describe and
measure only, no verdicts (docs/decisions.md, "exploratory DRDID weights diagnostic run").

**Design as committed before the run.** Code and tests at commit 3b6a0e0; at 774b3e8 the code also
records the outcome-regression coefficients by cell and the profile of dropped rows. The runner
writes nothing unless every stored DRDID ATT, N and G reproduces to 10<sup>−10</sup> (METHODS.md
section 19.1). An earlier real-data run at 3b6a0e0 was discarded uncommitted after the code gained
those quantities; the quantities common to both runs were identical (METHODS.md section 19.1;
docs/decisions.md). The two additions were therefore made after that earlier run's output existed.

**Simulated-data tests** (`tests/estimators/test_p3_drdid_diagnostic.py`). DGP: terciles 1 and 3,
treatment a logit in age, college and sex; employment probability 0.6 + 0.006 × (age − 40) × post
+ τ × treated × post with τ = 0.05; 4,000 people and 200 occupations unless stated. Checks and
criteria as coded:

| Test | Seeds and size | Criterion |
|---|---|---|
| Kish ESS and shares on known weight vectors | fixed vectors | exact to 10<sup>−12</sup> |
| Reimplementation against `drdid()` | — | ATT equal to 10<sup>−12</sup>; N = 4,000 |
| All seven estimators recover τ; outcome regressions recover the age trend | seeds 1, 2, 3; 8,000 people | each ATT within 4 SEs of τ; post − pre age coefficient 0.006 ± 0.004 |
| Planted treated-like controls | seed 4; 5 planted controls sharing the covariates of 600 treated | 5 scores above 0.95, none trimmed; max weight > 20 × uniform; Kish ESS < 0.2 × the clean one; ATT up by more than 0.1; the top-5% drop-and-rerun lies within 30% of the planted shift from the clean ATT |
| Planted control above the 0.995 trim | seed 4; 1 planted control | zero weight |
| Leave-one-occupation-out | seed 5; 3,000 people, 60 occupations, occupation 7 planted | the planted occupation gives the minimum |
| Runner stops on a non-reproduced ATT, N or G | fixed inputs | stops |

One replication per seed. The tests pass; the estimates they produced, Monte Carlo spreads and run
times are not recorded.

**A rule found wanting and supplemented.** The first design measured influence by contribution
shares, which hold the fitted score and outcome regressions fixed. "The simulated tests showed that
they miss the influence that runs through the fits", so a drop-and-rerun of the top 1% and 5% of
control weights was added (docs/decisions.md, "exploratory DRDID weights diagnostic run",
departures from the brief). Both are reported. The numbers behind "showed" are not recorded.

**Real run.** 2026-10-28T22:31:03Z, commit 774b3e8, one core, 92.0 s
(`analysis/exploratory_drdid_diagnostic_meta.json`); all six stored ATTs reproduced with difference
0. The run started with two idle cores instead of the three the program's compute rule requires
(docs/decisions.md; a process breach, not a methods change).

### M.9 Not recorded

The rule asks for these; the repository does not record them:

- a numerical threshold for "within simulation error" and "about the nominal rate" (section 13);
- for the runs before the freeze, Monte Carlo SEs of coverage, rejection rates and
  `share_no_change`, and the Monte Carlo SE of the mean estimate as its own number (only
  `bias_over_mcse`); the late −2Δ run records them;
- which seed went with which dry-run scenario, beyond the seed ranges, and the seeds of the first
  (weeks) run;
- the closed-form CR3 comparison: its design, criterion, replications, seeds, coverage and run time;
- a separate criterion for the stress scenarios;
- whether the duration model's separation was seen in the simulated run;
- the numerical results, seeds and run times of the estimator tests for Lee-type bounds and the
  weighted FWL transform beyond their pass/fail assertions;
- the numerical results and run times of the simulated-data tests of the two exploratory checks
  (M.7, M.8), and the numbers behind the finding that contribution shares miss influence through
  the fits;
- how the κ MDEs were computed (no committed function).

### M.10 Power report added after the freeze (supplementary)

**Status.** Post-freeze and supplementary: rules 9 and 10 of the econometric standards (author
decisions of 2026-10-29) were adopted four days after the frozen run, and this report was computed
on 2026-10-31 (docs/decisions.md, "Paper 3 power discussion"). It changes no estimate, interval,
label, design or code of the analysis. Rule 9 and rule 10.2 use stored outputs only; the planted
run of rule 10.1 (below) used the real outcomes again, on a design the author fixed on 2026-10-31
before the run. Code:
`ailabor.analysis.p3_power` (METHODS.md section 20), with simulated-data tests in
`tests/estimators/test_p3_power.py`; outputs `analysis/power/rule9_from_dryrun.json` and
`analysis/power/rule10_achieved_power.yaml`; figure `p3_power` (Figure 6). It also supplies two
items M.9 lists as unrecorded: Monte Carlo SEs of the pre-freeze rejection and label rates
(computed now from the stored replications), and a committed function for κ's MDE (from the real
SE, not the design one).

**Rule 9, from the stored dry-run replications.** The inputs are the per-replication files that the
dry run wrote before the freeze (501 replications per scenario; 504 under stress) and the late −2Δ
run (501). Detection means raw p < 0.05, as stored: the dry run did not run Romano–Wolf in each
replication. Points marked "analytic" are not simulated. They average the closed-form power of the
t-test over the standard errors of the 501 null replications, with t(397) as in the dry run.

*Table M10.1. Detection rate by true change (Monte Carlo SE in brackets, pp).*

| Outcome | 0 | ½Δ (analytic) | +Δ / −Δ | 1½Δ (analytic) | +2Δ / −2Δ | MDE at 80%: design (analytic) |
|---|---|---|---|---|---|---|
| Employed at survey | 3.8% (0.9) | 13% | 36% / 38% (2.1–2.2) | 69% | 93% / 92% (1.2) | 5.1 pp (5.1) |
| Kept pace (ρ) | 4.6% (0.9) | 11% | 25% / 31% (1.9–2.1) | 57% | 81% / 80% (1.7–1.8) | 5.9 pp (5.9) |
| Long jobless spell | 2.6% (0.7) | 8% | 17% / 17% (1.7) | 35% | 56% / 56% (2.2) | 8.2 pp (8.1) |

At the strictest Romano–Wolf step (5%/3) the analytic curve gives 23%, 17% and 9% at Δ and MDEs of
5.9, 6.8 and 9.3 pp.

*Table M10.2. Labels, wrong sign, exaggeration and interval width in the dry run.*

| Outcome | *No change of practical size* at 0 (equivalence power) | *Inconclusive* at 0 / ±Δ / ±2Δ | Wrong sign among detections at ±Δ | Median exaggeration among detections at ±Δ | ½Δ, analytic: wrong sign; mean exaggeration | Median 90% / 95% interval width (coverage) | Detection at +Δ under stress |
|---|---|---|---|---|---|---|---|
| Employed | 6.0% | 90% / 61–62% / 7–8% | 0 of 370 | 1.5 | 2.2%; 3.0 | 1.98Δ / 2.37Δ (90%, 96%) | 31% (2.1) |
| ρ | 0% | 95% / 69–75% / 19–20% | 0 of 280 | 1.7 | 3.6%; 3.4 | 2.30Δ / 2.75Δ (91%, 95%) | 26% (1.9) |
| Long spell | 0% | 97% / 83% / 44% | 1 of 167 (0.6%) | 2.1–2.3 | 8.2%; 4.6 | 3.16Δ / 3.76Δ (93%, 97%) | 13% (1.5) |

*No change of practical size* was reached in at most 2% of runs at ±Δ and never at ±2Δ; the rest
of each row is *change detected* (raw p). Widths and coverage are from the null scenario. Under the
other planted scenarios the median widths differ from these by at most 0.05Δ; they are up to 0.19Δ
wider under stress and up to 0.31Δ narrower with permuted exposure.

*Not computable from the stored outputs:* empirical detection at ½Δ and 1½Δ (no scenario was run
there; the analytic points stand in); detection with Romano–Wolf in each replication; family power
(rule 9.6), because long spells were simulated in separate replications (seeds 21–23) from
employment and ρ (seeds 11–13), so no replication holds all three, and Romano–Wolf was not run per
replication; power on the real layout under stress (rule 9.5, second part; the dry run already used
the real layout, and the achieved precision below replaces it); any rule 9 number for κ (one
simulated replication only). Rule 9.7 (forecasts) does not apply.

**Rule 10.2, achieved precision from the real standard errors.** For each estimate: the power of
the two-sided t-test with t(G − 1) against a true change θ, from the stored CR3 standard error and
G alone; the MDE at 80% by root-finding (close to 2.80 × SE at 5%); and the probability of the label
*no change of practical size* at θ, which needs the 90% interval inside ±Δ:

```math
\text{power}(\theta) = \Pr\!\left(|T| > t_{1-\alpha/2,\,G-1}\right),\quad T \sim t_{G-1}\!\left(\theta/\mathrm{SE}\right)
```

```math
\Pr(\text{no change} \mid \theta) = \Phi\!\left(\frac{h-\theta}{\mathrm{SE}}\right) - \Phi\!\left(\frac{-h-\theta}{\mathrm{SE}}\right),\qquad h = \Delta - t_{0.95,\,G-1}\,\mathrm{SE}
```

T is noncentral t with noncentrality θ/SE, and the second probability is 0 when h ≤ 0. α is the
frozen level: 5% for H1–H3 (Romano–Wolf) and 10% for the Benjamini–Hochberg families, each also at
the family's strictest step (α/m: 5%/3 for H1–H3, 10%/3 for κ). Power at the point estimate is not
computed.

*Table M10.3. Achieved precision.* SE and MDE in pp (κ: pp per loss year); power at 5% (H1–H3) or
10% (κ) per test, strictest step in brackets.

| Estimate | SE | G − 1 | MDE at 80% (in Δ) | MDE, strictest step (in Δ) | Power at ½Δ | Power at Δ | Power at 2Δ | *No change* at θ = 0 | Exaggeration at Δ | 90% width |
|---|---|---|---|---|---|---|---|---|---|---|
| H1 employed | 1.76 | 339 | 4.95 (1.65) | 5.73 (1.91) | 14% (6%) | 40% (24%) | 92% (84%) | 4.2% | 1.6 | 1.94Δ |
| H2 ρ | 2.09 | 317 | 5.87 (1.96) | 6.79 (2.26) | 11% (5%) | 30% (17%) | 82% (68%) | 0 | 1.8 | 2.30Δ |
| H3 long spell | 2.36 | 279 | 6.62 (2.21) | 7.66 (2.55) | 10% (4%) | 25% (13%) | 72% (56%) | 0 | 2.0 | 2.59Δ |
| κ employed | 1.77 | 339 | 4.40 (1.47) | 5.26 (1.75) | 22% (10%) | 52% (33%) | 96% (90%) | 4.0% | 1.4 | 1.94Δ |
| κ ρ | 1.84 | 317 | 4.59 (1.53) | 5.49 (1.83) | 21% (10%) | 49% (31%) | 95% (87%) | 0 | 1.5 | 2.03Δ |
| κ long spell | 5.46 | 279 | 13.61 (4.54) | 16.28 (5.43) | 11% (4%) | 15% (6%) | 30% (15%) | 0 | 3.9 | 6.01Δ |
| κ − λ employed | 1.98 | 339 | 4.94 (1.65) | 5.91 (1.97) | 20% (9%) | 45% (27%) | 92% (81%) | 0 | 1.6 | 2.18Δ |
| κ − λ ρ | 2.04 | 317 | 5.09 (1.70) | 6.08 (2.03) | 19% (8%) | 43% (25%) | 90% (79%) | 0 | 1.6 | 2.24Δ |
| κ − λ long spell | 5.35 | 279 | 13.34 (4.45) | 15.96 (5.32) | 11% (4%) | 15% (6%) | 30% (16%) | 0 | 3.8 | 5.89Δ |

Exaggeration: mean ratio of |estimate| to the true change among estimates that clear the per-test
level, normal approximation (Gelman and Carlin 2014). For κ the "no change" column applies the
preregistration's guard (90% interval inside ±Δ per year). An SE of 1.02 pp would give the H1–H3
equivalence label an 80% chance under a true zero.

*Secondary families* (BH at 10%; MDE at 10% per test, strictest step 10%/m in brackets; no margin
is frozen for these, so no Δ ratio): log replacement 7.4 log points (9.2), full-time re-employment
5.5 pp (6.8), same occupation 4.2 pp (5.3), weeks without work 1.5 weeks (1.8), with m = 4;
heterogeneity, nine groups per outcome (m = 9): 5.2–12.8 pp (7.0–17.5) in re-employment, 6.1–14.0
(8.3–19.1) in ρ, 10.2–29.8 (13.9–40.9) in long spells; exposure measures (m = 30), per sd of each
measure: 3.8–4.9 pp in re-employment, 4.5–5.3 in ρ and 6.0–9.5 in long spells, the Webb rows
included **[Webb: not for publication until permission]**. Every row is in
`analysis/power/rule10_achieved_power.yaml`.

**Rule 10.1, planted effects in the real data (rule 10.3's false-alarm rate is its θ = 0 point).**
Author decisions D1–D5 of 2026-10-31; the design was committed (af5cde3) and the code with its
simulated-data tests (2a9d976) before the run (METHODS.md section 21;
`analysis/rule10_proposal.md`). The sample, equation (1), CR3, t(G − 1), raw p and the frozen labels
are those of the corrections run (no Romano–Wolf per draw). In draw b = 0, …, 499
(`default_rng([20261031, 101, b])`), exposure is permuted across the lost occupations, one sign s is
drawn and, for each θ ∈ {0, ½Δ, Δ, 1½Δ, 2Δ}, the target shift τ<sub>i</sub> = sθE<sub>i</sub>Post<sub>i</sub>
is planted by flipping a 0 to 1 with probability min(1, τ<sub>i</sub>/(1 − Ȳ)) (τ<sub>i</sub> > 0) or a 1 to 0
with probability min(1, |τ<sub>i</sub>|/Ȳ) (τ<sub>i</sub> < 0), Ȳ the weighted post-period mean; missing values
stay missing. The cap at 1 was never reached. The realized planted slope averaged θ to within
0.06 pp. Run 2026-10-31, 20:35–22:19 UTC (1 h 44 min wall, about 23 s per grid point and 115 s
per draw on one core; peak memory 1.2 GB per worker): 12 workers on cores 0, 1, 5–9 and 15–19.
The two workers on cores 0 and 1 ran at about 200 s per draw and were stopped after 23 and 24
draws; their remaining 37 draws, with the same seeds, ran on cores 5–9 and 15–19 (logged in
`logs/p3_planted_run.log`). All 500 draws are reported. Output `analysis/power/rule10_planted.json`;
draws in `data/interim/p3/planted/`.

*Table M10.4. Planted effects in the real data, 500 draws per row.* Detection is raw p < 0.05 (MC SE
in brackets, pp). "Real-SE curve" is the rule 10.2 power at that θ from the real SE. "Recovered" is
the mean of sβ̂ at θ minus its mean at θ = 0 (the common baseline of each draw; at θ = 0 the
baseline itself), in pp. Coverage is of the planted sθ (at θ = 0, of zero) by the 95% interval.

| Outcome | θ | Detection | Real-SE curve | *No change* | *Inconclusive* | Wrong sign among detections | Median exaggeration among detections | Recovered | 95% coverage | Median SE |
|---|---|---|---|---|---|---|---|---|---|---|
| Employed | 0 | 4.0% (0.9) | 5% | 19.8% | 76.2% | — | — | −0.17 (baseline) | 96.0% | 1.58 |
| Employed | ½Δ | 12.4% (1.5) | 14% | 16.6% | 71.0% | 0 of 62 | 2.46 | 1.51 | 96.4% | 1.58 |
| Employed | Δ | 41.6% (2.2) | 40% | 3.4% | 55.0% | 0 of 208 | 1.37 | 3.04 | 94.8% | 1.58 |
| Employed | 1½Δ | 77.2% (1.9) | 72% | 0.4% | 22.4% | 0 of 386 | 1.05 | 4.52 | 95.8% | 1.59 |
| Employed | 2Δ | 96.8% (0.8) | 92% | 0 | 3.2% | 0 of 484 | 0.98 | 6.02 | 96.8% | 1.59 |
| ρ | 0 | 3.2% (0.8) | 5% | 3.2% | 93.6% | — | — | −0.02 (baseline) | 96.8% | 1.80 |
| ρ | ½Δ | 11.2% (1.4) | 11% | 4.2% | 84.6% | 1 of 56 | 2.69 | 1.51 | 96.6% | 1.80 |
| ρ | Δ | 39.0% (2.2) | 30% | 0.8% | 60.2% | 0 of 195 | 1.48 | 3.03 | 96.4% | 1.79 |
| ρ | 1½Δ | 70.6% (2.0) | 57% | 0.2% | 29.2% | 0 of 353 | 1.13 | 4.53 | 97.2% | 1.78 |
| ρ | 2Δ | 93.0% (1.1) | 82% | 0 | 7.0% | 0 of 465 | 1.02 | 6.04 | 96.8% | 1.79 |
| Long spell | 0 | 4.2% (0.9) | 5% | 0 | 95.8% | — | — | +0.29 (baseline) | 95.8% | 2.74 |
| Long spell | ½Δ | 10.2% (1.4) | 10% | 0 | 89.8% | 1 of 51 | 3.89 | 1.51 | 96.4% | 2.73 |
| Long spell | Δ | 20.0% (1.8) | 25% | 0 | 80.0% | 1 of 100 | 2.17 | 2.98 | 97.2% | 2.71 |
| Long spell | 1½Δ | 38.6% (2.2) | 48% | 0 | 61.4% | 0 of 193 | 1.53 | 4.45 | 96.4% | 2.71 |
| Long spell | 2Δ | 62.6% (2.2) | 72% | 0 | 37.4% | 0 of 313 | 1.25 | 6.00 | 96.4% | 2.70 |

Read beside Table M10.1 (dry run) and M10.3 (real-SE curve). The detection rates agree with the
dry run at Δ and 2Δ for re-employment (41.6% and 96.8% against 36–38% and 92–93%) and long spells
(20.0% and 62.6% against 17% and 56%), and are higher for ρ (39.0% and 93.0% against 25–31% and
80–81%). They differ from the real-SE curve in the direction of the permuted fits' standard errors
(1.58, 1.80 and 2.72 pp, against real SEs of 1.76, 2.09 and 2.36): shuffled exposure is estimated
more precisely than the real exposure for re-employment and ρ, and less precisely for long spells.
Which of the two is the better guide to the real test is not settled by this run; the real-SE
curve is the one the paper quotes. At θ = 0 the estimates average −0.04, +0.05 and −0.07 pp
(each within one Monte Carlo SE of zero), so the permuted null is centred. Multiplied by each draw's
sign they average −0.17, −0.02 and +0.29 pp (2.6, 0.2 and 2.6 Monte Carlo SEs from zero), a chance
pairing of signs and permutations that is common to every θ of a draw; net of it, the planted
increments are recovered to within 0.06 pp.

**Rules 10.3 to 10.5 otherwise, and family power.** No other placebo was added (D2). Sensitivity
(D3): the frozen Rambachan–Roth grid stands, and the breakdown point for any statement relative to
±Δ is M̄ = 0, because the 95% interval of the HonestDiD target under exact parallel trends
([−4.7, 3.4], [−6.3, 3.8], [−3.7, 10.8]) already crosses −Δ or +Δ. Family power (D4) is not
computed; it is at most the smallest single-test power at Δ, 25% at 5% per test and 13% at 5%/3.
Rule 10.5 (replication at the looks) is the revisit policy's 2028 and 2030 DWS looks.

---

## Figures proposed but not made

Each would draw only stored numbers (presentation, no estimation) unless stated.

1. **Competing-risks forest plot**: Fine–Gray SHRs (same vs different occupation; lower and upper
   censoring) beside the cloglog hazard ratio. Stored numbers suffice.
2. **Tercile contrasts, two estimators**: equation (1) level effects against DRDID ATTs, both
   contrasts, three outcomes. Stored numbers suffice.
3. **Balance**: weighted means by tercile × period (Table A5), with the age contrast marked.
4. **Heterogeneity forest plot**: Table A6 with the between-group differences as a second panel.
5. **Bounds**: Lee and Manski bounds with their confidence regions on one axis, to show how
   assumptions narrow the identified set.
6. **A9 exploratory split**: low vs high automation β per outcome, labelled exploratory.
7. **Rambachan–Roth at 50% and 90%**: needs a HonestDiD re-run (not stored); proposal only.
8. **Cumulative incidence curves** for same- vs different-occupation re-employment by exposure
   tercile and period: needs new computation from the competing-risks data; proposal only.
