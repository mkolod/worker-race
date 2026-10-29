# Paper 3 dry run: the −2Δ scenario, run late (design note)

Written and committed 2026-10-29 **before the run**. Author decision on PR #84 (docs/decisions.md,
2026-10-29).

**Why.** Section 13 of the frozen preregistration (tag `prereg-p3-v1`) lists the scenarios β = 0,
±Δ and ±2Δ. Before the freeze only +2Δ was run (`mc_summary.csv`). This note runs −2Δ now. It is run
**after the real data were seen** (frozen run 2026-10-25), on simulated outcomes only, and changes
no estimate, label, design or code of the analysis. It is reported beside +2Δ in the draft's
Appendix M and section 7, and in the errata.

**What is run.** `ailabor.analysis.p3_dryrun` unchanged: `simulate` and `mc` with the settings of
the `plus2` scenario and only the multiplier's sign changed (m = −2, so true β = −0.06 for each of
employed, ρ and long spell). Real sample, covariates, exposure, weights, clusters and missingness;
base rates 0.65, 0.35, 0.30; occupation effects N(0, 0.05²), sector × loss-year effects
N(0, 0.03²); CR3 by lost occupation, t(G − 1); the three outcomes fitted together in each
replication. Driver: `run_minus2_late.py` (this directory).

**Replications and seeds.** 501 replications in five chunks: seeds 41 (101 replications), 42, 43,
44 and 45 (100 each). These seeds were not used before (earlier: 1, 11–13, 21–23, 31–36). A timing
probe of 2 replications uses seed 40 and is discarded.

**Criteria (the preregistered ones, section 13, commit 721e11a).** Estimates recover the known β
within simulation error; 95% intervals cover within 93–97% over at least 500 replications. (The
permutation criterion does not apply to this scenario.) Reported as numbers beside +2Δ; no verdict
beyond reading them against these criteria.

**Stored.** Per outcome: mean β̂ and its Monte Carlo SE, bias / MCSE, sd of β̂, mean SE, coverage,
rejection rate (raw p < 0.05) and share labelled "no change of practical size", each rate with its
Monte Carlo SE √(p(1 − p)/n); run time per chunk and wall time. Outputs:
`data/interim/p3/dryrun_late/mc_minus2_<seed>.parquet` (main checkout, not committed),
`minus2_late_summary.csv`, `minus2_late_probe.json`, `minus2_late_run.json`.

**Compute.** Cores 2, 3, 4, 10, 11, 12 only, one worker per core (`taskset`); before taking each
core the driver checks that at least 3 cores are idle machine-wide; it stops if MemAvailable falls
below 40 GB; single-threaded BLAS and numba; in tmux; logs in `~/ai-labor-program/logs/`. Runtime is
estimated first from the 2-replication probe; if the projection exceeds 2 hours, the run is not
started.
