# Errata: Paper 3 preregistration (`preregistration/p3_worker_race.md`)

Frozen text: tag `prereg-p3-v1`, commit `f42aef1`, frozen 2026-10-25; sha256 of the file at the tag
`7e566c12232fcf9332b653d6ffd02f40a6434a3dd7484ae312fc7c19c9eeae19`
([docs/decisions.md, "Paper 3 preregistration frozen"](../../docs/decisions.md#2026-10-25-paper-3-preregistration-frozen)).
The frozen file is not edited. The slips below are corrected here and in the decision log. None of
them changes the design or any result.

| # | Recorded | Where | Says | Correct | Record |
|---|---|---|---|---|---|
| E1 | 2026-10-28 | preregistration/p3_worker_race.md, line 3 (status line) | "Status: approved text, not yet frozen." | Frozen on 2026-10-25 under the tag `prereg-p3-v1` (commit f42aef1), and run the same day. | [docs/decisions.md, "Paper 3, post-run corrections to the preregistration", item 7](../../docs/decisions.md#2026-10-28-paper-3-post-run-corrections-to-the-preregistration-author-approved); METHODS.md section 17, item 2 |
| E2 | 2026-10-28 | docs/decisions.md, entry "2026-10-24: Paper 3 pre-registration choices (A1–A10)", item A2 (the record of the preregistration, not the preregistration itself) | Δ = "2 weeks (weeks without work)" for H3 | D3 (2026-10-24, before the freeze) replaced H3 by a long-jobless-spell indicator with Δ = 3 percentage points, as the frozen text (section 2 and appendix, D3) and `config/p3_prereg.yaml` say. | [docs/decisions.md, "Paper 3, post-run corrections to the preregistration", item 7](../../docs/decisions.md#2026-10-28-paper-3-post-run-corrections-to-the-preregistration-author-approved); [D3 entry](../../docs/decisions.md#2026-10-24-paper-3-h3-redefined-d3); METHODS.md section 17, item 17 |

## The 18 post-run corrections are not errata

The frozen run departed from the frozen text in 18 places (code that did not do what the text says,
analyses with no code, and record or wording slips). These were corrected **to the text** on
2026-10-28 (author-approved): the list, the status of each item and what the corrections run
changes are in
[papers/p3_worker_race/analysis/METHODS.md](../../papers/p3_worker_race/analysis/METHODS.md),
sections 17 (where code, text and record disagree) and 18 (post-run corrections), and the decisions
in [docs/decisions.md, "Paper 3, post-run corrections to the preregistration"](../../docs/decisions.md#2026-10-28-paper-3-post-run-corrections-to-the-preregistration-author-approved)
and the entry after it ("author decisions on the corrections run's open questions (Q1–Q9)"). Only
items 2 and 17 of that list are slips of text and appear above as E1 and E2. The earlier
deviation 1 (robustness item 11, 2026-10-25) is logged in docs/decisions.md.
