# The same made-up reference data fitted with gamlss or gamlss2, for compare_versions.R. One package per run, because each
# masks functions of the other. Usage: Rscript checks/fit_versions.R gamlss|gamlss2 out_folder first_seed last_seed
a <- commandArgs(TRUE); suppressMessages({library(a[1], character.only = TRUE); library(chartlocal)}); q <- chartlocal:::quantile_z
TRUTH <- function(age, sex, family) c(list(mu = exp(0.9 + 0.25 * sin(age / 22) - 0.004 * age + 0.05 * sex), sigma = exp(-2.5 + 0.006 * age)),
                                      if (family == "GG") list(nu = rep(1.2, length(age))) else list(nu = rep(0.8, length(age)), tau = rep(10, length(age))))
GRID <- expand.grid(age = seq(10, 60, 2.5), sex = 0:1)
for (seed in as.integer(a[3]):as.integer(a[4])) for (family in c("GG", "BCT")) {
  set.seed(seed); size <- sample(20:60, 30, TRUE); site <- rep(1:30, size); n <- length(site); age <- runif(n, 8, 62); sex <- rbinom(n, 1, 0.5)
  p <- TRUTH(age, sex, family); p$mu <- p$mu * exp(rnorm(30, 0, 0.05)[site]); p$sigma <- p$sigma * exp(rnorm(30, 0, 0.1)[site])
  d <- data.frame(y = q(rnorm(n), p, family), age, sex = factor(sex), site = factor(site)); start <- proc.time()[[3]]
  f <- if (a[1] == "gamlss") gamlss(y ~ pb(age) + sex + random(site), ~ pb(age) + sex + random(site), data = d, trace = FALSE,
                                    family = if (family == "GG") GG else BCTo, control = gamlss.control(n.cyc = 200, trace = FALSE))
       else gamlss2(y ~ s(age) + sex + s(site, bs = "re") | s(age) + sex + s(site, bs = "re"), data = d, family = if (family == "GG") GG else BCTo, trace = FALSE)
  ok <- if (a[1] == "gamlss") f$converged else f$iterations < 100; sd <- chart_site_sd(f)
  out <- cbind(package = a[1], family, seed, GRID, chart_params(f, transform(GRID, sex = factor(sex))), sd_mu = sd[["mu"]], sd_sigma = sd[["sigma"]],
               deviance = -2 * as.numeric(logLik(f)), converged = ok, seconds = proc.time()[[3]] - start)
  if (family == "GG") out$tau <- NA
  file <- file.path(a[2], paste0(a[1], "-", family, "-", seed, ".csv")); write.csv(out, file, row.names = FALSE)
}
