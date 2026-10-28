# Paper 3, EXPLORATORY (author decision 2026-10-28): describe-and-measure diagnostic of the DRDID
# tercile contrasts as run in R/p3_reference.R (DRDID::drdid, repeated cross-sections, "imp",
# covariates ~ AGE + I(SEX == 2) + I(EDUC >= 111) + married, weights DWSUPPWT). No new effect
# estimates beyond DRDID's own components and the leave-one-occupation-out ATTs the author asked for.
#
# For each contrast (tercile k vs 1) and outcome:
#   1. reproduce: drdid() exactly as run; an in-file copy of drdid_imp_rc's point estimate gives
#      per-observation contributions c_i with ATT = mean(c_i) (checked to 1e-10);
#   2. propensity scores (the run's inverse-probability-tilting score, DRDID:::pscore.cal, and the
#      logit score of the "trad" estimators): quantiles by group x period, shares < 0.05 / > 0.95,
#      controls trimmed at 0.995;
#   3. weights by group x period cell (treated: DWSUPPWT; controls: DWSUPPWT * ps / (1 - ps)):
#      largest normalized weights (w_i / sum of the cell), Kish effective sample size
#      (sum w)^2 / sum w^2, with and without the propensity-score factor;
#   4. share of the ATT carried by the top 1% / 5% of observations ranked by weight relative to the
#      cell mean (all cells, and control cells only), and by the 5 occupations with the largest
#      |sum of c_i|, holding the fitted propensity score and outcome regressions fixed (so it misses
#      influence that runs through the fits); DRDID rerun without the top 1% / 5% of control
#      weights, which includes it; leave-one-occupation-out ATT (rerun without each occupation);
#   5. DRDID's estimators side by side: reg_did_rc (outcome regression), std_ipw_did_rc (normalized
#      IPW), ipw_did_rc (Horvitz-Thompson IPW), drdid_rc (traditional, locally efficient),
#      drdid_rc1 (traditional, not locally efficient), drdid_imp_rc (improved, locally efficient;
#      as run), drdid_imp_rc1 (improved, not locally efficient); SE clustered by lost occupation
#      from each influence function (cluster_se, R/p3_corrections.R) beside the analytic SE; and
#      drdid_imp_rc's two parts (residual DiD; local-efficiency term), with cell means of y, of the
#      covariates and of the fitted control outcome regressions, and the outcome-regression
#      coefficients by cell (control: survey weights, and survey x ps / (1 - ps) weights).
#
# Usage: Rscript R/p3_drdid_diagnostic.R <sample.parquet> <out.json> [contrasts] [outcomes] [loo]
#   contrasts "2,3" (default), outcomes "employed,rho,long_spell" (default), loo 1 (default) / 0.
suppressPackageStartupMessages({ library(DRDID) })
source("R/p3_corrections.R")  # cluster_se()

XFORMLA <- ~ AGE + I(SEX == 2) + I(EDUC >= 111) + married
CELLS <- c(treat_pre = "D == 1 & post == 0", treat_post = "D == 1 & post == 1",
           cont_pre = "D == 0 & post == 0", cont_post = "D == 0 & post == 1")
QS <- c(0, 0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99, 1)

# DRDID's input for contrast k vs 1 and outcome y, built exactly as R/p3_reference.R.
contrast_data <- function(d, k, y) {
  t <- d[d$E_tercile %in% c(1, k), ]
  t$treat <- as.integer(t$E_tercile == k)
  s <- t[!is.na(t[[y]]), ]
  s$id <- seq_len(nrow(s))
  s
}

run_drdid <- function(s, y) {
  drdid(yname = y, tname = "post", dname = "treat", idname = "id", xformla = XFORMLA, data = s,
        panel = FALSE, weightsname = "DWSUPPWT", boot = FALSE, inffunc = TRUE)
}

# The arrays drdid() passes to its estimators (pre_process_drdid, same arguments), with the
# occupation of each row in the same order (pre_process sorts by id, which is the row order).
prep <- function(s, y) {
  dp <- DRDID:::pre_process_drdid(yname = y, tname = "post", idname = "id", dname = "treat",
                                  xformla = XFORMLA, data = s, panel = FALSE,
                                  weightsname = "DWSUPPWT", inffunc = TRUE)
  o <- s[order(s$id, s$post), ]
  stopifnot(length(dp$y) == nrow(o), all(dp$y == o[[y]]), all(dp$D == o$treat))
  dp$occ <- o$lost_occ2010
  dp
}

cell_index <- function(D, post) {
  lapply(CELLS, function(e) which(eval(parse(text = e), list(D = D, post = post))))
}

# drdid_imp_rc's point estimate (DRDID 1.3.0), written out to give per-observation contributions.
imp_parts <- function(y, post, D, X, w) {
  n <- length(D); w <- w / mean(w)
  ps <- pmin(as.vector(DRDID:::pscore.cal(D, X, i.weights = w, n = n)$pscore), 1 - 1e-6)
  trim <- rep(TRUE, n); trim[D == 0] <- ps[D == 0] < 0.995
  orw <- w * ps / (1 - ps)
  fit <- function(sel, ww) {
    b <- DRDID:::fastglm_fit(X[sel, , drop = FALSE], y[sel], gaussian(), ww[sel])$coefficients
    as.vector(X %*% b)
  }
  m0pre <- fit(D == 0 & post == 0, orw); m0post <- fit(D == 0 & post == 1, orw)
  m1pre <- fit(D == 1 & post == 0, w); m1post <- fit(D == 1 & post == 1, w)
  m0 <- post * m0post + (1 - post) * m0pre
  wtp <- w * D * (1 - post); wtq <- w * D * post
  wcp <- trim * orw * (1 - D) * (1 - post); wcq <- trim * orw * (1 - D) * post
  wd <- w * D
  r1 <- wtq * (y - m0) / mean(wtq) - wtp * (y - m0) / mean(wtp) -
    (wcq * (y - m0) / mean(wcq) - wcp * (y - m0) / mean(wcp))
  r2 <- (wd * (m1post - m0post) / mean(wd) - wtq * (m1post - m0post) / mean(wtq)) -
    (wd * (m1pre - m0pre) / mean(wd) - wtp * (m1pre - m0pre) / mean(wtp))
  list(c = r1 + r2, part1 = mean(r1), part2 = mean(r2), ps = ps, trim = trim,
       weight = ifelse(D == 1, w, trim * orw), m0pre = m0pre, m0post = m0post,
       m1pre = m1pre, m1post = m1post)
}

logit_ps <- function(D, X, w) {
  w <- w / mean(w)
  pmin(DRDID:::fastglm_fit(X, D, binomial(), w, method = 3)$fitted.values, 1 - 1e-6)
}

kish <- function(w) sum(w)^2 / sum(w^2)

ps_summary <- function(ps, idx) {
  lapply(idx, function(i) {
    q <- unname(quantile(ps[i], QS, type = 7))
    list(n = length(i), quantiles = setNames(as.list(q), paste0("q", QS * 100)),
         share_below_0.05 = mean(ps[i] < 0.05), share_above_0.95 = mean(ps[i] > 0.95),
         n_above_0.995 = sum(ps[i] >= 0.995))
  })
}

weight_summary <- function(weight, surv, idx) {
  lapply(idx, function(i) {
    nw <- weight[i] / sum(weight[i])
    top <- sort(nw, decreasing = TRUE)[seq_len(min(5, length(i)))]
    list(n = length(i), kish_ess = kish(weight[i]), kish_ess_survey_only = kish(surv[i]),
         ess_share = kish(weight[i]) / length(i), max_normalized = max(nw),
         max_over_uniform = max(nw) * length(i), top5_normalized = top,
         share_top1pct_weight = sum(sort(nw, decreasing = TRUE)[seq_len(ceiling(0.01 * length(i)))]),
         n_zero_weight = sum(weight[i] == 0))
  })
}

# Share of the ATT (mean of c) carried by the observations with the largest weight relative to
# their cell mean; `among` restricts the ranking to some rows.
top_share <- function(c, rel, frac, among = rep(TRUE, length(c))) {
  j <- which(among)
  k <- ceiling(frac * length(j))
  top <- j[order(rel[j], decreasing = TRUE)[seq_len(k)]]
  list(n = k, share_of_att = sum(c[top]) / sum(c), share_of_abs = sum(abs(c[top])) / sum(abs(c)))
}

# DRDID rerun without the observations with the largest weight relative to their cell mean (rows
# of dp are the rows of s: prep() checks the order).
drop_top <- function(s, y, rel, frac, among) {
  j <- which(among)
  top <- j[order(rel[j], decreasing = TRUE)[seq_len(ceiling(frac * length(j)))]]
  X <- DRDID:::pre_process_drdid(yname = y, tname = "post", idname = "id", dname = "treat",
                                 xformla = XFORMLA, data = s, panel = FALSE,
                                 weightsname = "DWSUPPWT")$covariates
  list(n_dropped = length(top), n_dropped_post = sum(s$post[top] == 1),
       dropped_covariate_means = as.list(colMeans(X[top, -1, drop = FALSE])),
       att = tryCatch(run_drdid(s[-top, ], y)$ATT, error = function(e) NA_real_))
}

# Outcome-regression coefficients by cell, as DRDID fits them: control cells with the survey
# weights (reg_did_rc, drdid_rc) and with survey weights x ps / (1 - ps) (drdid_imp_rc); treated
# cells with the survey weights. Post minus pre is the covariate-specific change the outcome
# regression attributes to the comparison group.
or_coefficients <- function(dp, p) {
  X <- dp$covariates; w <- dp$i.weights / mean(dp$i.weights)
  orw <- w * p$ps / (1 - p$ps)
  fit <- function(sel, ww) {
    b <- DRDID:::fastglm_fit(X[sel, , drop = FALSE], dp$y[sel], gaussian(), ww[sel])$coefficients
    setNames(as.list(as.vector(b)), colnames(X))
  }
  pre <- dp$D == 0 & dp$post == 0; post <- dp$D == 0 & dp$post == 1
  dif <- function(a, b) setNames(Map(`-`, a, b), names(a))
  c_pre <- fit(pre, w); c_post <- fit(post, w)
  i_pre <- fit(pre, orw); i_post <- fit(post, orw)
  t_pre <- fit(dp$D == 1 & dp$post == 0, w); t_post <- fit(dp$D == 1 & dp$post == 1, w)
  list(control_survey_weights = list(pre = c_pre, post = c_post, post_minus_pre = dif(c_post, c_pre)),
       control_ps_weights = list(pre = i_pre, post = i_post, post_minus_pre = dif(i_post, i_pre)),
       treated = list(pre = t_pre, post = t_post, post_minus_pre = dif(t_post, t_pre)))
}

loo <- function(s, y) {
  occs <- sort(unique(s$lost_occ2010))
  vapply(occs, function(o) {
    r <- tryCatch(run_drdid(s[s$lost_occ2010 != o, ], y)$ATT, error = function(e) NA_real_)
    r
  }, numeric(1)) |> setNames(occs)
}

components <- function(dp) {
  a <- list(y = dp$y, post = dp$post, D = dp$D, covariates = dp$covariates,
            i.weights = dp$i.weights, inffunc = TRUE)
  est <- c(reg_did_rc = "outcome regression", std_ipw_did_rc = "IPW, normalized (Hajek)",
           ipw_did_rc = "IPW, Horvitz-Thompson", drdid_rc = "DR traditional, locally efficient",
           drdid_rc1 = "DR traditional, not locally efficient",
           drdid_imp_rc = "DR improved, locally efficient (as run)",
           drdid_imp_rc1 = "DR improved, not locally efficient")
  lapply(setNames(names(est), names(est)), function(f) {
    r <- suppressWarnings(do.call(getExportedValue("DRDID", f), a))
    cl <- cluster_se(r$att.inf.func, dp$occ)
    list(label = unname(est[f]), att = r$ATT, se = cl$se, se_analytic = r$se)
  })
}

wmean <- function(x, w) sum(x * w) / sum(w)

cell_means <- function(dp, p, idx) {
  X <- dp$covariates
  covs <- colnames(X)[-1]
  lapply(idx, function(i) {
    w <- dp$i.weights[i]
    out <- list(n = length(i), n_female = sum(X[i, "I(SEX == 2)TRUE"]),
                n_college = sum(X[i, "I(EDUC >= 111)TRUE"]),
                n_married = sum(X[i, "married"]), y = wmean(dp$y[i], w), m0_post_minus_pre = wmean(p$m0post[i] - p$m0pre[i], w),
                m1_minus_m0_post = wmean(p$m1post[i] - p$m0post[i], w),
                m1_minus_m0_pre = wmean(p$m1pre[i] - p$m0pre[i], w))
    out$covariates <- setNames(lapply(covs, function(v) wmean(X[i, v], w)), covs)
    out$covariates_dr_weighted <- setNames(lapply(covs, function(v) wmean(X[i, v], p$weight[i])),
                                           covs)
    out
  })
}

diagnose <- function(s, y, do_loo = TRUE) {
  r <- run_drdid(s, y)
  dp <- prep(s, y)
  p <- imp_parts(dp$y, dp$post, dp$D, dp$covariates, dp$i.weights)
  att <- mean(p$c)
  stopifnot(abs(att - r$ATT) < 1e-10)
  idx <- cell_index(dp$D, dp$post)
  cellmean <- numeric(length(p$weight))
  for (i in idx) cellmean[i] <- mean(p$weight[i])
  rel <- p$weight / cellmean
  occ_c <- tapply(p$c, dp$occ, sum) / length(p$c)
  top_occ <- occ_c[order(abs(occ_c), decreasing = TRUE)][1:5]
  out <- list(
    n = length(dp$y), clusters = length(unique(dp$occ)), att = r$ATT,
    att_reimplemented = att, imp_part1_residual_did = p$part1,
    imp_part2_local_efficiency = p$part2, ps_flag = r$ps.flag,
    pscore_ipt = ps_summary(p$ps, idx),
    pscore_logit = ps_summary(logit_ps(dp$D, dp$covariates, dp$i.weights), idx),
    weights = weight_summary(p$weight, dp$i.weights, idx),
    att_share = list(
      top1pct_all = top_share(p$c, rel, 0.01), top5pct_all = top_share(p$c, rel, 0.05),
      top1pct_controls = top_share(p$c, rel, 0.01, dp$D == 0),
      top5pct_controls = top_share(p$c, rel, 0.05, dp$D == 0),
      drop_rerun = list(
        top1pct_controls = drop_top(s, y, rel, 0.01, dp$D == 0),
        top5pct_controls = drop_top(s, y, rel, 0.05, dp$D == 0)),
      top5_occupations = list(occupations = as.integer(names(top_occ)),
                              contribution = unname(top_occ),
                              share_of_att = sum(top_occ) / att)),
    components = components(dp),
    or_coefficients = or_coefficients(dp, p),
    cell_means = cell_means(dp, p, idx),
    ps_hist = lapply(idx, function(i) {
      h <- hist(p$ps[i], breaks = seq(0, 1, 0.02), right = FALSE, plot = FALSE)
      list(lower = head(h$breaks, -1), count = h$counts,
           weighted = vapply(seq_along(h$counts), function(b)
             sum(dp$i.weights[i][p$ps[i] >= h$breaks[b] & p$ps[i] < h$breaks[b + 1]]), 0))
    }))
  if (do_loo) {
    l <- loo(s, y)
    ok <- l[!is.na(l)]
    out$loo <- list(n_occupations = length(l), n_failed = sum(is.na(l)),
                    min = min(ok), max = max(ok), occ_min = as.integer(names(ok)[which.min(ok)]),
                    occ_max = as.integer(names(ok)[which.max(ok)]),
                    n_sign_flip = sum(sign(ok) != sign(r$ATT)),
                    quantiles = setNames(as.list(unname(quantile(ok, c(0.01, 0.05, 0.5, 0.95, 0.99)))),
                                         c("q1", "q5", "q50", "q95", "q99")),
                    top5_occupations = as.list(l[as.character(names(top_occ))]))
  }
  out
}

if (sys.nframe() == 0L) {
  suppressPackageStartupMessages({ library(arrow); library(jsonlite) })
  a <- commandArgs(trailingOnly = TRUE)
  d <- as.data.frame(read_parquet(a[1]))
  ks <- if (length(a) >= 3) as.integer(strsplit(a[3], ",")[[1]]) else c(2L, 3L)
  ys <- if (length(a) >= 4) strsplit(a[4], ",")[[1]] else c("employed", "rho", "long_spell")
  do_loo <- if (length(a) >= 5) a[5] == "1" else TRUE
  out <- list(versions = list(R = R.version.string, DRDID = as.character(packageVersion("DRDID"))))
  for (k in ks) for (y in ys) {
    out$diagnostic[[paste0("T", k, "_vs_T1")]][[y]] <- diagnose(contrast_data(d, k, y), y, do_loo)
  }
  write_json(out, a[2], auto_unbox = TRUE, digits = NA, pretty = TRUE)
}
