# Paper 3 R reference (preregistration/p3_worker_race.md): run from Python by
# ailabor.analysis.p3_dws.r_reference(). Reads the analysis sample (Parquet) and the Python event
# study (JSON); writes JSON with
#   - fixest re-estimates of equation (1) for each confirmatory outcome (beta, CR1 SE), the
#     cross-check of pyfixest (econometrics_standards.md rule R6);
#   - HonestDiD relative-magnitude bounds for the post-period event-study coefficients, M-bar 0.5/1/2;
#   - DRDID doubly robust DiD (Sant'Anna-Zhao, repeated cross-sections) on the tercile contrasts
#     (middle vs bottom and top vs bottom tercile, as the level effects), post vs pre, with
#     pre-determined covariates; SEs clustered by lost occupation (section 6) from DRDID's influence
#     function, beside DRDID's own analytic SE (post-run correction 2026-10-28; the frozen script ran
#     top vs bottom only, with the analytic SE);
#   - the occupation-frailty cloglog duration model (lme4);
#   - Fine-Gray competing risks of re-employment in the same vs a different occupation (survival
#     finegray + coxph, weights DWSUPPWT, SEs clustered by lost occupation), with the not
#     re-employed censored at the lower end of the time since the loss and, as the sensitivity
#     check, at the upper end (section 11; post-run correction 2026-10-28, not in the frozen script).
# Usage: Rscript R/p3_reference.R <sample.parquet> <event_study.json> <out.json>
suppressPackageStartupMessages({
  library(arrow); library(fixest); library(jsonlite); library(HonestDiD); library(DRDID)
  library(lme4); library(survival)
})
source("R/p3_corrections.R")  # fine_gray(), cluster_se(), t_ci()
args <- commandArgs(trailingOnly = TRUE)
d <- as.data.frame(read_parquet(args[1]))
es <- fromJSON(args[2])
out <- list()

fe <- "lost_occ2010 + sector^loss_year + years_since + STATEFIP + age_bin + sex + eth + educ_g + married + tenure_bin + ft_lost"
for (y in es$outcomes) {
  s <- d[!is.na(d[[y]]), ]
  m <- feols(as.formula(paste(y, "~ EP |", fe)), data = s, weights = ~DWSUPPWT,
             cluster = ~lost_occ2010)
  out$fixest[[y]] <- list(beta = unname(coef(m)["EP"]), se_cr1 = unname(se(m)["EP"]), n = nobs(m))
}

for (y in names(es$event_study)) {
  e <- es$event_study[[y]]
  sigma <- matrix(unlist(e$vcov), nrow = length(e$beta), byrow = TRUE)
  hd <- createSensitivityResults_relativeMagnitudes(
    betahat = unlist(e$beta), sigma = sigma, numPrePeriods = e$n_pre, numPostPeriods = e$n_post,
    Mbarvec = c(0.5, 1, 2), l_vec = rep(1 / e$n_post, e$n_post))
  orig <- constructOriginalCS(betahat = unlist(e$beta), sigma = sigma,
                              numPrePeriods = e$n_pre, numPostPeriods = e$n_post,
                              l_vec = rep(1 / e$n_post, e$n_post))
  out$honestdid[[y]] <- list(robust = as.data.frame(hd), original = as.data.frame(orig))
}

for (k in c(2, 3)) {
  t <- d[d$E_tercile %in% c(1, k), ]
  t$treat <- as.integer(t$E_tercile == k)
  for (y in es$outcomes) {
    s <- t[!is.na(t[[y]]), ]
    s$id <- seq_len(nrow(s))
    r <- drdid(yname = y, tname = "post", dname = "treat", idname = "id",
               xformla = ~ AGE + I(SEX == 2) + I(EDUC >= 111) + married,
               data = s, panel = FALSE, weightsname = "DWSUPPWT", boot = FALSE, inffunc = TRUE)
    cl <- cluster_se(r$att.inf.func, s$lost_occ2010)
    out$drdid[[paste0("T", k, "_vs_T1")]][[y]] <- list(
      att = r$ATT, se = cl$se, se_analytic = r$se, clusters = cl$clusters, n = nrow(s),
      ci90 = t_ci(r$ATT, cl$se, cl$clusters, 0.90), ci95 = t_ci(r$ATT, cl$se, cl$clusters, 0.95),
      p = 2 * pt(-abs(r$ATT / cl$se), cl$clusters - 1))
  }
}

# Duration with an occupation frailty: cloglog hazard of re-employment by 4-week interval.
pp <- as.data.frame(read_parquet(file.path(dirname(args[1]), "person_period.parquet")))
pp$w <- pp$DWSUPPWT / mean(pp$DWSUPPWT)
fr <- glmer(exit ~ EP + E + factor(interval) + sector + factor(loss_year) + factor(years_since) +
              (1 | lost_occ2010),
            data = pp, family = binomial(link = "cloglog"), weights = w, nAGQ = 0)
out$duration_frailty <- list(coef_EP = unname(fixef(fr)["EP"]),
                             se = unname(sqrt(diag(vcov(fr)))[names(fixef(fr)) == "EP"]),
                             frailty_sd = as.data.frame(VarCorr(fr))$sdcor[1])

# Fine-Gray subdistribution hazards of re-employment in the same or a different occupation
# (R/p3_corrections.R); occupation not recorded is a further competing event.
for (censor in c("lower", "upper")) {
  cr <- as.data.frame(read_parquet(file.path(dirname(args[1]),
                                             paste0("competing_", censor, ".parquet"))))
  out$fine_gray[[censor]] <- list(same = fine_gray(cr, "same"),
                                  different = fine_gray(cr, "different"))
}

write_json(out, args[3], auto_unbox = TRUE, digits = NA, pretty = TRUE)
