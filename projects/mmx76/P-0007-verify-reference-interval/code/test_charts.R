# Runs charts.R on made-up sites with known rates. gamlss2 is replaced by a normal location-scale model from
# mgcv, so this checks the study hold-out, the age window, the counting and the failure handling, NOT gamlss2.
# Usage: Rscript test_charts.R people.csv counts.tsv
suppressMessages(library(mgcv)); source("charts.R"); a <- commandArgs(TRUE); set.seed(3)
stand_in <- function(train, family, more = FALSE) gam(list(y ~ s(age) + sex, ~ s(age) + sex), data = train, family = gaulss())
stand_limits <- function(fit, newdata) { p <- predict(fit, newdata = newdata, type = "response")
  cbind(p[, 1] + qnorm(.025) / p[, 2], p[, 1] + qnorm(.975) / p[, 2]) }
size <- c(A = 300, B = 300, C = 250, D = 150, E = 400, F = 400, G = 60)      # G is too small to be used
study <- c(A = 1, B = 1, C = 2, D = 3, E = 4, F = 5, G = 5); shift <- c(A = 0, B = 0, C = 1, D = 0, E = 0, F = 0, G = 0)
d <- do.call(rbind, lapply(names(size), function(s) { n <- size[[s]]; age <- runif(n, 8, 80); sex <- sample(c("female", "male"), n, TRUE)
  z <- rnorm(n) + shift[[s]]
  data.frame(id = paste0(s, seq_len(n)), site = s, study = study[[s]], age, sex,
    cortical_gmv = 5e5 - 1500 * age + 3e4 * (sex == "male") + 3.5e4 * z,
    mean_thickness = 2.8 - .005 * age + .1 * z, rh_entorhinal_thickness = 3.4 - .006 * age + .3 * z) }))
write.csv(d, a[1], row.names = FALSE)
r <- run_charts(d, list(BCT = NULL, GG = NULL), fit = stand_in, limits = stand_limits)
r$total <- (r$below + r$above) / r$n
print(r[r$family == "BCT", c("site", "measure", "n_site", "n_train", "n", "below", "above", "total")], row.names = FALSE)
stopifnot(!"G" %in% r$site, all(r$n <= r$n_site), nrow(r) == 6 * 3 * 2,
  r$n_train[r$site == "A"] == nrow(d) - 600,                    # both sites of study 1 left out
  mean(r$total[r$site == "C"]) > .12, abs(mean(r$total[!r$site %in% "C"]) - .05) < .02)
bad <- score_site(transform(d, site = as.character(site)), "A", "cortical_gmv", "BCT", NULL, fit = function(...) stop("no fit"))
stopifnot(grepl("^failed", bad$note), is.na(bad$below))
r$total <- NULL; write.table(rbind(r, bad), a[2], sep = "\t", row.names = FALSE, quote = FALSE); cat("chart checks passed\n")
