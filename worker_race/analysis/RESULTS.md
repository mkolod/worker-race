# Paper 3: results of the pre-registered analysis

Frozen run: tag `prereg-p3-v1` (commit f42aef1), 2026-10-25, `findings.yaml` (every pre-specified
estimate) and `findings_meta.json`. Deviation 1 (docs/decisions.md): `findings_deviation1.yaml`.
Nothing here is interpretation beyond the decision rule of section 2; numbers are rounded.

Sample: 5,961 displaced workers (3,962 with losses in 2015–2019, 1,999 in 2023–2025), 398 lost
occupations. β is the change, post vs pre, in the gap per standard deviation of exposure
(Eloundou human β), in percentage points. SEs CR3 by lost occupation; 90% CIs with t(G−1).

## Confirmatory (H1–H3, Δ = 3 pp)

| | β (pp) | 90% CI | p | Romano–Wolf p | N | decision |
|---|---|---|---|---|---|---|
| H1 employed at survey | −1.5 | [−4.5, 1.4] | 0.38 | 0.67 | 5,902 | inconclusive |
| H2 ρ, kept pace with lost wage | −1.1 | [−4.6, 2.3] | 0.59 | 0.70 | 4,623 | inconclusive |
| H3 long jobless spell | +1.5 | [−2.4, 5.4] | 0.53 | 0.70 | 2,933 | inconclusive |

No change detected for any hypothesis, and no 90% CI lies inside ±3 pp, so none is "no change of
practical size". Section 12 stated in advance that with minimum detectable effects of 5–9 pp a true
null would usually come out inconclusive. CR1 SEs are 10–13% smaller and change no decision. R
fixest reproduces all three β.

## Design checks

- Pre-trends (joint test of the 2015–2018 event-study terms): p = 0.89, 0.65, 0.48.
- Event study, employed: 2023 −3.7 (p 0.11), 2024 +7.9 (p 0.01), 2025 −6.2 (p 0.06), i.e. the
  post-period cohorts move in opposite directions; ρ and long spell: no cohort with p < 0.1.
- Placebo date (a fake break inside 2015–2019): −1.0, −0.4, +4.4 pp, all p > 0.15.
- Placebo exposures (Webb robots, routine task intensity, AIOE): all p > 0.10.
- HonestDiD, relative magnitudes M̄ = 0.5: employed [−9.6, 8.4], ρ [−15.4, 12.0], long spell
  [−9.4, 18.3].

## Acceleration (A11)

Change in the gap from one post-2022 cohort to the next (κ), against the same slope in 2015–2019
(λ): κ − λ = −0.6 (employed), +1.4 (ρ), −7.2 (long spell) pp per cohort, p = 0.78, 0.49, 0.18.
No acceleration detected in either direction.

## Robustness (section 10)

Items 1–10 for all three outcomes: β ranges −4.8 to +2.5 (employed and ρ) and −4.1 to +5.7 (long
spell), no p < 0.1. Top vs bottom tercile (item 9): employed −4.8 [−11.2, 1.6].

Item 11, missing lost-job wage (deviation 1, corrected run, N 5,902): ρ lower fill −1.0
[−3.8, 1.8], upper fill −1.8 [−4.6, 1.1]. The frozen run's item 11 repeats the main estimate
because of the bug described in deviation 1.

## Other exposure measures (secondary, not adjusted for 10 measures × 3 outcomes)

The other Eloundou variants, the pre-2022 task rating, AIOE and SML: all |β| ≤ 2.9 pp, p > 0.10.
The two patent-based Webb AI measures (pre-LLM machine learning, correlation about 0.1 with
Eloundou) differ: employed −4.3 and −4.8 pp (p 0.02, 0.002), ρ −4.2 and −4.3 (p 0.04, 0.02), long
spell +4.8 and +7.2 (p 0.12, 0.007).

## Secondary analyses

- Balance: age −0.77 years per sd (p 0.08); female, college, married, tenure, full-time, missing
  wage all p > 0.18.
- Heterogeneity (age, college, sex, tenure): no Benjamini–Hochberg q < 0.5.
- Measurement error (ORIV with SML as the second measure): employed −4.4 (se 2.6), ρ −0.9 (2.9),
  long spell −1.0 (3.6). The implied reliability is 0.36 for employed and outside [0, 1] for the
  other two, so the correction itself is not well determined.
- Tercile misclassification bounds (employed): [−12.9, −10.4], with the IV SE at 9.5 pp.
- Secondary outcomes: log replacement −0.5, full-time −2.6, same occupation +1.5, weeks to
  re-employment +0.5 weeks; all p > 0.2. Quantiles of log replacement (25/50/75): all |β| < 0.6.
- Duration (cloglog): hazard ratio 1.00 (se 0.03); with occupation frailty in R, the same.
- Lee bounds on the change, top vs bottom tercile: log replacement [−0.27, 0.22], weeks among the
  re-employed [−1.3, 2.5]; both contain 0.
- DRDID (top tercile vs rest): employed +7.1 (se 5.0), ρ +0.3 (6.3), long spell −11.4 (7.5).
