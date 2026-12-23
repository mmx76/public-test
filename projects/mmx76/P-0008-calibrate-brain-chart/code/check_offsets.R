# A made-up new site with a known shift: does the site offset enter once? Usage: Rscript check_offsets.R code_dir out_dir [skip_guard]
a <- commandArgs(TRUE); suppressMessages({library(gamlss.dist); library(gamlss2); library(gamlss2charts)}); source(file.path(a[1], "offset_guard.R"))
if (length(a) < 3) stop_if_offsets_added(); source(file.path(a[1], "fit_charts.R")); SHIFT <- c(.10, .25)
for (fam in names(FAMS)) {
  set.seed(9); S <- 40; mk <- function(site, m, s) { N <- length(site); age <- runif(N, 8, 60); sex <- rbinom(N, 1, .5); mu <- exp(1 - .004 * age + .05 * sex + m); sg <- exp(-2.5 + .004 * age + s)
    data.frame(y = if (fam == "GG") rGG(N, mu, sg, 1.5) else rBCT(N, mu, sg, .8, 12), age, sex = factor(sex, 0:1), site) }
  st <- rep(1:S, each = 80); tr <- mk(factor(st), rnorm(S, 0, .04)[st], rnorm(S, 0, .1)[st]); b <- fit_one(tr, fam)
  new <- mk(factor(rep("new", 3000)), SHIFT[1], SHIFT[2]); test <- mk(factor(rep("new", 6000)), SHIFT[1], SHIFT[2])
  t0 <- test; t0$site <- tr$site[1]; p0 <- predict(b, newdata = t0, type = "parameter", terms = FIXED)
  p <- predict_score(b, test, refdata = new, type = "parameter", rm.term = "site"); z <- predict_score(b, test, refdata = new, type = "quantile", rm.term = "site")
  cat(sprintf("%s gamlss2charts: offset in log location %.3f, log scale %.3f (true %.2f, %.2f, relative to the chart); rate %.3f\n", fam, mean(log(p$mu / p0$mu)), mean(log(p$sigma / p0$sigma)), SHIFT[1], SHIFT[2], mean(abs(z) > qnorm(.975))))
  if (length(a) < 3) { n0 <- new; n0$site <- tr$site[1]; pn <- predict(b, newdata = n0, type = "parameter", terms = FIXED)
    write.csv(data.frame(set = rep(c("cal", "test"), c(3000, 6000)), y = c(new$y, test$y), rbind(pn, p0)), file.path(a[2], paste0("offset_", fam, ".csv")), row.names = FALSE) }
}
