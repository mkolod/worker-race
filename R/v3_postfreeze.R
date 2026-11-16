# Paper 3, POST-FREEZE v3 (author approval 2026-11-16; docs/decisions.md):
#   C12: Fine-Gray (same / different occupation) on the s >= 2 sample with a common 52-week window
#        (time = raw weeks + 0.5 for returns before week 52; censored at 52 otherwise), with the
#        proportional-subdistribution-hazards check cox.zph on the finegray-weighted Cox fit.
#   C15: HonestDiD relative magnitudes with M-bar 1 and 4 (gap-aware upper case: the 2019 -> 2023
#        step may be up to four annual steps), same event-study input as R/p3_reference.R.
# Usage: Rscript R/p3_v3_postfreeze.R <competing_s2.parquet> <event_study.json> <out.json>
suppressPackageStartupMessages({ library(arrow); library(jsonlite); library(HonestDiD); library(survival) })
source("R/p3_corrections.R")

a <- commandArgs(trailingOnly = TRUE)
cr <- as.data.frame(read_parquet(a[1]))
rhs <- "EP + E + sector + factor(loss_year) + factor(years_since)"
out <- list()
for (cause in c("same", "different")) {
  r <- fine_gray(cr, cause, rhs)
  d <- cr
  d$status <- factor(d$status, levels = 0:3, labels = c("censor", "same", "different", "unknown"))
  d$w <- d$DWSUPPWT / mean(d$DWSUPPWT)
  fg <- finegray(Surv(time, status) ~ ., data = d, etype = cause, weights = w)
  m <- coxph(as.formula(paste("Surv(fgstart, fgstop, fgstatus) ~", rhs)), data = fg,
             weights = fgwt, cluster = lost_occ2010, ties = "efron")
  z <- cox.zph(m, transform = "km", terms = FALSE)
  r$ph_test_EP <- list(chisq = unname(z$table["EP", "chisq"]), p = unname(z$table["EP", "p"]))
  r$ph_test_global_p <- unname(z$table["GLOBAL", "p"])
  out$fine_gray[[cause]] <- r
}
es <- fromJSON(a[2], simplifyVector = FALSE)
for (y in names(es$event_study)) {
  e <- es$event_study[[y]]
  b <- unlist(e$beta)
  sigma <- matrix(unlist(e$vcov), nrow = length(b), byrow = TRUE)
  hd <- createSensitivityResults_relativeMagnitudes(
    betahat = b, sigma = sigma, numPrePeriods = e$n_pre, numPostPeriods = e$n_post,
    Mbarvec = c(1, 4), l_vec = rep(1 / e$n_post, e$n_post))
  out$honestdid[[y]] <- as.data.frame(hd)
}
write_json(out, a[3], auto_unbox = TRUE, digits = NA, pretty = TRUE)
