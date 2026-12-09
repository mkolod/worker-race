# Pre-registration: Paper 3, the worker race (CPS Displaced Worker Supplement strand)

**Status: approved text, not yet frozen.** The author decided A1–A10 on 2026-10-24, all as proposed
(appendix). Freezing follows the dry run (section 0). Nothing in this document was chosen after looking at
outcomes: before freezing, only row counts by wave and loss year, code coverage, and correlations
among exposure measures have been examined (docs/data_sources.md).

Sources of design rules: docs/program_plan.md (Paper 3, the race in worker units),
docs/econometrics_standards.md (ES), docs/decisions.md, docs/HANDOFF.md.

## 0. Procedure and freezing

1. The author approves this document (PR review); open [A#] items are resolved in the text.
2. Analysis code for every pre-specified estimate is written and run end to end on **simulated
   outcomes** (known effects, section 13) and on **permuted outcomes** (exposure shuffled across
   occupations). Real outcome columns are not read by the analysis code before step 4.
3. The minimum detectable effects (section 12) are computed from the sample's size and exposure
   distribution, with no outcome data, and added here.
4. Freeze: the approved document, the analysis code and `config/p3_prereg.yaml` (codes and cut-offs
   referenced below) are merged to main and tagged `prereg-p3-v1`; the tag, commit and the
   document's sha256 are logged in docs/decisions.md. Only then are real outcomes used.
5. Any later change is a deviation: logged in docs/decisions.md with date and reason, and results
   are reported both ways. Analyses not listed here are labelled exploratory.

An external registry (OSF, AEA) would add a public timestamp but publishes the design; that is the
author's call and is not part of this procedure unless decided.

## 1. Question and estimand

**Question (program_plan.md, Paper 3).** Do workers displaced from AI-exposed occupations recover
their earning power as well as other displaced workers, and did that change after generative AI
(ChatGPT, 30 Nov 2022)?

**Estimand.** The change, from pre-2022 to post-2022 job losses, in the gradient of displaced
workers' outcomes with respect to the AI exposure of the lost occupation, within lost occupation
and within industry-by-loss-year. It is a difference in exposure gradients among displaced workers,
not the effect of being displaced, and not the effect of AI on displacement itself.

**The race in worker units.** The headline outcome is the program's ρ: re-employed at or above the
pre-shock wage. Following HANDOFF decision 2, the pre-shock wage is the worker's own real weekly
earnings at the lost job (A1).

## 2. Hypotheses and how each can fail

All tests are two-sided. No direction is presumed: a gradient that worsens, improves or does not
change are equally reportable findings. For each confirmatory outcome <i>Y</i>, β is the coefficient on
<i>E<sub>o</sub></i> × Post<sub>ℓ</sub> in equation (1); exposure is standardized (section 4.1), so β is the post-2022
change in the outcome per one standard deviation of exposure.

| | Outcome | Null | Smallest effect of interest Δ (A2) |
|---|---|---|---|
| H1 | Employed at survey | β = 0 | 3 percentage points |
| H2 | Re-employed at ≥ pre-shock real weekly earnings (ρ) | β = 0 | 3 percentage points |
| H3 | Long jobless spell: not re-employed, or re-employed only after more than 26 weeks (section 4.2; D3) | β = 0 | 3 percentage points |

**Decision rule, fixed in advance, for each H (with Romano–Wolf adjusted p-values, section 7):**
- *Change detected:* adjusted p < 0.05; reported with its sign, whichever it is.
- *No change of practical size:* the 90% confidence interval lies inside (−Δ, +Δ)
  (two one-sided tests at 5%).
- *Inconclusive:* neither. Reported as such, not as "no effect".

**How the paper's central claim can fail.** If H1–H3 all fall in "no change of practical size",
the conclusion is that, through 2025 losses, displaced workers from AI-exposed occupations did no
worse and no better, relative to other displaced workers, than before 2022. If pre-trends or
placebo tests fail (section 9), the design cannot separate AI from other forces and the post-2022
estimates are reported as descriptive only.

## 3. Data and sample

**Data.** IPUMS CPS January supplements 2018, 2020, 2022, 2024, 2026 (extract 2,
data/processed/p3/dws_person.parquet; built by `make data-p3`, provenance in data/provenance.jsonl).
Jan 2024 lost-job earnings come from the Census public-use file (docs/decisions.md 2026-10-24).
Repeated cross-sections, not a panel.

**Sample (primary)** (A3):
- Displaced workers as defined by BLS: `DWSTAT == 1` (lost a job in the three prior calendar years
  because of plant closing or moving, insufficient work, or position or shift abolished).
- Age 20–64 at survey.
- Loss year known (`DWLASTWRK` 1–3) and in the pre-period 2015–2019 or the post-period 2023–2025
  (A4):
  - 2020–2021 losses (COVID) are excluded from the primary sample and enter a robustness check.
  - 2022 losses are excluded: the ChatGPT release (30 Nov 2022) falls inside the year and the
    survey does not give the month. Robustness assigns them to the pre-period.
- Lost occupation mapped to OCC2010 and scored by the primary exposure measure (unknown occupation,
  code 9990, is excluded; 342 people across all job losers).
- Lost job a wage or salary job: `DWCLASS` 1–3 (government, private for-profit, private
  non-profit). This drops unpaid family work (code 5) and unknown class (96–99), about 2% of
  displaced workers; no displaced worker has a self-employed lost job (code 4).

Counts in the pipeline before the age and class restrictions (DWREAS 1–3, any DWSTAT): 4,838
losses in 2015–2019 and 2,505 in 2023–2025; 417 distinct lost OCC2010 codes. Post-period losses
come from the 2024 wave (2023) and the 2026 wave (2023–2025).

## 4. Variables

### 4.1 Treatment: exposure of the lost occupation

- **Primary:** Eloundou et al. human-rated beta (`eloundou_human_beta`), frozen at commit 0471612, on
  OCC2010 (A5).
- **Standardization:** mean 0, sd 1 across OCC2010 cells weighted by OEWS May 2021 employment. Fixed
  outside the estimation sample, so it does not depend on who is displaced.
- **Continuous** in the confirmatory model; **terciles** (same weights) for level effects by bin
  (ES: continuous intensity) and for the selection bounds.

### 4.2 Outcomes

Earnings are deflated by CPI-U (all items, not seasonally adjusted, FRED CPIAUCNS): lost-job
earnings by the loss year's annual average, current earnings by January of the survey year.

| Outcome | Definition |
|---|---|
| Employed at survey (H1) | `EMPSTAT` in {10, 12} |
| ρ (H2) | Employed at survey and real `DWWEEKC` ≥ real `DWWEEKL`; 0 if not employed; missing if `DWWEEKL` is missing |
| Long jobless spell (H3) | 1 if not employed at survey and never asked the weeks question (`DWWKSUN` code 999: the Census universe asks it only of people who have worked since the loss), or `DWWKSUN` > 26; 0 if `DWWKSUN` ≤ 26; missing for don't know / refused / no response, and for losses under two calendar years before the survey (so every loss has at least 13 months in which a 26-week spell can be observed). 27+ weeks is BLS's long-term unemployment. |
| Weeks without work (secondary) | `DWWKSUN`, capped at 52 (the lowest top-code across waves: 52, 52, 77, 54, 54); defined only for people who worked again, so selected; reported with Lee-type bounds |
| Log earnings replacement (secondary) | log real `DWWEEKC` − log real `DWWEEKL`, re-employed only |
| Re-employed full time (secondary) | Employed at survey and `DWHRSWKC` ≥ 35 |
| Same occupation (secondary) | Re-employed and current OCC2010 = lost OCC2010 |

**Top-codes.** Weekly earnings top-codes differ by wave (lost and current 2884.61 through 2022;
in 2024 lost 11317.25 (Census file) and current 6675.12; in 2026 lost 5280 and current 6675.12). For ρ and the
replacement ratio, both earnings are capped at 2884.61 nominal in every wave before deflating, and
pairs with either side at that cap are flagged; robustness drops flagged pairs (ES: censoring).

### 4.3 Controls

Pre-determined or measured at the lost job only. Never re-employment industry or occupation (ES:
bad controls).
- Fixed effects: lost OCC2010 (absorbs the exposure main effect); lost major industry (DWIND1990
  grouped to about 13 sectors) × loss year (absorbs industry shocks, including the 2022–23 rate
  shock, so β uses within-industry variation as program_plan.md requires); years since loss (1, 2, 3);
  state.
- Covariates: age (5-year bins), sex, race and Hispanic origin, education (4 groups), marital status,
  tenure at the lost job (`DWYEARS`, bins 0–2, 3–5, 6–10, 11+), full-time at the lost job
  (`DWFULLTIME`).

## 5. Identification and estimating equation

```math
Y_i = \beta \,\bigl(E_{o(i)} \times \text{Post}_{\ell(i)}\bigr) + \alpha_{o(i)} + \gamma_{k(i)\,\ell(i)} + \delta_{s(i)} + \eta_{r(i)} + X_i'\theta + \varepsilon_i \qquad (1)
```

<i>o</i> = lost OCC2010, ℓ = loss year, <i>k</i> = lost major industry, <i>s</i> = years since loss
(1, 2, 3), <i>r</i> = state, <i>X<sub>i</sub></i> = covariates (section 4.3); Post<sub>ℓ</sub> = 1[ℓ ≥ 2023].
<i>E<sub>o</sub></i> is standardized exposure of the lost occupation.

The race outcome (H2) for worker <i>i</i>, with real weekly earnings <i>w<sub>i</sub></i><sup>now</sup> now and
<i>w̄<sub>i</sub></i> at the lost job:

```math
\rho_i = \mathbf{1}[\text{employed}_i] \cdot \mathbf{1}\bigl[w_i^{\text{now}} \ge \bar w_i\bigr]
```

**Identifying assumption.** Absent generative AI, the exposure gradient of displaced workers'
outcomes, within occupation and industry-by-year, would have followed its pre-2022 path
(parallel trends in exposure intensity). Continuous-treatment DiD also needs that the gradient
compares like with like across exposure levels; ES requires level effects by exposure bin and a
test for selection on gains, reported with the main estimate.

**Threats and what answers each:**
- Rate shock and tech layoffs: industry × loss-year FE; tech-exclusion robustness.
- Composition of who is displaced changing with exposure: balance of pre-determined covariates by
  exposure tercile × period; doubly robust DiD (Sant'Anna–Zhao) on tercile contrasts as secondary.
- Post-period loss years observed at different horizons: years-since-loss FE; robustness
  interacts them with exposure.
- Non-AI forces with a 2022 break by exposure: placebo treatments (section 9).

**Linear probability models** for binary outcomes (coefficients are the estimand; ES: binary
outcomes). Nonlinear models only as secondary checks with average marginal effects.

## 6. Inference

- Clusters: lost OCC2010 (treatment varies at occupation level; about 400 clusters). Never on
  exposure terciles (ES: Moulton).
- SEs: CR3 (pyfixest `CRV3`) primary; CR1 reported. The wild cluster bootstrap is required only if a
  specification has fewer than 50 clusters (e.g. heterogeneity cells).
- Weights: DWS supplement weight `DWSUPPWT` primary (A6); unweighted reported alongside. DWS
  replicate weights are not used (not verified to exist for the supplement).
- R reference reproduces each headline estimate (fixest; ES rule R6).

## 7. Multiple testing

- **Confirmatory family:** H1, H2, H3 (three OLS estimates of β in equation 1). Romano–Wolf
  step-down adjusted p-values, wild cluster bootstrap with 999 draws (pyfixest `rwolf`). pyfixest's
  wild bootstrap does not take weights, so it runs on the weighted Frisch–Waugh–Lovell transform
  (outcome and E × Post demeaned by the fixed effects with the weights, times √w), which reproduces
  the weighted β exactly (tests/estimators/test_p3_fwl_weighted.py).
- **Secondary families** (each Benjamini–Hochberg at 10%): secondary outcomes; heterogeneity
  (section 11); exposure-measure comparison (section 8); acceleration (section 11, three outcomes).

## 8. Measurement error and the other exposure measures

All coefficients below are reported in one table and one figure, whatever they show; the spread
across measures is a finding in itself (literature report).

- **Same rubric:** Eloundou GPT-4 beta; human and GPT-4 alpha and gamma; the pre-2022-task recomputation
  (`elotask_pre2022_human_beta`).
- **Other O*NET-based:** Felten AIOE (also the pre-generative-AI placebo, per docs/decisions.md;
  but note it correlates 0.88 with Eloundou, which weakens it as a placebo; so Webb robot exposure and RTI are added as placebo treatments (A8)).
- **Independent sources:** Brynjolfsson–Mitchell–Rock SML (crowd rubric, 2016–17); Webb AI
  (patents to 2019), v0.2 percentiles primary for Webb, v0.1 reported.
- **ORIV (secondary)** (A7): Eloundou human beta instrumented by SML and vice versa (obviously
  related IV, stacked; linearmodels), with effective F, LIML and Anderson–Rubin intervals (ES:
  weak IV). Pre-specified diagnostics: correlation and implied reliability ratio. Webb is not used
  as an instrument: its AI score is almost uncorrelated with the others on OCC2010 (Spearman 0.08
  with Eloundou), so it does not measure the same latent exposure; it is reported as a separate
  construct.
- **Terciles:** misclassification of a binary regressor is non-classical, so for the top vs
  bottom tercile × post contrast report (Kane–Rouse–Staiger 1999; Black–Berger–Scott 2000): OLS on
  the primary terciles (biased toward zero), OLS on the people whose primary and SML terciles agree
  (less so), and IV using SML-tercile × post as the second report (biased away from zero), with the
  first-stage F and the share of agreeing reports. The effect lies between the larger-magnitude OLS
  and the IV estimate if the two reports' errors are independent of each other and of the outcome
  and the misclassification rates sum to less than one; if the OLS and IV signs differ, no bound is
  reported (ES: errors in variables).
- **Blinded human-coded validation subsample** (program_plan.md), designed here before any rating:
  25 OCC2010 occupations drawn at random from each primary-exposure tercile among the lost
  occupations in the primary sample, 2 Core tasks drawn at random from each occupation's tasks in
  Eloundou et al.'s labelled set, 150 tasks in random order (seed 20261024;
  `ailabor.analysis.p3_validation`). The author rates each task E0–E3 on a page that shows only
  the occupation title and task text, with the rubric of arXiv 2303.10130 v5 Appendix A.1 verbatim
  and one added instruction: rate the model the rubric describes (2023, about 2,000 words of input),
  not today's models. E3 is folded into E2, as in the paper. Reported, whatever they show: Cohen's κ
  and raw agreement with the GPT-4 labels and with the human labels (three categories, and E1 vs
  not), and the Spearman correlation across the 75 occupations between the author's
  beta-equivalent (E1 + ½ E2, two tasks each) and `eloundou_human_beta`. No threshold makes the
  primary measure change: the statistics describe its reliability and feed the ORIV reliability
  discussion. Items flagged unsure are kept and also reported separately.

## 9. Pre-trends and placebo tests

- **Event study.** Replace <i>E<sub>o</sub></i> × Post<sub>ℓ</sub> by Σ<sub><i>j</i> ≠ 2019</sub> β<sub><i>j</i></sub> <i>E<sub>o</sub></i> 1[ℓ = <i>j</i>]
  for <i>j</i> ∈ {2015, …, 2018, 2023, 2024, 2025}. Pre-period coefficients are shown; Rambachan–Roth
  relative-magnitude sensitivity with M̄ = 1 primary, also 0.5 and 2 (HonestDiD; ES: pre-trends).
  Pretesting does not select the specification (ES: pretest bias).
- **Placebo date.** Within 2015–2019 only, a fake break at ℓ ≥ 2018 using equation (1).
- **Placebo treatments** (no reason for a 2022 break in their gradient): Webb robot exposure; the
  Autor–Dorn routine task intensity; AIOE (per docs/decisions.md, with the caveat in section 8).
- **Consequence, fixed now:** if the joint test of pre-period coefficients rejects at 5% and the
  Rambachan–Roth interval at M̄ = 1 includes zero, H1–H3 results are reported as descriptive, not
  causal.

## 10. Robustness (all reported)

1. Include 2020–2021 losses (COVID years with their own E × year terms).
2. Assign 2022 losses to the pre-period.
3. Exclude lost jobs in tech (DWIND1990 codes for communications and computer and data processing
   services; code list in config/p3_prereg.yaml).
4. Detailed lost-industry × post FE instead of major industry × loss year.
5. Exposure × years-since-loss interactions.
6. Unweighted.
7. Drop earnings pairs at the top-code cap.
8. Long-tenured displaced only (tenure ≥ 3 years, the BLS headline definition).
9. Exposure terciles instead of continuous.
10. Drop the 2022 wave entirely (ES: repeated cross-sections).
11. Bounds for the missing pre-shock wage (H2 only; D2). About 21% of the sample have no lost-job
    earnings, so ρ is undefined for them (17–26% across exposure terciles × period, examined
    before freezing; lost-job earnings are pre-determined, not an outcome). H2 is re-estimated with
    the missing ρ set to 0 (not keeping pace; lower bound) and to the employed indicator (keeping
    pace if employed; upper bound), on the full sample.

## 11. Secondary analyses

- **Level effects by exposure bin** (terciles × post), for each confirmatory outcome.
- **Duration:** time to re-employment as a grouped duration (4-week intervals), complementary
  log-log with interval, sector, loss-year and years-since dummies, E and E × Post; SEs clustered
  by lost occupation (statsmodels GLM), and an occupation frailty in the R lme4 reference. Sector ×
  loss-year cells and occupation dummies are not used: cells with no exit cause separation. People not yet
  re-employed are right-censored at the time since the loss, which is known only to the calendar
  year: censoring is set at the lower end (January of the survey year minus December of the loss
  year), with the upper end as a sensitivity check;
  competing risks re-employed in same vs different occupation (Fine–Gray, R survival).
- **Conditional earnings:** log replacement among the re-employed, with Lee-type bounds and Manski
  bounds; the Lee bounds cover only the always-re-employed (ES: selection). Implementation:
  Semenova's `basic_lee_bound` (github.com/vsemenova/leebounds, commit 8c79595; no licence, so
  downloaded at run time and never committed) for top vs bottom exposure tercile, within cells of
  age (20–34, 35–54, 55–64) × college, with the direction of selection free in each cell
  (conditional monotonicity on a discrete X), aggregated by always-taker mass; per period, and the
  change [L<sub>post</sub> − U<sub>pre</sub>, U<sub>post</sub> − L<sub>pre</sub>]. Confidence
  regions from 999 cluster-bootstrap draws over lost occupations (the same draw for both periods)
  and Semenova's `compute_confidence_region`. Her general routines are not used: they drop the
  weights in the first stage and stop on a failed draw (R/p3_leebounds.R).
- **Heterogeneity (pre-specified):** age (20–34, 35–54, 55–64), college degree vs not, sex, tenure
  ≥ 3 years. RIF / unconditional quantile regression for the replacement ratio at the 25th, 50th
  and 75th percentiles.
- **Acceleration (A11).** If capability compounds faster than workers adjust, the exposure gap
  should widen from one post-2022 loss cohort to the next; if adjustment keeps pace, it should not;
  it may also narrow. Equation (1) is augmented with an exposure × post × loss-year trend:

```math
Y_i = \beta\, E_o \text{Post}_\ell + \kappa\, E_o \text{Post}_\ell\,(\ell - 2024) + \lambda\, E_o (1-\text{Post}_\ell)(\ell - 2017) + \textstyle\sum_{s} \phi_s E_o \mathbf{1}[s_i = s] + \dots
```

  κ (change in the gap per loss year after 2022) is the parameter of interest, tested two-sided for
  H1–H3 outcomes as one secondary family. λ is the same slope within 2015–2019 and serves as its
  placebo: κ is read as acceleration only relative to λ, and κ − λ is reported. Because the 2025
  cohort is observed only one year after the loss and the 2023 cohort at one and three years,
  exposure × years-since-loss terms (φ<sub>s</sub>, identified mainly from the pre-period) are
  included. With three post-period cohorts the power is low; the dry run reports its MDE, and an
  insignificant κ is not read as evidence of no acceleration unless its interval lies inside ±Δ
  per year.
- **Augmentation vs automation:** no pre-2022 measure separates them. A split by Eloundou's GPT-4
  automation rubric (T0–T4, rated 2023) is **exploratory** only (A9).

## 12. Power

Minimum detectable effects (80% power, 5% two-sided, CR3, the primary sample of 5,961 displaced
workers in 398 occupation clusters) come from the dry run (section 13): the standard error of β over
501 simulated replications, scaled to the largest possible outcome standard deviation (0.5 for a
binary outcome, 26 weeks for weeks capped at 52), so they use no outcome data. Published BLS
aggregates were the planned source of outcome variances; the worst-case bound replaces them because
it needs no outside number and can only overstate the MDE.

| Outcome | Δ | MDE (simulated sd) | MDE (worst-case sd) | Power at Δ | Power at 2Δ |
|---|---|---|---|---|---|
| H1 employed | 3 pp | 5.1 pp | 5.4 pp | 36–38% | 93% |
| H2 ρ | 3 pp | 5.9 pp | 6.2 pp | 25–31% | 81% |
| H3 long jobless spell (D3) | 3 pp | 8.2 pp | 8.9 pp | 17% | 56% |
| A11 κ, per loss year | Δ per year | 5.0 pp (H1), 6.9 pp (H2), 15.6 pp (H3; only the 2023 and 2024 cohorts) (simulated sd; one replication) | | | |

**Stated in advance:** H1 and H2 are powered to detect changes of about 5–6 percentage points, and
H3 about 8–9 points, per sd of exposure, not 3. When the true change is zero, the "no change of practical size" verdict was
reached in 6% (H1) and 0% (H2) of simulated samples, so for H1 and H2 an "inconclusive" result is
the expected outcome of a true null and will be reported as such; the same holds for H3 (0% of
simulated nulls reached it). The acceleration test (A11) can detect only large changes per cohort,
and for H3 rests on two post-2022 cohorts.

## 13. Dry run on simulated outcomes

The full analysis runs on outcomes simulated on the real covariates and exposure with known β
(0, ±Δ, ±2Δ), and on permuted exposure. Pass criteria: estimates recover the known β within
simulation error; nominal coverage of 95% intervals within 93–97% over at least 500 replications;
permuted runs reject at about the nominal rate. Estimator tests go in tests/estimators, Python–R
cross-checks in tests/crosscheck (CLAUDE.md).

## 14. Reporting

- Every estimate listed here goes to papers/p3_worker_race/analysis/findings.yaml, whatever its
  sign or significance, with its SE, CI, N and clusters.
- Findings that displaced workers from exposed occupations fared worse, better or no differently
  get equal prominence (HANDOFF decision 1).
- Exploratory analyses are reported in their own section and never relabelled as confirmatory.

## 15. Out of scope for this document

The task distance of actual switches (matched CPS monthly panels, SIPP; Gathmann–Schönberg
distance; destination exposure from Paper 2) and the long-horizon earnings path (PSID, SIPP) get
their own pre-registration before their outcome data are examined (A10).

## Appendix: decisions for the author

| # | Choice | Decision (2026-10-24 unless open) | Alternatives considered |
|---|---|---|---|
| A1 | Pre-shock wage in ρ | Worker's own real lost-job weekly earnings | Occupation's pre-2022 median wage (OEWS 2021) |
| A2 | Smallest effects of interest | 3 pp (H1, H2, and H3 after D3), per sd of exposure | Other values; or no equivalence test, only "detected / not detected" |
| A3 | Sample | BLS displaced (`DWSTAT` 1), age 20–64, any tenure | All job losers (DWREAS 1–6); long-tenured only; age 25–64 |
| A4 | Periods | Pre 2015–2019, post 2023–2025; 2020–21 and 2022 out (in robustness) | 2022 losses in the pre-period; COVID years dummied in the primary |
| A5 | Primary exposure variant | Eloundou human beta | GPT-4 beta; pre-2022-task recomputation |
| A6 | Weights | `DWSUPPWT` primary, unweighted alongside | Unweighted primary |
| A7 | ORIV pair | Eloundou human beta with SML; Webb reported separately | Include Webb; no ORIV |
| A8 | Placebo treatments | Webb robots and RTI added to AIOE | AIOE only (the 2026-10-24 decision, now extended) |
| A9 | Augmentation vs automation | Exploratory only | Pre-specified secondary using the T-rubric |
| D1 | Δ for H1 and H2, given MDEs of 5–6 pp | Keep 3 pp; low power stated in section 12 | Raise Δ to the MDE |
| D2 | Missing pre-shock wage (21%) | Bounds as robustness check 11 | No adjustment |
| D3 | H3 definition (weeks are asked only of people who worked again) | Long jobless spell indicator, losses ≥ 2 years before survey | Weeks among the re-employed with Lee bounds; censored duration model as H3 |
| A11 | Acceleration test | Added 2026-10-24 by the author, as a secondary test (section 11) | Not tested; exploratory only |
| A10 | Scope | DWS strand only; switch distance and long horizon later | One document for all strands |
