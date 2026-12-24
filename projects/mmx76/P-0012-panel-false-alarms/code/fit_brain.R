# P-0008's charts for the 204 regional measures, plus the z-scores that the reference table of correlations needs. Written by AI (Claude).
# Usage: Rscript fit_brain.R people.csv measures.txt out_dir P0008_code_dir [cores]     Resumable. out_dir must be outside every repository.
# out_dir/charts: like P-0008's chart files, with the unit of y added. out_dir/ref: z-scores of the people each BCT chart was built from,
# with their own site's effect counted, so what is left is adjusted for age, sex and site.
a <- commandArgs(TRUE); source(file.path(a[4], "fit_charts.R")); source(file.path(a[4], "offset_guard.R")); stop_if_offsets_added()

one <- function(d, m, fam, k, out) {
  f <- file.path(out, "charts", sprintf("%s.%s.%d.csv", m, fam, k)); if (file.exists(f)) return("done")
  tr <- droplevels(d[d$fold != k, ]); te <- d[d$fold == k, ]; r <- quantile(tr$age, c(.01, .99))
  te <- te[te$age >= r[1] & te$age <= r[2], ]; s <- mean(tr[[m]]); tr$y <- tr[[m]] / s
  b <- try(fit_one(tr, fam), silent = TRUE); again <- inherits(b, "try-error") || !converged(b)
  if (again) b <- try(fit_one(tr, fam, TRUE), silent = TRUE)
  if (inherits(b, "try-error")) return("failed")
  if (fam == "BCT") {
    q <- predict(b, type = "parameter")
    z <- qnorm(pBCTo(tr$y, q$mu, q$sigma, q$nu, pmin(q$tau, 1e5))); g <- file.path(out, "ref", sprintf("%s.%d.csv", m, k))
    write.csv(data.frame(id = tr$id, z = z), paste0(g, ".tmp"), row.names = FALSE); file.rename(paste0(g, ".tmp"), g)
  }
  te$site <- tr$site[1]; p <- predict(b, newdata = te, type = "parameter", terms = FIXED)
  x <- data.frame(id = te$id, y = te[[m]] / s, p, sd_mu = site_sd(b, "mu"), sd_sigma = site_sd(b, "sigma"), unit = s, iterations = b$iterations, second_fit = again)
  write.csv(x, paste0(f, ".tmp"), row.names = FALSE); file.rename(paste0(f, ".tmp"), f); "ok"
}

d <- read.csv(a[1]); ms <- setdiff(readLines(a[2]), c("mean_thickness", "total_area", "total_volume")); out <- a[3]
for (s in c("charts", "ref")) dir.create(file.path(out, s), showWarnings = FALSE, recursive = TRUE)
d$sex <- factor(d$sex); d$site <- factor(d$site); g <- expand.grid(k = sort(unique(d$fold)), m = ms, f = c("BCT", "GG"), stringsAsFactors = FALSE)
r <- mclapply(seq_len(nrow(g)), mc.cores = if (length(a) > 4) as.integer(a[5]) else detectCores(), mc.preschedule = FALSE, function(i) one(d, g$m[i], g$f[i], g$k[i], out))
g$result <- vapply(r, function(z) if (is.character(z)) z[1] else "failed", ""); print(table(g$f, g$result)); print(g[!g$result %in% c("ok", "done"), ])
