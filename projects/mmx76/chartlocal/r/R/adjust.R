# Keep in line with python/src/chartlocal/_adjust.py.
METHODS <- c(eb = "empirical Bayes refit", adjusted = "refit with prediction adjustment", plain = "plain refit",
             shift = "shift only", none = "chart as it is")
LIMIT <- 2         # offsets stay within a factor of exp(2), about 7, of the chart (or twice its mu, for mu_link "identity")
FEWEST <- 5        # the smallest number of local people the methods were tested with
NO_SPREAD <- 1e-3  # below this the chart is treated as having found no difference between its sites
MIN_SD <- 1e-4     # a between-site SD of zero is set to this, which keeps the offset at zero

# 7-point Gauss-Hermite rule for the standard normal distribution, from the eigenvalues of its Jacobi matrix.
hermite <- function(k = 7) {
  J <- matrix(0, k, k); i <- seq_len(k - 1); J[cbind(i, i + 1)] <- J[cbind(i + 1, i)] <- sqrt(i)
  e <- eigen(J, symmetric = TRUE); o <- order(e$values); list(x = e$values[o], w = e$vectors[1, o]^2)
}

clean <- function(params, family, size = NULL) {
  if (!(is.character(family) && length(family) == 1 && family %in% names(NAMES))) stop("family must be \"GG\", \"BCT\" or \"BCCG\"", call. = FALSE)
  nm <- NAMES[[family]]; par <- as.list(params)[nm]
  if (any(vapply(par, is.null, TRUE))) stop("params needs ", paste(nm, collapse = ", "), " for a ", family, " chart", call. = FALSE)
  par <- lapply(par, as.numeric); names(par) <- nm
  if (is.null(size)) size <- max(lengths(par))
  if (!all(lengths(par) %in% c(1, size))) stop("params needs one value per person, or one value for everyone", call. = FALSE)
  par <- lapply(par, rep_len, size)
  if (!all(is.finite(unlist(par)))) stop("params has missing or infinite values", call. = FALSE)
  if (any(unlist(par[nm != "nu"]) <= 0)) stop("mu, sigma and tau must be above zero (give them on their natural scale, not as logs)", call. = FALSE)
  par$nu <- ifelse(abs(par$nu) < SMALL_NU, SMALL_NU, par$nu)
  if (family == "BCT") par$tau <- pmin(par$tau, MAX_TAU)
  if (family == "BCCG") par$tau <- rep(Inf, size)
  par
}

# The offsets with the highest likelihood (sd NULL) or posterior density, by Newton's method.
refit <- function(y, par, family, both, sd = NULL, unit = NULL) {
  prec <- if (is.null(sd)) c(0, 0) else 1 / sd^2; o <- c(0, 0)
  value <- function(o) { v <- loglik(y, par, family, o[1], o[2], unit, FALSE) - 0.5 * sum(prec * o * o); if (is.finite(v)) v else -Inf }
  f <- value(o)
  for (iteration in 1:200) {
    d <- loglik(y, par, family, o[1], o[2], unit); g <- d$g - prec * o
    A <- matrix(c(prec[1] - d$h[1], -d$h[2], -d$h[2], prec[2] - d$h[3]), 2)
    if (!both) step <- c(g[1] / max(abs(A[1, 1]), 1e-8), 0)
    else {                                                 # make the curvature positive where the likelihood isn't concave
      half <- (A[1, 1] + A[2, 2]) / 2; gap <- sqrt(((A[1, 1] - A[2, 2]) / 2)^2 + A[1, 2]^2); low <- half - gap
      if (low < 1e-8 * (half + gap) || half + gap <= 0) A <- A + diag(2) * (abs(low) + 1e-3 * (abs(half) + gap) + 1e-8)
      step <- c(A[2, 2] * g[1] - A[1, 2] * g[2], A[1, 1] * g[2] - A[1, 2] * g[1]) / (A[1, 1] * A[2, 2] - A[1, 2]^2)
    }
    step <- clip(step, -1, 1); found <- FALSE
    for (halving in 1:60) {
      new <- clip(o + step, -LIMIT, LIMIT); fn <- value(new)
      if (fn >= f - 1e-11 * (1 + abs(f))) { found <- TRUE; break }
      step <- step / 2
    }
    if (!found) break
    moved <- max(abs(new - o)); o <- new; f <- fn
    if (moved < 1e-10) break
  }
  o
}

# A small weighted set of plausible offsets around the mode (adaptive Gauss-Hermite quadrature).
posterior <- function(y, par, family, mode, sd, unit = NULL) {
  prec <- 1 / sd^2; h <- loglik(y, par, family, mode[1], mode[2], unit)$h; q <- hermite()
  L <- t(chol(solve(matrix(c(prec[1] - h[1], -h[2], -h[2], prec[2] - h[3]), 2))))
  G <- as.matrix(expand.grid(b = q$x, a = q$x)[, 2:1]); W <- as.vector(outer(q$w, q$w))
  nodes <- sweep(G %*% t(L), 2, mode, "+")
  lp <- apply(nodes, 1, function(o) loglik(y, par, family, o[1], o[2], unit, FALSE) - 0.5 * sum(prec * o^2))
  w <- log(W) + 0.5 * rowSums(G^2) + ifelse(is.finite(lp), lp, -Inf); w <- exp(w - max(w))
  list(nodes = unname(nodes), weights = w / sum(w))
}

# How often a new local healthy person has a z-score further from zero than r, allowing for the few local people.
beyond <- function(r, chart) {
  r <- pmin(abs(r), 30); n <- chart$n
  if (chart$method == "adjusted") return(2 * stats::pt(-r * sqrt((n - 1) / (n + 1)), n - 1))
  if (chart$method != "eb") return(2 * stats::pnorm(-r))
  mode <- at_site(chart, chart$typical); out <- numeric(length(r))
  lo <- quantile_z(-r, mode, chart$family); hi <- quantile_z(r, mode, chart$family)
  for (k in which(chart$weights > 0)) {
    site <- shift(chart$typical, chart$nodes[k, 1], chart$nodes[k, 2], chart$unit)
    out <- out + chart$weights[k] * (tails(lo, site, chart$family)$lower + tails(hi, site, chart$family)$upper)
  }
  out
}

at_site <- function(chart, par) {
  a <- if (is.null(chart$unit)) chart$mu_shift else chart$mu_shift / chart$unit
  shift(par, a, chart$sigma_shift, chart$unit)
}

find_cutoff <- function(chart) {
  alpha <- 1 - chart$level; n <- chart$n
  if (chart$method == "adjusted") return(-stats::qt(alpha / 2, n - 1) * sqrt((n + 1) / (n - 1)))
  if (chart$method != "eb") return(-stats::qnorm(alpha / 2))
  stats::uniroot(function(c) log(max(beyond(c, chart), 1e-300) / alpha), c(0, 30), tol = 1e-13, maxiter = 1000)$root
}

#' Adjust a brain chart to a new site
#'
#' Adjusts a GAMLSS-based chart of one measure to a new site, with a few local healthy people.
#'
#' @param y The measure in each local person.
#' @param params The chart's parameters for each of them, for their age and sex and with the site effect set to zero: a
#'   data frame or list with `mu`, `sigma`, `nu`, and `tau` for BCT, on their natural scale (not as logs).
#' @param family `"GG"`, `"BCT"` or `"BCCG"`, as in the package gamlss.dist, with a log link for `sigma`.
#' @param site_sd Two numbers: how much the chart's own sites vary, as the standard deviation of its site effects in
#'   `log(mu)` and in `log(sigma)`. Needed for method `"eb"`.
#' @param method How to adjust: `"eb"` (empirical Bayes refit), `"adjusted"` (refit with a cutoff that allows for having
#'   few local people), `"plain"` (refit with the usual cutoff), `"shift"` (location only) or `"none"`.
#' @param level Size of the reference range, 0.95 for a 95% range.
#' @param age Their ages, if you want a warning when the chart is used outside them.
#' @param mu_link The chart's link for `mu`. With `"log"` a site is some percentage above or below the chart. With
#'   `"identity"` it is above or below by some amount, and the first number of `site_sd` is in the units of the measure.
#' @return An object of class `adjusted_chart`, for [chart_interval()], [chart_score()] and [site_params()]. `mu_shift` and
#'   `sigma_shift` are the site's offsets, and `loglik` is the log-likelihood of the local people.
#' @examples
#' chart <- data.frame(mu = 2.5 - 0.005 * (20:29), sigma = 0.05, nu = 1)
#' y <- c(2.46, 2.61, 2.38, 2.52, 2.55, 2.41, 2.67, 2.49, 2.58, 2.44)
#' fit <- adjust_chart(y, chart, "GG", site_sd = c(0.03, 0.08), age = 20:29)
#' fit
#' chart_interval(fit, data.frame(mu = 2.375, sigma = 0.05, nu = 1), age = 25)
#' @export
adjust_chart <- function(y, params, family, site_sd = NULL, method = "eb", level = 0.95, age = NULL, mu_link = "log") {
  if (!identical(mu_link, "log") && !identical(mu_link, "identity")) stop("mu_link must be \"log\" or \"identity\"", call. = FALSE)
  if (!(is.character(method) && length(method) == 1 && method %in% names(METHODS)))
    stop("method must be one of ", paste0("\"", names(METHODS), "\"", collapse = ", "), call. = FALSE)
  if (!(is.numeric(level) && length(level) == 1 && level > 0 && level < 1)) stop("level must be between 0 and 1, such as 0.95", call. = FALSE)
  chart <- structure(list(family = family, method = method, level = level, n = 0L, mu_shift = 0, sigma_shift = 0, cutoff = 0,
                          mu_link = mu_link, loglik = NULL, site_sd = NULL, age_range = NULL, typical = NULL, unit = NULL,
                          nodes = NULL, weights = NULL), class = "adjusted_chart")
  if (method == "none") {
    if (!(is.character(family) && length(family) == 1 && family %in% names(NAMES))) stop("family must be \"GG\", \"BCT\" or \"BCCG\"", call. = FALSE)
    chart$cutoff <- find_cutoff(chart); return(chart)
  }
  y <- as.numeric(y); n <- length(y)
  if (!all(is.finite(y)) || any(y <= 0)) stop("y must be above zero, with no missing values", call. = FALSE)
  if (n < 1) stop("y is empty", call. = FALSE)
  from <- attributes(params)[c("family", "mu_link")]        # set by chart_params()
  if (!is.null(from$family) && !identical(from$family, family)) stop("the chart's family is ", from$family, call. = FALSE)
  if (!is.null(from$mu_link) && !identical(from$mu_link, mu_link)) stop("the chart's link for mu is ", from$mu_link, ", so use mu_link = \"", from$mu_link, "\"", call. = FALSE)
  par <- clean(params, family, n)
  if (method %in% c("plain", "adjusted") && n < 3) stop("method \"", method, "\" needs at least 3 local people", call. = FALSE)
  sd <- NULL
  if (method == "eb") {
    if (is.null(site_sd)) stop("method \"eb\" needs site_sd, the spread of the chart's own site effects. Without it, use method \"adjusted\"", call. = FALSE)
    sd <- as.numeric(unlist(site_sd))
    if (length(sd) != 2 || !all(is.finite(sd)) || any(sd < 0)) stop("site_sd must be two numbers, zero or above: for log(mu) and for log(sigma)", call. = FALSE)
  }
  unit <- if (mu_link == "identity") stats::median(par$mu); scale <- c(if (is.null(unit)) 1 else unit, 1)
  work <- if (!is.null(sd)) pmax(sd / scale, MIN_SD)
  o <- refit(y, par, family, method != "shift", work, unit)
  chart$n <- n; chart$mu_shift <- o[1] * scale[1]; chart$sigma_shift <- o[2]; chart$site_sd <- sd; chart$unit <- unit
  chart$loglik <- loglik(y, par, family, o[1], o[2], unit, FALSE)
  if (!is.null(age)) {
    if (length(age) != n || !all(is.finite(age))) stop("age needs one value per local person, with none missing", call. = FALSE)
    chart$age_range <- range(age)
  }
  if (method == "eb") {
    chart$typical <- lapply(par, stats::median); p <- posterior(y, par, family, o, work, unit)
    chart$nodes <- p$nodes; chart$weights <- p$weights
  }
  chart$cutoff <- find_cutoff(chart)
  advise(chart, y, par, max(abs(o)) >= LIMIT)
  chart
}

advise <- function(chart, y, par, at_limit) {
  n <- chart$n; alpha <- 1 - chart$level
  if (n < FEWEST) warning("Only ", n, " local people. These methods were tested with ", FEWEST, " or more.", call. = FALSE)
  else if (chart$method == "plain") {
    expected <- 2 * stats::pt(stats::qnorm(alpha / 2) * sqrt((n - 1) / (n + 1)), n - 1)
    if (expected > 2 * alpha) warning(sprintf("With %d local people, a plain refit flags about %.0f%% of healthy people on average instead of %g%%. Method \"adjusted\" or \"eb\" allows for this.", n, 100 * expected, 100 * alpha), call. = FALSE)
  }
  if (at_limit) warning("The refit stopped at its limit, far from the chart. Check the units of y and params, and mu_link.", call. = FALSE)
  if (chart$method == "eb") {
    still <- c("mu", "sigma")[c(chart$site_sd[1] / (if (is.null(chart$unit)) 1 else chart$unit), chart$site_sd[2]) < NO_SPREAD]
    if (length(still)) warning("site_sd says the chart's sites hardly differ in ", paste(still, collapse = " or "), ", so the chart's ", paste(still, collapse = " and "),
                               " can hardly move. If that seems unlikely, use method \"adjusted\".", call. = FALSE)
  }
  if (chart$method == "eb" && n >= FEWEST) {
    spread <- refit(y, par, chart$family, TRUE, unit = chart$unit)[2]
    if (spread > 2 * sqrt(chart$site_sd[2]^2 + 1 / (2 * n))) warning("Local people vary much more than site_sd leads one to expect. At sites like this, empirical Bayes can still flag too many healthy people. Compare with method \"adjusted\".", call. = FALSE)
  }
}

new_people <- function(chart, params, age, size = NULL) {
  if (!is.null(age) && !is.null(chart$age_range)) {
    out <- sum(age < chart$age_range[1] | age > chart$age_range[2], na.rm = TRUE)
    if (out) warning(sprintf("%d of %d people are outside the ages of the local people used to adjust the chart (%g to %g).", out, length(age), chart$age_range[1], chart$age_range[2]), call. = FALSE)
  }
  par <- at_site(chart, clean(params, chart$family, size))
  if (any(par$mu <= 0)) stop("mu is zero or below for someone after the adjustment", call. = FALSE)
  par
}

#' Reference ranges and scores from an adjusted chart
#'
#' `chart_interval()` gives the adjusted reference range for each person. `chart_score()` scores people at the site.
#'
#' The centile allows for the few local people, so a person is flagged exactly when their centile is outside the range:
#' below 0.025 or above 0.975 for a 95% range. A missing `y` gives missing scores.
#'
#' @param chart The result of [adjust_chart()].
#' @param params The chart's parameters for each person, as in [adjust_chart()].
#' @param age Their ages, if you want a warning when they fall outside the ages of the local people.
#' @param y The measure in each person.
#' @return `chart_interval()`: a data frame with `lower` and `upper`. `chart_score()`: a data frame with `centile` (0 to
#'   1), `z` and `flagged` (outside the reference range).
#' @examples
#' fit <- adjust_chart(family = "GG", method = "none")
#' chart_score(fit, y = c(2.1, 2.5, 2.8), params = list(mu = 2.4, sigma = 0.05, nu = 1))
#' @export
chart_interval <- function(chart, params, age = NULL) {
  par <- new_people(chart, params, age)
  data.frame(lower = quantile_z(-chart$cutoff, par, chart$family), upper = quantile_z(chart$cutoff, par, chart$family))
}

#' @rdname chart_interval
#' @export
chart_score <- function(chart, y, params, age = NULL) {
  y <- as.numeric(y); if (any(y <= 0, na.rm = TRUE)) stop("y must be above zero", call. = FALSE)
  par <- new_people(chart, params, age, length(y)); r <- zscore(y, par, chart$family)
  out <- data.frame(centile = rep(NA_real_, length(y)), z = NA_real_, flagged = FALSE); ok <- !is.na(y)
  if (any(ok)) {
    half <- pmax(beyond(r[ok], chart) / 2, 1e-300)
    out$centile[ok] <- ifelse(r[ok] < 0, half, 1 - half)
    out$z[ok] <- ifelse(r[ok] < 0, stats::qnorm(half), -stats::qnorm(half))
    out$flagged[ok] <- abs(r[ok]) > chart$cutoff
  }
  out
}

#' The chart's parameters at the adjusted site
#'
#' @inheritParams chart_interval
#' @return A data frame with `mu`, `sigma`, `nu`, and `tau` for BCT, for each person.
#' @examples
#' fit <- adjust_chart(c(2.6, 2.5, 2.7, 2.4, 2.6), list(mu = 2.4, sigma = 0.05, nu = 1), "GG", c(0.03, 0.08))
#' site_params(fit, list(mu = c(2.3, 2.4), sigma = 0.05, nu = 1))
#' @export
site_params <- function(chart, params) as.data.frame(new_people(chart, params, NULL)[NAMES[[chart$family]]])

#' @export
print.adjusted_chart <- function(x, ...) {
  pct <- function(v) sprintf("%+.1f%%", 100 * expm1(v))
  location <- if (x$mu_link == "log") pct(x$mu_shift) else sprintf("%+.4g", x$mu_shift)
  cat(x$family, " chart adjusted to a new site\n",
      "  method:        ", METHODS[[x$method]], " (\"", x$method, "\")\n",
      "  local people:  ", x$n, "\n",
      "  location (mu): ", location, " against the chart\n",
      "  spread (sigma): ", pct(x$sigma_shift), " against the chart\n",
      sprintf("  %g%% range:     z beyond %.3f (usual cutoff %.3f)\n", 100 * x$level, x$cutoff, stats::qnorm((1 + x$level) / 2)), sep = "")
  invisible(x)
}
