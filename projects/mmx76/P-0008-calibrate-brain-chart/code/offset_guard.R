# gamlss2 versions from commit b1fa169 (7 October 2026) on add formula offsets inside predict(). gamlss2charts 0.1.1 adds them
# again, so its site adjustment is counted twice. This stops the run unless offsets are left out of predict(), as in f34c742.
stop_if_offsets_added <- function() {
  suppressMessages(library(gamlss.dist)); set.seed(1); d <- data.frame(y = exp(rnorm(200, 2, .1)), o = 2)
  b <- gamlss2::gamlss2(y ~ offset(o) | 1, data = d, family = gamlss.dist::GG(mu.link = "log"), trace = FALSE)
  p <- mean(predict(b, newdata = d, type = "link")[, "mu"])       # about 0 without the offset, about 2 with it
  if (p > 1) stop("This gamlss2 adds offsets in predict(), so gamlss2charts would count the site adjustment twice. Install gamlss2 at f34c742.", call. = FALSE)
  invisible(TRUE)
}
