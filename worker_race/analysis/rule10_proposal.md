# Paper 3: proposal for the rule 10 items that need the author's decisions

**Status: proposal only, nothing here has been run.** Written 2026-10-31 with the post-freeze power
report (docs/decisions.md, "Paper 3 power discussion"). Paper 3 was frozen (tag `prereg-p3-v1`,
2026-10-25) before rule 10 of docs/econometrics_standards.md existed (2026-10-29). Rule 10 says its
items are "preregistered before the freeze and run as part of the frozen run". For Paper 3 that is
no longer possible: every item below would be designed after the real results were seen. So each
one, if run, is **post-freeze and supplementary**. It cannot change a frozen estimate, interval or
label (rule 8.6), it is logged in docs/decisions.md before it is run, and all of its results are
reported, whatever they show.

Already done without new design choices (paper section 9, last part; Appendix M.10; METHODS.md
section 20): rule 9 from the stored dry-run replications, and rule 10.2 (achieved-precision power
and MDE from the real SEs). Already in the frozen design: the placebo date (break at 2018), three
placebo exposures (Webb robots, RTI, AIOE), the Rambachan–Roth intervals at M̄ = 0.5, 1, 2
(rule 10.4 in part), and the revisit looks at the 2028 and 2030 DWS waves (rule 10.5;
docs/revisit_policy.md).

Each decision is self-contained, so the items can be put to the author one at a time. Compute
estimates use the dry run's measured cost: about 40 s per replication for the three confirmatory
outcomes with CR3 (leave-one-cluster-out refits), on cores 0, 1, 5–9 and 15–19 (at most 12 jobs).

## D1. Planted effects in the real data (rule 10.1): run them, and how?

What it would add: the power of the frozen method with the real outcomes' noise, dependence and
missingness, rather than the dry run's simulated noise or the normal approximation of rule 10.2.
Rule 10.2 already gives MDEs of 5.0, 5.9 and 6.6 pp from the real SEs. In the dry run the two
agreed closely (Figure 6), so the expected gain is a check on that agreement in the real data.

**D1a. Whether to run it.**
- (a) Run it as below, post-freeze and supplementary.
- (b) Do not run it; rely on rule 10.2 and the dry run, and say so in the paper.

**D1b. How to remove the real signal before planting.** The rule plants into "randomly chosen
pseudo-treated units".
- (a) Permute exposure across lost occupations in each draw (the dry run's `perm` scenario, with
  real outcomes). This keeps the exposure distribution and the occupation clusters, and makes the
  true gradient change zero by construction.
- (b) Keep the real exposure and subtract the real β̂ × E × Post before planting. This uses the
  point estimate, which comes close to the banned observed power, and it carries the estimate's
  error into every draw.
- (c) Draw a random set of "treated" occupations and plant a binary contrast. This does not match
  the continuous estimand.

**D1c. How to plant into a binary outcome.**
- (a) Bernoulli flips. For a worker with permuted exposure E and Post = 1, with planted change
  θ·E > 0, a 0 becomes 1 with probability θ·E / (1 − Ȳ). For θ·E < 0, a 1 becomes 0 with
  probability |θ·E| / Ȳ. Ȳ is the outcome's weighted post-period mean, and probabilities are
  clipped to [0, 1]. The expected shift is θ·E·Post, and the outcome stays binary.
- (b) Add θ·E·Post to Y on the linear-probability scale. The shift is exact and the SE does not
  change, so recovery is just the permuted null distribution moved by θ. It is cheap (one set of
  null fits), but it says nothing about how binary noise changes with θ.
- (c) Both: (b) as the cheap check, and (a) as the record.

**D1d. Grid, draws, multiplicity and seed.**
- (a) θ = 0, ½Δ, Δ, 1½Δ, 2Δ, with the sign drawn at random in each draw (the test is two-sided).
  500 draws per point, raw p < 0.05 and the frozen labels in each draw (as in the dry run), no
  Romano–Wolf. Cost about 5 × 500 × 40 s ≈ 28 core-hours, about 2.5–4 hours on 7–12 cores.
  Monte Carlo SE at most 2.2 pp.
- (b) As (a) with 200 draws: about 11 core-hours, Monte Carlo SE at most 3.5 pp.
- (c) As (a) plus Romano–Wolf (999 wild-bootstrap draws) in each draw, which gives the label
  probabilities of the test of record and family power when all three outcomes are planted
  together. This costs several times more (not timed); a probe of 2 draws would set the estimate
  before any decision.
- The seed is fixed in the design note before the run, for example `default_rng([20261031, 101])`.

**Recommendation:** D1a (a), D1b (a), D1c (a), D1d (a). Permuted exposure is the only option that
sets the truth to zero without touching the estimate. Bernoulli flips keep the outcome binary, as
the estimand's noise is. 500 draws matches the dry run, and one design note committed before the
run fixes the seed, grid and draws. If compute is tight, D1d (b).

## D2. Placebo false-alarm rates in the real data (rule 10.3)

The frozen placebos are single draws (one fake date, three placebo exposures). They report
estimates, not a false-alarm rate.

- (a) Use D1's θ = 0 point. Permuted exposure on the real outcomes is randomization inference, so
  its rejection share is the false-alarm rate in the data's own noise and dependence. No extra
  cost if D1 runs.
- (b) Add fake break years within 2015–2019 (2016, 2017 and 2018). That is only three draws, too
  few for a rate, and the years overlap.
- (c) Add pre-determined covariates as outcomes in equation (1) (age, sex, college, tenure, lost
  wage missing). These are single draws, close to the balance checks already reported (age shows
  −2.1 years, top vs bottom tercile, p 0.036).
- (d) Nothing new. The frozen single placebos stand, and the paper says that no rate is available.

**Recommendation:** (a) if D1 runs, otherwise (d). Options (b) and (c) add few or near-duplicate
draws and more forking paths.

## D3. Sensitivity bounds (rule 10.4)

The frozen run already has the Rambachan–Roth relative-magnitudes intervals at M̄ = 0.5, 1 and 2
for the average post-period event-study coefficient (section 4.1, Figure 3). The rule asks how
large a violation would overturn the finding. All three confirmatory results are *inconclusive*,
so no finding exists to overturn.

- (a) No new computation. Say in the paper that, for inconclusive results, the frozen M̄ grid is
  the sensitivity analysis. The "breakdown" for any statement relative to ±Δ is already M̄ = 0,
  because the target's original 95% interval ([−4.7, 3.4], [−6.3, 3.8], [−3.7, 10.8]) crosses −Δ
  or +Δ before any violation is allowed.
- (b) Compute and report the breakdown M̄ for each outcome mechanically (the smallest M̄ at which
  the robust interval contains 0, or ±Δ). By the arithmetic in (a), it is 0 for every statement
  the paper makes, so this adds a table of zeros.
- (c) Smoothness-restriction bounds (ΔSD) with M chosen now. That is a new sensitivity parameter
  chosen after the results.
- (d) Oster-type bounds on omitted variables. These need R²<sub>max</sub> and δ chosen now,
  and the design is DiD, so Rambachan–Roth is the analogue that fits.

**Recommendation:** (a). It is mechanical, adds no forking path and states the point plainly.

## D4. Family power (rule 9.6), which the stored dry run cannot give

Long spells were simulated in separate replications from employment and ρ, and Romano–Wolf was
not run in each replication, so family power under the test of record cannot be read from the
stored outputs (Appendix M.10).

- (a) Do not compute it. Report why, and give the per-test power (40%, 30%, 25% at Δ; 24%, 17%,
  13% at the strictest step). The probability that all three tests detect a planted Δ is at most
  the smallest of these.
- (b) Rerun the dry run's +Δ scenario with all three outcomes in each replication and Romano–Wolf
  in each one (simulated outcomes only; about 501 × 40 s ≈ 5.6 core-hours before Romano–Wolf, and
  the bootstrap multiplies that, not timed). This is a new simulation after the freeze.
- (c) Get it from D1 (c) on the real data, if that option is chosen.

**Recommendation:** (a). The bound already shows that family power at Δ is low, and a new
simulation would refine a number that cannot change any reading.

## D5. Where the results go and how they are labelled

- (a) Appendix M.10 and the last part of section 9, labelled "added after the freeze;
  supplementary", beside the rule 10.2 numbers.
- (b) Section 6 (exploratory).

**Recommendation:** (a). These are power and false-alarm checks, not new findings about the
estimand. The label makes their timing plain, and section 6 is kept for analyses that estimate
something new.
