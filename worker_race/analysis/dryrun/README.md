# Paper 3 dry run on simulated outcomes

Section 13 of preregistration/p3_worker_race.md. Every pre-specified estimate in this PR was run on
outcomes **simulated** on the real sample's covariates and exposure; no real outcome was read
(`ailabor.analysis.p3_dws.load` refuses outcome columns until the `prereg-p3-v1` tag exists).

- `report_simulated.json`: one full pass (β = 0): H1–H3 with Romano–Wolf, event study and pretest,
  placebo date and treatments, every exposure measure, the acceleration test (A11), the ten
  robustness checks. Numbers in it are simulation noise, not findings.
- `mc_summary.csv`: 501 replications for each of five scenarios (true β = 0, +Δ, −Δ, +2Δ, and
  exposure permuted across occupations), and 504 for two stress scenarios (β = 0 and +Δ) that add
  occupation × post (sd 0.05) and occupation × loss-year (sd 0.03) shocks the fixed effects do not
  absorb. `bias_over_mcse` is bias divided by its Monte Carlo SE. H3 is the long-jobless-spell
  indicator (D3); its replications were re-run after the redefinition.
- `mde.csv`: minimum detectable effects at the simulated and at the worst-case outcome sd.

Commands: `python -m ailabor.analysis.p3_dryrun report | mc --scenario S --seed K --reps N | summarize`.
**Assumed distribution.** Sample, exposure, weights, clusters and missingness are real. Each binary
outcome is Bernoulli with probability base + β·E·Post + occupation effect (N(0, 0.05²)) +
sector × loss-year effect (N(0, 0.03²)), clipped to [0.01, 0.99]; base rates employed 0.65, ρ 0.35,
long spell 0.30 are assumptions that only set the noise scale (MDEs are also given at the
worst-case sd 0.5). The normal effects are absorbed by the fixed effects; the stress scenarios add
dependence that is not.

## Pass criteria (section 13) and results

| Criterion | Result |
|---|---|
| Estimates recover the known β | Mean β̂ within 0.0015 of the truth in all 21 scenario × outcome cells; absolute bias ≤ 2.0 Monte Carlo SEs. The largest (ρ, about −0.001, 4% of Δ) comes from clipping simulated probabilities to [0.01, 0.99]. |
| 95% coverage within 93–97% | 95.0–97.4% in all 15 standard scenario × outcome cells; 95.2–97.6% under the stress scenarios (CR3 is slightly conservative). |
| Permuted exposure rejects at about the nominal rate | 4.4–5.0%. |
| β = 0 rejects at about 5% | 2.6–4.6% (standard), 3.0–4.8% (stress). |
| Every pre-specified estimate runs end to end | `p3_dws.run_all`, the same function `p3_run` applies to the real outcomes after the freeze, for all three confirmatory outcomes: H1–H3 with CR3 and CR1 and Romano–Wolf, event studies and pretests, acceleration, placebo date and treatments, every exposure measure, robustness 1–11, balance, tercile level effects, heterogeneity (BH), ORIV, Manski, misclassification bounds, duration (cloglog; R frailty agrees), RIF quantiles, secondary outcomes, Lee-type bounds (log replacement and weeks among the re-employed), HonestDiD, DRDID, fixest cross-check (β equal to 6 decimals). About 13 minutes per pass. |

Runtime: about 40 s per replication under full load (CR3 refits leave-one-cluster-out), 1 h 25 min on
15 processes for the first run. A closed-form CR3 with the fixed effects partialled out once was
tried and rejected: its SEs were 12–17% below pyfixest's CR3, which re-absorbs the other fixed
effects in each leave-one-out fit. Later runs re-ran only what changed (H3: 20 min; stress: 33 min).
