# Runs charts.R with gamlss2 itself on made-up sites whose true rates are known. No real data.
# Every site has its own offset in log location and log scale. A held-out site's true rate is worked out from its
# offsets, measured from the average of the sites its chart was fitted on, which is what a site effect of zero means.
# Measures 1 and 2 come from a Box-Cox t, measure 3 from a generalized gamma; both families are fitted to all three.
# Usage: Rscript test_gamlss2.R counts.tsv
suppressMessages({library(gamlss2); library(gamlss.dist)}); source("charts.R"); a <- commandArgs(TRUE); set.seed(20261222)

# 1. The site effect enters a prediction once, and the interval for a new site leaves it out completely.
n <- 1500; e <- data.frame(age = runif(n, 8, 80), sex = factor(sample(c("female", "male"), n, TRUE)), site = factor(sample(letters[1:12], n, TRUE)))
e$y <- rBCTo(n, exp(.1 - .003 * e$age + rnorm(12, 0, .05)[e$site]), exp(-2.8 + rnorm(12, 0, .1)[e$site]), .8, 12)
m <- fit_chart(e, chart_families()$BCT); full <- predict(m, type = "link", newdata = e); fix <- predict(m, type = "link", newdata = e, terms = FIXED)
for (p in c("mu", "sigma")) { u <- m$fitted.specials[[p]]; u <- u[[grep("site", names(u))]]$coefficients
  stopifnot(max(abs(full[[p]] - fix[[p]] - u[as.integer(e$site)])) < 1e-8, sd(u) > 0) }
other <- e; other$site <- rev(e$site); stopifnot(identical(chart_limits(m, e), chart_limits(m, other)))
# How this gamlss2 treats a formula offset in predict(): 0 at f34c742, 0.3 (once) from October 2026 on. charts.R uses none.
e$o <- .3; w <- gamlss2(y ~ age + offset(o) | 1, data = e, family = chart_families()$BCT, trace = FALSE)
b <- predict(w, newdata = transform(e, o = 0), type = "link", parameter = "mu"); d1 <- predict(w, newdata = e, type = "link", parameter = "mu")
cat("gamlss2", as.character(packageVersion("gamlss2")), "adds an offset of 0.3 as", round(mean(unlist(d1) - unlist(b)), 6), "\n")
cat("site effect enters once: passed\n")

# 2. Rates at held-out sites
S <- data.frame(site = sprintf("s%02d", 1:32), study = rep(1:10, c(8, 6, 6, 5, 2, 1, 1, 1, 1, 1)))
S$n <- c(rep(c(110, 40, 30, 60), length.out = 25), 300, 280, 400, 260, 240, 150, 60); S$b <- rnorm(32, 0, 1); S$g <- rnorm(32, 0, 1)
sd_b <- c(cortical_gmv = .04, mean_thickness = .03, rh_entorhinal_thickness = .03); sd_g <- .08
M <- list(cortical_gmv = c(5.6e5, -.004, .05, .09), mean_thickness = c(2.75, -.002, 0, .035), rh_entorhinal_thickness = c(3.5, -.002, 0, .09))
par <- function(m, x, b = 0, g = 0) { v <- M[[m]]; list(mu = v[1] * exp(v[2] * (x$age - 20) + v[3] * (x$sex == "male") + b), sigma = v[4] * exp(.004 * (x$age - 20) + g)) }
gg <- function(m) m == "rh_entorhinal_thickness"
draw <- function(m, x, b, g) { p <- par(m, x, b, g); if (gg(m)) rGG(nrow(x), p$mu, p$sigma, 1.5) else rBCTo(nrow(x), p$mu, p$sigma, .8, 12) }
truth <- function(m, x, b, g) { p <- par(m, x); q <- par(m, x, b, g); f <- function(u) if (gg(m)) pGG(qGG(u, p$mu, p$sigma, 1.5), q$mu, q$sigma, 1.5)
  else pBCTo(qBCTo(u, p$mu, p$sigma, .8, 12), q$mu, q$sigma, .8, 12); mean(f(.025) + 1 - f(.975)) }
d <- do.call(rbind, lapply(seq_len(nrow(S)), function(i) { k <- S$n[i]; x <- data.frame(id = paste0(S$site[i], "_", seq_len(k)), site = S$site[i], study = S$study[i],
  age = if (i %% 3) pmin(80, 8 + rgamma(k, 3, .15)) else runif(k, 18, 82), sex = sample(c("female", "male"), k, TRUE))
  for (m in MEASURES) x[[m]] <- draw(m, x, S$b[i] * sd_b[[m]], S$g[i] * sd_g); x }))
t0 <- proc.time()[3]; r <- run_charts(d, chart_families())
cat(nrow(r), "charts in", round(proc.time()[3] - t0), "seconds,", sum(grepl("^failed", r$note)), "failed,", sum(nzchar(r$note)), "with a note\n")
rate <- function(r) (r$below + r$above) / r$n
r$total <- rate(r); r$true <- mapply(function(s, m) { i <- match(s, S$site); k <- S$study != S$study[i]
  truth(m, d[d$site == s, ], (S$b[i] - mean(S$b[k])) * sd_b[[m]], (S$g[i] - mean(S$g[k])) * sd_g) }, r$site, r$measure)
r$z <- (r$total - r$true) / sqrt(r$true * (1 - r$true) / r$n)
no_term <- run_charts(d, chart_families()["BCT"], fit = function(train, family, more = FALSE)
  gamlss2(y ~ s(age) + sex | s(age) + sex, data = train, family = family, trace = FALSE),
  limits = function(fit, x) { p <- predict(fit, newdata = x, type = "parameter"); sapply(c(.025, .975), function(q) family(fit)$quantile(par = p, p = rep(q, nrow(x)))) })
show <- aggregate(cbind(true, total) ~ measure + family, r, mean); show[3:4] <- round(show[3:4], 3); print(show, row.names = FALSE)
no_term$total <- rate(no_term); cat("the same sites under BCT charts with no site term:", paste(MEASURES, round(tapply(no_term$total, no_term$measure, mean)[MEASURES], 3)), "\n")
cat("correlation of estimated with true rates:", round(cor(r$total, r$true), 3), " sites:", length(unique(r$site)), "\n")
write.table(r[, c("site", "measure", "family", "n_site", "n_train", "n", "below", "above", "note")], a[1], sep = "\t", row.names = FALSE, quote = FALSE)
stopifnot(!any(grepl("^failed", r$note)), abs(mean(r$total) - mean(r$true)) < .02, cor(r$total, r$true) > .9)
cat("gamlss2 chart checks passed\n")
