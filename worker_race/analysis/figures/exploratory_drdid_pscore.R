# Paper 3, EXPLORATORY (author decision 2026-10-28): propensity-score overlap of the DRDID tercile
# contrasts by group x period (docs/figure_style.md). Presentation only: draws the tidy CSV that
# ailabor.analysis.p3_drdid_diag wrote (weighted share of each cell per 0.02 bin of DRDID's
# inverse-probability-tilting score, DWSUPPWT weights). Usage (repo root):
#   Rscript papers/p3_worker_race/analysis/figures/exploratory_drdid_pscore.R [data_dir] [out_dir]
source("R/figures/theme_ailabor.R")

args <- commandArgs(trailingOnly = TRUE)
data_dir <- if (length(args) >= 1) args[1] else "papers/p3_worker_race/figures/data"
out <- if (length(args) >= 2) args[2] else "papers/p3_worker_race/figures"
d <- utils::read.csv(file.path(data_dir, "exploratory_drdid_pscore.csv"))

cells <- c(treat_post = "treated, post", treat_pre = "treated, pre",
           cont_post = "comparison, post", cont_pre = "comparison, pre")
cols <- c(treat_post = "blue", treat_pre = "skyblue", cont_post = "vermillion", cont_pre = "orange")
outcomes <- c(employed = "H1 employed", rho = "H2 ρ (kept pace)", long_spell = "H3 long spell")
contrasts <- c(T2_vs_T1 = "middle vs bottom tercile", T3_vs_T1 = "top vs bottom tercile")
d$cell <- factor(d$cell, levels = names(cells))
d$outcome_l <- factor(outcomes[d$outcome], levels = outcomes)
d$contrast_l <- factor(contrasts[d$contrast], levels = contrasts)
# step outline: each bin drawn from its lower to its upper edge
steps <- do.call(rbind, lapply(split(d, list(d$contrast, d$outcome, d$cell), drop = TRUE), function(g) {
  g <- g[order(g$bin_lower), ]
  data.frame(contrast_l = g$contrast_l[1], outcome_l = g$outcome_l[1], cell = g$cell[1],
             x = c(rbind(g$bin_lower, g$bin_upper)), y = rep(100 * g$weighted_share, each = 2))
}))

build <- function(mode) {
  pal <- vapply(names(cols), function(k) ail_col(AIL_OKABE_ITO[[cols[[k]]]], mode), character(1))
  grey <- ail_mix(ail_mode(mode)$ink, ail_mode(mode)$paper, 0.35)
  lab <- data.frame(x = 0.62, y = c(15, 12.5, 10, 7.5), label = unname(cells), colour = pal,
                    contrast_l = factor(contrasts[[1]], levels = contrasts),
                    outcome_l = factor(outcomes[[1]], levels = outcomes))
  ggplot(steps, aes(x, y, colour = cell)) +
    geom_vline(xintercept = c(0.05, 0.95), colour = grey, linewidth = ail_lw(0.5),
               linetype = "dashed") +
    geom_path(linewidth = ail_lw(0.9)) +
    geom_text(data = lab, aes(x = x, y = y, label = label), colour = lab$colour, hjust = 0,
              size = 8, size.unit = "pt", family = ail_font(), inherit.aes = FALSE) +
    scale_colour_manual(values = pal, guide = "none") +
    scale_x_continuous(limits = c(0, 1), breaks = c(0, 0.05, 0.25, 0.5, 0.75, 0.95, 1),
                       labels = c("0", ".05", ".25", ".5", ".75", ".95", "1")) +
    facet_grid(contrast_l ~ outcome_l) +
    labs(title = "Paper 3 (exploratory): DRDID propensity scores by group and period",
         x = "Propensity score P(higher tercile | age, female, college, married)",
         y = "% of the cell (weighted), per 0.02 bin",
         caption = paste0("DRDID::drdid as run (repeated cross-sections, \"imp\", inverse-probability",
                          "-tilting score), DWSUPPWT weights.\nDashed: 0.05 and 0.95. Sample of the ",
                          "corrections run, rows with the outcome observed.")) +
    theme_ailabor(mode)
}

s <- ail_save(build, "p3_exploratory_drdid_pscore", out, height = 4.6)
