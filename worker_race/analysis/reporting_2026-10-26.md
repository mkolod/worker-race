# Paper 3: reporting under the 2026-10-26 standard

A logged **reporting change, not an analysis change** (author decision 2026-10-26, "size before
significance"; docs/econometrics_standards.md rules 8 and 3a; docs/decisions.md). The frozen
record is unchanged: `findings.yaml`, `findings_meta.json` and `findings_deviation1.yaml` (tag
`prereg-p3-v1`, run 2026-10-25), RESULTS.md, the preregistration, the config and the code. Every
number and label below is read from `findings.yaml` as stored, except where a row says
"computed": those are mechanical transformations of stored estimates, SEs and p-values (no new
estimation, no data read). Numbers are in percentage points (pp) per standard deviation of exposure
and are rounded.

**Margins.** Δ = 3 pp for H1–H3 and Δ = 3 pp per loss year for κ, both preregistered
(preregistration/p3_worker_race.md, section 2, lines 52–54, decision A2, kept by D1; section 11,
"±Δ per year"). The text gives no external source for 3 pp. No margin is added now.

## 1. Confirmatory results (H1–H3), size first

| | β | 90% CI | 95% CI | p (raw) | p (Romano–Wolf) | Position of the 90% CI vs ±3 pp | MDE at 80% power (design) | Power at Δ (design) | Preregistered label |
|---|---|---|---|---|---|---|---|---|---|
| H1 employed at survey | −1.5 | [−4.5, 1.4] | [−5.0, 1.9] | 0.38 | 0.67 | straddles 0; not inside ±3; reaches below −3 | 5.1–5.4 | 36–38% | inconclusive |
| H2 ρ, kept pace with lost wage | −1.1 | [−4.6, 2.3] | [−5.2, 3.0] | 0.59 | 0.70 | straddles 0; not inside ±3; reaches below −3 | 5.9–6.2 | 25–31% | inconclusive |
| H3 long jobless spell | +1.5 | [−2.4, 5.4] | [−3.2, 6.1] | 0.53 | 0.70 | straddles 0; not inside ±3; reaches above +3 | 8.2–8.9 | 17% | inconclusive |

SEs CR3 by lost occupation, intervals with t(G − 1); N 5,902, 4,623 and 2,933 in 340, 318 and 280
clusters. The 95% intervals are stored in `findings.yaml`. MDE and power come from the dry run
(preregistration section 12), never from the estimates; the same section stated in advance that a
true null would be labelled *no change of practical size* in only 6% (H1) and 0% (H2, H3) of
simulated samples, so *inconclusive* was the expected label of a true null.

## 2. Acceleration (A11; secondary family, Benjamini–Hochberg at 10%)

*Note 2026-10-28:* the corrections run stores these κ − λ intervals and q-values with G after
singleton removal (340, 318, 280) instead of 398, 381, 355; they agree to the first decimal
(RESULTS.md). The "no acceleration detected" text was not a preregistered label and is withdrawn.

κ is the change in the exposure gap per post-2022 loss year and λ the same slope within 2015–2019;
the preregistration reads κ as acceleration only relative to λ, and its guard (section 11) says an
insignificant κ is not evidence of no acceleration unless its interval lies inside ±Δ per year.

| Outcome | κ | κ 90% CI | κ 95% CI | κ p | κ − λ | κ − λ 90% CI (computed) | κ − λ 95% CI (computed) | κ − λ p | BH q, κ − λ (computed) | Position, κ − λ 90% CI vs ±3 | Preregistered label (RESULTS.md) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| employed | +0.1 | [−2.8, 3.0] | [−3.4, 3.6] | 0.96 | −0.6 | [−3.8, 2.7] | [−4.5, 3.3] | 0.78 | 0.78 | straddles 0; not inside ±3 | no acceleration detected |
| ρ | +1.8 | [−1.2, 4.8] | [−1.8, 5.4] | 0.33 | +1.4 | [−2.0, 4.8] | [−2.6, 5.4] | 0.49 | 0.73 | straddles 0; not inside ±3 | no acceleration detected |
| long spell | −6.9 | [−15.9, 2.1] | [−17.7, 3.8] | 0.21 | −7.2 | [−16.0, 1.7] | [−17.7, 3.4] | 0.18 | 0.54 | straddles 0; not inside ±3 | no acceleration detected |

- **Computed:** `findings.yaml` stores κ − λ with its SE and p only. Its intervals are κ − λ ± t ×
  SE with t from t(G − 1), and G is the number of lost occupations in the outcome's sample (398,
  381, 355). That is the G the frozen `acceleration()` used for this p-value; the stored p-values
  are reproduced exactly with it. The BH q-values are Benjamini–Hochberg on the three stored
  κ − λ p-values (on κ's own p-values they are 0.96, 0.49, 0.49).
- κ for *employed* has a 90% interval of [−2.83, 3.00] pp, just inside ±3 pp per loss year (upper
  end 2.997). κ − λ, the quantity the preregistration reads, does not lie inside ±3.
- MDE at 80% power (design, one dry-run replication): 5.0 (employed), 6.9 (ρ), 15.6 (long spell;
  two post-2022 cohorts) pp per loss year.

## 3. Pretest-dependent finding (ES rule 3a): the pre-trend gate

**Flag.** "Depends on: joint pre-period test at 5% with the Rambachan–Roth interval at M̄ = 1
(section 9, lines 239–241), outcome: not triggered." The gate decides whether H1–H3 are described as
causal or as descriptive; it does not change the estimator.

| Outcome | Pre-trend F (df) | p | Branch A, headline (gate passed: causal reading) | Branch B (gate triggered: descriptive reading) | Robust companion: Rambachan–Roth, 95%, average of the post-period event-study coefficients | Original 95% CI of that average |
|---|---|---|---|---|---|---|
| employed | 0.28 (4, 397) | 0.89 | β −1.5, 95% CI [−5.0, 1.9] | same numbers, labelled descriptive | M̄ 0.5 [−9.6, 8.4]; **M̄ 1 [−17.2, 16.1]**; M̄ 2 [−33.0, 31.9] | [−4.7, 3.4] |
| ρ | 0.62 (4, 380) | 0.65 | β −1.1, 95% CI [−5.2, 3.0] | same numbers, labelled descriptive | M̄ 0.5 [−15.4, 12.0]; **M̄ 1 [−27.5, 23.8]**; M̄ 2 [−51.7, 48.6] | [−6.3, 3.8] |
| long spell | 0.88 (4, 354) | 0.48 | β +1.5, 95% CI [−3.2, 6.1] | same numbers, labelled descriptive | M̄ 0.5 [−9.4, 18.3]; **M̄ 1 [−18.1, 27.9]**; M̄ 2 [−37.2, 48.1] | [−3.7, 10.8] |

M̄ = 1 is the preregistration's primary value (section 9, line 234); RESULTS.md quoted only
M̄ = 0.5. HonestDiD's default level is 95%; its target is the equal-weight average of the
post-period event-study coefficients (R/p3_reference.R), not β itself.

**Does the pretest matter?** (rule 3a(4), applied after the run with the preregistered Δ = 3 pp;
logged as the review of this flagged finding.)
- *Between the gate's two branches:* the estimates and intervals are identical, and only the
  wording changes. By rule 3a(4) the gate **does not matter for the numbers**.
- *Against the robust companion:* the Rambachan–Roth intervals at M̄ = 1 differ from β's 95%
  interval by 12–22 pp at the endpoints, far more than Δ. So the **causal reading matters**: it rests
  on parallel trends, which the gate tests with low power.
- *Scrutiny the rule requires:*
  - **Power.** The power of the pre-trend test at this sample was not measured in the dry run. Roth
    (2022) shows that such tests have low power, and that conditioning on passing them biases the
    estimates (ES, "Differential pre-trends").
  - **Robust result.** It is the table above.
  - **What hinges on the gate.** Under exact parallel trends, the data are compatible with changes of
    about −5 to +2 (employed), −5 to +3 (ρ) and −3 to +6 pp (long spell). Allowing post-period
    violations up to the largest pre-period one (M̄ = 1), they are compatible with changes of about
    −17 to +16 (employed), −28 to +24 (ρ) and −18 to +28 pp (long spell). No statement relative to ±3 pp survives the second reading.
  - **Labels.** The label is *inconclusive* under either reading, because β's own interval already
    straddles ±3 pp.

No other P3 finding depends on a model-selecting pretest. Short DiD panels are not tested for
unit roots (ES rule 4).

## 4. Interpretation (scaffold; the author writes this section)

Every result above, with its label beside it. The statements are only what each interval says
relative to Δ = 3 pp. They are not readings of the economics.

- **H1 employed (label: *inconclusive*).**
  - The 90% interval [−4.5, 1.4] is compatible with a worsening of up to 4.5 pp per sd and an
    improvement of up to 1.4 pp.
  - A 3 pp worsening is not excluded, and neither is no change.
  - The design could detect only changes of about 5 pp (MDE).
- **H2 ρ (label: *inconclusive*).** The 90% interval is [−4.6, 2.3]. A 3 pp worsening is not
  excluded, and no change is not excluded.
- **H3 long jobless spell (label: *inconclusive*).**
  - The 90% interval [−2.4, 5.4] does not exclude a 3 pp rise in long spells.
  - The MDE is 8–9 pp, so the design could not have detected one of 3 pp reliably (power 17%).
- **Acceleration, κ − λ (label: *no acceleration detected*).** None of the three intervals lies
  inside ±3 pp per loss year. By the preregistration's own guard, they are therefore not evidence of
  no acceleration. The long-spell interval is the widest, at [−16.0, 1.7].
- **Causal reading.** See section 3. It holds only under parallel trends. Under M̄ = 1 the intervals
  are many times Δ.
- **Other results.**
  - These are reported in RESULTS.md and `findings.yaml` with their own estimates, intervals and
    p-values or q-values: the event study, placebos, robustness items 1–11 (deviation 1 for
    item 11), the other exposure measures, balance, heterogeneity, ORIV, bounds, secondary
    outcomes and duration.
  - No secondary result carries a margin beyond the preregistered ones.
  - The two Webb AI measures, whose p-values are below 0.05 unadjusted, are in a family of 10
    measures × 3 outcomes. *Corrected 2026-10-28:* this note first said the preregistration did
    not adjust that family; section 7 makes it a Benjamini–Hochberg family at 10%, and the
    corrections run computes it (q 0.064–0.25 for the Webb rows with p < 0.05; RESULTS.md).
- **Post hoc context (labelled post hoc; not a margin, not a verdict).** The review
  (docs/research_notes/significance_review.md, C7) lists displaced-worker magnitudes:
  - Jacobson–LaLonde–Sullivan (1993): long-term earnings losses of about 25% a year.
  - Davis–von Wachter (2011): 1.4 to 2.8 years of pre-displacement earnings.

  These are in earnings units, not pp of the outcomes above. They may help the author describe
  what size would matter; they do not change Δ.
