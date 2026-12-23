# P-0008's charts fitted with the original gamlss package instead of gamlss2, in the same layout, for p0008_rates.py.
# The output has one row per person, so it stays outside the repository.
# Usage: Rscript checks/p0008_gamlss.R people.csv measures.txt out_folder [processes]
suppressMessages({library(gamlss); library(chartlocal)}); a <- commandArgs(TRUE); d <- read.csv(a[1]); out <- a[3]
d$sex <- factor(d$sex); d$site <- factor(d$site); dir.create(out, showWarnings = FALSE)
g <- expand.grid(k = sort(unique(d$fold)), f = c("GG", "BCT"), m = readLines(a[2]), stringsAsFactors = FALSE)
one <- function(i) {
  file <- file.path(out, sprintf("%s.%s.%d.csv", g$m[i], g$f[i], g$k[i])); if (file.exists(file)) return("done")
  tr <- droplevels(d[d$fold != g$k[i], ]); te <- d[d$fold == g$k[i], ]; r <- quantile(tr$age, c(0.01, 0.99))
  te <- te[te$age >= r[1] & te$age <= r[2], ]; s <- mean(tr[[g$m[i]]]); tr$y <- tr[[g$m[i]]] / s
  tr <- tr[c("y", "age", "sex", "site")]; fam <- if (g$f[i] == "GG") GG else BCTo
  b <- gamlss(y ~ pb(age) + sex + random(site), ~ pb(age) + sex + random(site), data = tr, family = fam, control = gamlss.control(n.cyc = 300, trace = FALSE))
  sd <- chart_site_sd(b)
  write.csv(data.frame(id = te$id, y = te[[g$m[i]]] / s, chart_params(b, te), sd_mu = sd[["mu"]], sd_sigma = sd[["sigma"]]), file, row.names = FALSE)
  if (b$converged) "converged" else "not converged"
}
r <- parallel::mclapply(seq_len(nrow(g)), function(i) tryCatch(one(i), error = function(e) paste("failed:", conditionMessage(e))), mc.cores = as.integer(c(a[4], 3)[1 + is.na(a[4])]), mc.preschedule = FALSE)
print(table(g$f, unlist(r)))
