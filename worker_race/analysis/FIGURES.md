# Paper 3: figures

Presentation only: drawn from the corrections run (`findings_corrected.yaml`; post-run corrections
to the preregistration, 2026-10-28, author-approved; docs/decisions.md), in the house style
(docs/figure_style.md). Nothing is estimated. The frozen run (`findings.yaml`, tag
`prereg-p3-v1`) is reported beside it in RESULTS.md; the figures from the frozen record are in git
history at the tag.
`make figures-p3` runs `analysis/figures/make_inputs.py` (stored values to tidy CSVs in
`figures/data/`) and `analysis/figures/make_figures.R` (PDF, light and dark PNG, JSON sidecar in
`figures/`).

Common to all: units are pp per standard deviation of exposure (Eloundou human β unless stated).
Sample: 5,961 displaced workers in the CPS Displaced Worker Supplement, losses in 2015–2019
(3,962) vs 2023–2025 (1,999), 398 lost occupations; N per outcome 5,902 (employed), 4,623 (ρ),
2,933 (long spell). Intervals are 50%, 90% and 95% (thick to thin), CR3 SEs clustered by lost
occupation, t(G − 1) with G after singleton removal (340, 318, 280). The 90% and 95% endpoints are
stored. The 50% endpoints are computed from the
stored β and SE by the same method, and the script checks that this method reproduces every stored
90% and 95% endpoint and p-value. Grey band: ±Δ = 3 pp (preregistration section 2, decision A2,
kept by D1; for κ, ±3 pp per loss year, section 11). The preregistration gives no external source
for 3 pp. Labels appear only beside the numbers, never as the headline.

1. **`p3_headline_margin`**: H1–H3 β (Romano–Wolf family) and acceleration κ − λ (secondary,
   Benjamini–Hochberg family over the three outcomes) against ±Δ, each with its 90% interval, raw
   p, the Romano–Wolf p and preregistered label for H1–H3, and the BH q for κ − λ (no label: the
   preregistration has none for κ − λ). The κ − λ intervals are stored by the corrections run
   (G after singleton removal: 340, 318, 280).

   <picture>
     <source media="(prefers-color-scheme: dark)" srcset="../figures/p3_headline_margin-dark.png">
     <img alt="H1-H3 and acceleration estimates with 50/90/95% intervals against ±3 pp" src="../figures/p3_headline_margin-light.png" width="800">
   </picture>

2. **`p3_event_study`**: event-study coefficients by loss year, with 2019 as the reference and
   2020–22 not in the sample (preregistration section 9). ±Δ is shown for scale. The strip gives
   the stored joint pre-trend F test of the 2015–18 terms (df 4 and 339, 317, 279: G after
   singleton removal, corrections run; the frozen run used 397, 380, 354). There is no
   2025 term for the long-spell outcome.

   <picture>
     <source media="(prefers-color-scheme: dark)" srcset="../figures/p3_event_study-dark.png">
     <img alt="Event-study coefficients by loss year for the three outcomes" src="../figures/p3_event_study-light.png" width="800">
   </picture>

3. **`p3_honestdid`**: Rambachan–Roth relative-magnitude sensitivity (HonestDiD, C-LF, ΔRM).
   **95% intervals only**, the level HonestDiD stores; 50% and 90% would need a re-run, so they
   are not drawn. Shown: the original interval and M̄ = 0.5, 1 (preregistered primary, drawn
   thicker) and 2. The target is the equal-weight average of the 2023–25 event-study coefficients,
   not β.

   <picture>
     <source media="(prefers-color-scheme: dark)" srcset="../figures/p3_honestdid-dark.png">
     <img alt="Rambachan-Roth 95% intervals by M-bar against ±3 pp" src="../figures/p3_honestdid-light.png" width="800">
   </picture>

4. **`p3_exposure_measures`**: the one figure for all exposure measures that preregistration
   section 8 requires. It shows the primary measure (vermillion), the other Eloundou variants, the
   pre-2022 task rating, AIOE, SML and Webb AI (v0.2 and v0.1), and the placebo treatments of
   section 9 (Webb robots, Autor–Dorn RTI; AIOE is both a measure and a placebo). The secondary
   measures form one Benjamini–Hochberg family of 10 measures × 3 outcomes (preregistration
   section 7; q-values in RESULTS.md; the earlier "not adjusted" was wrong). N 5,843–5,902 / 4,570–4,623 /
   2,902–2,933.

   <picture>
     <source media="(prefers-color-scheme: dark)" srcset="../figures/p3_exposure_measures-dark.png">
     <img alt="Post-2022 change by exposure measure and placebo treatment" src="../figures/p3_exposure_measures-light.png" width="800">
   </picture>

5. **`p3_robustness`**: robustness items 1–11 (preregistration section 10) and the placebo date (a
   fake break at 2018 within 2015–19, section 9), beside the main estimate (vermillion). Item 7 is
   for ρ only. Item 11 (ρ) fills the missing ρ on the whole sample, as deviation 1 does; item 1 has
   one E × year term per COVID year (corrections run). Item 9 is a top-vs-bottom tercile contrast,
   not a per-sd slope. N 1,320–7,654, by item.

   <picture>
     <source media="(prefers-color-scheme: dark)" srcset="../figures/p3_robustness-dark.png">
     <img alt="Robustness items and placebo date against ±3 pp" src="../figures/p3_robustness-light.png" width="800">
   </picture>

6. **`p3_power`** (added 2026-10-31, after the freeze; supplementary; docs/decisions.md, "Paper 3
   power discussion"): the probability that the confirmatory test flags a true post-2022 change of
   a given size, from each estimate's real CR3 standard error and t(G − 1) alone, never from the
   estimate (rule 10.2): strong line at 5% per test, faint line at 5%/3 (the strictest Romano–Wolf
   step), MDE at 80% marked. Circles: detection rates (raw p < 0.05) of the stored dry-run
   replications at 0, ±Δ (pooled) and ±2Δ (pooled), with 95% Monte Carlo intervals (rule 9).
   Diamonds (shifted right): detection rates when changes of 0, ½Δ, Δ, 1½Δ and 2Δ are planted in
   the real outcomes with exposure permuted, 500 draws (rule 10.1; `figures/data/power_planted.csv`
   from `python -m ailabor.analysis.p3_planted summarize`; METHODS.md section 21).
   Drawn by `make_power_figure.R` from `figures/data/power_*.csv`, which
   `python -m ailabor.analysis.p3_power` writes (METHODS.md section 20).

   <picture>
     <source media="(prefers-color-scheme: dark)" srcset="../figures/p3_power-dark.png">
     <img alt="Probability of detecting a true post-2022 change, by size, from the real standard errors" src="../figures/p3_power-light.png" width="800">
   </picture>

Not drawn, because the numbers are not stored: 50% and 90% Rambachan–Roth intervals (HonestDiD
stored 95% only).

## Manuscript v2 changes (2026-11-16)

- `p3_headline_margin`: the labels give 95% intervals (the bands stay nested 50/90/95%), and internal rule
  references are moved out of the artwork.
- `p3_robustness`: item 9 (top vs bottom tercile, pp) is drawn in its own panel without the per-sd margin.
  Item 11's rows are labeled as all-low and all-high imputation scenarios, not bounds.
- `p3_popsci_headline`, `p3_popsci_power` (`make_popsci_figures.R`): plain-language figures with 95% ranges
  only. H3 is shown as "back at work within six months" (1 − long spell) so that left means worse recovery
  in every row. The power figure is three rows of detection chances at 3 and 6 per 100, from
  `power/rule10_achieved_power.yaml`.
