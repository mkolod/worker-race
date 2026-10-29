# Errata: Paper 3 preregistration (`preregistration/p3_worker_race.md`)

Frozen text: tag `prereg-p3-v1`, commit `f42aef1`, frozen 2026-10-25; sha256 of the file at the tag
`7e566c12232fcf9332b653d6ffd02f40a6434a3dd7484ae312fc7c19c9eeae19`
([docs/decisions.md, "Paper 3 preregistration frozen"](../../docs/decisions.md#2026-10-25-paper-3-preregistration-frozen)).
The frozen file is not edited. The slips below are corrected here and in the decision log. None of
them changes the design or any result. Dry-run shortfalls and late checks found after the freeze
are listed separately, in the section of that name below.

| # | Recorded | Where | Says | Correct | Record |
|---|---|---|---|---|---|
| E1 | 2026-10-28 | preregistration/p3_worker_race.md, line 3 (status line) | "Status: approved text, not yet frozen." | Frozen on 2026-10-25 under the tag `prereg-p3-v1` (commit f42aef1), and run the same day. | [docs/decisions.md, "Paper 3, post-run corrections to the preregistration", item 7](../../docs/decisions.md#2026-10-28-paper-3-post-run-corrections-to-the-preregistration-author-approved); METHODS.md section 17, item 2 |
| E2 | 2026-10-28 | docs/decisions.md, entry "2026-10-24: Paper 3 pre-registration choices (A1–A10)", item A2 (the record of the preregistration, not the preregistration itself) | Δ = "2 weeks (weeks without work)" for H3 | D3 (2026-10-24, before the freeze) replaced H3 by a long-jobless-spell indicator with Δ = 3 percentage points, as the frozen text (section 2 and appendix, D3) and `config/p3_prereg.yaml` say. | [docs/decisions.md, "Paper 3, post-run corrections to the preregistration", item 7](../../docs/decisions.md#2026-10-28-paper-3-post-run-corrections-to-the-preregistration-author-approved); [D3 entry](../../docs/decisions.md#2026-10-24-paper-3-h3-redefined-d3); METHODS.md section 17, item 17 |

## Dry-run shortfalls and late checks found after the freeze

Not errata: these record gaps between the freeze record and what the dry run actually did (L1–L3),
and one note on an exploratory check (L4). They may report simulated-data results (L2), never a
real-data outcome. Added 2026-10-29 by author decision on PR #84 (first logged as E3–E6, renumbered
the same day when this section was created).

| # | Recorded | Where | Says | Correct | Record |
|---|---|---|---|---|---|
| L1 | 2026-10-29 | papers/p3_worker_race/analysis/dryrun/README.md, "Pass criteria (section 13) and results", coverage row (the record of the dry run, not the preregistration) | "95% coverage within 93–97%: 95.0–97.4% in all 15 standard scenario × outcome cells; 95.2–97.6% under the stress scenarios", listed under the criterion without comment | Coverage lies above the preregistered 93–97% band in 3 of 21 cells: 0.9741 (null × long spell), 0.9702 (stress × ρ) and 0.9762 (stress_plus × ρ) (`dryrun/mc_summary.csv`). All three are on the conservative side (intervals too wide). No estimate or label changes. | [docs/decisions.md, 2026-10-29 Paper 3 entries](../../docs/decisions.md); draft Appendix M.2 and section 7 |
| L2 | 2026-10-29 | preregistration/p3_worker_race.md, section 13 (scenarios "0, ±Δ, ±2Δ"); dry-run record | The dry run before the freeze is described as covering the section 13 scenarios | Only +2Δ was run before the freeze; −2Δ was not. It was run late, on simulated outcomes only, on 2026-10-29, after the real data were seen (design note `papers/p3_worker_race/analysis/dryrun/minus2_late.md`, commit 225e7a4; seeds 41–45; 501 replications). Result (`dryrun/minus2_late_summary.csv`, Monte Carlo SEs in brackets): mean β̂ −0.0603 (0.0007), −0.0596 (0.0009), −0.0609 (0.0012) for employed, ρ, long spell against a truth of −0.06; coverage 0.9601 (0.0087), 0.9641 (0.0083), 0.9581 (0.0090), inside 93–97%; rejection 0.9202 (0.0121), 0.8044 (0.0177), 0.5649 (0.0221), beside +2Δ's 0.9281, 0.8124, 0.5589. It changes no estimate, label or design. | [docs/decisions.md, 2026-10-29 Paper 3 entries](../../docs/decisions.md); `dryrun/minus2_late_summary.csv`; draft Appendix M.2 and section 7 |
| L3 | 2026-10-29 | preregistration/p3_worker_race.md, section 0, step 2 ("Analysis code for every pre-specified estimate is written and run end to end on simulated outcomes … before step 4") | Implied by the freeze record: every pre-specified analysis was coded and run on simulated outcomes before the freeze | Five pre-specified analyses had no code at the freeze and were coded only in the corrections run of 2026-10-28, after the real data were seen: Fine–Gray competing risks, the upper-end censoring sensitivity, the Anderson–Rubin sets for ORIV, the Manski bounds for log replacement, and the A9 automation split (exploratory). Their simulated-data tests were written then (`tests/estimators/test_p3_corrections.py`, `test_p3_corrections_r.py`). Their text was fixed before the freeze; they are already listed among the 18 post-run corrections (items 9, 12, 13). | [docs/decisions.md, "Paper 3, post-run corrections to the preregistration", item 2](../../docs/decisions.md#2026-10-28-paper-3-post-run-corrections-to-the-preregistration-author-approved); METHODS.md sections 17–18; draft Appendix M.6 |
| L4 | 2026-10-29 | papers/p3_worker_race/paper/draft.md section 6.2 and METHODS.md section 19.1 (exploratory DRDID diagnostic; not preregistered) | "Fixed and tested on simulated data before the real run" | The diagnostic's outcome-regression coefficients by cell and the profile of dropped rows were added (commit 774b3e8) after an earlier real-data run of the diagnostic at 3b6a0e0, which was discarded uncommitted; the quantities common to both runs were identical. The diagnostic is exploratory and changes no preregistered result. | [docs/decisions.md, "Paper 3, exploratory DRDID weights diagnostic run"](../../docs/decisions.md#2026-10-28-paper-3-exploratory-drdid-weights-diagnostic-run); METHODS.md section 19.1; draft Appendix M.8 |

## The 18 post-run corrections are not errata

The frozen run departed from the frozen text in 18 places (code that did not do what the text says,
analyses with no code, and record or wording slips). These were corrected **to the text** on
2026-10-28 (author-approved): the list, the status of each item and what the corrections run
changes are in
[papers/p3_worker_race/analysis/METHODS.md](../../papers/p3_worker_race/analysis/METHODS.md),
sections 17 (where code, text and record disagree) and 18 (post-run corrections), and the decisions
in [docs/decisions.md, "Paper 3, post-run corrections to the preregistration"](../../docs/decisions.md#2026-10-28-paper-3-post-run-corrections-to-the-preregistration-author-approved)
and the entry after it ("author decisions on the corrections run's open questions (Q1–Q9)"). Only
items 2 and 17 of that list are slips of text and appear above as E1 and E2; L3 notes that
items 9, 12 and 13 (analyses with no code at the freeze) were coded only after the real data were
seen. The earlier
deviation 1 (robustness item 11, 2026-10-25) is logged in docs/decisions.md.
