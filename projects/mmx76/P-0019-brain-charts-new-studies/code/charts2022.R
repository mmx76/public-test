# Read the 2022 Lifespan brain charts (Bethlehem et al.) from a local clone of github.com/brainchart/Lifespan.
# Written from the public files. Nothing derived from those files is saved in this repository: their licence is CC BY-NC-ND 4.0.
# chart2022(file, age_years, male) returns the location, spread and shape of the generalized gamma distribution on the files' own scale
# (raw volume in mm3, area in mm2 or thickness in mm, divided by 10,000), for a new study: no study effect and no FreeSurfer version term.

fracpoly <- function(x, powers) {                       # fractional polynomial terms, a repeated power is multiplied by log(x)
  out <- matrix(0, length(x), length(powers)); last <- NULL
  for (i in seq_along(powers)) {
    last <- if (i > 1 && powers[i] == powers[i - 1]) log(x) * last else if (powers[i] == 0) log(x) else x^powers[i]
    out[, i] <- last
  }
  out
}

linear_part <- function(part, x, male) {
  b <- part$fixef; form <- part$equ$fixef; eta <- rep(unname(b["(Intercept)"]), length(x))
  if ("sexMale" %in% names(b)) eta <- eta + b["sexMale"] * male
  fp <- grep("^bfpNA", names(b), value = TRUE)
  if (length(fp)) {
    powers <- eval(parse(text = sub(".*powers *= *(c\\([^)]*\\)|-?[0-9.]+).*", "\\1", form)))
    stopifnot(length(powers) == length(fp)); eta <- eta + drop(fracpoly(x, powers) %*% b[fp])
  }
  known <- c("(Intercept)", "sexMale", fp, grep("^fs_version", names(b), value = TRUE), "random(study)")
  if (length(setdiff(names(b), known))) stop("terms not understood: ", paste(setdiff(names(b), known), collapse = ", "))
  unname(eta)
}

chart2022 <- function(file, age, male) {
  p <- readRDS(file)$param; stopifnot(p$family == "GGalt")
  x <- log(age * 365.245 + 280)                         # the files count age in days from conception, on a log scale
  data.frame(mu = exp(linear_part(p$mu, x, male)), sigma = exp(linear_part(p$sigma, x, male)), nu = linear_part(p$nu, x, male))
}

pgg <- function(y, mu, sigma, nu) {                     # generalized gamma, in the parametrization the files use
  n <- max(length(y), length(mu), length(sigma), length(nu)); nu <- rep_len(nu, n); y <- rep_len(y, n)
  theta <- 1 / (sigma^2 * nu^2); z <- theta * (y / mu)^nu
  ifelse(abs(nu) < 1e-6, pnorm(log(y), log(mu), sigma), ifelse(nu > 0, pgamma(z, theta), pgamma(z, theta, lower.tail = FALSE)))
}
