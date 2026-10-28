# Paper 3: estimators added by the post-run corrections to the preregistration (2026-10-28,
# author-approved; docs/decisions.md). Sourced by R/p3_reference.R; also a small command-line entry
# for the simulated-data tests in tests/estimators/test_p3_corrections_r.py:
#   Rscript R/p3_corrections.R finegray <competing.parquet> <out.json>
#   Rscript R/p3_corrections.R clusterse <psi.parquet> <out.json>
# - fine_gray(): Fine-Gray subdistribution hazard (survival::finegray + coxph, Efron ties, case
#   weights, SEs clustered by lost occupation) of one cause of re-employment; the other causes
#   compete (section 11: "competing risks re-employed in same vs different occupation").
# - cluster_se(): SE clustered by lost occupation (section 6) from an influence function on DRDID's
#   scale (se = sqrt(sum psi^2) / n): sqrt(G / (G - 1) * sum_g (sum_{i in g} psi_i)^2) / n.
# - t_ci(): interval with t(G - 1), as the Python side (p3_dws.tidy).
suppressPackageStartupMessages({ library(survival) })

t_ci <- function(b, se, G, level) b + c(-1, 1) * qt(1 - (1 - level) / 2, G - 1) * se

cluster_se <- function(psi, g) {
  G <- length(unique(g))
  list(se = sqrt(G / (G - 1) * sum(tapply(psi, g, sum)^2)) / length(psi), clusters = G)
}

# cr: one row per person with time (> 0), status (0 censored, 1 same occupation, 2 different,
# 3 occupation not recorded), DWSUPPWT, lost_occ2010 and the covariates in `rhs`.
fine_gray <- function(cr, cause, rhs = "EP + E + sector + factor(loss_year) + factor(years_since)") {
  cr$status <- factor(cr$status, levels = 0:3, labels = c("censor", "same", "different", "unknown"))
  cr$w <- cr$DWSUPPWT / mean(cr$DWSUPPWT)
  fg <- finegray(Surv(time, status) ~ ., data = cr, etype = cause, weights = w)
  m <- coxph(as.formula(paste("Surv(fgstart, fgstop, fgstatus) ~", rhs)), data = fg,
             weights = fgwt, cluster = lost_occ2010, ties = "efron")
  b <- unname(coef(m)["EP"]); se <- unname(sqrt(diag(vcov(m)))[names(coef(m)) == "EP"])
  G <- length(unique(cr$lost_occ2010))
  list(coef_EP = b, se = se, shr = exp(b), ci90 = t_ci(b, se, G, 0.90),
       ci95 = t_ci(b, se, G, 0.95), p = 2 * pt(-abs(b / se), G - 1), clusters = G,
       people = nrow(cr), events = sum(cr$status == cause))
}

if (sys.nframe() == 0L) {
  suppressPackageStartupMessages({ library(arrow); library(jsonlite) })
  a <- commandArgs(trailingOnly = TRUE)
  d <- as.data.frame(read_parquet(a[2]))
  out <- switch(a[1],
    finegray = list(same = fine_gray(d, "same", "EP"), different = fine_gray(d, "different", "EP")),
    clusterse = list(cluster = cluster_se(d$psi, d$g), iid = sqrt(sum(d$psi^2)) / nrow(d)))
  write_json(out, a[3], auto_unbox = TRUE, digits = NA, pretty = TRUE)
}
