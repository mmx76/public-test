# Manuscript figures for P-0001, drawn with ggplot2 from the committed summary tables.
# Usage: Rscript figures.R RESULTS_DIR FIGURES_DIR
suppressPackageStartupMessages(library(ggplot2))
args <- commandArgs(trailingOnly = TRUE)
res <- args[1]; out <- args[2]
dir.create(out, showWarnings = FALSE, recursive = TRUE)

# One Okabe-Ito colour per method, the same in every figure.
labels <- c(none = "No harmonization (site in model)",
            prot = "ComBat, outcome protected",
            ctrl = "Controls-only ComBat, then predict",
            omit = "ComBat, outcome left out",
            prots = "Protected, site in model",
            ctrls = "Controls-only, site in model")
cols <- setNames(c("#000000", "#D55E00", "#0072B2", "#009E73", "#E69F00", "#56B4E9"), labels)
key <- c(A0 = "none", B0 = "none", A1 = "prot", B1 = "prot", A2 = "ctrl", A3 = "omit", B3 = "omit",
         A1s = "prots", B1s = "prots", A2s = "ctrls")
lab <- function(d) {
  d$Method <- factor(labels[key[d$method]], levels = labels)
  d$Outcome <- factor(ifelse(d$outcome == "case", "Case-control status (imbalance d)",
                             "Continuous outcome (site difference c)"),
                      levels = c("Case-control status (imbalance d)", "Continuous outcome (site difference c)"))
  d
}
cutoffs <- list(
  geom_hline(yintercept = 0.05, linetype = "dashed", colour = "grey45"),
  geom_hline(yintercept = 0.10, linetype = "dotted", colour = "grey20"))
style <- theme_bw(base_size = 11) + theme(legend.position = "bottom", legend.title = element_blank(),
                                          panel.grid.minor = element_blank(), strip.background = element_rect(fill = "grey95"))
guide <- guides(colour = guide_legend(nrow = 2))

perm <- lab(subset(read.delim(file.path(res, "permutation_fpr.tsv")), outcome %in% c("case", "cont")))
main <- subset(perm, method %in% c("A0", "A1", "A2", "A3", "B0", "B1", "B3"))
p1 <- ggplot(main, aes(level, fpr, colour = Method)) + cutoffs +
  geom_line(linewidth = 0.7) + geom_point(size = 1.8) +
  geom_errorbar(aes(ymin = lo, ymax = hi), width = 0.06) +
  facet_wrap(~Outcome, scales = "free_x") +
  scale_colour_manual(values = cols, drop = TRUE) +
  scale_y_continuous(labels = function(x) paste0(100 * x, "%")) +
  labs(x = "Imbalance across sites", y = "False positive rate (p < 0.05)") + style + guide
ggsave(file.path(out, "fig1-permutation.png"), p1, width = 8, height = 4.4, dpi = 200)

sim <- lab(read.delim(file.path(res, "simulation_fpr.tsv")))
sim <- subset(sim, sample == "full" & method %in% c("A0", "A1", "A2", "A3", "B0", "B1", "B3"))
sim$Short <- factor(ifelse(sim$outcome == "case", "Case-control (d)", "Continuous (c)"))
sim$Sites <- factor(paste0("Site effects x ", sim$site_multiplier),
                    levels = paste0("Site effects x ", c(0, 0.5, 1, 2)))
p2 <- ggplot(sim, aes(level, fpr, colour = Method)) + cutoffs +
  geom_line(linewidth = 0.6) + geom_point(size = 1.4) +
  facet_grid(Short ~ Sites) +
  scale_colour_manual(values = cols, drop = TRUE) +
  scale_y_continuous(labels = function(x) paste0(100 * x, "%")) +
  labs(x = "Imbalance across sites (d or c)", y = "False positive rate (p < 0.05)") + style + guide
ggsave(file.path(out, "fig2-simulation.png"), p2, width = 9, height = 5.6, dpi = 200)

site <- subset(perm, method %in% c("A0", "A1", "A2", "A1s", "A2s", "B0", "B1", "B1s"))
p3 <- ggplot(site, aes(level, fpr, colour = Method)) + cutoffs +
  geom_line(linewidth = 0.7) + geom_point(size = 1.8) +
  geom_errorbar(aes(ymin = lo, ymax = hi), width = 0.06) +
  facet_wrap(~Outcome, scales = "free_x") +
  scale_colour_manual(values = cols, drop = TRUE) +
  scale_y_continuous(labels = function(x) paste0(100 * x, "%")) +
  labs(x = "Imbalance across sites", y = "False positive rate (p < 0.05)") + style + guide
ggsave(file.path(out, "fig3-site-in-model.png"), p3, width = 8, height = 4.4, dpi = 200)

# Exploratory: observed false positive rate against the closed-form prediction (formula_check.py).
fc_path <- file.path(res, "formula_check.tsv")
if (file.exists(fc_path)) {
  fc <- read.delim(fc_path)
  fc$Method <- factor(labels[key[fc$method]], levels = labels)
  fc$Outcome <- factor(c(case = "Case-control status", cont = "Continuous outcome",
                         pfactor = "p-factor (shuffled within site)")[fc$outcome],
                       levels = c("Case-control status", "Continuous outcome", "p-factor (shuffled within site)"))
  fc$Panel <- factor(ifelse(fc$group == "permutation", "Permutation (RBC)",
                            sub("simulation, site effects x ", "Simulation, site effects x ", fc$group)),
                     levels = c("Permutation (RBC)", paste0("Simulation, site effects x ", c("0.0", "0.5", "1.0", "2.0"))))
  lim <- c(0, max(c(fc$predicted, fc$observed_hi)) * 1.02)
  p4 <- ggplot(fc, aes(predicted, observed, colour = Method, shape = Outcome)) +
    geom_abline(slope = 1, intercept = 0, colour = "grey45") +
    geom_errorbar(aes(ymin = observed_lo, ymax = observed_hi), width = 0, alpha = 0.6) +
    geom_point(size = 1.8) +
    facet_wrap(~Panel, nrow = 1) + coord_equal(xlim = lim, ylim = lim) +
    scale_colour_manual(values = cols, drop = TRUE) +
    scale_shape_manual(values = c(16, 17, 15)) +
    scale_x_continuous(labels = function(x) paste0(100 * x, "%")) +
    scale_y_continuous(labels = function(x) paste0(100 * x, "%")) +
    labs(x = "Predicted false positive rate", y = "Observed false positive rate") +
    style + guides(colour = guide_legend(nrow = 2), shape = guide_legend(nrow = 3))
  ggsave(file.path(out, "fig4-predicted-vs-observed.png"), p4, width = 11, height = 4.2, dpi = 200)
}

# ABIDE I and II (AMENDMENT-2026-12-21-abide.md): randomly drawn case status (false positives)
# and the real diagnosis subsampled to the same imbalance (rejection rates, exploratory).
ab_path <- file.path(res, "abide_fpr.tsv")
if (file.exists(ab_path)) {
  ab <- read.delim(ab_path)
  ab <- subset(ab, design %in% c("random", "real_subsample") & method %in% c("A0", "A1", "A2", "A3", "A1s", "A2s"))
  ab$Method <- factor(labels[key[ab$method]], levels = labels)
  ab$Design <- factor(ifelse(ab$design == "random",
                             "Randomly drawn case status:\nfalse positive rate",
                             "Real diagnosis, subsampled:\nrejection rate (exploratory)"),
                      levels = c("Randomly drawn case status:\nfalse positive rate",
                                 "Real diagnosis, subsampled:\nrejection rate (exploratory)"))
  p5 <- ggplot(ab, aes(level, fpr, colour = Method)) + cutoffs +
    geom_line(linewidth = 0.7) + geom_point(size = 1.8) +
    geom_errorbar(aes(ymin = lo, ymax = hi), width = 0.06) +
    facet_wrap(~Design) +
    scale_colour_manual(values = cols, drop = TRUE) +
    scale_y_continuous(labels = function(x) paste0(100 * x, "%")) +
    labs(x = "Imbalance across sites (d)", y = "Proportion of tests with p < 0.05") + style + guide
  ggsave(file.path(out, "fig5-abide.png"), p5, width = 8, height = 4.6, dpi = 200)
}
