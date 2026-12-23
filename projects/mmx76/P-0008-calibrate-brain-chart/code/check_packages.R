# Writes made-up calibration samples scored by gamlss2charts and ReForm, for check_packages.py. Usage: Rscript check_packages.R code_dir out_dir
a <- commandArgs(TRUE); source(file.path(a[1], "fit_charts.R")); source(file.path(a[1], "offset_guard.R")); stop_if_offsets_added(); suppressMessages({library(gamlss2charts); library(ReForm)}); set.seed(5)
for (fam in names(FAMS)) {
  S <- 40; site <- rep(1:S, each = 60); N <- length(site); age <- runif(N, 8, 60); sex <- rbinom(N, 1, .5)
  mu <- exp(1 - .004 * age + .05 * sex + rnorm(S, 0, .04)[site]); sg <- exp(-2.5 + .004 * age + rnorm(S, 0, .1)[site])
  d <- data.frame(y = if (fam == "GG") rGG(N, mu, sg, 1.5) else rBCT(N, mu, sg, .8, 12), age, sex = factor(sex), site = factor(site))
  tr <- droplevels(d[site <= 30, ]); b <- fit_one(tr, fam); out <- list()
  for (j in 1:100) {
    s <- sample(31:40, 1); n <- sample(c(10, 20, 30, 50), 1); x <- d[site == s, ][sample(60, n), ]; x$site <- factor("new")
    z <- try(predict_score(b, x, type = "quantile", rm.term = "site"), silent = TRUE); if (inherits(z, "try-error")) { cat("predict_score failed\n"); next }
    x0 <- x; x0$site <- tr$site[1]; out[[j]] <- data.frame(j, y = x$y, predict(b, newdata = x0, type = "parameter", terms = FIXED), z = as.numeric(z))
  }
  write.csv(do.call(rbind, out), file.path(a[2], paste0("oos_", fam, ".csv")), row.names = FALSE)
  # the same random-effect chart in the ReForm package, with the site term left out of its intervals
  ri <- refint(b); inner <- ri$get.ri; ri$get.ri <- function(newdata, ...) { newdata$site <- factor(levels(tr$site)[1], levels(tr$site)); inner(newdata, type = "parameter", terms = FIXED) }; r <- list()
  for (j in 1:100) { x <- d[site > 30, ][sample(600, sample(c(10, 39, 40, 80), 1)), ]; q <- suppressWarnings(reform(ri, x)); w <- ri$get.ri(x); r[[j]] <- data.frame(j, y = x$y, lower = w$lower, upper = w$upper, cl = q$cali[1], cu = q$cali[2]) }
  write.csv(do.call(rbind, r), file.path(a[2], paste0("reform_", fam, ".csv")), row.names = FALSE)
}
