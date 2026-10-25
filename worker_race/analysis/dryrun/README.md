# Paper 3 dry run on simulated outcomes

Section 13 of preregistration/p3_worker_race.md. Every pre-specified estimate in this PR was run on
outcomes **simulated** on the real sample's covariates and exposure; no real outcome was read
(`ailabor.analysis.p3_dws.load` refuses outcome columns until the `prereg-p3-v1` tag exists).

- `report_simulated.json`: one full pass (β = 0): H1–H3 with Romano–Wolf, event study and pretest,
  placebo date and treatments, every exposure measure, the acceleration test (A11), the ten
  robustness checks. Numbers in it are simulation noise, not findings.
- `mc_summary.csv`: 501 replications for each of five scenarios (true β = 0, +Δ, −Δ, +2Δ, and
  exposure permuted across occupations). `bias_over_mcse` is bias divided by its Monte Carlo SE.
- `mde.csv`: minimum detectable effects at the simulated and at the worst-case outcome sd.

Commands: `python -m ailabor.analysis.p3_dryrun report | mc --scenario S --seed K --reps N | summarize`.
The simulation's base rates (employed 0.65, ρ 0.35, weeks 20 ± 15) are assumptions that only set the
noise scale.

## Pass criteria (section 13) and results

| Criterion | Result |
|---|---|
| Estimates recover the known β | Mean β̂ within 0.001 (binary) and 0.01 weeks of the truth in all scenarios. ρ shows a bias of about −0.001 (1.1–2.0 Monte Carlo SEs), 4% of Δ; it comes from clipping simulated probabilities to [0.01, 0.99]. |
| 95% coverage within 93–97% | 95.4–96.6% in all 15 scenario × outcome cells (CR3 is slightly conservative). |
| Permuted exposure rejects at about the nominal rate | 4.2–4.6%. |
| β = 0 rejects at about 5% | 3.4–4.6%. |

Runtime: about 40 s per replication under full load (CR3 refits leave-one-cluster-out), 1 h 25 min on
15 processes. Later Monte Carlos will demean once and use a closed-form CR3.
