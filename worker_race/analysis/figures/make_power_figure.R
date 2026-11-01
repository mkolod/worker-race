# Paper 3 power figure (docs/figure_style.md). POST-FREEZE AND SUPPLEMENTARY: rules 9 and 10.2 of
# docs/econometrics_standards.md, added after the freeze (docs/decisions.md, "Paper 3 power
# discussion"). Presentation only: draws the tidy CSVs written by `python -m
# ailabor.analysis.p3_power` (power curves from the real SEs of findings_corrected.yaml, never
# from the estimates; detection rates of the stored dry-run replications). No estimation here.
# Usage (repo root):
#   Rscript papers/p3_worker_race/analysis/figures/make_power_figure.R [data_dir] [out_dir]
source("R/figures/theme_ailabor.R")

args <- commandArgs(trailingOnly = TRUE)
data_dir <- if (length(args) >= 1) args[1] else "papers/p3_worker_race/figures/data"
out <- if (length(args) >= 2) args[2] else "papers/p3_worker_race/figures"
DELTA <- 3
blue <- AIL_OKABE_ITO[["blue"]]
verm <- AIL_OKABE_ITO[["vermillion"]]
rd <- function(f) utils::read.csv(file.path(data_dir, f), check.names = FALSE, encoding = "UTF-8")
pp <- function(x, d = 1) formatC(x, format = "f", digits = d) |> sub(pattern = "^-", replacement = "−")
cap <- function(...) paste(c(...), collapse = "\n")
outcome_order <- c("employed", "rho", "long_spell")
outcome_name <- c(employed = "Employed at survey", rho = "Kept pace with lost wage (ρ)",
                  long_spell = "Long jobless spell")

cu <- rd("power_curves.csv")
dr <- rd("power_dryrun.csv")
pl <- rd("power_planted.csv")  # planted effects in the real data (rule 10.1)
green <- AIL_OKABE_ITO[["green"]]
md <- rd("power_mde.csv")
strip <- stats::setNames(sprintf("%s\nSE %s pp; MDE %s pp (%s Δ)", outcome_name[md$outcome],
                                 pp(md$se_pp, 2), pp(md$mde80_pp), pp(md$mde80_in_delta, 2)),
                         md$outcome)
lev <- strip[outcome_order]
cu$panel <- factor(strip[cu$outcome], levels = lev)
dr$panel <- factor(strip[dr$outcome], levels = lev)
pl$panel <- factor(strip[pl$outcome], levels = lev)
pl$lo <- pmax(0, pl$detect - 1.96 * pl$mc_se)
pl$hi <- pmin(1, pl$detect + 1.96 * pl$mc_se)
md$panel <- factor(strip[md$outcome], levels = lev)
dr$lo <- pmax(0, dr$detect - 1.96 * dr$mc_se)
dr$hi <- pmin(1, dr$detect + 1.96 * dr$mc_se)

power_fig <- function(mode) {
  m <- ail_mode(mode)
  c_main <- ail_col(blue, mode)
  c_strict <- ail_mix(c_main, m$paper, if (mode == "dark") 0.6 else 0.45)
  c_dry <- ail_col(verm, mode)
  c_pl <- ail_col(green, mode)
  ref <- ail_mix(m$ink, m$paper, 0.5)
  main <- cu[cu$level == "per-test 5%", ]
  strict <- cu[cu$level != "per-test 5%", ]
  lab <- data.frame(panel = factor(unname(lev[1]), levels = lev), x = c(0.35, 5.5), y = c(0.74, 0.56),
                    label = c("5% per test", "5%/3, the\nstrictest\nRomano–Wolf\nstep"),
                    colour = c(c_main, c_strict))
  dlab <- data.frame(panel = factor(unname(lev[1]), levels = lev), x = 3.25, y = 0.27,
                     label = "dry run", colour = c_dry)
  plab <- data.frame(panel = factor(unname(lev[1]), levels = lev), x = 4.75, y = 0.17,
                     label = "planted in\nreal data", colour = c_pl)
  ggplot() +
    ail_margin(DELTA, mode, axis = "x") +
    geom_hline(yintercept = 0.8, colour = ref, linewidth = 0.3, linetype = "22") +
    geom_segment(data = md, aes(x = mde80_pp, xend = mde80_pp, y = 0, yend = 0.8),
                 colour = ref, linewidth = 0.3) +
    geom_line(data = strict, aes(theta_pp, power), colour = c_strict, linewidth = ail_lw(0.9)) +
    geom_line(data = main, aes(theta_pp, power), colour = c_main, linewidth = ail_lw(1.2)) +
    geom_linerange(data = dr, aes(x = theta_pp, ymin = lo, ymax = hi), colour = c_dry,
                   linewidth = ail_lw(1.4)) +
    geom_point(data = dr, aes(theta_pp, detect), shape = 21, size = 1.6, fill = m$paper,
               colour = c_dry, stroke = 0.9) +
    geom_text(data = lab, aes(x, y, label = label), colour = lab$colour, hjust = 0, vjust = 1,
              size = 8, size.unit = "pt", family = ail_font(), lineheight = 0.9) +
    geom_linerange(data = pl, aes(x = theta_pp + 0.25, ymin = lo, ymax = hi), colour = c_pl,
                   linewidth = ail_lw(1.4)) +
    geom_point(data = pl, aes(theta_pp + 0.25, detect), shape = 23, size = 1.6, fill = m$paper,
               colour = c_pl, stroke = 0.9) +
    geom_text(data = plab, aes(x, y, label = label), colour = plab$colour, hjust = 0, vjust = 1,
              size = 8, size.unit = "pt", family = ail_font(), lineheight = 0.9) +
    geom_text(data = dlab, aes(x, y, label = label), colour = dlab$colour, hjust = 0, size = 8,
              size.unit = "pt", family = ail_font()) +
    facet_wrap(~panel, ncol = 3) +
    coord_cartesian(xlim = c(0, 9), ylim = c(0, 1), expand = TRUE) +
    scale_x_continuous(breaks = seq(0, 9, 3)) +
    scale_y_continuous(breaks = c(0, 0.2, 0.4, 0.6, 0.8, 1),
                       labels = function(x) paste0(round(100 * x), "%")) +
    labs(title = "Paper 3: what size of change the study could detect",
         subtitle = "Probability of detecting a true post-2022 change, from each estimate's real standard error",
         x = "True change, pp per sd of exposure (either sign)", y = "Probability of detection",
         caption = cap(
           "Post-freeze and supplementary (rules 9, 10.1 and 10.2, added 2026-10-31). Curves: two-sided t-test, t(G − 1), from the real CR3 SE alone,",
           "never the estimate. Strong line: 5% per test; faint line: 5%/3, the strictest Romano–Wolf step. Dashed: 80%; vertical: MDE at 5% per test.",
           "Circles: detection (raw p < 0.05) in the stored dry-run replications, ± pooled, 95% Monte Carlo intervals; their SEs were simulated.",
           "Diamonds (shifted right): effects planted in the real outcomes, exposure permuted, 500 draws, raw p < 0.05, 95% MC intervals.",
           "Grey: changes smaller than Δ = 3 pp (prereg. §2). N 5,902 / 4,623 / 2,933 in 340 / 318 / 280 lost occupations.")) +
    theme_ailabor(mode) + theme(panel.spacing = unit(10, "pt"))
}

s <- ail_save(power_fig, "p3_power", out, height = 4.15)
cat(sprintf("%-22s %-6s pdf %5.0f KB  max marks %d\n", "p3_power", s$path, s$final_pdf_bytes / 1024,
            max(unlist(s$marks_per_layer))))
