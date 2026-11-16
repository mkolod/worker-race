# Paper 3 figures (docs/figure_style.md). Presentation only: draws the tidy CSVs that
# make_inputs.py wrote from the corrections run (findings_corrected.yaml; post-run corrections to
# the preregistration, 2026-10-28). No estimation here. Usage (repo root):
#   Rscript papers/p3_worker_race/analysis/figures/make_figures.R [data_dir] [out_dir]
# Δ = 3 pp for H1-H3 and 3 pp per loss year for κ (preregistration/p3_worker_race.md, section 2,
# decision A2, kept by D1; section 11). Units: pp per sd of exposure (Eloundou human β).
source("R/figures/theme_ailabor.R")
suppressPackageStartupMessages(library(patchwork))

args <- commandArgs(trailingOnly = TRUE)
data_dir <- if (length(args) >= 1) args[1] else "papers/p3_worker_race/figures/data"
out <- if (length(args) >= 2) args[2] else "papers/p3_worker_race/figures"
DELTA <- 3
blue <- AIL_OKABE_ITO[["blue"]]
verm <- AIL_OKABE_ITO[["vermillion"]]
rd <- function(f) utils::read.csv(file.path(data_dir, f), check.names = FALSE, encoding = "UTF-8")
pp <- function(x, d = 1) formatC(x, format = "f", digits = d, flag = "") |> sub(pattern = "^-", replacement = "−")
pv <- function(p) ifelse(p < 0.001, "<0.001", formatC(p, format = "f", digits = 2))
ci <- function(lo, hi) sprintf("[%s, %s]", pp(lo), pp(hi))
ink_mix <- function(mode, w) ail_mix(ail_mode(mode)$ink, ail_mode(mode)$paper, w)
cap <- function(...) paste(c(...), collapse = "\n")
n_range <- function(d) {
  r <- vapply(outcome_order, function(o) {
    n <- d$n[d$outcome == o]
    paste(format(range(n), big.mark = ","), collapse = "–")
  }, character(1))
  paste0("N by outcome: ", paste(r, collapse = " / "), ".")
}
outcome_order <- c("employed", "rho", "long_spell")
outcome_short <- c(employed = "H1 employed at survey", rho = "H2 ρ, kept pace with lost wage",
                   long_spell = "H3 long jobless spell")
outcome_tiny <- c(employed = "H1 employed", rho = "H2 ρ (kept pace)", long_spell = "H3 long spell")
# Main-text figures show 95% intervals only; the nested 50/90/95% versions go to the supplement
# (author decision 2026-11-16, v2.1). LV is set before each save pass below.
LV <- c(0.5, 0.9, 0.95)
level_note <- function() if (length(LV) == 1) "Intervals: 95%, CR3 SEs by lost occupation, t(G − 1)." else
  "Intervals: 50%, 90%, 95% (thick to thin), CR3 SEs by lost occupation, t(G − 1)."
DELTA_NOTE <- "Grey: ±Δ = 3 pp, the margin the author fixed in advance."
SAMPLE_NOTE <- "5,961 displaced workers (DWS), losses 2015–19 vs 2023–25, 398 lost occupations."

# ---- 1. Headline: H1-H3 and acceleration κ − λ against ±Δ ------------------------------------
conf <- rd("confirmatory.csv")
acc <- rd("acceleration.csv")
conf$ylab <- sprintf("%s\nβ %s, 95%% %s, p %s (RW %s)\nlabel: %s", conf$label, pp(conf$estimate),
                     ci(conf$lower_0.95, conf$upper_0.95), pv(conf$p), pv(conf$p_rw), conf$decision)
acc$ylab <- sprintf("%s\nκ − λ %s, 95%% %s, p %s (BH q %s)", outcome_short[acc$outcome],
                    pp(acc$estimate), ci(acc$lower_0.95, acc$upper_0.95), pv(acc$p), pv(acc$q_bh))
conf$y <- factor(conf$ylab, levels = rev(conf$ylab))
acc$y <- factor(acc$ylab, levels = rev(acc$ylab))
panel_iv <- function(d, mode, title, xlab) {
  ggplot() +
    ail_margin(DELTA, mode, axis = "x") +
    ail_pointintervals(d, blue, mode, x = "y", horizontal = TRUE, levels = LV) +
    labs(subtitle = title, x = xlab, y = NULL) +
    theme_ailabor(mode) + theme(panel.grid.major.y = element_blank())
}
headline <- function(mode) {
  a <- panel_iv(conf, mode, "Confirmatory H1–H3: post-2022 change in the gap per sd of exposure",
                "pp per sd of exposure")
  b <- panel_iv(acc, mode, "Acceleration (secondary, BH family): κ − λ",
                "pp per sd of exposure, per loss year")
  (a / b) + plot_annotation(
    title = "Paper 3: headline estimates against the preregistered margin",
    caption = cap(paste(level_note(), "The label gives the 95% interval."),
                  paste(DELTA_NOTE, "RW: Romano–Wolf adjusted p (corrected bootstrap, v3)."),
                  "BH q: Benjamini–Hochberg over the three κ − λ.",
                  paste(SAMPLE_NOTE, "N 5,902 / 4,623 / 2,933.")),
    theme = theme_ailabor(mode))
}

# ---- 2. Event study by loss year, 2019 = reference --------------------------------------------
es <- rd("event_study.csv")
es$reference <- as.character(es$reference) %in% c("True", "TRUE")
pre <- unique(es[, c("outcome", "pretest_F", "pretest_df1", "pretest_df2", "pretest_p")])
strip <- stats::setNames(sprintf("%s\npre-trend F = %s, p = %s", outcome_tiny[pre$outcome],
                                 pp(pre$pretest_F, 2),
                                 pv(pre$pretest_p)), pre$outcome)
es$panel <- factor(strip[es$outcome], levels = strip[outcome_order])
est <- es[!es$reference, ]
ref <- es[es$reference, ]
event_study <- function(mode) {
  ggplot() +
    annotate("rect", xmin = 2019.5, xmax = 2022.5, ymin = -Inf, ymax = Inf,
             fill = ink_mix(mode, 0.05)) +
    ail_margin(DELTA, mode, axis = "y") +
    ail_pointintervals(est, blue, mode, x = "loss_year", levels = LV) +
    geom_point(data = ref, aes(loss_year, estimate), shape = 4, size = 1.8,
               colour = ink_mix(mode, 0.7)) +
    facet_wrap(~panel, ncol = 3) +
    scale_x_continuous(breaks = c(2015, 2017, 2019, 2021, 2023, 2025),
                       labels = c("2015", "2017", "2019\nref.", "", "2023", "2025")) +
    labs(title = "Paper 3: event study by loss year (gap per sd of exposure, 2019 = 0)",
         x = "Year of job loss (2020–22 not in the sample)", y = "pp per sd of exposure",
         caption = cap(level_note(), paste(DELTA_NOTE, "Cross: 2019 reference."),
                       sprintf("Pre-trend: stored joint F test of the 2015–18 terms, df (4, %s). No 2025 term for H3. Samples as H1–H3.",
                               paste(pre$pretest_df2, collapse = " / ")),
                       SAMPLE_NOTE)) +
    theme_ailabor(mode) + theme(panel.spacing = unit(10, "pt"))
}

# ---- 3. Rambachan-Roth sensitivity (95%) ------------------------------------------------------
hd <- rd("honestdid.csv")
hd$set <- factor(hd$set, levels = rev(c("Original (exact parallel trends)", "M̄ = 0.5", "M̄ = 1",
                                         "M̄ = 2")))
hd$panel <- factor(outcome_short[hd$outcome], levels = outcome_short[outcome_order])
hd$primary <- hd$Mbar == 1
honestdid <- function(mode) {
  c_main <- ail_col(blue, mode)
  c_other <- ail_mix(c_main, ail_mode(mode)$paper, AIL_INTERVAL_WEIGHTS[["0.9"]])
  ggplot(hd) +
    ail_margin(DELTA, mode, axis = "x") +
    geom_linerange(aes(y = set, xmin = lower, xmax = upper, colour = primary,
                       linewidth = primary)) +
    scale_colour_manual(values = c(`TRUE` = c_main, `FALSE` = c_other)) +
    scale_linewidth_manual(values = c(`TRUE` = ail_lw(2.4), `FALSE` = ail_lw(1.4))) +
    facet_wrap(~panel, ncol = 1) +
    labs(title = "Paper 3: how far the causal reading rests on parallel trends",
         subtitle = "95% intervals for the average post-period event-study coefficient (HonestDiD, relative magnitudes)",
         x = "pp per sd of exposure", y = NULL,
         caption = cap("95% intervals only (HonestDiD's default level; C-LF, ΔRM). M̄ = 1, the preregistered primary, is thicker.",
                       paste(DELTA_NOTE, "Target: average of the 2023–25 event-study terms, not β."),
                       SAMPLE_NOTE)) +
    theme_ailabor(mode) + theme(panel.grid.major.y = element_blank())
}

# ---- 4. All exposure measures and placebo treatments (prereg. §8: one table and one figure) ---
ms <- rd("measures.csv")
groups <- c("Same rubric", "Other O*NET-based", "Independent sources", "Placebo treatments")
group_short <- c("Same rubric" = "Same rubric", "Other O*NET-based" = "O*NET",
                 "Independent sources" = "Independent", "Placebo treatments" = "Placebo")
mlev <- unique(ms$measure_label)
ms$y <- factor(ms$measure_label, levels = rev(mlev))
ms$group <- factor(group_short[ms$group], levels = group_short[groups])
ms$panel <- factor(outcome_tiny[ms$outcome], levels = outcome_tiny[outcome_order])
measures <- function(mode) {
  prim <- ms[ms$measure == "exp_eloundou_human_beta", ]
  ggplot() +
    ail_margin(DELTA, mode, axis = "x") +
    ail_pointintervals(ms[ms$measure != "exp_eloundou_human_beta", ], blue, mode, x = "y",
                       horizontal = TRUE, point_size = 1.5, levels = LV) +
    ail_pointintervals(prim, verm, mode, x = "y", horizontal = TRUE, point_size = 1.5, levels = LV) +
    facet_grid(group ~ panel, scales = "free_y", space = "free_y", switch = "y") +
    labs(title = "Paper 3: the post-2022 change by exposure measure",
         x = "pp per sd of that measure", y = NULL,
         caption = cap(level_note(), DELTA_NOTE,
                       "Vermillion: primary measure (the H1–H3 estimate). The ten alternatives form one",
                       "Benjamini–Hochberg family of 10 measures × 3 outcomes (q in the supplement). AIOE is also a placebo.",
                       "Row groups: Same rubric (Eloundou variants); O*NET: other O*NET-based; Independent sources; Placebo treatments.",
                       n_range(ms))) +
    theme_ailabor(mode) +
    theme(panel.grid.major.y = element_blank(), strip.placement = "outside",
          strip.text.y.left = element_text(angle = 90, size = rel(AIL_MIN_TEXT_PT / 9)),
          panel.spacing = unit(6, "pt"))
}

# ---- 5. Robustness items and the placebo date -------------------------------------------------
rb <- rd("robustness.csv")
clev <- c("Main estimate", sort(setdiff(unique(rb$check), c("Main estimate", "Placebo date (break at 2018)")),
                                method = "radix"), "Placebo date (break at 2018)")
num <- suppressWarnings(as.integer(sub(" .*", "", clev)))
clev <- clev[order(is.na(num) & clev != "Main estimate", ifelse(clev == "Main estimate", 0, num))]
clean <- function(s) sub("^([0-9]+) ", "\\1. ", s)
rb$y <- factor(clean(rb$check), levels = rev(clean(clev)))
rb$y <- droplevels(rb$y)
rb$panel <- factor(outcome_tiny[rb$outcome], levels = outcome_tiny[outcome_order])
rb$y <- factor(sub("lower bound", "all-low scenario", sub("upper bound", "all-high scenario", as.character(rb$y))),
               levels = sub("lower bound", "all-low scenario", sub("upper bound", "all-high scenario", levels(rb$y))))
is_ter <- grepl("^9\\. ", as.character(rb$y))
robustness <- function(mode) {
  per_sd <- rb[!is_ter, ]
  per_sd$y <- droplevels(per_sd$y)
  main <- per_sd[per_sd$check == "Main estimate", ]
  a <- ggplot() +
    ail_margin(DELTA, mode, axis = "x") +
    ail_pointintervals(per_sd[per_sd$check != "Main estimate", ], blue, mode, x = "y", horizontal = TRUE,
                       point_size = 1.5) +
    ail_pointintervals(main, verm, mode, x = "y", horizontal = TRUE, point_size = 1.5) +
    facet_wrap(~panel, ncol = 3) +
    labs(subtitle = "Per-sd estimates (pp per sd of exposure) against ±Δ", x = "pp per sd of exposure", y = NULL) +
    theme_ailabor(mode) + theme(panel.grid.major.y = element_blank(), panel.spacing = unit(10, "pt"))
  ter <- rb[is_ter, ]
  ter$y <- factor("9. Top vs bottom tercile")
  b <- ggplot() +
    geom_vline(xintercept = 0, colour = ink_mix(mode, 0.5), linewidth = 0.3) +
    ail_pointintervals(ter, blue, mode, x = "y", horizontal = TRUE, point_size = 1.5) +
    facet_wrap(~panel, ncol = 3) +
    labs(subtitle = "Item 9: top vs bottom third of exposure, in pp (different units; no per-sd margin)",
         x = "pp, top vs bottom tercile", y = NULL) +
    theme_ailabor(mode) + theme(panel.grid.major.y = element_blank(), panel.spacing = unit(10, "pt"),
                                strip.text = element_blank())
  (a / b) + plot_layout(heights = c(5, 1)) + plot_annotation(
    title = "Paper 3: robustness items and the placebo date",
    caption = cap("Intervals: 50%, 90%, 95% (thick to thin), CR3 SEs by lost occupation, t(G − 1).", DELTA_NOTE,
                  "Vermillion: main estimate. Item 7 is for ρ only. Item 11 (ρ): two imputation scenarios for the missing lost wage, not bounds.",
                  "Item 1: one E × year term for each COVID year. Placebo date: break at 2018.",
                  n_range(rb)),
    theme = theme_ailabor(mode))
}

figs <- list(
  p3_headline_margin = list(headline, 5.2),
  p3_event_study = list(event_study, 3.8),
  p3_honestdid = list(honestdid, 5.0),
  p3_exposure_measures = list(measures, 6.4),
  p3_robustness = list(robustness, 5.6)
)
W0 <- AIL_INTERVAL_WEIGHTS; L0 <- AIL_INTERVAL_WIDTHS
for (pass in c("main", "nested")) {
  LV <- if (pass == "main") 0.95 else c(0.5, 0.9, 0.95)
  # a lone 95% interval is drawn with the ink and width of the house 90% line, so it stays legible
  AIL_INTERVAL_WEIGHTS <- W0; AIL_INTERVAL_WIDTHS <- L0
  if (pass == "main") {
    AIL_INTERVAL_WEIGHTS[["0.95"]] <- W0[["0.5"]]; AIL_INTERVAL_WIDTHS[["0.95"]] <- L0[["0.9"]]
  }
  for (nm in names(figs)) {
    if (pass == "nested" && !nm %in% c("p3_headline_margin", "p3_event_study", "p3_exposure_measures")) next
    if (pass == "main" && nm == "p3_robustness") {  # supplement figure: house nested style
      LV <- c(0.5, 0.9, 0.95); AIL_INTERVAL_WEIGHTS <- W0; AIL_INTERVAL_WIDTHS <- L0
    }
    out_nm <- if (pass == "nested") paste0(nm, "_nested") else nm
    s <- ail_save(figs[[nm]][[1]], out_nm, out, height = figs[[nm]][[2]])
    cat(sprintf("%-29s %-6s pdf %5.0f KB  max marks %d\n", out_nm, s$path, s$final_pdf_bytes / 1024,
                max(unlist(s$marks_per_layer))))
    if (pass == "main") LV <- 0.95
  }
}
