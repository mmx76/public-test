# Which charts needed the second fit, and whether that one converged (plan, section 4). Same fits as fit_charts.R; reads no rate.
# Usage: Rscript check_convergence.R people.csv measures.txt result.csv cores
suppressMessages({library(gamlss.dist); library(gamlss2); library(parallel)}); source("fit_charts.R")
a <- commandArgs(TRUE); d <- read.csv(a[1]); ms <- readLines(a[2]); d$sex <- factor(d$sex); d$site <- factor(d$site)
g <- expand.grid(m = ms, f = names(FAMS), k = sort(unique(d$fold)), stringsAsFactors = FALSE)
r <- mclapply(seq_len(nrow(g)), mc.cores = as.integer(a[4]), mc.preschedule = FALSE, function(i) {
  tr <- droplevels(d[d$fold != g$k[i], ]); tr$y <- tr[[g$m[i]]] / mean(tr[[g$m[i]]]); b <- try(fit_one(tr, g$f[i]), silent = TRUE); i1 <- if (inherits(b, "try-error")) NA else b$iterations; i2 <- NA
  if (is.na(i1) || i1 >= 100) { b <- try(fit_one(tr, g$f[i], TRUE), silent = TRUE); i2 <- if (inherits(b, "try-error")) Inf else b$iterations }
  c(i1, i2) })
g$first <- vapply(r, `[`, 0, 1); g$second <- vapply(r, `[`, 0, 2); write.csv(g, a[3], row.names = FALSE)
cat("fits", nrow(g), "; second fit needed", sum(is.na(g$first) | g$first >= 100), "; not converged after it", sum(!is.na(g$second) & g$second >= 500), "\n"); print(summary(g$first)); print(table(g$f, g$first >= 100))
