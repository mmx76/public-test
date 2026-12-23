# Fits the charts of the plan (section 3) with gamlss2, for both datasets. Written by AI (Claude). Resumable.
#   Rscript charts.R brain people.csv measures.txt out_dir [families] [cores]
#   Rscript charts.R blood people.csv measures.txt out_dir [families] [cores]
# Every file goes to out_dir, outside the repository. For each measure, family and held-out part:
#   <measure>.<family>.<part>.csv    held-out people: the chart's parameters, and the chart's spread between sites
#   <measure>.<family>.<part>.z.csv  people the chart was built from: z-scores, given age, sex and their own site
# Brain charts are P-0008's own (its fit_charts.R is loaded here). Blood charts have a smooth age curve for each sex and
# a level and spread for each survey round; the chart is the average of the three rounds it was built from.
suppressMessages({library(gamlss.dist); library(gamlss2); library(parallel)})
here <- dirname(sub("^--file=", "", grep("^--file=", commandArgs(), value = TRUE)[1]))
p8 <- file.path(here, "..", "..", "P-0008-calibrate-brain-chart", "code")
source(file.path(p8, "fit_charts.R")); source(file.path(p8, "offset_guard.R"))

zscore <- function(y, p, fam) {
  a <- as.list(p); names(a) <- c("mu", "sigma", "nu", "tau")[seq_along(a)]
  f <- if (fam == "GG") pGG else pBCTo
  up <- do.call(f, c(list(q = y), a, list(lower.tail = FALSE))); lo <- do.call(f, c(list(q = y), a))
  ifelse(lo < .5, qnorm(pmax(lo, 1e-15)), -qnorm(pmax(up, 1e-15)))
}

keep_fit <- function(f) { b <- try(f(FALSE), silent = TRUE); if (inherits(b, "try-error") || !converged(b)) b <- try(f(TRUE), silent = TRUE); b }

brain <- function(d, m, fam, k) {
  tr <- droplevels(d[d$fold != k, ]); te <- d[d$fold == k, ]; r <- quantile(tr$age, c(.01, .99))
  te <- te[te$age >= r[1] & te$age <= r[2], ]; s <- mean(tr[[m]]); tr$y <- tr[[m]] / s
  b <- keep_fit(function(more) fit_one(tr, fam, more)); if (inherits(b, "try-error")) return(NULL)
  own <- predict(b, newdata = tr, type = "parameter"); te$site <- tr$site[1]
  p <- predict(b, newdata = te, type = "parameter", terms = FIXED)
  list(new = data.frame(id = te$id, y = te[[m]] / s, unit = s, p, sd_mu = site_sd(b, "mu"), sd_sigma = site_sd(b, "sigma"), ok = converged(b)),
       ref = data.frame(id = tr$id, z = zscore(tr$y, own, fam)))
}

blood <- function(d, m, fam, k) {
  tr <- droplevels(d[d$round != k, ]); te <- d[d$round == k, ]; s <- mean(tr[[m]]); tr$y <- tr[[m]] / s; te$y <- te[[m]] / s
  tr$wt <- tr$w / ave(tr$w, tr$round); te$wt <- 1               # rounds count by their number of people
  fit <- function(more) {
    a <- list(y ~ s(age, by = sex) + sex + round | s(age, by = sex) + sex + round, data = tr, weights = quote(wt), family = FAMS[[fam]], trace = FALSE)
    if (more) a$maxit <- c(500, 50)
    do.call(gamlss2, a)
  }
  b <- keep_fit(fit); if (inherits(b, "try-error")) return(NULL)
  own <- predict(b, newdata = tr, type = "parameter"); R <- levels(tr$round)
  L <- lapply(R, function(u) { n <- te; n$round <- factor(u, levels = R); as.matrix(predict(b, newdata = n, type = "parameter")) })
  p <- L[[1]]; p[, "mu"] <- exp(Reduce(`+`, lapply(L, function(x) log(x[, "mu"]))) / 3); p[, "sigma"] <- exp(Reduce(`+`, lapply(L, function(x) log(x[, "sigma"]))) / 3)
  e <- function(q) sapply(L, function(x) mean(log(x[, q])))      # level and spread of each round, on the log scale
  a <- (e("mu") - mean(e("mu"))) / mean(p[, "sigma"]); v <- e("sigma") - mean(e("sigma"))
  list(new = data.frame(id = te$id, y = te$y, unit = s, p, var_mu = sum(a^2) / 2, var_sigma = sum(v^2) / 2, ok = converged(b)),
       ref = data.frame(id = tr$id, z = zscore(tr$y, own, fam)))
}

if (!is.null(here) && length(commandArgs(TRUE)) >= 4) {
  stop_if_offsets_added(); a <- commandArgs(TRUE); what <- a[1]; d <- read.csv(a[2]); ms <- readLines(a[3]); out <- a[4]
  fams <- if (length(a) > 4) strsplit(a[5], ",")[[1]] else c("BCT", "GG"); dir.create(out, showWarnings = FALSE, recursive = TRUE)
  d$sex <- factor(d$sex); if (what == "brain") d$site <- factor(d$site) else d$round <- factor(d$round)
  parts <- if (what == "brain") sort(unique(d$fold)) else levels(d$round); f1 <- if (what == "brain") brain else blood
  g <- expand.grid(m = ms, k = parts, f = fams, stringsAsFactors = FALSE)
  r <- mclapply(seq_len(nrow(g)), mc.cores = if (length(a) > 5) as.integer(a[6]) else detectCores(), mc.preschedule = FALSE, function(i) {
    f <- file.path(out, sprintf("%s.%s.%s.csv", g$m[i], g$f[i], g$k[i])); if (file.exists(f)) return("done")
    x <- f1(d, g$m[i], g$f[i], g$k[i]); if (is.null(x)) return("failed")
    write.csv(x$ref, sub("csv$", "z.csv", f), row.names = FALSE)
    write.csv(x$new, paste0(f, ".tmp"), row.names = FALSE); file.rename(paste0(f, ".tmp"), f); if (x$new$ok[1]) "ok" else "not converged" })
  g$result <- vapply(r, function(z) if (is.character(z)) z[1] else "failed", ""); print(table(g$f, g$result)); if (any(!g$result %in% c("ok", "done"))) print(g[!g$result %in% c("ok", "done"), ])
}
