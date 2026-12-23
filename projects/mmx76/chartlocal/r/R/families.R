# GG, BCT and BCCG distributions, in the parameterisation of the R package gamlss.dist. BCCG is BCT with infinite tau.
# The formulas are written out here so that the Python and R versions do the same arithmetic, step for step.
# Keep this file in line with python/src/chartlocal/_families.py.

NAMES <- list(GG = c("mu", "sigma", "nu"), BCT = c("mu", "sigma", "nu", "tau"), BCCG = c("mu", "sigma", "nu"))
SMALL_NU <- 1e-3   # nu closer to zero than this is set to it: the formulas divide by nu
MAX_TAU <- 1e5     # a BCT tail this light is a normal tail

# Parameters at a site whose offsets are a in log(mu), or a times unit in mu itself, and b in log(sigma).
shift <- function(par, a, b, unit = NULL) {
  par$mu <- if (is.null(unit)) par$mu * exp(a) else par$mu + a * unit
  par$sigma <- par$sigma * exp(b); par
}

gg_theta <- function(par) 1 / (par$sigma * par$nu)^2
bct_bound <- function(par) 1 / (par$sigma * abs(par$nu))
everyone <- function(par, n) lapply(par, rep_len, max(n, lengths(par)))      # ifelse() takes its length from nu
clip <- function(x, lo, hi) pmin(pmax(x, lo), hi)

# P(Y <= y) and P(Y > y), each computed directly so that neither loses precision.
tails <- function(y, par, family) {
  par <- everyone(par, length(y)); nu <- par$nu
  if (family == "GG") {
    th <- gg_theta(par); x <- th * exp(nu * log(y / par$mu))
    lo <- stats::pgamma(x, th); hi <- stats::pgamma(x, th, lower.tail = FALSE)
    return(list(lower = ifelse(nu > 0, lo, hi), upper = ifelse(nu > 0, hi, lo)))
  }
  z <- expm1(nu * log(y / par$mu)) / (nu * par$sigma); b <- bct_bound(par); pt <- stats::pt
  inside <- pt(b, par$tau); below <- pt(-b, par$tau)
  list(lower = clip(ifelse(nu > 0, pt(z, par$tau) - below, pt(z, par$tau)) / inside, 0, 1),
       upper = clip(ifelse(nu > 0, pt(-z, par$tau), pt(-z, par$tau) - below) / inside, 0, 1))
}

# The person's z-score under the chart: the standard normal value with the same centile.
zscore <- function(y, par, family) {
  p <- tails(y, par, family)
  ifelse(p$lower < p$upper, stats::qnorm(p$lower), -stats::qnorm(p$upper))
}

# The measure whose z-score is z.
quantile_z <- function(z, par, family) {
  par <- everyone(par, length(z)); z <- rep_len(z, length(par$mu))
  p <- stats::pnorm(-abs(z)); left <- z < 0; nu <- par$nu                  # p is the smaller tail
  if (family == "GG") {
    th <- gg_theta(par)
    x <- ifelse(left == (nu > 0), stats::qgamma(p, th), stats::qgamma(p, th, lower.tail = FALSE))
    return(par$mu * exp(log(x / th) / nu))
  }
  b <- bct_bound(par); inside <- stats::pt(b, par$tau); below <- stats::pt(-b, par$tau)
  extra <- ifelse(left == (nu > 0), below, 0)                               # the part of the t distribution that is cut off
  t <- stats::qt(p * inside + extra, par$tau); t <- ifelse(left, t, -t)
  par$mu * exp(log(pmax(1 + nu * par$sigma * t, 0)) / nu)
}

log_t_pdf <- function(z, v) {
  f <- ifelse(is.infinite(v), 1, v)
  ifelse(is.infinite(v), -0.5 * (z * z + log(2 * pi)),
         lgamma((f + 1) / 2) - lgamma(f / 2) - 0.5 * log(pi * f) - (f + 1) / 2 * log1p(z * z / f))
}

# th*log(th) - th - lgamma(th), log(th) - digamma(th) and th*trigamma(th) - 1. Series for large th, where the direct
# forms subtract nearly equal numbers.
gamma_terms <- function(th) {
  big <- th > 50; s <- ifelse(big, th, 50); t <- ifelse(big, 50, th); u <- 1 / (s * s)
  a <- 0.5 * log(s / (2 * pi)) - (1 / 12 - u * (1 / 360 - u * (1 / 1260 - u / 1680))) / s
  d <- 0.5 / s + u * (1 / 12 - u * (1 / 120 - u * (1 / 252 - u / 240)))
  e <- 0.5 / s + u * (1 / 6 - u * (1 / 30 - u * (1 / 42 - u / 30)))
  list(ifelse(big, a, t * log(t) - t - lgamma(t)), ifelse(big, d, log(t) - digamma(t)), ifelse(big, e, t * trigamma(t) - 1))
}

# Log-likelihood of the site offsets a and b, with its gradient and second derivatives (aa, ab, bb).
loglik <- function(y, par, family, a, b, unit = NULL, derivatives = TRUE) {
  par <- shift(par, a, b, unit); nu <- par$nu
  if (any(par$mu <= 0)) return(-Inf)
  l <- log(y / par$mu)
  if (family == "GG") {
    th <- gg_theta(par); w <- nu * l; ew <- expm1(w); g <- gamma_terms(th)
    f <- sum(log(abs(nu)) - log(y) + g[[1]] + th * (w - ew))
    if (!derivatives) return(f)
    A <- g[[2]] + w - ew
    return(totals(f, par$mu, unit, nu * th * ew, -2 * th * A, -nu * nu * th * (ew + 1), -2 * nu * th * ew, 4 * th * (A - g[[3]])))
  }
  tau <- par$tau; e <- exp(nu * l) / par$sigma; z <- expm1(nu * l) / (nu * par$sigma); c <- bct_bound(par)
  log_inside <- log(stats::pt(c, tau))
  f <- sum(nu * l - log(y) - log(par$sigma) + log_t_pdf(z, tau) - log_inside)
  if (!derivatives) return(f)
  k <- 1 / tau; s1 <- -(1 + k) * z / (1 + k * z * z); s2 <- -(1 + k) * (1 - k * z * z) / (1 + k * z * z)^2
  h <- exp(log_t_pdf(c, tau) - log_inside); dh <- h * (-(1 + k) * c / (1 + k * c * c) - h)
  totals(f, par$mu, unit, -nu - s1 * e, -1 - s1 * z + c * h, s2 * e * e + s1 * nu * e, s2 * e * z + s1 * e,
         s2 * z * z + s1 * z - c * h - c * c * dh)
}

# Sums over people, after changing from log(mu) to mu itself when the offset is in mu.
totals <- function(f, mu, unit, ga, gb, haa, hab, hbb) {
  if (!is.null(unit)) { d <- unit / mu; haa <- (haa - ga) * d * d; ga <- ga * d; hab <- hab * d }
  list(f = f, g = c(sum(ga), sum(gb)), h = c(sum(haa), sum(hab), sum(hbb)))
}
