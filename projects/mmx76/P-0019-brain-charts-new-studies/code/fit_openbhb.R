# The OpenBHB charts, one per measure, fitted with P-0008's own fit_one(), and their parameters on a grid of ages for each sex (site effects at zero).
# Usage: Rscript fit_openbhb.R P0008_code_folder openbhb_train.csv out_folder [cores]        (resumable)
# Charts: GG on everyone (GG.100), GG on random tenths, quarters and halves (GG.10, GG.25, GG.50), and BCT on everyone (BCT.100).
a <- commandArgs(TRUE); suppressMessages({library(gamlss.dist); library(gamlss2); library(parallel)})
source(file.path(a[1], "fit_charts.R")); source(file.path(a[1], "offset_guard.R")); stop_if_offsets_added()
d <- read.csv(a[2]); out <- a[3]; dir.create(out, showWarnings = FALSE, recursive = TRUE); ms <- setdiff(names(d), c("id", "site", "age", "sex", "order"))
d$sex <- factor(d$sex, levels = 0:1); d$site <- factor(d$site); full <- range(d$age); g <- expand.grid(m = ms, v = c("GG.100", "BCT.100", "GG.10", "GG.25", "GG.50"), stringsAsFactors = FALSE)
converged <- function(b) b$iterations < 20                       # gamlss2 at f34c742 stops after 20 outer steps; P-0008's fit_charts.R took the limit to be 100
one <- function(i) {
  m <- g$m[i]; v <- strsplit(g$v[i], ".", fixed = TRUE)[[1]]; f <- file.path(out, sprintf("%s.%s.csv", m, g$v[i])); if (file.exists(f)) return("done")
  tr <- droplevels(d[d$order < round(as.numeric(v[2]) / 100 * nrow(d)), ]); s <- mean(tr[[m]]); tr$y <- tr[[m]] / s
  b <- try(fit_one(tr, v[1]), silent = TRUE); more <- inherits(b, "try-error") || !converged(b)
  if (more) b <- try(fit_one(tr, v[1], TRUE), silent = TRUE); if (inherits(b, "try-error")) return("failed")
  r <- range(tr$age); te <- expand.grid(age = seq(5, 90, by = .1), sex = factor(0:1, levels = 0:1)); te <- te[te$age >= full[1] - .1 & te$age <= full[2] + .1, ]
  te$site <- tr$site[1]; q <- te; q$age <- pmin(pmax(q$age, r[1]), r[2])                    # a small chart holds its end value outside its own ages
  p <- predict(b, newdata = q, type = "parameter", terms = FIXED); names(p) <- sub("[.].*", "", names(p))
  x <- data.frame(age = te$age, male = as.integer(as.character(te$sex)), p); x$mu <- x$mu * s; x$sd_mu <- site_sd(b, "mu"); x$sd_sigma <- site_sd(b, "sigma"); x$iterations <- b$iterations
  write.csv(x, paste0(f, ".tmp"), row.names = FALSE); file.rename(paste0(f, ".tmp"), f); if (more) "refitted" else "ok"
}
r <- mclapply(seq_len(nrow(g)), one, mc.cores = if (length(a) > 3) as.integer(a[4]) else detectCores(), mc.preschedule = FALSE)
g$result <- vapply(r, function(z) if (is.character(z)) z[1] else "failed", ""); print(table(g$v, g$result)); if (any(g$result == "failed")) print(g[g$result == "failed", ])
