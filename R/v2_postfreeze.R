# Paper 3, POST-FREEZE analyses for manuscript v2 (author approval 2026-11-16; docs/decisions.md):
#   C8: Fine-Gray (same / different occupation; R/p3_corrections.R fine_gray(), full right-hand
#       side as run in R/p3_reference.R) on the whole sample (reproduction check against the stored
#       corrections run) and on the one-job-since-the-loss subsample.
#   C9: DRDID effective sample sizes by group x period and DRDID re-run without the top 1%, 2.5%
#       and 5% of control weights (relative to the cell mean), each with an SE clustered by lost
#       occupation from its influence function (cluster_se). Diagnostics: trimming changes the
#       represented population.
# Usage: Rscript R/p3_v2_postfreeze.R <competing_all.parquet> <competing_onejob.parquet>
#                                      <drdid sample.parquet> <out.json>
suppressPackageStartupMessages({ library(arrow); library(jsonlite); library(DRDID) })
source("R/p3_drdid_diagnostic.R")  # contrast_data, run_drdid, prep, imp_parts, cell_index, kish
                                     # (sources R/p3_corrections.R: fine_gray, cluster_se, t_ci)

fg_both <- function(f) {
  cr <- as.data.frame(read_parquet(f))
  list(same = fine_gray(cr, "same"), different = fine_gray(cr, "different"))
}

drdid_trim <- function(s, y) {
  r <- run_drdid(s, y)
  dp <- prep(s, y)
  p <- imp_parts(dp$y, dp$post, dp$D, dp$covariates, dp$i.weights)
  stopifnot(abs(mean(p$c) - r$ATT) < 1e-10)
  idx <- cell_index(dp$D, dp$post)
  cellmean <- numeric(length(p$weight))
  for (i in idx) cellmean[i] <- mean(p$weight[i])
  rel <- p$weight / cellmean
  cl <- cluster_se(r$att.inf.func, s$lost_occ2010)
  base <- list(att = r$ATT, se = cl$se, clusters = cl$clusters, n = nrow(s),
               ci95 = t_ci(r$ATT, cl$se, cl$clusters, 0.95))
  ess <- lapply(idx, function(i) list(n = length(i), kish_ess = kish(p$weight[i]),
                                      kish_ess_survey_only = kish(dp$i.weights[i])))
  j <- which(dp$D == 0)
  trims <- lapply(c(0.01, 0.025, 0.05), function(frac) {
    top <- j[order(rel[j], decreasing = TRUE)[seq_len(ceiling(frac * length(j)))]]
    X <- dp$covariates
    t <- s[-top, ]
    rr <- tryCatch(run_drdid(t, y), error = function(e) NULL)
    if (is.null(rr)) return(list(frac = frac, n_dropped = length(top), att = NA))
    cc <- cluster_se(rr$att.inf.func, t$lost_occ2010)
    list(frac = frac, n_dropped = length(top), n_dropped_post = sum(s$post[top] == 1),
         college_share_dropped = mean(X[top, "I(EDUC >= 111)TRUE"]),
         att = rr$ATT, se = cc$se, clusters = cc$clusters,
         ci95 = t_ci(rr$ATT, cc$se, cc$clusters, 0.95))
  })
  list(base = base, ess = ess, trim_controls = trims)
}

a <- commandArgs(trailingOnly = TRUE)
out <- list(versions = list(R = R.version.string, DRDID = as.character(packageVersion("DRDID")),
                            survival = as.character(packageVersion("survival"))))
out$fine_gray <- list(all = fg_both(a[1]), one_job = fg_both(a[2]))
d <- as.data.frame(read_parquet(a[3]))
for (k in c(2L, 3L)) for (y in c("employed", "rho", "long_spell")) {
  out$drdid[[paste0("T", k, "_vs_T1")]][[y]] <- drdid_trim(contrast_data(d, k, y), y)
}
write_json(out, a[4], auto_unbox = TRUE, digits = NA, pretty = TRUE)
