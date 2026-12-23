# Charts fitted here on made-up people, then read back. The parameters without the site effect have to differ from the
# fitted values by one constant per site, and the spread of those constants has to be near the one reported.
made_up <- function() {
  set.seed(3); site <- rep(1:15, each = 40); n <- length(site); age <- runif(n, 8, 60); sex <- rbinom(n, 1, 0.5)
  mu <- exp(1 - 0.004 * age + 0.05 * sex + rnorm(15, 0, 0.05)[site]); sigma <- exp(-2.5 + 0.004 * age + rnorm(15, 0, 0.1)[site])
  data.frame(y = quantile_z(rnorm(n), list(mu = mu, sigma = sigma, nu = rep(1.5, n)), "GG"), age, sex = factor(sex), site = factor(site))
}
one_shift_per_site <- function(p, fitted, d) {
  for (k in c("mu", "sigma")) { s <- log(fitted[[k]] / p[[k]]); expect_lt(max(tapply(s, d$site, function(v) diff(range(v)))), 1e-8) }
  expect_equal(p$nu, fitted$nu, tolerance = 1e-8)
}

test_that("gamlss2 charts are read without the site effect", {
  skip_if_not_installed("gamlss2"); d <- made_up(); requireNamespace("gamlss2")
  f <- gamlss2::gamlss2(y ~ s(age) + sex + s(site, bs = "re") | s(age) + s(site, bs = "re"), data = d, family = gamlss.dist::GG, trace = FALSE)
  p <- chart_params(f, d); one_shift_per_site(p, as.data.frame(predict(f, type = "parameter")), d)
  expect_equal(chart_params(f, d[c("age", "sex")]), p)                            # the site isn't needed
  sd <- chart_site_sd(f); expect_named(sd, c("mu", "sigma")); expect_true(sd[["mu"]] > 0.03 && sd[["mu"]] < 0.08)
  expect_equal(attr(p, "family"), "GG"); expect_error(adjust_chart(d$y, p, "BCT", sd), "family is GG")
  expect_error(adjust_chart(d$y, p, "GG", sd, mu_link = "identity"), "link for mu is log")
  expect_error(chart_site_sd(f, "scanner"), "no random effect of 'scanner'")
})

test_that("gamlss charts are read without the site effect or their data", {
  skip_if_not_installed("gamlss"); d <- made_up()
  # in a fresh R session, because gamlss needs to be attached to fit a chart
  file <- tempfile(fileext = ".rds"); script <- tempfile(fileext = ".R"); data <- tempfile(fileext = ".rds"); saveRDS(d, data)
  writeLines(sprintf(".libPaths(%s); suppressMessages(library(gamlss)); d <- readRDS('%s')
    f <- gamlss(y ~ pb(age) + sex + random(site), ~ pb(age) + random(site), family = GG, data = d, trace = FALSE)
    g <- gamlss(y ~ poly(age, 2) + sex + random(site), ~ age, family = BCCGo, data = d, trace = FALSE)
    out <- function(f) as.data.frame(lapply(setNames(f$parameters, f$parameters), function(k) fitted(f, k)))
    environment(f$mu.formula) <- environment(f$sigma.formula) <- environment(g$mu.formula) <- globalenv()
    saveRDS(list(f = f, g = g, vf = out(f), vg = out(g)), '%s')", paste(deparse(.libPaths()), collapse = ""), data, file), script)
  system2(file.path(R.home("bin"), "Rscript"), script, stdout = FALSE, stderr = FALSE); x <- readRDS(file)
  one_shift_per_site(chart_params(x$f, d), x$vf, d); one_shift_per_site(chart_params(x$g, d), x$vg, d)
  expect_equal(chart_params(x$g, d[5, ]), chart_params(x$g, d)[5, ], ignore_attr = TRUE)   # poly() keeps the basis of the fit
  expect_equal(unname(chart_site_sd(x$g)["sigma"]), 0); expect_true(chart_site_sd(x$f)[["mu"]] > 0.03)
  levels(d$sex) <- c("0", "2"); expect_error(chart_params(x$f, d), "a level the chart doesn't know")
})
