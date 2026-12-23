# Do gamlss and gamlss2 give the same chart? Compares the fits of fit_versions.R with each other and with the truth the
# data were made from. Every rate is exact: the true chance of falling outside the range, not a count of made-up people.
# Usage: Rscript checks/compare_versions.R folder_of_fits
library(chartlocal); ns <- asNamespace("chartlocal"); folder <- commandArgs(TRUE)[1]
source_lines <- readLines(file.path(dirname(sub("^--file=", "", grep("^--file=", commandArgs(), value = TRUE)[1])), "fit_versions.R"))
eval(parse(text = source_lines[grep("^TRUTH", source_lines) + 0:1]))
d <- do.call(rbind, lapply(list.files(folder, "csv$", full.names = TRUE), read.csv)); d$range <- NA
outside <- function(lo, hi, truth, family) ns$tails(lo, truth, family)$lower + ns$tails(hi, truth, family)$upper
one <- function(x) {
  family <- x$family[1]; par <- as.list(x[ns$NAMES[[family]]]); truth <- TRUTH(x$age, x$sex, family); set.seed(x$seed[1] + 1e6)
  none <- adjust_chart(family = family, method = "none"); r0 <- chart_interval(none, par); t0 <- chart_interval(none, truth); rate <- matrix(NA, 40, 3)
  for (s in 1:40) {                                            # new sites, the same ones for both packages
    a <- rnorm(1, 0, 0.05); b <- rnorm(1, 0, 0.1); here <- ns$shift(truth, a, b); rate[s, 1] <- mean(outside(r0$lower, r0$upper, here, family))
    k <- sample(nrow(x), 10); y <- ns$quantile_z(rnorm(10), lapply(here, `[`, k), family)
    for (m in 2:3) {
      f <- suppressWarnings(adjust_chart(y, lapply(par, `[`, k), family, c(x$sd_mu[1], x$sd_sigma[1]), c("eb", "adjusted")[m - 1])); r <- chart_interval(f, par)
      rate[s, m] <- mean(outside(r$lower, r$upper, here, family))
    }
  }
  data.frame(package = x$package[1], family, seed = x$seed[1], sd_mu = x$sd_mu[1], sd_sigma = x$sd_sigma[1], deviance = x$deviance[1], converged = x$converged[1], seconds = x$seconds[1],
             lower = 100 * mean(r0$lower / t0$lower - 1), upper = 100 * mean(r0$upper / t0$upper - 1), curve_mu = 100 * sqrt(mean(log(par$mu / truth$mu)^2)),
             curve_sigma = 100 * sqrt(mean(log(par$sigma / truth$sigma)^2)), unadjusted = 100 * mean(rate[, 1]), eb10 = 100 * mean(rate[, 2]), adjusted10 = 100 * mean(rate[, 3]))
}
r <- do.call(rbind, parallel::mclapply(split(d, paste(d$package, d$family, d$seed)), one, mc.cores = 2))
old <- subset(r, package == "gamlss"); z <- stats::qnorm(c(0.025, 0.5, 0.975))
for (new in setdiff(unique(r$package), "gamlss")) for (fam in c("GG", "BCT")) {
  m <- merge(subset(old, family == fam), subset(r, package == new & family == fam), by = "seed", suffixes = c(".old", ".new"))
  cat("\n", fam, ": gamlss against ", new, ", ", nrow(m), " data sets, converged ", sum(m$converged.old), " and ", sum(m$converged.new), "\n", sep = "")
  print(do.call(rbind, lapply(c("sd_mu", "sd_sigma", "curve_mu", "curve_sigma", "unadjusted", "eb10", "adjusted10", "seconds"), function(v) {
    x <- m[[paste0(v, ".old")]]; y <- m[[paste0(v, ".new")]]
    data.frame(what = v, gamlss = mean(x), other = mean(y), difference = mean(y - x), se = sd(y - x) / sqrt(nrow(m)), largest = max(abs(y - x))) })), digits = 3, row.names = FALSE)
  pair <- function(p) lapply(m$seed, function(s) { x <- d[d$package == p & d$family == fam & d$seed == s, ]; x[order(x$age, x$sex), ] })
  A <- pair("gamlss"); B <- pair(new); y <- NULL
  gap <- mapply(function(a, b) { pa <- as.list(a[ns$NAMES[[fam]]]); pb <- as.list(b[ns$NAMES[[fam]]])
    c(vapply(z, function(q) mean(abs(ns$zscore(ns$quantile_z(q, pa, fam), pb, fam) - q)), 0), 100 * mean(outside(ns$quantile_z(z[1], pa, fam), ns$quantile_z(z[3], pa, fam), pb, fam))) }, A, B)
  cat("average gap in z-score between the two charts at the 2.5th, 50th and 97.5th centile:", round(rowMeans(gap)[1:3], 3), "\n")
  cat("share outside the gamlss chart's 95% range according to the other chart: mean", round(mean(gap[4, ]), 2), "range", round(range(gap[4, ]), 2), "\n")
}
