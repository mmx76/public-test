chart <- list(mu = 2.5, sigma = 0.08, nu = 1.2)
prior <- c(0.05, 0.1)
site <- function(seed, n, a = 0, b = 0) { set.seed(seed); quantile_z(rnorm(n), shift(lapply(chart, rep, n), a, b), "GG") }

test_that("the shared cases give the same numbers as the Python version", {
  cases <- read.csv(test_path("synthetic", "cases.csv")); people <- read.csv(test_path("synthetic", "people.csv"))
  for (i in seq_len(nrow(cases))) {
    c <- cases[i, ]; p <- people[people$case == c$case, ]; k <- seq_len(c$n)
    par <- p[NAMES[[c$family]]]; sd <- if (c$method == "eb") c(c$sd_mu, c$sd_sigma)
    a <- suppressWarnings(adjust_chart(p$y[k], par[k, ], c$family, sd, c$method, c$level, mu_link = c$mu_link))
    for (f in c("mu_shift", "sigma_shift", "cutoff", if (!is.na(c$loglik)) "loglik"))
      expect_lt(abs(a[[f]] - c[[f]]), 1e-8 * max(1, abs(c[[f]])), label = paste("case", c$case, f))
    s <- chart_score(a, p$y, par); r <- chart_interval(a, par); at <- site_params(a, par)
    expect_equal(cbind(s$centile, s$z, r$lower, r$upper, at$mu, at$sigma),
                 unname(as.matrix(p[c("centile", "z", "lower", "upper", "site_mu", "site_sigma")])), tolerance = 1e-7, ignore_attr = TRUE)
    expect_identical(s$flagged, p$flagged == 1)
  }
})

test_that("the distributions match gamlss.dist", {
  skip_if_not_installed("gamlss.dist")
  y <- seq(1.7, 3.6, length.out = 25)
  for (nu in c(1.4, -0.9, 0.1)) {
    p <- list(mu = 2.5, sigma = 0.11, nu = nu)
    expect_equal(tails(y, p, "GG")$lower, gamlss.dist::pGG(y, 2.5, 0.11, nu), tolerance = 1e-10)
    expect_equal(quantile_z(qnorm(c(0.025, 0.5, 0.9)), p, "GG"), gamlss.dist::qGG(c(0.025, 0.5, 0.9), 2.5, 0.11, nu), tolerance = 1e-9)
    expect_equal(loglik(y, lapply(p, rep, 25), "GG", 0, 0, derivatives = FALSE), sum(gamlss.dist::dGG(y, 2.5, 0.11, nu, log = TRUE)), tolerance = 1e-10)
    b <- c(p, tau = 7)
    expect_equal(tails(y, b, "BCT")$lower, gamlss.dist::pBCT(y, 2.5, 0.11, nu, 7), tolerance = 1e-10)
    expect_equal(quantile_z(qnorm(c(0.025, 0.5, 0.9)), b, "BCT"), gamlss.dist::qBCT(c(0.025, 0.5, 0.9), 2.5, 0.11, nu, 7), tolerance = 1e-9)
    expect_equal(loglik(y, lapply(b, rep, 25), "BCT", 0, 0, derivatives = FALSE), sum(gamlss.dist::dBCT(y, 2.5, 0.11, nu, 7, log = TRUE)), tolerance = 1e-10)
    b$tau <- Inf
    expect_equal(tails(y, b, "BCCG")$lower, gamlss.dist::pBCCG(y, 2.5, 0.11, nu), tolerance = 1e-10)
    expect_equal(loglik(y, lapply(b, rep, 25), "BCCG", 0, 0, derivatives = FALSE), sum(gamlss.dist::dBCCG(y, 2.5, 0.11, nu, log = TRUE)), tolerance = 1e-10)
  }
})

test_that("a known site shift is recovered once", {
  y <- site(2, 20000, 0.10, 0.25); a <- adjust_chart(y, chart, "GG", method = "plain")
  expect_lt(abs(a$mu_shift - 0.10), 0.003); expect_lt(abs(a$sigma_shift - 0.25), 0.02)
  expect_lt(abs(mean(chart_score(a, site(3, 20000, 0.10, 0.25), chart)$flagged) - 0.05), 0.006)
  expect_gt(mean(chart_score(adjust_chart(family = "GG", method = "none"), y, chart)$flagged), 0.2)
})

test_that("flags, ranges and centiles agree", {
  y <- site(6, 12, 0.05); new <- site(7, 500, 0.05)
  for (m in names(METHODS)) {
    a <- suppressWarnings(adjust_chart(y, chart, "GG", if (m == "eb") prior, m)); s <- chart_score(a, new, chart); r <- chart_interval(a, chart)
    expect_identical(s$flagged, new < r$lower | new > r$upper); expect_identical(s$flagged, s$centile < 0.025 | s$centile > 0.975)
  }
})

test_that("it warns", {
  y <- site(10, 12)
  expect_warning(adjust_chart(y[1:4], chart, "GG", prior), "Only 4 local people")
  expect_warning(adjust_chart(y[1:10], chart, "GG", method = "plain"), "plain refit flags about 11%")
  expect_warning(adjust_chart(site(11, 40, 0, 0.7), chart, "GG", prior), "vary much more than site_sd")
  expect_warning(adjust_chart(y, chart, "GG", c(0.05, 0)), "hardly differ in sigma, so the chart's sigma can")
  expect_warning(adjust_chart(y * 1000, chart, "GG", method = "plain"), "stopped at its limit")
  expect_silent(adjust_chart(y, chart, "GG", method = "plain"))
  a <- expect_silent(adjust_chart(y, chart, "GG", prior, age = 20:31))
  expect_silent(chart_score(a, y[1:2], chart, age = c(20, 31)))
  expect_warning(chart_score(a, y[1:2], chart, age = c(25, 60)), "1 of 2 people are outside the ages .*20 to 31")
})

test_that("it refuses bad input and passes missing values through", {
  y <- site(12, 10)
  expect_error(adjust_chart(y, chart, "NO", prior), "family"); expect_error(adjust_chart(y, chart, "GG"), "site_sd")
  expect_error(adjust_chart(y, chart, "GG", 0.1), "two numbers"); expect_error(adjust_chart(y, chart, "GG", prior, level = 95), "level")
  expect_error(adjust_chart(y, chart[1:2], "GG", prior), "params needs"); expect_error(adjust_chart(y, chart, "GG", prior, "best"), "method")
  expect_error(adjust_chart(y, replace(chart, "sigma", -2.5), "GG", prior), "natural scale")
  expect_error(adjust_chart(c(1, NA), chart, "GG", prior), "missing"); expect_error(adjust_chart(y[1:2], chart, "GG", method = "plain"), "at least 3")
  s <- chart_score(adjust_chart(y, chart, "GG", prior), c(2.5, NA), chart)
  expect_true(is.na(s$centile[2]) && is.na(s$z[2]) && !s$flagged[2] && !is.na(s$centile[1]))
  expect_output(print(adjust_chart(y, chart, "GG", prior)), "empirical Bayes refit")
})
