# How far are the refitted 2022 charts (Share/RefittedModels) from the originals (Share/OriginalModels)? No brain data are used, only the two sets of curves.
# Usage: Rscript compare_refits.R <path to a clone of brainchart/Lifespan>
# For each measure in both sets: people are made up from the original chart, scored with the refitted one after the site adjustment (one shift, one scale),
# and we report the share of the centile's variation that still follows age and sex (0% = the two charts agree on the age and sex pattern).
args <- commandArgs(FALSE); here <- dirname(sub("--file=", "", grep("--file=", args, value = TRUE))); source(file.path(here, "charts2022.R")); repo <- commandArgs(TRUE)[1]
rgg <- function(mu, sigma, nu) { th <- 1 / (sigma^2 * nu^2); mu * (rgamma(length(mu), th) / th)^(1 / nu) }
dgg <- function(y, mu, sigma, nu) { th <- 1 / (sigma^2 * nu^2); z <- (y / mu)^nu; log(abs(nu)) + th * log(th) + th * log(z) - th * z - lgamma(th) - log(y) }
left <- function(orig, refit, lo, hi, n = 20000) {
  age <- runif(n, lo, hi); male <- rbinom(n, 1, .5); a <- chart2022(orig, age, male); b <- chart2022(refit, age, male); y <- rgg(a$mu, a$sigma, a$nu)
  fit <- optim(c(median(log(y / b$mu)), 0), function(p) -mean(dgg(y, b$mu * exp(p[1]), b$sigma * exp(p[2]), b$nu)))
  cen <- pgg(y, b$mu * exp(fit$par[1]), b$sigma * exp(fit$par[2]), b$nu)
  100 * summary(lm(cen ~ splines::ns(age, 6) * male))$adj.r.squared
}
set.seed(1); O <- file.path(repo, "Share/OriginalModels"); R <- file.path(repo, "Share/RefittedModels")
pair <- intersect(list.files(O, "^FIT_.*rds$"), list.files(R, "^FIT_.*rds$")); pair <- data.frame(o = pair, r = pair)
pair <- rbind(pair, data.frame(o = c("FIT_CT.rds", "FIT_SA.rds"), r = c("FIT_meanCT2.rds", "FIT_totalSA2.rds")))
grid <- seq(5, 90, .5)
tab <- do.call(rbind, lapply(seq_len(nrow(pair)), function(i) { o <- file.path(O, pair$o[i]); r <- file.path(R, pair$r[i])
  d <- sapply(0:1, function(m) { x <- log(chart2022(r, grid, m)$mu / chart2022(o, grid, m)$mu); 100 * (x - mean(x)) })
  data.frame(measure = sub("FIT_(.*).rds", "\\1", pair$r[i]), n_orig = readRDS(o)$param$N, n_refit = readRDS(r)$param$N, max_curve_gap_pct = max(abs(d)), at_age = grid[which.max(apply(abs(d), 1, max))],
             left_5_22 = left(o, r, 5, 22), left_20_60 = left(o, r, 20, 60), left_50_89 = left(o, r, 50, 89), left_5_89 = left(o, r, 5, 89)) }))
tab[, -1] <- round(tab[, -1], 2); print(tab[order(-tab$left_5_89), ], row.names = FALSE)
cat("\nregions: median, 90th percentile and largest share left to age and sex\n"); reg <- !tab$measure %in% c("GMV", "sGMV", "WMV", "Ventricles", "TCV", "meanCT2", "totalSA2")
print(round(sapply(tab[reg, 6:9], quantile, c(.5, .9, 1)), 2))
