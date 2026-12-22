# Two shifted sites (8% up, 10% down) in the training data of a BCT chart with no site term: rate at the other sites.
suppressMessages({library(gamlss2); library(gamlss.dist)}); source("charts.R"); MEASURES <- c("y1", "y2"); set.seed(20261222)
size <- c(300, 280, 250, 120, 700, 500, 400, 300, 110); study <- c(1, 1, 2, 3, 4, 5, 6, 7, 8); shift <- c(1, 1, 1, 1, 1, 1, 1, 1.08, .9)
s <- rep(1:9, size); n <- length(s); age <- pmin(80, 8 + rgamma(n, 3, .15)); sex <- factor(sample(c("female", "male"), n, TRUE))
y <- function(v) rBCTo(n, exp(-.002 * (age - 20)) * shift[s], v * exp(.004 * (age - 20)), .8, 12)
d <- data.frame(site = letters[s], study = study[s], age, sex, y1 = y(.06), y2 = y(.035))
old <- function(d, sites) run_charts(d, chart_families()["BCT"], sites = sites, fit = function(train, family, more = FALSE)
  gamlss2(y ~ s(age) + sex | s(age) + sex, data = train, family = family, trace = FALSE),
  limits = function(fit, x) { p <- predict(fit, newdata = x, type = "parameter"); sapply(c(.025, .975), function(q) family(fit)$quantile(par = p, p = rep(q, nrow(x)))) })
rate <- function(r) round(mean((r$below + r$above) / r$n), 4)
cat("shifted sites left out of the data:", rate(old(d[!d$site %in% c("h", "i"), ], letters[1:7])), " left in:", rate(old(d, letters[1:7])), "\n")
