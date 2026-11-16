# Paper 3 methods as implemented

This file describes in plain English what the code does for `preregistration/p3_worker_race.md`
(A1–A11 and D1–D3, decided by the author on 2026-10-24; frozen under the tag `prereg-p3-v1`, commit
f42aef1, on 2026-10-25; run the same day). It was written after the run, as documentation only: no
result, code, configuration, preregistration text or decision was changed for it. Where this file
and the preregistration differ, the preregistration governs; every difference found is listed in
section 17, "Where code, text and record disagree". Section numbers (§) refer to the
preregistration.

**Post-run corrections (2026-10-28, author-approved).** The author decided to correct the analysis
to the preregistration's text (docs/decisions.md, 2026-10-28). Sections 1–16 describe the frozen run
as implemented at the tag; section 18 describes what the corrections run
(`analysis/p3_corrections.py`, output `findings_corrected.yaml`) changes, and section 17 marks each
item resolved or open.

Code (all under `src/ailabor/` unless stated):

- `ingest/ipums_cps.py`, `ingest/p3.py` — the pulls of §3 (IPUMS extract; exposure files,
  crosswalks, CPI, the Census January 2024 file, Semenova's code)
- `build/crosswalks.py` — SOC → Census → OCC2010 crosswalks ("X")
- `build/exposure.py` — exposure measures on OCC2010 ("EX")
- `build/panels.py` — the person-level DWS panel, target `dws` ("P")
- `analysis/p3_dws.py` — the guarded loader, sample, variables and every pre-specified estimate,
  `run_all` ("D")
- `analysis/p3_run.py` — the real-data runner and the deviation-1 rerun ("RUN")
- `analysis/p3_dryrun.py` — simulated outcomes, Monte Carlo and minimum detectable effects ("DR")
- `analysis/p3_validation.py` — the blinded validation subsample of §8 ("V")
- `analysis/p3_power.py` — power report added after the freeze, rules 9 and 10.2 ("PW"; section 20)
- `analysis/p3_planted.py` — planted effects in the real data, rule 10.1 ("PL"; section 21)
- `R/p3_reference.R` — fixest cross-check, HonestDiD, DRDID, the occupation-frailty duration model
- `R/p3_leebounds.R` — Lee-type bounds with Semenova's `basic_lee_bound`
- `config/p3_prereg.yaml` — every code and cut-off fixed in advance; `config/dws_coding.yaml`,
  `config/samples.yaml` (`dws_extract`), `config/exposure.yaml`, `config/sources.yaml` (build side)
- `papers/p3_worker_race/analysis/figures/make_inputs.py`, `make_figures.R` — figures from the
  stored record

Tests: `tests/unit/test_p3_analysis.py`, `tests/unit/test_p3_build.py`;
`tests/estimators/test_p3_fwl_weighted.py`, `tests/estimators/test_p3_leebounds.py`;
`tests/figures/test_paper_figures.py` (Paper 3 case). There is no Paper 3 file in
`tests/crosscheck/` (section 17, item 15). The dry run (`DR`, §13) is the simulated-data validation
of equation (1) with CR3.

## 1. Freezing and the guard (§0)

- **Guarded loader.** `D.load(real_outcomes=False)` reads only `D.PREDETERMINED` and the `exp_*`
  columns of `data/processed/p3/dws_person.parquet`. With `real_outcomes=True` it raises
  `PermissionError` unless `D.frozen()` finds the tag `D.TAG` = `prereg-p3-v1`; then it also reads
  `D.OUTCOMES` (EMPSTAT, DWWEEKC and its top-code flag, DWWKSUN and its special code, DWHRSWKC,
  OCC2010). DWWEEKL, the lost-job wage, is pre-determined and readable before the freeze (it
  enters ρ as the benchmark, not as an outcome).
- **Runner.** `RUN.main` refuses unless the tag exists and `git diff --name-only prereg-p3-v1` is
  empty on `RUN.FROZEN_PATHS`: the whole of `src/ailabor/analysis/`, `R/p3_reference.R`,
  `R/p3_leebounds.R`, `config/p3_prereg.yaml` and the preregistration. The build code
  (`build/`, `ingest/`) and the build configs are not in the list (section 17, item 16). The
  frozen run's `findings_meta.json` records tag commit = HEAD = f42aef1 and run time
  2026-10-25T15:00:43Z.
- **Freeze record.** docs/decisions.md, "2026-10-25: Paper 3 preregistration frozen": tag on
  f42aef1 (merge of PR #13), sha256 of the preregistration at the tag
  `7e566c12…9eeae19`.
- **Shared code path.** The dry run (`DR.report`) and the runner call the same `D.run_all`; the only
  difference is the outcome columns (simulated vs `D.outcomes` on the real columns).
- **Tests:** `test_p3_analysis.py::test_load_refuses_outcomes_before_freeze` (loader refuses
  without the tag; outcome and pre-determined lists are disjoint). The runner's refusal has no
  unit test.

## 2. Data and sample (§3; A3, A4)

- **Panel** (`P.build_dws`, `make data-p3`): IPUMS CPS January basic + DWS, samples cps2018_01s,
  cps2020_01s, cps2022_01s, cps2024_01s, cps2026_01s (extract 2, `config/samples.yaml`
  `dws_extract`), rows with `DWREAS` 1–6 (19,052 rows). `P.clean_dws`: IPUMS special codes to
  missing (`config/dws_coding.yaml` `special_from`, the raw code kept as `*_special`, e.g.
  `DWWKSUN_special` = 999 for "not asked"), DWWEEKL set missing for the 2024 wave (IPUMS stores
  0.00), per-wave top-code flags (`topcodes`), and loss year ℓ = YEAR − DWLASTWRK for DWLASTWRK
  1–3. `P.patch_dwweekl`: the 2024 lost-job wage from the Census public-use file (PRSLWKLY / 100,
  negative = missing; top-code flag from PTSLWKLY), linked on HRHHID, HRHHID2 and line number
  (decision 2026-10-24, "exposure measure, data gaps and licences"). `P.lost_occ2010`: DWOCC to
  OCC2010 through the OCC → OCC2010 pairs IPUMS assigns to current jobs in the same wave
  (`X.cps_occ_to_occ2010`); in 2018 a DWOCC that is itself a valid OCC2010 code is kept; 9990
  stays missing. Exposure columns `exp_*` are merged on `lost_occ2010`.
- **Primary sample** (`D.prepare(df, c, "primary")`, config `sample`): DWSTAT = 1; AGE 20–64;
  DWCLASS ∈ {1, 2, 3}; ℓ ∈ {2015, …, 2019} ∪ {2023, 2024, 2025}; `lost_occ2010` and the primary
  exposure not missing. Post<sub>ℓ</sub> = 1[ℓ ≥ 2023]; years since loss s = YEAR − ℓ ∈ {1, 2, 3}.
  Other periods: `"covid"` adds 2020–21 (robustness 1), `"y2022_pre"` adds 2022 with Post = 0
  (robustness 2), `"all"` is the union (simulation and outcome construction only).
- **As run:** 5,961 people (3,962 pre, 1,999 post) in 398 lost occupations (`findings.yaml` `n`,
  `pre`, `post`, `clusters`), as §12 states.
- **Tests:** `test_p3_build.py` (`test_clean_dws_codes_loss_year_and_topcodes`,
  `test_lost_occ2010_same_wave_identity_and_unknown`, `test_patch_dwweekl_fills_one_wave_from_census`,
  `test_cps_occ_map_must_be_a_function`). `D.prepare` has no unit test of its own; it runs in every
  dry-run replication.

## 3. Exposure (§4.1, §8; A5, A7, A8)

- **Measures on OCC2010** (`EX.main`, output `data/interim/p3/exposure_occ2010.parquet`): Eloundou
  et al. occupation scores (GPTs-are-GPTs commit 0471612; `EX.eloundou_soc`), the task-level
  recomputation over tasks whose text is unchanged since O*NET 26.1 (`EX.unchanged_since`,
  `EX.task_scores`; `elotask_pre2022_*`), Felten AIOE (commit adca5fc), BMR SML rebuilt from the
  DWA ratings on O*NET 22.0 (`EX.sml_dwa`, `EX.sml_onet`, `EX.sml_soc`), Webb v0.2 percentiles via
  occ1990dd (`EX.webb_occ1990dd_to_occ2010`) and v0.1 raw scores (`EX.webb_soc`), Autor–Dorn RTI
  = ln routine − ln manual − ln abstract (`EX.rti`). SOC scores go to the Census code with the most
  specific matching SOC pattern (`X.match_soc`) and then to OCC2010 as OEWS May 2021
  employment-weighted means (`EX.aggregate`, `EX.oews_weights`); unreached cells take the other SOC
  vintage, then the SOC broad-group mean (`EX.to_occ2010`, `EX.group_fill`). Weight column
  `occ2010_emp_oews2021` (`EX.occ2010_employment`).
- **Standardisation** (`D.exposure_constants`, applied in `D.prepare` to every `exp_*` column as
  `z_*`): over OCC2010 cells c with both the measure x and the employment weight w (at least 11
  cells),

```math
z_o = \frac{x_o - \mu}{\sigma}, \qquad \mu = \frac{\sum_c w_c x_c}{\sum_c w_c}, \qquad \sigma^2 = \frac{\sum_c w_c (x_c - \mu)^2}{\sum_c w_c}
```

  fixed outside the estimation sample. E<sub>o</sub> = z of `exp_eloundou_human_beta`
  (config `exposure.primary`); EP = E<sub>o</sub> × Post<sub>ℓ</sub>.
- **Terciles** (`D.add_terciles`): cells sorted by the raw measure; cut-points c<sub>1</sub>,
  c<sub>2</sub> are the values at the first cell whose cumulative employment share reaches 1/3 and
  2/3; tercile = 1 + 1[x > c<sub>1</sub>] + 1[x > c<sub>2</sub>]. Used for the primary measure
  (`E_tercile`) and, in the misclassification bounds, for SML (`T_other`).
- **Families of measures** (config `exposure`): same rubric (Eloundou GPT-4 β; human and GPT-4 α
  and γ; `elotask_pre2022_human_beta`), other O*NET (AIOE), independent (SML, Webb AI v0.2
  `webb_pct_ai`, Webb AI v0.1 `webb_ai`): 10 measures. Placebo treatments: `webb_pct_robot`,
  `ad_rti`, `aioe`. ORIV pair: Eloundou human β and SML.
- **Tests:** `test_p3_build.py` (`test_soc_pattern_specificity`,
  `test_match_soc_prefers_most_specific_and_rejects_ties`, `test_parse_collapse`,
  `test_aggregate_weights_and_imputed_share`, `test_group_fill_uses_broad_group_of_residual_code`,
  `test_eloundou_soc_and_rti`, `test_oews_weights_keeps_detailed_national_rows`,
  `test_unchanged_since_and_task_scores`, `test_sml_dwa_filters_and_reverses`,
  `test_sml_onet_weights_and_soc`, `test_webb_occ1990dd_to_occ2010_and_soc`). Standardisation and
  terciles have no unit test.

## 4. Outcomes (§4.2; A1, D3)

`D.outcomes(d, cpi, c)`, called by `RUN.real_sample` on `D.prepare(df, c, "all")` after the tag.
CPI-U NSA (`D.cpi`, FRED CPIAUCNS); both weekly earnings capped at the nominal 2,884.61 (config
`outcomes.earnings_cap_nominal`) before deflating:

```math
\bar w_i = \frac{\min(\text{DWWEEKL}_i,\,2884.61)}{\overline{\text{CPI}}_{\ell(i)}}, \qquad w_i^{\text{now}} = \frac{\min(\text{DWWEEKC}_i,\,2884.61)}{\text{CPI}_{\text{Jan},\,\text{YEAR}(i)}}
```

with CPI̅<sub>ℓ</sub> the calendar-year mean of the monthly index.

- **employed (H1):** EMPSTAT ∈ {10, 12}.
- **ρ (H2):** 1[employed] · 1[w<sup>now</sup> ≥ w̄]; 0 if not employed; missing if DWWEEKL is
  missing, and also if employed with DWWEEKC missing (section 17, item 5). `pair_topcoded` flags
  DWWEEKL ≥ cap or DWWEEKC ≥ cap (nominal).
- **long_spell (H3, D3):** 1 if not employed and `DWWKSUN_special` = 999 (never asked: has not
  worked since the loss; also stored as `never_reemp`), or DWWKSUN > 26; 0 if DWWKSUN ≤ 26; missing
  otherwise (don't know, refused, no response) and whenever s < 2 (config
  `long_spell_min_years_since`). So H3 has no 2025 cohort and only the 2023 and 2024 post cohorts.
- **Secondary:** `log_repl` = ln w<sup>now</sup> − ln w̄ for the employed with both positive;
  `fulltime` = employed and DWHRSWKC ≥ 35; `same_occ` = employed and OCC2010 = lost OCC2010 (both 0
  for the non-employed); `weeks_reemp` = DWWKSUN capped at 52.
- **Tests:** `test_p3_analysis.py::test_outcomes_definitions` (deflation and ρ, the cap with both
  sides top-coded, the long-spell coding including "never asked", don't know and s < 2,
  fulltime, same occupation).

## 5. Equation (1), standard errors and intervals (§5, §6; A6)

```math
Y_i = \beta \,\bigl(E_{o(i)} \times \text{Post}_{\ell(i)}\bigr) + \alpha_{o(i)} + \gamma_{k(i)\,\ell(i)} + \delta_{s(i)} + \eta_{r(i)} + X_i'\theta + \varepsilon_i
```

- **Estimator** (`D.fit`): pyfixest 0.60.0 `feols`, weights `DWSUPPWT`, fixed effects `D.FE` =
  `lost_occ2010 + sector^loss_year + years_since + STATEFIP` plus the covariates as fixed effects
  (`D.COVARIATE_FE`: 5-year age bins, sex, race/Hispanic origin in five groups, education in four
  (EDUC ≤ 72, 73, 74–110, ≥ 111), married, tenure bins [0, 3), [3, 6), [6, 11), [11, 100) with
  missing as its own level, full-time at the lost job). Sector: config `industry_groups`, 14
  DWIND1990 ranges plus one "unknown_or_other" group (`D.sector`). Linear probability models for
  the binary outcomes. pyfixest's default drops singleton fixed-effect observations (section 17,
  item 3).
- **Variance:** CR3 (`CRV3`) clustered by lost OCC2010; CR1 for H1–H3 as `se_cr1`.
- **Intervals and p** (`D.tidy`), with G the number of lost occupations in the estimation sample
  (after singleton removal):

```math
\hat\beta \pm t_{G-1,\,1-\alpha/2}\,\widehat{\text{SE}}_{\text{CR3}}, \qquad p = 2\,\Bigl[1 - F_{t,\,G-1}\bigl(|\hat\beta / \widehat{\text{SE}}_{\text{CR3}}|\bigr)\Bigr]
```

  for α = 0.10 and 0.05. As run, G = 340, 318, 280 for H1–H3 (N 5,902, 4,623, 2,933).
- **Few clusters:** §6 requires the wild cluster bootstrap below 50 clusters. The code has no such
  branch; the smallest cluster count in the record is 119 (a heterogeneity cell), so it was not
  needed.
- **Tests:** dry run (§13; section 15 below) for β recovery, CR3 coverage and size;
  `test_p3_analysis.py::test_sector_groups_and_unknown`.

## 6. Confirmatory family and decision rule (§2, §7; A2, D1)

- `D.confirmatory`: H1–H3 by `D.fit` with `sw(employed, rho, long_spell)` (each on its own
  non-missing rows), CR3 and CR1.
- **Romano–Wolf:** pyfixest `rwolf(reps=999, seed=20261024)` over the three models
  `y ~ EP − 1` (CRV1) fitted on the weighted Frisch–Waugh–Lovell transform (`D.fwl_weighted`): each
  column is demeaned by the fixed effects with the weights (pyfixest `demean`, tolerance
  10<sup>−10</sup>) and multiplied by √w,

```math
\tilde y = \sqrt{w}\,\bigl(y - \Pi_w^{FE}\, y\bigr), \qquad \widetilde{EP} = \sqrt{w}\,\bigl(EP - \Pi_w^{FE}\, EP\bigr)
```

  which reproduces the weighted β. Each FWL fit uses the outcome's non-missing rows (singletons
  included, where the transform is zero).
- **Decision** (`D.decide`, Δ = 0.03 for each outcome, config `outcomes.delta`): label *change
  detected* if the Romano–Wolf p < 0.05; else *no change of practical size* if the CR3 90% interval
  lies inside (−Δ, Δ); else *inconclusive*. The label is stored as `decision`.
- **Reporting:** under the author's 2026-10-26 standard ("size before significance",
  docs/decisions.md) the estimate, 90% and 95% intervals, raw and adjusted p, position relative to
  ±Δ and the design MDE are reported first and the label beside them
  (`reporting_2026-10-26.md`, a reporting change; no stored number changed).
- **Tests:** `test_p3_analysis.py::test_decide_rule` (all three branches; adjusted p takes
  precedence); `tests/estimators/test_p3_fwl_weighted.py::test_fwl_weighted_matches_wls_with_fe`
  (FWL OLS β equals WLS-with-FE β to 10<sup>−6</sup>; SEs within 5%). `rwolf` itself is
  pyfixest's.

## 7. Event study, pre-trends, HonestDiD (§9)

- `D.event_study(d, y)`: on the outcome's non-missing rows, E<sub>o</sub>·1[ℓ = j] for every loss
  year j present except 2019 (2015–2018, 2023–2025; no 2025 for H3), same fixed effects, weights
  and CR3. Joint pre-period test (2015–2018, q = 4) with the CR3 covariance V:

```math
F = \frac{\hat b' V^{-1} \hat b}{q} \sim F(q,\,G_0 - 1)
```

  where G<sub>0</sub> is the number of occupations in the outcome's rows before singleton removal
  (398, 381, 355; df 397, 380, 354 as stored). Section 17, item 3.
- **HonestDiD** (`D.event_study_vcov` → `D.r_reference` → `R/p3_reference.R`):
  `createSensitivityResults_relativeMagnitudes` with M̄ ∈ {0.5, 1, 2} and
  `constructOriginalCS`; target l = equal weights 1/n<sub>post</sub> on the post-period
  coefficients (the preregistration does not name a target); 95% level (package default); method
  C-LF, Δ<sup>RM</sup>.
- **Gate** (§9, "Consequence, fixed now"): pre-trend p < 0.05 and the M̄ = 1 interval containing
  zero would make H1–H3 descriptive. The code stores both inputs; the gate is applied in the text
  (RESULTS.md; `reporting_2026-10-26.md` section 3, where it is flagged as pretest-dependent under
  ES rule 3a). As run it was not triggered (p = 0.89, 0.65, 0.48).
- **Placebo date** (`D.placebo_date`): pre-period losses only, E<sub>o</sub>·1[ℓ ≥ 2018] in
  equation (1).
- **Placebo treatments** (`D.by_measure` with config `exposure.placebo`): equation (1) with
  z × Post of Webb robots, Autor–Dorn RTI and AIOE.
- **Tests:** none specific; run end to end in the dry run (`report_simulated.json`).

## 8. Acceleration (§11, A11)

`D.acceleration(d, y)` on the outcome's non-missing rows:

```math
Y_i = \beta\, E_o \text{Post}_\ell + \kappa\, E_o \text{Post}_\ell\,(\ell - 2024) + \lambda\, E_o (1-\text{Post}_\ell)(\ell - 2017) + \textstyle\sum_{s \ne s_{\min}} \phi_s E_o \mathbf{1}[s_i = s] + \dots
```

with the lowest years-since level in the outcome's rows as reference (s = 1, or s = 2 for H3).
κ and λ by `D.tidy`; κ − λ with

```math
\widehat{\text{SE}}(\hat\kappa - \hat\lambda) = \sqrt{V_{\kappa\kappa} + V_{\lambda\lambda} - 2V_{\kappa\lambda}}
```

and p from t(G<sub>0</sub> − 1), G<sub>0</sub> before singleton removal (398, 381, 355). Only β,
SE and p of κ − λ are stored; its intervals and the Benjamini–Hochberg q-values were computed
afterwards from the stored numbers (`reporting_2026-10-26.md` section 2,
`figures/make_inputs.py`, which checks that this G reproduces the stored p). Section 17, item 7.

## 9. Robustness (§10)

`D.robustness(df, d, y, c, s)`; df = the full panel, d = the primary sample with y observed,
s = the whole primary sample (deviation 1). All with equation (1), weights and CR3 unless stated:

| Item | Implementation |
|---|---|
| 1 COVID years in | `prepare(df, c, "covid")`, one extra term E × 1[ℓ ∈ {2020, 2021}] (`EC`; section 17, item 8) |
| 2 2022 in pre | `prepare(df, c, "y2022_pre")` |
| 3 no tech | drops DWIND1990 ∈ {440, 441, 442, 732} (config `tech_industries_dwind1990`) |
| 4 detailed industry × post | fixed effects `ind^post + loss_year` in place of `sector^loss_year` |
| 5 E × years since | adds E × 1[s = k] for the non-reference levels |
| 6 unweighted | `weights=None` |
| 7 drop top-coded pairs | ρ only: drops `pair_topcoded` |
| 8 long tenure | DWYEARS ≥ 3 |
| 9 terciles | T2P, T3P (tercile × post); the T3P (top vs bottom) contrast is stored |
| 10 no 2022 wave | YEAR ≠ 2022 |
| 11 missing wage (D2) | ρ only: on s, ρ missing set to 0 (lower) and to `employed` (upper) |

- **Deviation 1** (docs/decisions.md, 2026-10-25): the frozen code passed only the rows with ρ
  observed, so item 11 had nothing to fill and repeated the main estimate (N 4,623). The fix adds
  the argument `s` (whole primary sample; ρ missing for 1,273 of 5,961). `findings.yaml` keeps the
  frozen item 11; `RUN.deviation1` writes `findings_deviation1.yaml` (N 5,902; head 97e9430).
- **Tests:** `test_p3_analysis.py::test_robustness_item11_fills_missing_rho` (fails on the frozen
  code, passes on the fix). Items 1–10 have no unit test; they run in the dry run.

## 10. Other exposure measures, ORIV, misclassification, validation (§8; A7)

- **By measure** (`D.by_measure`): equation (1) with z × Post of each of the 10 measures, on the
  rows where that measure exists. Stored without a multiplicity adjustment (section 17, item 1).
- **ORIV** (`D.oriv`): rows with y, Eloundou human β and SML. Two copies: in copy 1 X = z<sub>A</sub>
  × Post is instrumented by Z = z<sub>B</sub> × Post, in copy 2 the reverse; each copy is passed
  separately through `D.fwl_weighted` (fixed effects per copy, weights), stacked, and estimated by
  linearmodels 7.1 `IV2SLS` and `IVLIML` with clusters = lost occupation. Stored: the 2SLS and LIML
  estimates and SEs (identical, as the model is just identified), the first-stage
  `f.stat` (the cluster-robust Wald statistic; with one instrument this is the robust first-stage
  F), `corr_measures` (the unweighted correlation across people of z<sub>A</sub>·Post and
  z<sub>B</sub>·Post), the two OLS estimates and the implied reliability
  β̂<sub>OLS,A</sub> / β̂<sub>ORIV</sub>. No Anderson–Rubin interval (section 17, item 9).
- **Misclassification bounds** (`D.misclassification_bounds`): terciles 1 and 3 of the primary
  measure, with an SML tercile. OLS of y on T3P (top × post); OLS on the people whose two terciles
  agree; IV of T3P on Z3P (SML top × post) via the FWL transform and `IV2SLS` (clustered). With
  β<sub>near</sub> the larger-magnitude OLS, the bounds are sorted(β<sub>near</sub>,
  β<sub>IV</sub>) if the signs agree, otherwise none. Also stored: first-stage F, share of agreeing
  reports, N of the agreeing sample.
- **Validation subsample** (`V.draw`, `V.task_occ2010`, `V.agreement`): seed 20261024; 25 OCC2010
  cells per primary tercile among the lost occupations of the primary sample, 2 Core tasks each
  from `full_labelset.tsv`, shuffled; page from `validation/rating.template.html` (`V.main page`).
  `V.agreement`: Cohen's κ (sklearn) and raw agreement against `gpt4_exposure` and
  `human_exposure_agg`, three categories and E1 vs not (κ only), with the author's E3 folded into
  E2; Spearman across the 75 occupations of the mean of E1 = 1, E2 = ½, E0 = 0 over the two tasks
  with `eloundou_human_beta`. Output `validation/agreement.json`. Section 17, item 14.
- **Tests:** none for `D.oriv`, `D.misclassification_bounds` or `V` (section 17, item 15).

## 11. Secondary analyses (§5, §11)

- **Balance** (`D.balance`): age, female, college (EDUC ≥ 111), married, tenure (DWYEARS),
  full-time at the lost job (DWFULLTIME = 2), lost wage missing, each regressed on E × Post with
  the design's fixed effects without the covariate fixed effects (section 17, item 10).
- **Level effects** (`D.level_effects`): T2P and T3P together, per confirmatory outcome.
- **Heterogeneity** (`D.heterogeneity`, `D.HETEROGENEITY`, `D.bh`): equation (1) within each of
  nine groups (age 20–34, 35–54, 55–64; college, no college; female, male; tenure ≥ 3, < 3),
  Benjamini–Hochberg q-values across the nine groups of each outcome (section 17, item 11).
- **Secondary outcomes:** `log_repl`, `fulltime`, `same_occ`, `weeks_reemp` by equation (1) on
  their non-missing rows (no BH; section 17, item 1).
- **RIF quantiles** (`D.rif_quantiles`, `log_repl`, τ = 0.25, 0.5, 0.75): weighted quantile
  q<sub>τ</sub>, Gaussian kernel density with h = 1.06 σ̂<sub>w</sub> n<sup>−1/5</sup>,

```math
\text{RIF}_i = q_\tau + \frac{\tau - \mathbf{1}[y_i \le q_\tau]}{\hat f(q_\tau)}
```

  regressed by equation (1) with CR3 (q<sub>τ</sub> and f̂ treated as known).
- **Duration** (`D.person_period`, `D.duration_cloglog`): person × 4-week intervals up to 52
  weeks. Re-employed after w < 52 weeks: exit in interval ⌊w/4⌋; w ≥ 52 (`weeks_reemp` is capped at
  52) censored at 13 intervals. Never re-employed: censored after
  ⌊((s − 1)·52 + 2)/4⌋ intervals, capped at 13 (the lower end of the time since loss). statsmodels
  GLM, binomial with cloglog link, `exit ~ EP + E + C(interval) + C(sector) + C(loss_year) +
  C(years_since)`, frequency weights DWSUPPWT / mean, SEs clustered by lost occupation; hazard ratio
  exp(β̂). R reference (`R/p3_reference.R`): `lme4::glmer` with the same terms and an occupation
  random intercept (`nAGQ = 0`). The upper-end censoring sensitivity and the Fine–Gray competing
  risks of §11 are not implemented (section 17, item 12).
- **Lee-type bounds** (`D.lee_bounds` → `R/p3_leebounds.R`): terciles 1 vs 3; selection =
  employed for `log_repl`, re-employed (1 − `never_reemp`) for `weeks_reemp`; cells age (20–34,
  35–54, 55–64) × college. Per period and cell, Semenova's `basic_lee_bound` (commit 8c79595,
  `treat_helps = NULL`, weights) when both arms exist and each has ≥ 2 selected; aggregated by
  always-taker mass m<sub>x</sub> = W<sub>x</sub> min(s<sub>0x</sub>, s<sub>1x</sub>); the change is

```math
\bigl[\,L_{\text{post}} - U_{\text{pre}},\; U_{\text{post}} - L_{\text{pre}}\,\bigr]
```

  with 95% regions from 999 cluster-bootstrap draws over lost occupations (seed 20261024 + b, the
  same draw for both periods) and `compute_confidence_region`. `mass_used` and `draws_ok` are
  stored (1 and 999 for both outcomes as run).
- **Manski** (`D.manski_rho`): unweighted mean of ρ with missing set to 0 and to 1, by tercile ×
  period (section 17, item 13).
- **DRDID** (`R/p3_reference.R`): `DRDID::drdid`, repeated cross-sections (`panel = FALSE`),
  tercile 3 vs tercile 1, post vs pre, covariates age, female, college, married, weights DWSUPPWT,
  analytic SE (`boot = FALSE`; not clustered; section 17, item 6).
- **Fixest cross-check** (`R/p3_reference.R`): `fixest::feols` of equation (1) for H1–H3, weights,
  CR1 by lost occupation; β, SE and N stored under `r_reference.fixest` (β agree with pyfixest to
  about 10<sup>−14</sup> as run; nothing asserts it).
- **Augmentation vs automation** (A9, exploratory): not implemented.
- **Tests:** `tests/estimators/test_p3_leebounds.py` (bounds collapse to the truth without
  differential selection; bracket it with; skipped without R or the downloaded code). None for
  the RIF, the duration models, DRDID, Manski, balance or heterogeneity.

## 12. Multiple testing (§7)

| Family | Preregistered | Implemented |
|---|---|---|
| H1–H3 | Romano–Wolf, wild cluster bootstrap, 999 | `D.confirmatory`, `p_rw` |
| Heterogeneity | BH at 10% | `D.heterogeneity`, `q_bh` per outcome (9 groups) |
| Secondary outcomes | BH at 10% | not computed |
| Exposure-measure comparison | BH at 10% | not computed |
| Acceleration (3 outcomes) | BH at 10% | not computed in the run; BH on the stored κ − λ p (and on κ) computed afterwards in `reporting_2026-10-26.md` |

Section 17, item 1.

## 13. Power (§12)

`DR.summarize`: MDE = (t<sub>0.975, 397</sub> + t<sub>0.80, 397</sub>) × mean CR3 SE under the null
scenario (G = 398 hard-coded), and the same scaled by 0.5 / sd<sub>sim</sub> (worst-case binary
sd); `dryrun/mde.csv`. Power at Δ and 2Δ is the rejection rate (raw p < 0.05) of the ±Δ and +2Δ
scenarios in `dryrun/mc_summary.csv`; the shares of "no change of practical size" under the null
(6% H1, 0% H2 and H3) are `share_no_change`. The κ MDEs of §12 (5.0, 6.9, 15.6 pp) equal about 2.8
× κ's SE in `dryrun/report_simulated.json` (one replication); no committed function computes them.

## 14. Figures

`make figures-p3`: `make_inputs.py` reads `findings.yaml` and `findings_deviation1.yaml` only,
checks that t(G − 1) with the stored G reproduces every stored 90%/95% endpoint and p, adds 50%
intervals and the κ − λ intervals (G = 398, 381, 355), and writes tidy CSVs to
`papers/p3_worker_race/figures/data/`; `make_figures.R` draws the five figures in the house style
(docs/figure_style.md; decisions 2026-10-27). The §8 figure is `p3_exposure_measures`. Details and
captions in `FIGURES.md`. Test: `tests/figures/test_paper_figures.py::test_figure_scripts_run_headless`
(Paper 3 case).

## 15. The dry run (§13)

- `DR.simulate`: on the real sample, covariates, exposure, weights and missingness, each
  confirmatory outcome is Bernoulli with probability

```math
\pi_i = \text{clip}_{[0.01,\,0.99]}\bigl(b_y + m\,\Delta_y\, EP_i + u_{o(i)} + v_{k(i)\ell(i)}\bigr), \quad u \sim N(0, 0.05^2),\ v \sim N(0, 0.03^2)
```

  with b = 0.65, 0.35, 0.30 and m ∈ {0, 1, −1, 2}; "perm" shuffles E across occupations before
  estimation; "stress" adds occupation × post (sd 0.05) and occupation × loss-year (sd 0.03)
  shocks. ρ is missing where DWWEEKL is, long_spell where s < 2. Secondary outcomes are simulated
  with assumed scales.
- `DR.mc`: `D.fit` + `D.tidy` + `D.decide` (raw p) per replication. Seeds as run: 11–13 (H1, H2;
  501 replications), 21–23 (H3 after D3), 31–36 (stress, 504). `DR.report`: one full `D.run_all`
  pass (seed 1, 199 Lee draws). Results and pass criteria: `dryrun/README.md`.

## 16. Inputs, outputs and commands

**Raw inputs** (data/raw, never edited; sha256 in data/provenance.jsonl):

| Source (`config/sources.yaml`) | Folder | Version |
|---|---|---|
| `ipums_cps_dws` | `ipums_cps_dws/2026-10-24-2/` (extract 2, `cps_00002`; extract 1 in `2026-10-24/` is superseded, it lacked the Census IDs) | IPUMS CPS v13.0, January 2018–2026 |
| `census_cps_jan2024_supp` | `census_cps_jan2024_supp/2026-10-24/` | Jan 2024 public-use file, cpsjan24.pdf |
| `fred_cpi` | `fred_cpi/2026-10-24/` (pulled 2026-10-25T02:46Z) | CPIAUCNS as of the pull |
| `eloundou_gpts` | `eloundou_gpts/2026-10-24/` | commit 0471612 |
| `oews_2021_national` | `oews_2021_national/2026-10-24/` | May 2021 (copy at 0471612) |
| `felten_aioe` | `felten_aioe/2026-10-24/` | commit adca5fc |
| `bmr_sml` | `bmr_sml/2026-10-24/` (placed by hand) | openICPSR E114436 V1 |
| `webb_patents` | `webb_patents/2026-10-24/` | data page v0.2 and v0.1 |
| `autor_dorn_tasks` | `autor_dorn_tasks/2026-10-24/` | ddorn.net B1, A8 |
| `occ_crosswalks` | `occ_crosswalks/2026-10-24/` | Census list 2019-09-26; IPUMS files |
| `onet_db` | `onet_db/2026-10-24/` | O*NET 22.0, 26.1, 27.2 |
| `semenova_leebounds` | `semenova_leebounds/2026-10-24/` | commit 8c79595 (no licence; never committed) |

**Derived:** `data/interim/p3/` (crosswalks, `exposure_occ2010.parquet`, `leebounds/`,
`validation/key.parquet`, `dryrun/mc_*.parquet`, `real/r/` R exchange files);
`data/processed/p3/dws_person.parquet`.

**Outputs (committed):** `analysis/findings.yaml`, `findings_meta.json` (frozen run);
`findings_deviation1.yaml`; `RESULTS.md` (written by hand from the record);
`reporting_2026-10-26.md`; `dryrun/` (`report_simulated.json`, `mc_summary.csv`, `mde.csv`,
README); `validation/` (`items.json`, `ratings_author.json`, `agreement.json`, README);
`FIGURES.md`; `figures/` (PDF, PNG, JSON sidecars, `data/*.csv`).

**Commands** (repo root; long jobs in tmux, logs in logs/; none was re-run for this document):

```bash
make data-p3                                   # needs IPUMS_API_KEY in .env and the SML zip by hand
uv run python -m ailabor.analysis.p3_dryrun report
uv run python -m ailabor.analysis.p3_dryrun mc --scenario null --seed 11 --reps 167   # etc.
uv run python -m ailabor.analysis.p3_dryrun summarize
uv run python -m ailabor.analysis.p3_validation sample      # then: page; agreement <ratings>
# frozen run: only from a checkout of the tag (on main the runner refuses, since
# src/ailabor/analysis has changed); data/ must be present in that checkout
git worktree add ../p3-frozen prereg-p3-v1 && cd ../p3-frozen && uv run python -m ailabor.analysis.p3_run
uv run python -m ailabor.analysis.p3_run --deviation 1      # on main; records HEAD
make figures-p3
uv run pytest tests/unit/test_p3_analysis.py tests/unit/test_p3_build.py \
  tests/estimators/test_p3_fwl_weighted.py tests/estimators/test_p3_leebounds.py \
  tests/figures/test_paper_figures.py -k p3
```

Software as run: pyfixest 0.60.0, linearmodels 7.1, statsmodels; R from `renv.lock` (fixest,
HonestDiD, DRDID, lme4, arrow).

## 17. Where code, text and record disagree

Reported at first, not fixed; each item now carries its status after the post-run corrections of
2026-10-28. "Text" is the frozen preregistration unless stated.

1. **BH families not computed.** *Resolved (section 18.1).* §7 makes secondary outcomes, the exposure-measure comparison and
   acceleration Benjamini–Hochberg families at 10%. `D.run_all` computes BH only for
   heterogeneity. RESULTS.md, FIGURES.md and `reporting_2026-10-26.md` describe the 10 measures ×
   3 outcomes as "not adjusted" and the reporting note says "the preregistration did not adjust"
   them; §7 lists them as a BH family. The acceleration q-values exist only as the reporting
   note's computed values.
2. **Status line.** *Resolved by record (docs/decisions.md, 2026-10-28, item 7); the frozen file is not edited; errata mechanism: question for the author.* The frozen preregistration still begins "Status: approved text, not yet
   frozen"; the freeze is recorded in docs/decisions.md only (changing the line would change the
   logged sha256).
3. **Clusters and singletons.** *Resolved (section 18.4).* pyfixest drops singleton fixed-effect observations by default, so
   H1–H3 use 340, 318 and 280 clusters (N 5,902 of 5,961 for H1), while §6 and §12 speak of about
   400 and 398 clusters. `D.tidy` uses the post-removal G for t(G − 1), but the event-study F test
   and the κ − λ p use G<sub>0</sub> before removal (df 397, 380, 354). The difference in critical
   values is small (t(339) vs t(397)). The MDE uses G = 398.
4. **H3 cohorts.** *Documentation only; stated in RESULTS.md (no code change).* §11's κ for H3 rests on 2023 and 2024 only, and the event study has no 2025
   term, both because of the s ≥ 2 rule of D3; this is stated in §12 and FIGURES.md, not in §9.
5. **ρ missing rule.** *Resolved (section 18.5); no row affected.* §4.2 makes ρ missing only when DWWEEKL is missing; `D.outcomes` also sets it
   missing for an employed person with DWWEEKC missing.
6. **DRDID.** *Resolved (section 18.3); covariate set: question for the author.* RESULTS.md says "top tercile vs rest"; the code compares tercile 3 with tercile 1
   (N 4,376 for H1). Its SE is analytic and not clustered by lost occupation, as §6 requires for
   every estimate.
7. **Acceleration labels.** *Resolved (section 18.1, 18.4): intervals, p and q stored; no label.* The code stores no label for κ or κ − λ; "no acceleration detected"
   in RESULTS.md and the figures is text. The §11 guard (an interval not inside ±Δ per year is not
   evidence of no acceleration) is applied in the reporting note.
8. **Robustness 1.** *Resolved (section 18.5).* §10 says COVID years enter "with their own E × year terms"; the code uses one
   pooled term E × 1[ℓ ∈ {2020, 2021}].
9. **ORIV.** *Resolved (sections 18.2, 18.5); weighted or unweighted correlation: question for the author.* §8 asks for Anderson–Rubin intervals; none are computed. LIML equals 2SLS (just
   identified), so it adds no check. `corr_measures` is the correlation of z<sub>A</sub>·Post and
   z<sub>B</sub>·Post across people (zero in the pre-period), not of the two measures.
10. **Balance.** *Resolved (section 18.5); table or test: question for the author.* §5 says "by exposure tercile × period"; the code regresses each covariate on the
    continuous E × Post.
11. **Heterogeneity.** *Both computed (section 18.5); which the family holds, and RIF by group: questions for the author.* The code estimates β within each of nine groups (both sides of each split)
    and adjusts across those nine per outcome; it does not test differences between groups. §11
    does not say which. §11 lists RIF quantiles under heterogeneity; the code runs them once on the
    whole sample.
12. **Duration.** *Resolved (section 18.2).* §11's upper-end censoring sensitivity and the Fine–Gray competing-risks model
    (same vs different occupation) are not implemented; neither RESULTS.md nor the reporting note
    says so. People never re-employed with s = 1 contribute no interval (censored within the
    first four weeks).
13. **Manski bounds.** *Resolved (section 18.2); support and intervals: question for the author.* §11 pairs Lee bounds with Manski bounds for log replacement among the
    re-employed. The code's Manski bounds are on the share keeping pace (ρ, missing set to 0 and
    1), unweighted, by tercile × period; there are none for log replacement.
14. **Validation code.** *Resolved (section 18.6): all README numbers reproduced by committed code.* The documented command `p3_validation agreement ratings_author.json` fails
    on the committed file: `V.agreement` expects {item: label} and the file holds {item: {label,
    unsure, at}}. Flattened to labels, it reproduces `agreement.json` exactly (checked for this
    document; 150 items, no estimation). The "without the unsure item" statistics (one item, t147),
    raw agreement for E1 vs not, and the 64% / κ 0.41 agreement between Eloundou's own labels are
    in the README but not in committed code or `agreement.json`.
15. **Tests the house rules ask for.** *Resolved (section 18.6).* CLAUDE.md asks for a simulated-data test with known
    parameters for new estimators and a tests/crosscheck file for methods in both Python and R.
    Equation (1) with CR3 is validated by the dry run and the FWL transform and Lee wrapper by
    tests/estimators; ORIV, the misclassification bounds, RIF and the cloglog model have none, and
    the pyfixest–fixest and cloglog–glmer agreements are stored by `run_all` but not asserted by
    any test.
16. **Runner guard scope.** *Resolved (section 18.7).* `RUN.FROZEN_PATHS` covers `src/ailabor/analysis/` but not
    `src/ailabor/build/`, `ingest/`, `utils/` or `config/dws_coding.yaml`; the panel is not
    hashed by the runner. The build code is unchanged since the tag (`git diff prereg-p3-v1 --
    src/ailabor/build` is empty). Because the guard covers the whole analysis directory, the
    runner refuses on main for unrelated modules (Papers 1, 11, 12) as well.
17. **Wording of A2.** *Resolved by record (docs/decisions.md, 2026-10-28, item 7).* docs/decisions.md's A2 entry still reads "2 weeks (weeks without work)" for
    H3; D3 replaced it with Δ = 3 pp, which the preregistration and the config use.
18. **Docstring timing.** *Documentation only; both timings stand for their loads (no code change).* `p3_dryrun.py` says about 12 s per replication; `dryrun/README.md` says
    about 40 s under full load.

Not mapped: the nonlinear secondary checks with average marginal effects (§5, "only as secondary
checks") have no code (the exploratory automation split, A9, has code since 2026-10-28, section 18); the BLS-aggregate outcome
variances mentioned in §12 were replaced by the worst-case bound, as §12 itself says.

## 18. Post-run corrections (2026-10-28, author-approved)

The author decided on 2026-10-28 to correct the analysis to the preregistration's text
(docs/decisions.md, same date). Entry point `analysis/p3_corrections.py` ("CORR"): it refuses with
uncommitted changes in `CORR.GUARDED` (the frozen runner's paths, now including build/, ingest/,
`config/dws_coding.yaml`, `R/p3_corrections.R`, plus `config/samples.yaml`, `config/exposure.yaml`)
and records the code commit, tag, sha256 of the panel and of the exposure file, package versions
and run time in `findings_corrected_meta.json`. It calls the same `D.run_all` (corrected) on the
real outcomes and writes `findings_corrected.yaml`. As run: commit 8376b70, 2,930 s on 6 cores
(2026-10-28). The frozen files are never written.

The questions this section left to the author (acceleration and heterogeneity families, balance,
ORIV correlation, Manski support, DRDID, Fine–Gray causes, errata, Lee-bounds gap) were decided on
2026-10-28 (docs/decisions.md, "Paper 3, author decisions on the corrections run's open questions
(Q1–Q9)"; RESULTS.md); no code or number changed.

### 18.1 Multiple testing (§7; item 1)

`D.bh` / `D.with_bh` (Benjamini–Hochberg step-up q-values). Families as run in the corrected
`run_all`:

| Family | Members | Stored as |
|---|---|---|
| H1–H3 | Romano–Wolf (unchanged) | `confirmatory[].p_rw` |
| Secondary outcomes | log_repl, fulltime, same_occ, weeks_reemp (4) | `secondary.secondary_outcomes[].q_bh` |
| Exposure-measure comparison | 10 measures × 3 outcomes (30) | `by_measure.<y>[].q_bh` |
| Acceleration | 3 outcomes, on κ − λ and (separately) on κ | `acceleration.<y>.{kappa_minus_lambda,kappa}.q_bh` |
| Heterogeneity | 9 groups per outcome (as run) and 27 across outcomes; group differences per outcome and across | `heterogeneity.<y>[].q_bh`, `q_bh_across_outcomes`; `heterogeneity_differences[]` |

### 18.2 Analyses that had no code (items 9, 12, 13; A9)

- **Fine–Gray** (`R/p3_corrections.R` `fine_gray`, called by `R/p3_reference.R`; data from
  `D.competing_risks_data`): one row per person on the 4-week grid of `D.person_period`. Re-employed
  after w < 52 weeks exits at time ⌊w/4⌋ + 1 with cause `occ_cause` (`D.outcomes`: 1 if OCC2010 =
  lost OCC2010, 2 if different, 3 if OCC2010 is NIU, codes `D.OCC2010_NIU`; OCC2010 is the current
  job, or the last job for people not employed now); not re-employed and w ≥ 52 are censored; time 0
  is left out. `survival::finegray(etype = cause, weights = DWSUPPWT/mean)` then
  `coxph(Surv(fgstart, fgstop, fgstatus) ~ EP + E + sector + factor(loss_year) +
  factor(years_since), weights = fgwt, cluster = lost_occ2010, ties = "efron")`; intervals and p with
  t(G − 1), G = lost occupations in the data. For cause "same" and "different", each censoring end.
- **Censoring ends** (`D.censor_weeks`): lower (s − 1)·52 + 2 weeks (frozen), upper s·52 + 2 weeks
  (sensitivity), both capped at the 52-week horizon. `secondary.duration` (lower) and
  `secondary.duration_upper_censoring` (cloglog), `r_reference.fine_gray.{lower,upper}`.
- **Anderson–Rubin** (`D.anderson_rubin`, called in `D.oriv` on the stacked FWL data): with g<sub>y</sub>,
  g<sub>x</sub> the OLS coefficients of y and X on Z and V their joint cluster-robust covariance
  (factor G/(G − 1)), β<sub>0</sub> is in the set iff

```math
(g_y - \beta_0 g_x)^2 \le t^2_{G-1,\,1-\alpha/2}\,\bigl(V_{yy} - 2\beta_0 V_{yx} + \beta_0^2 V_{xx}\bigr)
```

  solved in closed form (bounded interval, two rays, or the real line); G counts clusters with a
  non-zero transformed row (post-singleton). This is the CRV1 grid inversion of
  docs/econometrics_standards.md (test: endpoints equal pyfixest's critical t). `oriv[].ar90`, `ar95`.
- **Manski bounds for log replacement** (`D.manski_bounds`): Lee-bound sample (terciles 1 and 3,
  employed observed, employed without the outcome dropped), DWSUPPWT weights; non-selected outcome
  set to the observed minimum and maximum [y<sub>min</sub>, y<sub>max</sub>]; per period
  [L<sub>3</sub> − U<sub>1</sub>, U<sub>3</sub> − L<sub>1</sub>]; change
  [L<sub>post</sub> − U<sub>pre</sub>, U<sub>post</sub> − L<sub>pre</sub>]; Imbens–Manski 90/95%
  intervals with bound SEs from 999 cluster-bootstrap draws over lost occupations (seed 20261024,
  support fixed). `secondary.manski_log_repl`. The frozen `manski_rho` is not recomputed.
- **A9, exploratory** (`D.automation_occ2010`, `D.automation_split`): GPT-4 automation rubric
  (`gpt4_automation`, T0–T4 → 0–4) averaged within O*NET-SOC, SOC, then OCC2010 by OEWS employment
  (`build.exposure.to_occ2010`); split at the employment-weighted median across cells (1.45);
  equation (1) with E × Post × High. `exploratory.automation_split_a9`.

### 18.3 DRDID (item 6)

`R/p3_reference.R`: `DRDID::drdid` (repeated cross-sections, default "imp", same covariates as
run) for tercile 2 vs 1 and tercile 3 vs 1 (`r_reference.drdid.T2_vs_T1`, `T3_vs_T1`); SE
clustered by lost occupation from the influence function (`cluster_se`):

```math
\widehat{\text{SE}} = \frac{1}{n}\sqrt{\frac{G}{G-1}\sum_g \Bigl(\sum_{i \in g}\psi_i\Bigr)^2}
```

with t(G − 1); DRDID's analytic SE stored as `se_analytic`.

### 18.4 Clusters (item 3)

`D.clusters(model)` = lost occupations in pyfixest's estimation data after the singleton drop. Used
by `D.tidy` (unchanged), `D.event_study` (F df now (4, G − 1) = (4, 339), (4, 317), (4, 279)),
`D.acceleration` (κ − λ p, intervals, G stored: 340, 318, 280), heterogeneity joint tests, A9.
H1–H3: G = 340, 318, 280 (N 5,902, 4,623, 2,933). The design MDE (G = 398) is unchanged.

### 18.5 Smaller items (items 5, 8, 9, 10, 11)

- ρ (`D.outcomes`): missing only if DWWEEKL is missing; no row in any sample is affected.
- Robustness 1: terms E·1[ℓ = 2020] and E·1[ℓ = 2021].
- ORIV: `corr_measures` = correlation of z<sub>A</sub> and z<sub>B</sub> across the people in the ORIV
  sample (unweighted); `corr_measures_weighted` with DWSUPPWT.
- Balance (`D.balance`): `means` (weighted, tercile × period) and `contrasts` (T2P, T3P with the
  design's FE without covariate FE, weights, CR3).
- Heterogeneity differences (`D.heterogeneity_differences`): per split, equation (1) with
  E × Post × 1[group k] for non-reference groups and the group as an extra FE; joint F for age.

### 18.6 Tests and validation (items 14, 15)

`tests/estimators/test_p3_corrections.py` (ORIV, AR vs pyfixest grid and coverage, misclassification
bounds, RIF, cloglog, censoring ends, competing-risks data, Manski, Imbens–Manski c, heterogeneity
differences, balance, post-singleton G, BH); `tests/estimators/test_p3_corrections_r.py` (Fine–Gray
on the Fine–Gray 1999 design, grouped times, clustered influence-function SE);
`tests/crosscheck/test_p3_fixest.py` (pyfixest vs fixest on equation (1) with singletons; stored
corrected run). `V.read_ratings` reads the committed ratings format; `V.agreement` adds the
statistics without unsure items, raw E1-vs-not agreement and Eloundou's own GPT-4 vs human
agreement (64%, κ 0.41), all reproduced in `validation/agreement.json`.

### 18.7 Guard (item 16)

`RUN.FROZEN_PATHS` adds `src/ailabor/build`, `src/ailabor/ingest`, `config/dws_coding.yaml` and
`R/p3_corrections.R`. The ingest directory also holds other papers' code, so the guard is coarse.

## 19. Exploratory: DRDID vs fixed-effects tercile contrasts (author decision 2026-10-28)

Not preregistered. `analysis/p3_explore_drdid.py` ("XD") reads the corrections run's R exchange
file `data/interim/p3/corrected/r/sample.parquet`, the exact DRDID input. For k ∈ {2, 3} and each
confirmatory outcome, `XD.design` keeps terciles 1 and k with the outcome observed (treat =
1[tercile = k], TP = treat × post); `XD.run` fits, weighted by DWSUPPWT with CR3 by lost occupation
and `D.tidy` (t(G − 1), G after singletons), the specifications `XD.SPECS`: S0 TP + treat + post;
S1 adds age, female, college, married (linear, DRDID's covariates); S2 adds occupation FE; S3 adds
sector × loss-year FE instead; S4 both; S5 TP with equation (1)'s FE. Output
`analysis/exploratory_drdid_fe.yaml` and `_meta.json` (code commit, sample sha256, threads, run
time). It refuses with uncommitted changes in its own file. Tests:
`tests/estimators/test_p3_explore_drdid.py` (composition and sector shocks of known size: S1 biased,
S4 recovers τ; without confounding all recover τ). Run on real outcomes 2026-10-28, 22:01 UTC, one
core (core 13), single thread, 165 s; the meta file records commit 2509204, whose analysis code is
identical to b9e270e on main (only the draft differs). Results: paper draft section 6.2.

### 19.1 Diagnostic of DRDID's propensity scores, weights and components (author approval 2026-10-28)

Exploratory and not preregistered. It describes and measures only, with no verdicts.

**Code.** `R/p3_drdid_diagnostic.R` ("DG") does the computation. The runner
`analysis/p3_drdid_diag.py` refuses with any uncommitted change in the repository and then calls
`Rscript R/p3_drdid_diagnostic.R <sample> <json>`.

**Sample and reproduction.** The input is the exact DRDID file
`data/interim/p3/corrected/r/sample.parquet` (sha256 `0ecc268c8f3317dd0626897b04eff1ef4adddb8785db847de012245a00f818f5`).
`DG.contrast_data` builds each contrast as `R/p3_reference.R` does, and `DG.run_drdid` uses the same
`drdid()` call. `DG.prep` takes the arrays from `DRDID:::pre_process_drdid` with the same arguments.
`DG.imp_parts` is an in-file copy of `drdid_imp_rc` (DRDID 1.3.0). It gives per-observation
contributions c<sub>i</sub> with ATT = mean(c<sub>i</sub>), checked against `drdid()` to 10<sup>−10</sup>.
It also splits the ATT into the residual DiD and the local-efficiency term. The runner writes
nothing unless every stored ATT, N and G in `findings_corrected.yaml` reproduces to 10<sup>−10</sup>.
As run, all six reproduce with difference 0.

**Propensity scores (`DG.ps_summary`).** Both of DRDID's scores are recorded: the
inverse-probability-tilting score of the "improved" estimators (`DRDID:::pscore.cal`, the one used
in the run) and the weighted logit of the "traditional" ones. For each group × period cell the
diagnostic stores the quantiles (0, 1, 5, 25, 50, 75, 95, 99, 100%), the shares below 0.05 and
above 0.95, and the count at or above the trim level 0.995. Weighted histograms in 0.02 bins go to
`figures/data/exploratory_drdid_pscore.csv`, drawn by `analysis/figures/exploratory_drdid_pscore.R`.

**Weights (`DG.weight_summary`).** Treated weights are w<sub>i</sub> = DWSUPPWT/mean. Control weights
are w<sub>i</sub>·p/(1 − p)·1[p < 0.995], as in `drdid_imp_rc`. Each cell records its five largest
normalized weights w<sub>i</sub>/Σ<sub>cell</sub>w, the largest weight relative to the cell mean, and
the Kish effective sample size

```math
\mathrm{ESS} = \frac{\bigl(\sum_i w_i\bigr)^2}{\sum_i w_i^2},
```

with and without the propensity factor.

**Shares and reruns.**

- `DG.top_share` gives the share of the ATT, Σc<sub>i</sub>/Σc, carried by the top 1% and 5% of
  observations, ranked by weight relative to their cell mean (all observations, and controls only).
  It also gives the share carried by the five occupations with the largest |Σc<sub>i</sub>|. These
  shares hold the fitted score and outcome regressions fixed, so they miss influence that runs
  through the fits. They are unstable when the ATT is near 0 (top vs bottom ρ).
- `DG.drop_top` reruns `drdid()` without the top 1% and 5% of control weights and records the
  profile of the dropped rows.
- `DG.loo` reruns `drdid()` without each lost occupation in turn.

**Components (`DG.components`).** DRDID's estimators for repeated cross-sections, called on the
same arrays:

- `reg_did_rc` (outcome regression);
- `std_ipw_did_rc` (normalized IPW) and `ipw_did_rc` (Horvitz–Thompson IPW);
- `drdid_rc` and `drdid_rc1` (traditional DR, with and without the local-efficiency terms);
- `drdid_imp_rc` (as run) and `drdid_imp_rc1` (improved DR, without the local-efficiency terms).

Each reports its ATT with the SE clustered by lost occupation from its influence function
(`cluster_se`, §18.3) beside the analytic SE.

**Outcome-regression coefficients (`DG.or_coefficients`).** The coefficients are fitted by cell:
control cells with the survey weights (as `reg_did_rc` fits them) and with survey × p/(1 − p) (as
`drdid_imp_rc` fits them), and treated cells with the survey weights. Each fit is recorded pre,
post and post − pre. `DG.cell_means` adds, per cell, the counts, the weighted means of y and the
covariates, and the reweighted control covariate means.

**Tests.** `tests/estimators/test_p3_drdid_diagnostic.py` checks:

- Kish ESS and shares on known weight vectors;
- the reimplementation against `drdid()`;
- all seven estimators recovering a known τ, and the outcome regressions recovering a known
  age-specific trend;
- a planted handful of treated-like controls (scores above 0.95, ESS cut, ATT moved, the top-5%
  drop rerun back near the clean ATT);
- a planted control above the 0.995 trim getting zero weight;
- leave-one-occupation-out finding a planted occupation;
- the runner stopping on a non-reproduced ATT, N or G.

Only R computes these quantities, so no crosscheck is needed.

**Run.** 2026-10-28 at 22:31 UTC, commit 774b3e8, one core (taskset), single-threaded BLAS, 92 s.
An earlier run at 3b6a0e0 had no outcome-regression coefficients or dropped-row profiles. It was
discarded uncommitted after the code gained those quantities; the quantities common to both runs
were identical. Output: `analysis/exploratory_drdid_diagnostic.yaml` and `_meta.json`. Results:
paper draft section 6.2, Tables 4–5.

## 20. Power report after the freeze (rules 9 and 10.2; post-freeze, supplementary)

Added 2026-10-31 (docs/decisions.md, "Paper 3 power discussion"). Rules 9 and 10 of
docs/econometrics_standards.md date from 2026-10-29, after the freeze and the frozen run, so this
is a reporting addition: no estimate, label, design or frozen code changes, no outcome is read and
no regression is fitted. Code `src/ailabor/analysis/p3_power.py` ("PW"); run
`python -m ailabor.analysis.p3_power` from a checkout that holds the dry-run replications in
`data/interim/p3/dryrun/` and `dryrun_late/` (or point `P3_DRYRUN_DIR` and `P3_DRYRUN_LATE_DIR` at
them); about 5 s on one core.

| Item | What the code does | Function | Output | Test (`tests/estimators/test_p3_power.py`) |
|---|---|---|---|---|
| Power curve, rule 10.2 | two-sided t-test, t(G − 1), noncentral t with noncentrality θ/SE (normal limit where scipy's noncentral t returns NaN far in the tail) | `PW.power` | `power/rule10_achieved_power.yaml` | `test_power_at_zero_is_alpha_and_mde_near_2_8_se` |
| MDE at 80% | root of power(θ) = 0.80; also the normal approximation (z<sub>1−α/2</sub> + z<sub>0.80</sub>) SE | `PW.mde`, `PW.mde_normal` | same | `test_mde_against_simulated_t_statistics` (noncentral-t draws), `test_mde_against_simulated_cluster_regression` (clustered linear probability model, statsmodels CR1, rejection at the MDE = 80% within 4 MC SEs) |
| Probability of *no change of practical size* | 90% interval inside ±Δ with β̂ ~ N(θ, SE²); 0 when t<sub>0.95</sub> SE ≥ Δ; the SE that gives it 80% at θ = 0 | `PW.p_no_change`, `PW.se_for_equivalence` | same | `test_equivalence_probability_against_simulation` |
| Type S and type M | Gelman and Carlin (2014), normal, closed form | `PW.retrodesign` | same | `test_retrodesign_against_simulation` |
| Per estimate | the above from SE and G only (never β), at the frozen α and at the family's strictest step α/m; Δ = 3 pp only for H1–H3 and κ, κ − λ (frozen margins) | `PW.achieved`, `PW.rule10` | same | `test_achieved_uses_se_and_clusters_only` |
| Rule 9 | from the stored replications: detection (raw p < 0.05, as stored), label shares, coverage, median 90%/95% widths in Δ, empirical type S/M among detections, each rate with MC SE √(p(1 − p)/n); analytic curve over 0, ½Δ, …, 2Δ and MDE at the null replications' SEs with t(397); the probe seed 40 of the late run and the old weeks outcome dropped | `PW.load_replications`, `PW.rule9` | `power/rule9_from_dryrun.json` | `test_rule9_on_stored_replication_layout` |
| Figure inputs | tidy CSVs for `p3_power` | `PW.curves`, `PW.figure_inputs` | `figures/data/power_*.csv` | `tests/figures/test_paper_figures.py::test_p3_power_figure_runs_headless` |

Inputs: `findings_corrected.yaml` (the corrections run; H1–H3 SEs equal the frozen ones to machine
precision) for SE and G of H1–H3, κ, κ − λ (BH 10%, m = 3), the secondary outcomes (BH 10%, m = 4),
heterogeneity (BH 10% per outcome, m = 9) and the exposure measures (BH 10%, m = 30). Observed power
at the point estimate is not computed anywhere (rule 8.1). The figure is drawn by
`analysis/figures/make_power_figure.R` (house style; presentation only). Not computed, and why:
`rule9_from_dryrun.json`, key `not_computable_from_stored_outputs`. Rules 10.1, 10.3 and 10.4: the
author decided them on 2026-10-31 (`rule10_proposal.md`); rule 10.1 with its θ = 0 false-alarm rate
is section 21.

## 21. Planted effects in the real data (rule 10.1; author decisions D1–D5 of 2026-10-31; post-freeze, supplementary)

Design committed before any real-data run (docs/decisions.md, 2026-10-31, "author decisions on the
rule 10 proposal"). Code and tests are listed below once written; results in RESULTS.md and the
paper's Appendix M.10.

**Design of the planted-effect run (fixed before any real-data run; post-freeze, supplementary).**

- **Sample and estimator.** The frozen primary sample and equation (1) exactly as the corrections
  run uses them: `p3_run.real_sample()`, `p3_dws.prepare(·, "primary")`, `p3_dws.fit` with the three
  confirmatory outcomes together (CR3 by lost occupation, `DWSUPPWT`, the frozen fixed effects),
  `p3_dws.tidy` (t(G − 1)) and `p3_dws.decide` with Δ = 3 pp and **raw p** (no Romano–Wolf per
  draw). No frozen code is changed; the new module only calls it.
- **Draws and seeds.** 500 draws, b = 0, …, 499; draw b uses `numpy.random.default_rng([20261031,
  101, b])`, consumed in a fixed order: (1) the permutation, (2) the sign, (3) one uniform per row
  of the primary sample for each outcome in the order employed, ρ, long spell. The timing probe uses
  draws 9000 and 9001 and is discarded.
- **Permutation (removes the real signal).** In each draw the primary standardized exposure E is
  permuted across the lost occupations of the primary sample (one value per occupation, shuffled
  among occupations, as in the dry run's `perm` scenario); E × Post is recomputed. The true change is
  then zero by construction, with the real outcomes, missingness, weights, fixed effects and
  clusters unchanged.
- **Grid and sign.** θ ∈ {0, ½Δ, Δ, 1½Δ, 2Δ} = {0, 1.5, 3, 4.5, 6} pp per sd. One sign s ∈ {−1, +1}
  (probability ½ each) per draw, shared by the grid points and the three outcomes. The same
  permutation and the same uniforms are used at every grid point of a draw (common random numbers),
  so θ = 0 is the permuted real data itself.
- **Flip calibration.** For worker i with a non-missing outcome Y<sub>i</sub> ∈ {0, 1}, the target
  shift in Pr(Y<sub>i</sub> = 1) is τ<sub>i</sub> = s θ E<sub>i</sub> Post<sub>i</sub>. With Ȳ the
  `DWSUPPWT`-weighted mean of Y over post-period rows with a non-missing Y in the primary sample:
  if τ<sub>i</sub> > 0 and Y<sub>i</sub> = 0, Y<sub>i</sub> becomes 1 when U<sub>i</sub> <
  q<sub>i</sub> = min(1, τ<sub>i</sub> / (1 − Ȳ)); if τ<sub>i</sub> < 0 and Y<sub>i</sub> = 1,
  Y<sub>i</sub> becomes 0 when U<sub>i</sub> < q<sub>i</sub> = min(1, |τ<sub>i</sub>| / Ȳ); other
  rows are unchanged. Because the permuted E is independent of Y, the expected change at each E is
  τ<sub>i</sub> (before the cap at 1). The cap keeps every flip probability in [0, 1]; the share of
  rows at the cap is recorded per draw, grid point and outcome. The outcome stays binary.
- **ρ and long spell.** Both are 0/1 with missing values (ρ missing without the lost-job wage; long
  spell missing for losses under two years before the survey or an unknown weeks answer). Each
  outcome is planted on its own non-missing rows; missing values stay missing. ρ is planted
  independently of employment, as the dry run simulated the outcomes independently, so a planted
  ρ = 1 can occur for a worker not employed; the ρ regression uses ρ alone, so this does not affect
  it.
- **Recorded per draw, grid point and outcome:** b, the seed, s, θ, the planted shift sθ, β̂, SE,
  90% and 95% intervals, raw p, the label, N, G, the capped share, and the realized planted slope
  (weighted least squares of Y<sub>planted</sub> − Y<sub>real</sub> on E × Post with an intercept, no
  fixed effects), plus run time. Checkpoint: one parquet file per draw in
  `data/interim/p3/planted/`, skipped on resume; a run JSON with the commit, seeds, cores and times.
- **Reported, whatever it shows:** by outcome and θ, the detection rate (raw p < 0.05) and each
  label's share with Monte Carlo SEs; the θ = 0 detection rate as the false-alarm rate (rule 10.3,
  D2); among detections, the wrong-sign share and the median and mean of |β̂| / θ; the mean of
  sβ̂ − θ and the 95% coverage of sθ; set beside the dry run (rule 9) and the analytic
  achieved-precision curve at the real SE (rule 10.2). No family power (D4).
- **Compute.** Timing probe first; the full run only if the projection is under about 6 hours wall.
  Cores 0, 1, 5–9, 15–19 only (taskset), at least 3 idle cores before starting, stop if
  MemAvailable < 40 GB; tmux, logs in `logs/`.

**Code and tests.** `src/ailabor/analysis/p3_planted.py` ("PL"; commit 2a9d976 for the run, the
summary gained the unsigned θ = 0 mean afterwards). `PL.permute_exposure` (occupation-level
shuffle), `PL.post_mean` (weighted post-period Ȳ), `PL.plant` (flips, cap, capped share),
`PL.realized_slope`, `PL.draw` (one draw: permutation, sign, uniforms, every grid point, the frozen
fit), `PL.frozen_fit` (`p3_dws.fit` + `tidy`), `PL.real_primary` (`p3_run.real_sample` +
`p3_dws.prepare(·, "primary")`), `PL.run_draws` (checkpoint per draw, stops below 40 GB
MemAvailable), `PL.summarize_rows` / `PL.summarize` (detection and label shares with MC SEs,
wrong sign and exaggeration among detections, signed and unsigned mean estimates, 95% coverage,
capped share, realized slope; writes `power/rule10_planted.json` and
`figures/data/power_planted.csv`). Tests in `tests/estimators/test_p3_planted.py` on simulated data:
the flip shift equals τ (and by exposure level), the cap and missing values; the permutation is by
occupation; draws are reproducible with one sign and an unplanted θ = 0; a planted θ is recovered
and θ = 0 rejects near 5% with a weighted LPM with occupation effects.

**Run.** 2026-10-31, 20:35–22:19 UTC, code 2a9d976; timing probe first (draws 9000–9001, 94 s per
draw on an idle core, 1.2 GB peak; discarded). 12 workers, one per core (0, 1, 5–9, 15–19), at
about 115 s per draw; the workers on cores 0 and 1 ran at about 200 s per draw and were stopped
after 23 and 24 draws, and their 37 remaining draws (same seeds) ran on cores 5–9 and 15–19. Logs:
`logs/p3_planted_run.log`, `p3_planted_w*.log`, `p3_planted_r*.log`. The flip cap was never
reached. Results: RESULTS.md and the paper's Appendix M.10 (Table M10.4).

## 22. Manuscript v1 (paper/, popsci/; 2026-11-16): what each table and figure reads

Presentation only: no estimate is computed. `paper/make_tables.py` reads the stored outputs and writes
`paper/tables/*.tex` (table rows) and `paper/tables/macros.tex` (numbers in the text); its only
arithmetic is unit scaling, rounding, exp() of stored hazard-ratio interval ends, and a check that the
frozen and corrected confirmatory estimates agree (largest difference 6e-14) and that deviation 1's
item 11 equals the corrections run's.

| Manuscript item | Stored output | Code that produced it | Tests |
|---|---|---|---|
| Table 2 (confirmatory), abstract, sections 1, 5, 12 | `findings_corrected.yaml` `confirmatory` (= `findings.yaml`) | `p3_dws.fit`/`tidy`/`decide` via `p3_run` and `p3_corrections` (sections 5–6, 18) | `tests/unit/test_p3_analysis.py::test_decide_rule`, `tests/estimators/test_p3_fwl_weighted.py`, `tests/crosscheck/test_p3_fixest.py` |
| Figure 2, Table S1 (event study, pre-trends) | `event_study` | section 7 | `test_p3_analysis.py`, `test_p3_corrections.py` (cluster count) |
| Table 3, Figure 3 (Rambachan–Roth) | `secondary.r_reference.honestdid` | `R/p3_reference.R` (section 7) | none specific to Paper 3 (the R package is the reference implementation; it loads in `tests/unit/test_environment.py`); a gap to note |
| Table 4 (placebos), Table S2, Figure S1 (robustness) | `placebo_date`, `placebo_treatments`, `robustness`; `findings_deviation1.yaml` | sections 9, 3 | `test_p3_analysis.py::test_robustness_item11_fills_missing_rho` |
| Table 5, Figure 1 lower panel (acceleration) | `acceleration` | section 8, 18.1 | `test_p3_corrections.py` |
| Tables 6, S3, Figure 4 (exposure measures; Webb rows) | `by_measure` | section 10, 18.1 | `test_p3_analysis.py`, `test_p3_corrections.py` |
| Table 7 (secondary outcomes), RIF | `secondary.secondary_outcomes`, `rif_log_repl` | section 11 | `test_p3_corrections.py` |
| Table 8 (level effects, DRDID) | `secondary.level_effects`, `r_reference.drdid` | sections 11, 18.3; `R/p3_corrections.R` | `test_p3_corrections_r.py` |
| Tables S4–S5 (balance), S6 (heterogeneity) | `secondary.balance`, `heterogeneity`, `heterogeneity_differences` | sections 11, 18.5 | `test_p3_corrections.py` |
| Table S7 (ORIV), misclassification bounds | `secondary.oriv`, `misclassification` | sections 10, 18.2 | `test_p3_corrections.py` |
| Lee and Manski bounds (section 8.6) | `secondary.lee_bounds`, `manski_log_repl` | `R/p3_leebounds.R`, section 11, 18.2 | `test_p3_leebounds.py`, `test_p3_corrections.py` |
| Duration, Table 9 (Fine–Gray) | `secondary.duration*`, `r_reference.fine_gray` | sections 11, 18.2; `R/p3_corrections.R` | `test_p3_corrections_r.py` |
| Table S8 (automation split, exploratory) | `exploratory.automation_split_a9` | section 18.2 | `test_p3_corrections.py` |
| Table S9 and the diagnostic bullets (exploratory) | `exploratory_drdid_fe.yaml`, `exploratory_drdid_diagnostic.yaml` | `p3_explore_drdid`, `R/p3_drdid_diagnostic.R` (section 19) | `test_p3_explore_drdid.py`, `test_p3_drdid_diagnostic.py` |
| Table 10, Figure 5 (power, post-freeze) | `power/rule10_achieved_power.yaml`, `power/rule10_planted.json`, `power/rule9_from_dryrun.json` | `p3_power`, `p3_planted` (sections 20–21) | `test_p3_power.py`, `test_p3_planted.py` |
| Table S10 (dry run), appendix A | `dryrun/mc_summary.csv`, `dryrun/minus2_late_summary.csv` | `p3_dryrun` (section 15) | — (simulation itself) |
| Validation numbers (section 3) | `validation/agreement.json` | `p3_validation` | `test_p3_analysis.py::test_validation_reads_the_page_export` |

Figures are the committed files in `../figures/` (section 14; `analysis/figures/make_figures.R`,
`make_power_figure.R`); none was redrawn for the manuscript. Missing from the stored outputs and
therefore not reported: see supplement section S11.

## 23. Post-freeze analyses C1–C9 for manuscript v2 (author approval 2026-11-16)

These analyses were logged in docs/decisions.md (2026-11-16, "Paper 3 v2: code check …") before any of them
ran. They are labeled post-freeze; none replaces a preregistered estimate and none carries a verdict. Code:
`analysis/p3_v2_postfreeze.py` ("V2") and `R/p3_v2_postfreeze.R`. Output: `postfreeze_v2.yaml` and
`postfreeze_v2_meta.json`. The entry point refuses to run with uncommitted changes in `src/ailabor/analysis`
or its R script, so the meta file names the code commit. `P3_DATA_ROOT` points the data paths (panel,
interim, raw) at a checkout that holds the data; code and R scripts always come from the running checkout.
Run on cores 5–6 (`taskset -c 5,6`), single-threaded BLAS. Tests: `tests/estimators/test_p3_v2_postfreeze.py`.

**Code check (before revising).** The missing-wage rows of robustness item 11 are uniform fills (the frozen
text, coded as written), not coefficient bounds. H3 codes "never worked since the loss" from DWWKSUN = 999
among the non-employed, and the first return from the weeks item. The Fine–Gray cause and `same_occ` use
the survey occupation. The dry run applies the real lost-wage and two-year masks, but no outcome-side
non-response. `fulltime` is NaN for employed people whose DWHRSWKC is out of universe or non-response: the
nullable `>=` with pd.NA propagates (3,143 of 4,245 employed). This is stated in manuscript v2 and not
recoded.

- **C1** (`V2.reg_weights`, `V2.coef_bound_fills`, `V2.c1_bounds`). a_i = w_i x̃_i / Σ w x̃², where x̃ is
  `fwl_weighted(d, ["EP"])` divided by √w. Then

```math
\hat\beta=\sum_i a_i Y_i,\qquad
\hat\beta_{\text{lo}}=\sum_{i\,\text{known}} a_iY_i+\sum_{i\,\text{unknown}} a_i\,1[a_i<0],\qquad
\hat\beta_{\text{hi}}=\sum_{i\,\text{known}} a_iY_i+\sum_{i\,\text{unknown}} a_i\,1[a_i>0]
```

  "Unknown" means employed with DWWEEKL missing. The non-employed with DWWEEKL missing keep ρ = 0. Each
  filled outcome is refit with pyfixest, the fit is checked against Σ a_i y_i to 1e-8, and CR3 intervals
  are reported for it. The conservative region is [lo.ci95[0], hi.ci95[1]]. The logical-fill estimate drops
  the unknown rows. The uniform item-11 fills are recomputed for the record.
- **C2/C8** (`V2.incidence_outcomes`, `V2.c2_incidence`, `V2.one_job_subsample`). Losses with s ≥ 2. The
  indicators `ci_{any,same,different}_{13,26,39}` are 1 if first re-employed within h weeks (weeks ≤ h), in
  the same or a different survey occupation (`occ_cause` 1/2), 0 otherwise (never re-employed: 0), and
  missing if the weeks are non-response. Each is fit with equation (1), and weighted levels are given by
  tercile × period. The horizon 52 is the lowest top code, so it is not used. C8 keeps never-re-employed
  people plus re-employed people with DWJOBSINCE = 1. It re-runs `same_occ`, the incidence indicators, and
  Fine–Gray (both causes, lower-end censoring, the full right-hand side of R/p3_reference.R). The whole-sample
  Fine–Gray re-run must reproduce the stored coefficients (checked in `paper/make_tables.py`).
- **C3** (`V2.c3_composition`). Sample flow steps as in `p3_dws.prepare`; per-outcome observed counts, N and
  G after singleton removal; the reasons outcomes are missing; tercile × period counts and weighted shares by
  loss year, wave and DWREAS; loss-year × wave counts; DWJOBSINCE among the re-employed.
- **C4** (`V2.augment`, `V2.info`, `V2.stepdown_rw`, `V2.c4_power`). k future waves, each a copy of the
  YEAR = 2026 rows with YEAR and loss year shifted by 2k, post = 1, and each outcome's availability mask kept.
  The projected SE is SE_now · √(I_now / I_aug), where I = Σ (√w x̃)² is recomputed with the fixed effects
  on the augmented design. The correlation of the three β̂ comes from cluster-summed scores
  ψ_g = Σ_{i∈g} X_i(Y_i − β̂X_i)/ΣX² on each outcome's FWL transform. The FWL β̂ is checked against the
  stored estimate. There are 200,000 multivariate-normal draws (seed 20261116). Detection, marginal: |t| > t(G−1).
  Detection, RW: the step-down max-|t| rule with null max distributions from separate null draws. The test
  checks that rule against pyfixest's `_get_rwolf_pval`. Equivalence: the 90% interval inside ±Δ at a true
  zero. The SE needed for 80% equivalence probability is Δ/(t₀.₉₅ + z₀.₉). The "now" marginal power must match
  the stored power report within 0.02 (checked in `paper/make_tables.py`).
- **C5** (`V2.c5_mcse`). From `dryrun/mc_summary.csv`: √(p(1−p)/R) for coverage, rejection and the
  no-change share; bias = bias_over_mcse · sd/√R; MCSE of the mean = sd/√R.
- **C6.** Nothing is computed; `paper/make_tables.py` tabulates `secondary.heterogeneity_differences` of the
  corrections run.
- **C7** (`V2.laus_state`, `V2.c7_tightness`). LAUS statewide unemployment rates (LASST…03, from the pull
  `bls_p9_laus/2026-11-10`): the annual mean over the loss year, and December of the year before the survey.
  Each is joined on STATEFIP (state of residence at the survey) and centered at its weighted mean. Equation
  (1) plus E × centered rate, with β with and without the term on the same sample.
- **C9** (`R/p3_v2_postfreeze.R` `drdid_trim`). It sources `R/p3_drdid_diagnostic.R` and reproduces each
  stored DRDID ATT, checked to 1e-10 against the in-file reimplementation. It reports the Kish ESS by
  group × period. It re-runs DRDID without the top 1%, 2.5% and 5% of comparison weights, ranked by weight
  relative to the cell mean, with SEs clustered by lost occupation from the influence function and t(G−1)
  intervals.

### 23.1 v2.1 additions (author decisions 2026-11-16)

- **C10** (`V2.c10_fulltime`, `python -m ailabor.analysis.p3_v2_postfreeze fulltime`, output
  `postfreeze_v21_fulltime.yaml`). Unknown hours means an employed person with `fulltime` missing (3,143). It
  reports two uniform fills (all set to not full time, all set to full time), the sign-of-weight coefficient
  bounds of C1 (`coef_bound_fills`, closed form checked against the fit to 1e-8), and the frozen estimate
  as run. Equation (1), weights, CR3. Cores 5–6.
- **Figures.** `make_figures.R` draws the main-text versions of the headline, event-study and
  exposure-measure figures with 95% intervals only. A lone 95% line uses the ink and width of the house 90%
  line so it stays legible. It also draws `*_nested` versions with the house 50/90/95% intervals, which go in
  supplement section S13. The robustness figure (supplement) stays nested.
- **R from a worktree.** The R scripts run under renv (`.Rprofile` sources `renv/activate.R`). A git
  worktree has its own empty `renv/library`, so calls from a worktree fail with "there is no package
  called 'arrow'". Set `RENV_PATHS_LIBRARY` to the main checkout's library, e.g.
  `RENV_PATHS_LIBRARY=~/ai-labor-program/renv/library P3_DATA_ROOT=~/ai-labor-program taskset -c 5,6
  python -m ailabor.analysis.p3_v2_postfreeze`. The Python entry points pass the environment on to
  `Rscript`. A failed call leaves an empty `renv/library/<platform>` directory in the worktree; delete it.

## 24. Post-freeze analyses C11–C18 for manuscript v3 (author approval 2026-11-16)

These were logged in docs/decisions.md before they ran. Code: `analysis/p3_v3_postfreeze.py` ("V3"; `run` and
`rwsim`) and `R/p3_v3_postfreeze.R`. Output: `postfreeze_v3.yaml` and `postfreeze_v3_rwsim.yaml`. Tests:
`tests/estimators/test_p3_v3_rw.py`.

- **C11, corrected Romano–Wolf** (`V3.Outcome`, `rw_corrected`, `holm`).
  - The sample per outcome is pyfixest's after singleton removal (`drop_singletons`, checked against pyfixest N).
  - x̃ and ũ are E×Post and y demeaned by the FE with the weights (`demean` = pyfixest's weighted demean);
    ũ is the restricted residual under β = 0.
  - Each draw uses one Rademacher vector over the union of the outcomes' lost occupations; each outcome
    selects its own entries.
  - The bootstrap outcome is re-demeaned (the FE are re-estimated in every draw).
  - The statistic is t = β̂/SE_CRV1, with factor G/(G−1), the same in the original and the bootstrap.
  - Step-down adjusted p comes from pyfixest's `_get_rwolf_pval` ((count+1)/(B+1)); B = 999, seed 20261116.
  - Holm uses the raw CR3 t(G−1) p.
  - Checks: brute-force pyfixest re-estimation (exact β*, t* up to the ssc factor); pyfixest `wildboottest`
    WCR11 (single outcome, within MC error); shared multipliers across outcomes.
  - The old pyfixest `rwolf` values remain in `findings_corrected.yaml` (provenance) and in the v3 table.
  - `rwsim` runs 500 joint-null replications with B = 199:
    - employed ~ Bern(0.71 + u_o);
    - ρ = employed × Bern(0.55 + u_o);
    - long spell ~ Bern(0.25 − u_o) if employed, else Bern(0.9);
    - u_o ~ N(0, 0.06²) shared across outcomes;
    - the real masks; β = 0.
  - It reports the familywise rejection rate for: the corrected RW, the position-aligned RW (an emulation of
    the old defect: the seed is restarted per outcome and draws are mapped by sorted position), Holm on the
    CRV1 t(G−1) p, and no correction.
- **C12, duration** (`V3.duration_sample`, `c12_duration`; R Fine–Gray).
  - Sample: s ≥ 2, people never re-employed or with a weeks answer. Raw DWWKSUN is used before the cap.
  - Coding: event if w < 52, at time w + 0.5; otherwise censored at 52.
  - Cloglog on 4-week intervals k = ⌊w/4⌋ (0–12), with the PH check EP × 1[k ≥ 7].
  - Fine–Gray is the same as R/p3_corrections.R, with `cox.zph` (KM transform) on the finegray-weighted
    coxph.
  - Cumulative incidence: w ≤ h for h = 13, 26, 39, and w < 52.
- **C13.** `bound_endpoints` (C1's sign fills) is recomputed in each leave-one-occupation-out sample. The
  jackknife SE is √((G−1)/G Σ(θ_g − θ̄)²), and the Imbens–Manski c uses `p3_dws.imbens_manski_c`.
- **C14.**
  - `REDUCED_FE` drops educ_g, married and STATEFIP.
  - Standardization multiplies DWSUPPWT by pooled share/cell share, where the cell is reason × age group
    (20–34/35–54/55–64) × sex within each tercile × period.
  - The by-reason analysis fits equation (1) on each DWREAS subsample.
  - Variation: Σ w x̃² over the weighted total sum of squares of E×Post, and the top-10 occupation share of
    Σ w x̃².
  - Leave-one-occupation-out β uses `beta_fast` (FWL, FE re-estimated).
  - Two-way CRV1 clustering is by lost_occ2010 + STATEFIP.
- **C15.** HonestDiD relative magnitudes with M̄ ∈ {1, 4}, from the stored event-study input
  (`data/interim/p3/corrected/r/event_study.json`).
- **C17.** Between-group differences as in `p3_dws.heterogeneity_differences`, plus Post × 1[group] and
  E × 1[group] for every non-reference group.
- **C18.** The weighted share of `pair_topcoded` among the employed with ρ observed, by tercile × period.
- **R from a worktree:** see 23.1 (`RENV_PATHS_LIBRARY`).
