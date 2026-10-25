# Paper 3 R reference (preregistration/p3_worker_race.md): run from Python by
# ailabor.analysis.p3_dws.r_reference(). Reads the analysis sample (Parquet) and the Python event
# study (JSON); writes JSON with
#   - fixest re-estimates of equation (1) for each confirmatory outcome (beta, CR1 SE), the
#     cross-check of pyfixest (econometrics_standards.md rule R6);
#   - HonestDiD relative-magnitude bounds for the post-period event-study coefficients, M-bar 0.5/1/2;
#   - DRDID doubly robust DiD (Sant'Anna-Zhao, repeated cross-sections): top vs bottom exposure
#     tercile, post vs pre, with pre-determined covariates.
# Usage: Rscript R/p3_reference.R <sample.parquet> <event_study.json> <out.json>
suppressPackageStartupMessages({
  library(arrow); library(fixest); library(jsonlite); library(HonestDiD); library(DRDID)
  library(lme4)
})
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

t <- d[d$E_tercile %in% c(1, 3), ]
t$treat <- as.integer(t$E_tercile == 3)
for (y in es$outcomes) {
  s <- t[!is.na(t[[y]]), ]
  s$id <- seq_len(nrow(s))
  r <- drdid(yname = y, tname = "post", dname = "treat", idname = "id",
             xformla = ~ AGE + I(SEX == 2) + I(EDUC >= 111) + married,
             data = s, panel = FALSE, weightsname = "DWSUPPWT", boot = FALSE)
  out$drdid[[y]] <- list(att = r$ATT, se = r$se, n = nrow(s))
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

write_json(out, args[3], auto_unbox = TRUE, digits = NA, pretty = TRUE)
