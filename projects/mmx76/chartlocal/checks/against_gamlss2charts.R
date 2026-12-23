# Does method "plain" give the scores of gamlss2charts? Charts fitted to made-up people, 24 made-up local samples of 8 to 40
# people each, and the largest gap in z-score. One package per run, because gamlss and gamlss2 mask each other.
# Needs gamlss2 at commit f34c742: later versions make gamlss2charts 0.1.1 count offsets twice.
# Usage: Rscript checks/against_gamlss2charts.R gamlss|gamlss2
from <- commandArgs(TRUE)[1]; suppressMessages({library(from, character.only = TRUE); library(chartlocal)}); ns <- asNamespace("chartlocal")
set.seed(3); site <- rep(1:20, each = 40); n <- length(site); age <- runif(n, 8, 60); sex <- rbinom(n, 1, 0.5)
mu <- exp(1 - 0.004 * age + 0.05 * sex + rnorm(20, 0, 0.05)[site]); sigma <- exp(-2.5 + 0.004 * age + rnorm(20, 0, 0.1)[site])
d <- data.frame(y = ns$quantile_z(rnorm(n), list(mu = mu, sigma = sigma, nu = rep(0.8, n), tau = rep(12, n)), "BCT"), age, sex = factor(sex), site = factor(site))
FAMILIES <- list(GG = GG, BCT = BCTo, `BCT, identity link` = BCT, BCCG = BCCGo)
charts <- lapply(FAMILIES, function(F) if (from == "gamlss") gamlss(y ~ pb(age) + sex + random(site), ~ pb(age) + sex + random(site), data = d, family = F, trace = FALSE)
                 else gamlss2(y ~ s(age) + sex + s(site, bs = "re") | s(age) + sex + s(site, bs = "re"), data = d, family = F, trace = FALSE))
suppressMessages(library(gamlss2charts)); if ("offset" %in% all.names(body(getS3method("predict", "gamlss2")))) warning("this gamlss2 may add offsets in predict()")
for (name in names(charts)) {
  b <- charts[[name]]; gap <- NULL
  for (k in 1:24) {
    m <- c(8, 20, 40)[1 + k %% 3]; new <- data.frame(age = runif(m, 10, 58), sex = factor(rbinom(m, 1, 0.5), levels = 0:1), site = factor("new"))
    p <- chart_params(b, new); family <- attr(p, "family"); here <- ns$shift(ns$clean(p, family), 0.08, 0.15); new$y <- ns$quantile_z(rnorm(m), here, family)
    invisible(capture.output(old <- suppressWarnings(predict_score(b, new, type = "quantile", rm.term = "site", which.params = c("mu", "sigma")))))
    now <- chart_score(suppressWarnings(adjust_chart(new$y, p, family, method = "plain", mu_link = attr(p, "mu_link"))), new$y, p)$z
    gap <- c(gap, max(abs(as.numeric(old) - now)))
  }
  cat(from, name, ": largest gap in z-score", signif(max(gap), 2), "\n")
}
