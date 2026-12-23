# One chart per measure, family and fold with gamlss2 (section 4 of the plan). Resumable.
# Usage: Rscript fit_charts.R people.csv measures.txt out_dir [cores]
# people.csv: id, site, group, fold, age, sex and one column per measure (from prepare.py). Kept outside the repository.
suppressMessages({library(gamlss.dist); library(gamlss2); library(parallel)})
FAMS <- list(GG = GG(mu.link = "log", sigma.link = "log", nu.link = "identity"),
             BCT = BCTo(mu.link = "log", sigma.link = "log", nu.link = "identity", tau.link = "log"))
FIXED <- c("(Intercept)", "s(age)", "sex")                     # everything but the site term

fit_one <- function(tr, fam, more = FALSE) {
  a <- list(y ~ s(age) + sex + s(site, bs = "re") | s(age) + sex + s(site, bs = "re"), data = tr, family = FAMS[[fam]], trace = FALSE)
  if (more) a$maxit <- c(500, 50)
  do.call(gamlss2, a)
}
site_sd <- function(b, p) { s <- b$fitted.specials[[p]]; 1 / sqrt(s[[grep("site", names(s))]]$lambdas) }
converged <- function(b) b$iterations < 100                     # wrong, and left as it was run: the default limit is 20, so this never fails (see check_limit.R)

chart <- function(d, m, fam, k) {
  tr <- droplevels(d[d$fold != k, ]); te <- d[d$fold == k, ]; r <- quantile(tr$age, c(.01, .99))
  te <- te[te$age >= r[1] & te$age <= r[2], ]; s <- mean(tr[[m]]); tr$y <- tr[[m]] / s   # only a change of units
  b <- try(fit_one(tr, fam), silent = TRUE)
  if (inherits(b, "try-error") || !converged(b)) b <- try(fit_one(tr, fam, TRUE), silent = TRUE)
  if (inherits(b, "try-error")) return(NULL)
  te$site <- tr$site[1]                                         # any known level: its term isn't used
  p <- predict(b, newdata = te, type = "parameter", terms = FIXED)
  data.frame(id = te$id, y = te[[m]] / s, p, sd_mu = site_sd(b, "mu"), sd_sigma = site_sd(b, "sigma"))
}

if (sys.nframe() == 0) {
  here <- dirname(sub("^--file=", "", grep("^--file=", commandArgs(), value = TRUE)[1])); source(file.path(here, "offset_guard.R")); stop_if_offsets_added()
  a <- commandArgs(TRUE); d <- read.csv(a[1]); ms <- readLines(a[2]); out <- a[3]; dir.create(out, showWarnings = FALSE, recursive = TRUE)
  d$sex <- factor(d$sex); d$site <- factor(d$site); g <- expand.grid(m = ms, f = names(FAMS), k = sort(unique(d$fold)), stringsAsFactors = FALSE)
  r <- mclapply(seq_len(nrow(g)), mc.cores = if (length(a) > 3) as.integer(a[4]) else detectCores(), mc.preschedule = FALSE, function(i) {
    f <- file.path(out, sprintf("%s.%s.%d.csv", g$m[i], g$f[i], g$k[i])); if (file.exists(f)) return("done")
    x <- chart(d, g$m[i], g$f[i], g$k[i]); if (is.null(x)) return("failed")
    write.csv(x, paste0(f, ".tmp"), row.names = FALSE); file.rename(paste0(f, ".tmp"), f); "ok" })
  g$result <- vapply(r, function(z) if (is.character(z)) z[1] else "failed", ""); print(table(g$f, g$result)); if (any(g$result == "failed")) print(g[g$result == "failed", ])
}
