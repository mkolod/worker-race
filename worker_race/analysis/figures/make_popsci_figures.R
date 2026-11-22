# Paper 3, plain-language version: two simple figures (docs/figure_style.md). Presentation only:
# draws popsci_headline.csv and popsci_power.csv written by make_inputs.py from the stored record.
# Usage (repo root): Rscript papers/p3_worker_race/analysis/figures/make_popsci_figures.R [data_dir] [out_dir]
source("R/figures/theme_ailabor.R")

args <- commandArgs(trailingOnly = TRUE)
data_dir <- if (length(args) >= 1) args[1] else "papers/p3_worker_race/figures/data"
out <- if (length(args) >= 2) args[2] else "papers/p3_worker_race/figures"
blue <- AIL_OKABE_ITO[["blue"]]
rd <- function(f) utils::read.csv(file.path(data_dir, f), check.names = FALSE, encoding = "UTF-8")
fmt <- function(x) sub("^-", "−", formatC(x, format = "f", digits = 1))
ink_mix <- function(mode, w) ail_mix(ail_mode(mode)$ink, ail_mode(mode)$paper, w)

h <- rd("popsci_headline.csv")
h$y <- factor(h$label, levels = rev(h$label))
h$txt <- sprintf("%s  (range %s to %s)", fmt(h$estimate), fmt(h$`lower_0.95`), fmt(h$`upper_0.95`))
headline <- function(mode) {
  col <- ail_col(blue, mode)
  ggplot(h) +
    annotate("rect", xmin = -3, xmax = 3, ymin = -Inf, ymax = Inf, fill = ink_mix(mode, 0.09)) +
    geom_vline(xintercept = 0, colour = ink_mix(mode, 0.5), linewidth = 0.3) +
    geom_linerange(aes(y = y, xmin = `lower_0.95`, xmax = `upper_0.95`), colour = col,
                   linewidth = ail_lw(2.2)) +
    geom_point(aes(y = y, x = estimate), shape = 21, size = 2.2, fill = ail_mode(mode)$paper,
               colour = col, stroke = 0.9) +
    geom_text(aes(y = y, x = 6.6, label = txt), hjust = 1, vjust = -1.1, size = 9 / ggplot2::.pt,
              colour = ail_mode(mode)$ink, family = ail_font()) +
    scale_x_continuous(limits = c(-7, 7), breaks = seq(-6, 6, 2)) +
    scale_y_discrete(labels = function(x) sub(", among", ",\namong", x, fixed = TRUE)) +
    labs(title = "How the recovery gap changed from 2015–19 to 2023–25 job losses",
         subtitle = "per 100 workers, for a one-standard-deviation difference in the lost jobs' AI exposure",
         x = "Change per 100 workers (left of 0 = worse recovery)", y = NULL,
         caption = paste("Dot: best estimate. Line: 95% uncertainty range under the study's assumptions.",
                         "Grey: ±3 in 100, the size the author chose in advance as mattering.",
                         "A large step = one standard deviation on the study's exposure scale.", sep = "\n")) +
    theme_ailabor(mode) + theme(panel.grid.major.y = element_blank())
}

pw <- rd("popsci_power.csv")
labs_y <- unique(pw$label)
pw$yn <- (length(labs_y) + 1 - match(pw$label, labs_y)) + ifelse(pw$size == "6 in 100", 0.17, -0.17)
power <- function(mode) {
  cols <- c(`3 in 100` = ail_col(AIL_OKABE_ITO[["vermillion"]], mode), `6 in 100` = ail_col(blue, mode))
  ggplot(pw, aes(y = yn, x = power, colour = size)) +
    geom_segment(aes(x = 0, xend = power, yend = yn), linewidth = ail_lw(1.2)) +
    geom_point(size = 2.2) +
    geom_text(aes(label = sprintf("%.0f%% (a true setback of %s)", power, size)), hjust = -0.08,
              size = 9 / ggplot2::.pt, family = ail_font(), show.legend = FALSE) +
    scale_colour_manual(values = cols, guide = "none") +
    scale_y_continuous(breaks = rev(seq_along(labs_y)), labels = labs_y, expand = expansion(add = 0.4)) +
    scale_x_continuous(limits = c(0, 160), breaks = seq(0, 100, 25)) +
    labs(title = "How often the study would spot a true setback",
         x = "Chance of spotting it (%)", y = NULL,
         caption = paste("For a large step up in AI exposure; one test per outcome, at the study's precision.",
                         "A study can miss even a setback it usually spots.", sep = "\n")) +
    theme_ailabor(mode) + theme(panel.grid.major.y = element_blank())
}

for (nm in c("p3_popsci_headline", "p3_popsci_power")) {
  f <- if (nm == "p3_popsci_headline") headline else power
  s <- ail_save(f, nm, out, height = 2.8)
  cat(sprintf("%-22s %-6s pdf %5.0f KB\n", nm, s$path, s$final_pdf_bytes / 1024))
}
