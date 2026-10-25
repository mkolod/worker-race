# Blinded validation subsample of exposure (Paper 3)

Pre-specified in preregistration/p3_worker_race.md, section 8, before any rating. The author rated
150 O*NET tasks (75 occupations, 25 per exposure tercile, 2 Core tasks each, seed 20261024) on a page
showing only the occupation title and task text with the rubric of arXiv 2303.10130 v5 (A.1); rated
2026-10-24/25. `items.json` is what the page showed; `ratings_author.json` the ratings;
`agreement.json` the pre-specified statistics (`python -m ailabor.analysis.p3_validation agreement`).
E3 is folded into E2, as in the paper.

| Statistic | vs GPT-4 labels | vs human labels |
|---|---|---|
| Raw agreement (E0/E1/E2) | 56.7% | 60.7% |
| Cohen's κ (E0/E1/E2) | 0.27 | 0.36 |
| Cohen's κ (E1 vs not) | 0.01 | 0.16 |

For reference, Eloundou's own GPT-4 and human labels agree 64% on these 150 items (κ 0.41).
Across the 75 occupations, the author's beta-equivalent (E1 + ½ E2 over two tasks) has Spearman
0.56 with `eloundou_human_beta`. One item was flagged unsure; without it κ is 0.26 (GPT-4) and 0.35
(human).

The author used E1 rarely (6 of 150, against 23 GPT-4 and 22 human E1 labels) and E2 often (87,
including 40 E3): most disagreement is between "the chatbot alone halves the time" and "software
built on it would". The E0 boundary agrees closely with the human labels (51 of the author's 57
E0 are human E0). Two notes on the page: its summary said to use E3 rarely, which the rubric does
not say (E3 is merged into E2, so it does not affect these statistics); and it asked about
"ChatGPT as it was in 2023", matching the rubric's model description.
