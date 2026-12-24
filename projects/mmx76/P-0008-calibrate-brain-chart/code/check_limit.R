# How many charts stopped at gamlss2's step limit, and those charts refitted with more steps (added 23 December 2026).
# fit_charts.R took the default limit to be 100 steps, but it is 20 in the version used, so its test for convergence never failed.
# Usage: Rscript check_limit.R people.csv measures.txt out_dir cores. Resumable. out_dir is outside the repository: it gets a steps file per chart, and the refitted charts in out_dir/charts.
suppressMessages({library(gamlss.dist); library(gamlss2); library(parallel)}); source("fit_charts.R")
LIMIT <- 20; a <- commandArgs(TRUE); d <- read.csv(a[1]); ms <- readLines(a[2]); d$sex <- factor(d$sex); d$site <- factor(d$site); o <- a[3]
for (x in c("steps", "charts")) dir.create(file.path(o, x), recursive = TRUE, showWarnings = FALSE)
g <- expand.grid(m = ms, f = names(FAMS), k = sort(unique(d$fold)), stringsAsFactors = FALSE)
r <- mclapply(seq_len(nrow(g)), mc.cores = as.integer(a[4]), mc.preschedule = FALSE, function(i) {
  m <- g$m[i]; fam <- g$f[i]; k <- g$k[i]; n <- sprintf("%s.%s.%d.csv", m, fam, k); if (file.exists(file.path(o, "steps", n))) return("done")
  tr <- droplevels(d[d$fold != k, ]); s <- mean(tr[[m]]); tr$y <- tr[[m]] / s; b <- fit_one(tr, fam); e <- data.frame(measure = m, family = fam, fold = k, steps = b$iterations, deviance = -2 * b$logLik, steps_more = NA, deviance_more = NA)
  if (b$iterations >= LIMIT) {
    b <- try(fit_one(tr, fam, TRUE), silent = TRUE); if (inherits(b, "try-error")) e$steps_more <- Inf else {
      e$steps_more <- b$iterations; e$deviance_more <- -2 * b$logLik
      te <- d[d$fold == k, ]; q <- quantile(tr$age, c(.01, .99)); te <- te[te$age >= q[1] & te$age <= q[2], ]; te$site <- tr$site[1]
      p <- predict(b, newdata = te, type = "parameter", terms = FIXED); write.csv(data.frame(id = te$id, y = te[[m]] / s, p, sd_mu = site_sd(b, "mu"), sd_sigma = site_sd(b, "sigma")), file.path(o, "charts", n), row.names = FALSE) } }
  write.csv(e, file.path(o, "steps", n), row.names = FALSE); "ok" })
print(table(unlist(r))); z <- do.call(rbind, lapply(list.files(file.path(o, "steps"), full.names = TRUE), read.csv))
print(table(z$family, z$steps >= LIMIT)); print(summary(z$steps_more))
