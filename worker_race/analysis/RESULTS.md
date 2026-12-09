# Paper 3: results of the pre-registered analysis

Two records are reported side by side:

- **As run (frozen):** tag `prereg-p3-v1` (commit f42aef1), 2026-10-25. Files: `findings.yaml` and
  `findings_meta.json`, plus `findings_deviation1.yaml` for robustness item 11 (deviation 1).
- **Corrected:** the post-run corrections to the preregistration, 2026-10-28, author-approved
  (docs/decisions.md). The corrections were found in METHODS.md section 17. The run is
  `python -m ailabor.analysis.p3_corrections` on code commit 8376b70, output in
  `findings_corrected.yaml` and `findings_corrected_meta.json` (2,930 s on 6 cores). Each item is
  implemented as the preregistration's text says, and nothing else changes.

This file goes no further than the decision rule of section 2. Numbers are rounded, and every
estimate is reported whatever its sign.

**Sample.** 5,961 displaced workers in 398 lost occupations: 3,962 with losses in 2015–2019 and
1,999 with losses in 2023–2025. β is the change, post vs pre, in the gap per standard deviation of
exposure (Eloundou human β), in percentage points (pp). SEs are CR3, clustered by lost occupation.
Intervals and p use t(G − 1).

**Clusters (G).** pyfixest drops singleton fixed-effect observations, and the corrected run keeps
that standard drop. G is the number of lost occupations after the drop:

| Outcome | N | G |
|---|---|---|
| H1 employed | 5,902 | 340 |
| H2 ρ | 4,623 | 318 |
| H3 long spell | 2,933 | 280 |

The frozen run used this G for β but used the pre-drop count (398, 381, 355) for the event-study F
test and for κ − λ. The corrected run uses the post-drop G everywhere. H3 has no 2025 cohort,
because the D3 rule requires the loss to be at least two years before the survey. So its event
study has no 2025 term, and its κ rests on the 2023 and 2024 cohorts only.

Δ = 3 pp, and the MDE comes from the design (preregistration section 12). In the tables below, a
pair "x / y" means as run / corrected.

## Confirmatory (H1–H3, Romano–Wolf family)

| | β (pp) | 90% CI | 95% CI | p | Romano–Wolf p | MDE (design) | label |
|---|---|---|---|---|---|---|---|
| H1 employed at survey | −1.5 / −1.5 | [−4.5, 1.4] / same | [−5.0, 1.9] / same | 0.38 / 0.38 | 0.67 / 0.67 | 5.1–5.4 | inconclusive / inconclusive |
| H2 ρ, kept pace with lost wage | −1.1 / −1.1 | [−4.6, 2.3] / same | [−5.2, 3.0] / same | 0.59 / 0.59 | 0.70 / 0.70 | 5.9–6.2 | inconclusive / inconclusive |
| H3 long jobless spell | +1.5 / +1.5 | [−2.4, 5.4] / same | [−3.2, 6.1] / same | 0.53 / 0.53 | 0.70 / 0.70 | 8.2–8.9 | inconclusive / inconclusive |

The corrections change nothing in H1–H3; the numbers are identical to machine precision.

- **Labels.** No interval lies inside ±3 pp, so no outcome is labelled "no change of practical
  size". Section 12 stated in advance that, with MDEs of 5–9 pp, a true null would usually come
  out inconclusive.
- **CR1.** CR1 SEs are 10–13% smaller than CR3.
- **R cross-check.** R fixest reproduces all three β to 10<sup>−12</sup> and the CR1 SEs. This is
  now asserted by `tests/crosscheck/test_p3_fixest.py`.

## Design checks

- **Pre-trends.** The joint F test of the 2015–2018 event-study terms gives F = 0.28, 0.62 and
  0.88. The degrees of freedom change from (4, 397/380/354) as run to (4, 339/317/279) corrected.
  p is 0.89, 0.65 and 0.48 in both runs (to two decimals). The event-study coefficients are
  unchanged.
- **Event study, employed.** The cohort coefficients are 2023 −3.7 (p 0.11), 2024 +7.9 (p 0.01) and
  2025 −6.2 (p 0.06). For ρ and long spell, no cohort has p < 0.1. Both runs give these numbers.
- **Placebo date.** A fake break at 2018, inside 2015–2019, gives −1.0, −0.4 and +4.4 pp, all with
  p > 0.15. Unchanged.
- **Placebo exposures.** Webb robots, routine task intensity and AIOE all give p > 0.10.
  Unchanged.
- **HonestDiD (95%), average of the post-period event-study terms.** These are unchanged.

  | M̄ | employed | ρ | long spell |
  |---|---|---|---|
  | 0.5 | [−9.6, 8.4] | [−15.4, 12.0] | [−9.4, 18.3] |
  | 1 (primary) | [−17.2, 16.1] | [−27.5, 23.8] | [−18.1, 27.9] |

## Acceleration (A11; secondary, Benjamini–Hochberg family over the three outcomes)

| | κ (pp/yr), 90% CI, p | κ − λ | κ − λ 90% CI | κ − λ 95% CI | κ − λ p | BH q, κ − λ | BH q, κ |
|---|---|---|---|---|---|---|---|
| employed | +0.1 [−2.8, 3.0], 0.96 | −0.6 / −0.6 | [−3.8, 2.7] | [−4.5, 3.3] | 0.776 / 0.776 | 0.78 | 0.96 |
| ρ | +1.8 [−1.2, 4.8], 0.33 | +1.4 / +1.4 | [−2.0, 4.8] | [−2.6, 5.4] | 0.490 / 0.490 | 0.74 | 0.49 |
| long spell | −6.9 [−15.9, 2.1], 0.21 | −7.2 / −7.2 | [−16.0, 1.7] | [−17.7, 3.4] | 0.181 / 0.181 | 0.54 | 0.49 |

- **Corrections.** The frozen run stored only β, SE and p for κ − λ, with p from t(G<sub>0</sub> − 1)
  using the pre-drop G<sub>0</sub>. The corrected run stores the intervals, p and q, with G = 340,
  318 and 280. The changes show only beyond the third decimal.
- **Family (author decision 2026-10-28).** The BH family is κ, as frozen section 11 says; the
  κ − λ q-values are secondary numbers.
- **Label.** The frozen text ("no acceleration detected") was not a preregistered label and is
  withdrawn.
- **The preregistration's guard.** None of the three κ − λ intervals lies inside ±3 pp per loss
  year, so they are not evidence of no acceleration.
- **MDE.** 5.0, 6.9 and 15.6 pp per loss year.

## Robustness (section 10)

Items 2–10 are unchanged. Item 9, top vs bottom tercile, gives employed −4.8 [−11.2, 1.6]. Items
1–10 give β from −4.8 to +2.5 pp (employed and ρ) and from −4.1 to +5.7 pp (long spell).

| Item | Outcome | As run (90% CI) | Corrected (90% CI; 95% CI; p; N; G) |
|---|---|---|---|
| 1 COVID years in (corrected: own E × 2020 and E × 2021 terms) | employed | −1.3 [−4.1, 1.5] | −1.3 [−4.1, 1.5]; [−4.6, 2.1]; 0.46; 7,654; 360 |
| | ρ | −1.4 [−4.8, 2.0] | −1.4 [−4.8, 2.0]; [−5.5, 2.6]; 0.49; 5,959; 340 |
| | long spell | +1.2 [−2.6, 4.9] | +1.2 [−2.5, 4.9]; [−3.3, 5.7]; 0.60; 4,141; 307 |
| 11 missing wage, lower fill | ρ | −1.1 (frozen; repeats main, bug) / −1.0 [−3.8, 1.8] (deviation 1) | −1.0 [−3.8, 1.8]; [−4.3, 2.3]; 0.56; 5,902; 340 |
| 11 missing wage, upper fill | ρ | −1.1 (frozen) / −1.8 [−4.6, 1.1] (deviation 1) | −1.8 [−4.6, 1.1]; [−5.2, 1.6]; 0.31; 5,902; 340 |

The corrected item 1 differs from the pooled-term version only in the second decimal.

## Other exposure measures (secondary; one Benjamini–Hochberg family, 10 measures × 3 outcomes)

The frozen record and the earlier text called this family "not adjusted". That was wrong:
preregistration section 7 makes it a Benjamini–Hochberg family at 10%. The estimates are unchanged
and the q-values are new. The rows below are the measures with raw p < 0.25 in any outcome. Every
row is in `findings_corrected.yaml` and in the figure.

| Measure | Outcome | β | 90% CI | 95% CI | p | BH q |
|---|---|---|---|---|---|---|
| Webb AI v0.2 (percentiles) | employed | −4.2 | [−7.2, −1.3] | [−7.8, −0.7] | 0.019 | 0.17 |
| Webb AI v0.1 | employed | −4.8 | [−7.3, −2.2] | [−7.8, −1.7] | 0.002 | 0.064 |
| Webb AI v0.2 | ρ | −4.2 | [−7.6, −0.8] | [−8.3, −0.2] | 0.041 | 0.25 |
| Webb AI v0.1 | ρ | −4.3 | [−7.4, −1.2] | [−8.0, −0.6] | 0.022 | 0.17 |
| Webb AI v0.2 | long spell | +4.8 | [−0.3, 9.8] | [−1.3, 10.8] | 0.12 | 0.46 |
| Webb AI v0.1 | long spell | +7.2 | [2.8, 11.5] | [2.0, 12.3] | 0.007 | 0.10 |
| AIOE | employed | −2.6 | [−5.1, 0.0] | [−5.6, 0.5] | 0.11 | 0.45 |
| SML | employed | −2.9 | [−5.9, 0.0] | [−6.5, 0.6] | 0.10 | 0.45 |
| Eloundou GPT-4 β | employed | −2.0 | [−4.9, 0.8] | [−5.5, 1.4] | 0.24 | 0.70 |
| Eloundou human γ | employed | −1.9 | [−4.5, 0.7] | [−5.0, 1.2] | 0.24 | 0.70 |

All the other Eloundou variants, the pre-2022 task rating, AIOE and SML have |β| ≤ 2.4 pp in the ρ
and long-spell outcomes, with q ≥ 0.70.

## Secondary analyses

### Secondary outcomes (Benjamini–Hochberg family of four)

| Outcome | β | 90% CI | 95% CI | p | BH q | N | G |
|---|---|---|---|---|---|---|---|
| log replacement (×100) | −0.5 | [−5.4, 4.4] | [−6.3, 5.3] | 0.87 | 0.87 | 3,288 | 280 |
| re-employed full time (pp) | −2.6 | [−6.2, 1.0] | [−6.9, 1.7] | 0.23 | 0.51 | 2,714 | 248 |
| same occupation (pp) | +1.5 | [−1.3, 4.3] | [−1.8, 4.9] | 0.37 | 0.51 | 5,902 | 340 |
| weeks without work (weeks) | +0.5 | [−0.5, 1.5] | [−0.6, 1.7] | 0.38 | 0.51 | 4,181 | 307 |

The estimates are unchanged and the q-values are new. Quantiles of log replacement (RIF, 25/50/75)
are unchanged, all with |β| < 0.6.

### Balance by exposure tercile × period (section 5)

The frozen run regressed each covariate on the continuous E × Post. That gave age −0.77 years per
sd (p 0.08), and every other covariate had p > 0.18. The corrected run reports two things, because
the text does not say whether balance is a table or a test:

- weighted means for each tercile × period cell (`findings_corrected.yaml`, `balance.means`);
- the tercile × post contrasts with the design's fixed effects, below.

| Covariate | middle vs bottom × post | p | top vs bottom × post | 90% CI (top) | p |
|---|---|---|---|---|---|
| age (years) | −0.61 | 0.59 | −2.14 | [−3.82, −0.46] | 0.036 |
| female (pp) | +0.9 | 0.85 | +1.2 | [−5.9, 8.3] | 0.78 |
| college (pp) | −1.9 | 0.66 | −2.8 | [−9.2, 3.6] | 0.48 |
| married (pp) | +3.7 | 0.46 | −2.8 | [−10.1, 4.6] | 0.54 |
| tenure (years) | +0.46 | 0.45 | −0.41 | [−1.47, 0.64] | 0.52 |
| full-time at lost job (pp) | +6.1 | 0.09 | +3.6 | [−2.4, 9.7] | 0.32 |
| lost wage missing (pp) | −5.2 | 0.19 | −0.8 | [−7.9, 6.3] | 0.85 |

Weighted mean age by tercile (pre → post) is 39.6 → 39.0 (bottom), 39.4 → 40.5 (middle) and
43.4 → 41.5 (top).

### Heterogeneity (section 11)

- **Within-group estimates.** There are nine groups per outcome, and the estimates are unchanged.
  - BH q per outcome is ≥ 0.51 everywhere.
  - BH q across the 27 group × outcome estimates is ≥ 0.99 (new).
  - The largest estimates are ρ for ages 20–34, −6.6 [−13.5, 0.3] (p 0.11), and ρ for tenure under
    3 years, −5.2 [−10.2, −0.2] (p 0.09).
- **Differences between groups (new).** There are five per outcome: age 35–54 and 55–64 vs 20–34,
  college vs not, female vs male, and tenure 3+ vs under 3.
  - All 15 have p ≥ 0.28 and BH q ≥ 0.93, both per outcome and across outcomes.
  - The joint age test gives p = 0.84, 0.81 and 0.56.
  - The largest is long spell, ages 55–64 vs 20–34: −7.7 [−19.6, 4.1].

### Measurement error

- **ORIV, with SML as the second measure.** The estimates are unchanged:

  | | ORIV β (SE) | Anderson–Rubin 90% (new) | Anderson–Rubin 95% (new) |
  |---|---|---|---|
  | employed | −4.4 (2.6) | [−8.8, −0.1] | [−9.7, 0.8] |
  | ρ | −0.9 (2.9) | [−5.7, 4.0] | [−6.6, 5.0] |
  | long spell | −1.0 (3.6) | [−7.1, 5.0] | [−8.3, 6.1] |

  - The AR sets are cluster-robust and bounded, with G = 340, 318 and 280.
  - The first-stage F is 76, 69 and 72.
  - The correlation of the two measures across people was 0.52 as run, but the frozen code
    correlated the measures × Post. Corrected, it is 0.53, 0.52 and 0.53 (weighted 0.53, 0.52,
    0.53).
  - The implied reliability is 0.36 for employed and outside [0, 1] for the other two outcomes.
- **Tercile misclassification bounds.** Unchanged. For employed they are [−12.9, −10.4], with an IV
  SE of 9.5 pp.
- **Validation subsample.** The statistics are unchanged, and the code now reproduces every number
  in validation/README.md (κ 0.27 / 0.36; without the unsure item 0.26 / 0.35; Eloundou's own
  labels 64%, κ 0.41).

### Selection on re-employment

- **Lee bounds on the change, top vs bottom tercile.** Unchanged. Log replacement is [−0.27, 0.22]
  and weeks among the re-employed [−1.3, 2.5].
- **Manski bounds for log replacement (new).** The frozen code computed unweighted bounds on ρ
  instead, which are not preregistered and not recomputed.
  - Setup: weighted, on the Lee-bound sample (N 3,735, G 282). The observed support of log
    replacement is [−10.4, 6.4].
  - Top minus bottom tercile: pre [−5.50, 5.63], post [−6.93, 6.91].
  - Change: [−12.55, 12.41] log points, Imbens–Manski 95% [−13.1, 13.0].
  - Without assumptions on the non-re-employed, the bounds are uninformative.

### Duration (section 11)

- **cloglog hazard of re-employment, coefficient on E × Post.** As run, censoring at the lower end
  gives −0.000, 90% CI [−0.055, 0.054], p 0.99 (N 4,708, G 382); the hazard ratio is 1.00, and the
  frailty model in R gives the same.
- **Upper-end censoring (new).** −0.026, 90% CI [−0.083, 0.031], 95% CI [−0.094, 0.042], p 0.45
  (N 5,700, G 394).
- **Fine–Gray competing risks (new).** The coefficient is on E × Post, with SEs clustered by lost
  occupation. An occupation not recorded (88 people) is a third competing event.

  | Censoring | Cause | coef | SHR | 90% CI (coef) | 95% CI (coef) | p | events |
  |---|---|---|---|---|---|---|---|
  | lower | same occupation | +0.185 | 1.20 | [0.071, 0.299] | [0.049, 0.320] | 0.008 | 1,203 |
  | lower | different occupation | −0.123 | 0.88 | [−0.203, −0.043] | [−0.218, −0.027] | 0.012 | 2,728 |
  | upper | same occupation | +0.157 | 1.17 | [0.035, 0.279] | [0.012, 0.302] | 0.034 | 1,203 |
  | upper | different occupation | −0.136 | 0.87 | [−0.204, −0.068] | [−0.218, −0.055] | 0.001 | 2,728 |

  N is 4,708 (lower) and 5,700 (upper), with G = 382 and 394. The preregistration puts no
  multiplicity family and no margin on these.

### DRDID (Sant'Anna–Zhao; section 5, "tercile contrasts")

These use the same covariates as run. The SE is clustered by lost occupation; DRDID's analytic SE
is in brackets.

| Contrast | Outcome | ATT (pp) | SE (analytic) | 90% CI | 95% CI | p | N | G |
|---|---|---|---|---|---|---|---|---|
| middle vs bottom (new) | employed | +9.6 | 4.2 (4.4) | [2.7, 16.6] | [1.3, 18.0] | 0.023 | 3,607 | 261 |
| | ρ | +5.0 | 5.5 (5.6) | [−4.1, 14.2] | [−5.9, 15.9] | 0.37 | 2,776 | 248 |
| | long spell | −7.4 | 7.4 (6.8) | [−19.6, 4.7] | [−21.9, 7.1] | 0.31 | 1,807 | 230 |
| top vs bottom | employed | +7.1 | 4.5 (5.0) | [−0.4, 14.5] | [−1.8, 16.0] | 0.12 | 4,376 | 292 |
| | ρ | +0.3 | 6.2 (6.3) | [−9.9, 10.5] | [−11.8, 12.4] | 0.96 | 3,435 | 278 |
| | long spell | −11.4 | 7.7 (7.5) | [−24.1, 1.4] | [−26.6, 3.8] | 0.14 | 2,176 | 256 |

- **Top vs bottom.** The ATTs equal the frozen run's, but the frozen run reported only the analytic
  SE: 5.0, 6.3 and 7.5.
- **Earlier label corrected.** The earlier RESULTS.md called this contrast "top tercile vs rest".
  The code compared top with bottom.

## Exploratory (A9; not preregistered beyond "a split by the automation rubric")

The split uses Eloundou's GPT-4 automation rubric (T0–T4 as 0–4). Lost occupations are split at
the employment-weighted median, 1.45, and equation (1) is estimated with E × Post × High.

| Outcome | β low | β high | high − low (90% CI; 95% CI; p) | N low / high | G |
|---|---|---|---|---|---|
| employed | +0.8 [−5.4, 7.0] | −3.3 [−10.3, 3.6] | −4.2 ([−15.9, 7.5]; [−18.1, 9.8]; 0.56) | 2,691 / 3,196 | 336 |
| ρ | −2.0 [−9.3, 5.3] | −0.1 [−6.6, 6.4] | +1.9 ([−10.0, 13.8]; [−12.3, 16.1]; 0.79) | 2,062 / 2,570 | 315 |
| long spell | −3.7 [−13.6, 6.3] | +6.0 [−3.6, 15.5] | +9.6 ([−8.2, 27.5]; [−11.6, 30.9]; 0.37) | 1,352 / 1,630 | 276 |

## Questions for the author (all resolved 2026-10-28)

The author decided all nine on 2026-10-28 (docs/decisions.md, "Paper 3, author decisions on the
corrections run's open questions (Q1–Q9)"). Every version was already computed above; nothing was
re-estimated.

1. **Acceleration family.** Section 11 tests κ as the family, while the instruction of 2026-10-28
   says κ − λ. BH q is given for both.
   *Resolved:* the BH family is κ, as frozen section 11 says (q 0.96, 0.49, 0.49); the κ − λ
   q-values (0.78, 0.74, 0.54) are reported as secondary numbers.
2. **Heterogeneity family.** The text does not say whether it is the within-group estimates (as
   run) or the between-group differences, nor whether BH is applied per outcome (as run) or across
   the three outcomes. All four versions are given. Section 11 also lists RIF under heterogeneity,
   and it is unclear whether RIF should be run by group; as run, it is on the whole sample.
   *Resolved:* as run. The family is the within-group estimates with BH per outcome; the
   between-group differences are descriptive; RIF stays on the whole sample.
3. **Balance.** The text does not say whether balance is a means table or a regression test. Both
   are given.
   *Resolved:* the regression contrasts are primary, with the weighted means table beside them.
4. **ORIV correlation.** Unweighted (as run) or DWSUPPWT-weighted? Both are given; they differ in
   the third decimal.
   *Resolved:* unweighted, as run; the weighted value goes in a note.
5. **Manski bounds.** The support of log replacement, taken as the observed range in the sample,
   and the Imbens–Manski bootstrap intervals were not specified.
   *Resolved:* both accepted; the paper says the preregistration did not specify them.
6. **DRDID.** Two points are open:
   - The covariate set is not specified. The run used age, female, college and married, as run.
   - Whether "tercile contrasts" means the two contrasts against the bottom tercile (implemented),
     or includes top vs rest.

   *Resolved:* as run. Covariates age, female, college, married; contrasts middle vs bottom and top
   vs bottom only.
7. **Fine–Gray causes.** Cause = OCC2010 of the job held at the survey (or the last job if not
   employed now). 88 re-employed people with no recorded occupation (code 9999) form a third
   competing event. Should they instead be dropped, or assigned?
   *Resolved:* they stay a third competing event.
8. **Errata.** The repo has no errata mechanism for frozen preregistrations. The status line and
   the A2 wording are corrected in docs/decisions.md only. Should a `preregistration/errata/` file
   be added?
   *Resolved:* yes. `preregistration/errata/README.md` explains the mechanism (errata never change a
   frozen file) and `preregistration/errata/p3_worker_race.md` lists the status line (E1) and the A2
   wording (E2), with a pointer to the 18 corrections in METHODS.md sections 17–18.
9. **Not in the correction list.**
   - Lee bounds for weeks among the re-employed: the selection indicator (1 − `never_reemp`) is
     missing for the 247 people who worked since the loss but are not employed now, so they are
     dropped from those bounds.
   - §5's optional nonlinear checks with average marginal effects have no code.

   Both are left as run.
   *Resolved:* both left as run and disclosed as limitations in the paper.

## Power report added after the freeze (2026-10-31; supplementary)

Rules 9 and 10.2 of docs/econometrics_standards.md (2026-10-29) postdate the freeze; this section
changes no estimate or label (docs/decisions.md, "Paper 3 power discussion"; METHODS.md
section 20). From each real CR3 SE and G alone, never from β (observed power is not computed):

| | SE | MDE at 80%, 5% per test (in Δ) | MDE at 5%/3, strictest Romano–Wolf step (in Δ) | Power at Δ (strictest) | P(*no change of practical size*) if the truth is 0 |
|---|---|---|---|---|---|
| H1 employed | 1.76 | 4.95 (1.65) | 5.73 (1.91) | 40% (24%) | 4.2% |
| H2 ρ | 2.09 | 5.87 (1.96) | 6.79 (2.26) | 30% (17%) | 0 |
| H3 long spell | 2.36 | 6.62 (2.21) | 7.66 (2.55) | 25% (13%) | 0 |

κ (BH 10%): MDE 4.40, 4.59 and 13.61 pp per loss year; κ − λ: 4.94, 5.09 and 13.34. All rows,
the secondary families and the rule 9 numbers from the stored dry-run replications:
`power/rule10_achieved_power.yaml`, `power/rule9_from_dryrun.json`, and the paper's Appendix M.10.

### Planted effects in the real data (rule 10.1; author decisions of 2026-10-31; supplementary)

500 draws, exposure permuted across lost occupations, changes planted by calibrated flips, frozen
equation (1), raw p < 0.05 (METHODS.md section 21). Detection rate (Monte Carlo SE about 1–2 pp):

| | θ = 0 (false alarm) | ½Δ | Δ | 1½Δ | 2Δ | Median exaggeration among detections at Δ | Wrong sign among all detections |
|---|---|---|---|---|---|---|---|
| employed | 4.0% | 12.4% | 41.6% | 77.2% | 96.8% | 1.37 | 0 of 1,140 |
| ρ | 3.2% | 11.2% | 39.0% | 70.6% | 93.0% | 1.48 | 1 of 1,069 |
| long spell | 4.2% | 10.2% | 20.0% | 38.6% | 62.6% | 2.17 | 2 of 657 |

*No change of practical size* at θ = 0: 19.8%, 3.2%, 0. The planted increments are recovered to
within 0.06 pp. All rows, labels and coverage: `power/rule10_planted.json`; paper Table M10.4.
