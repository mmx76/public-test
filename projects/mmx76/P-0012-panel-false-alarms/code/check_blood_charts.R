# The gamlss2 blood charts against the original gamlss package, for every test in one held-out round. Written by AI (Claude).
# Usage: Rscript check_blood_charts.R blood.csv tests.txt held_out_round result.tsv P0008_code_dir [cores]
a <- commandArgs(TRUE); here <- dirname(sub("^--file=", "", grep("^--file=", commandArgs(), value = TRUE)[1]))
args <- a; commandArgs <- function(...) c(a[1], a[2], tempdir(), a[5], "1")            # fit_blood.R reads its arguments when it is sourced
sys_source <- function(f) { e <- parse(f); for (x in e) if (!identical(x[[1]], as.name("if"))) eval(x, globalenv()) }
sys_source(file.path(here, "fit_blood.R")); suppressMessages(library(gamlss))
d <- read.csv(args[1]); d$sex <- factor(d$sex); ms <- readLines(args[2]); tr <- droplevels(d[d$round != args[3], ]); tr$round <- factor(tr$round)
r <- parallel::mclapply(ms, mc.cores = as.integer(if (length(args) > 5) args[6] else 1), function(m) {
  tr$y <- tr[[m]] / mean(tr[[m]]); assign("TR", tr, globalenv()); b <- fit_blood(tr, "BCT"); p <- to_par(as.matrix(predict(b, newdata = tr, type = "link")))
  g <- try(suppressWarnings(gamlss(y ~ sex + round + pvc(age, by = sex), sigma.formula = ~ sex + round + pvc(age, by = sex), data = TR, family = BCTo, weights = w, trace = FALSE, control = gamlss.control(n.cyc = 100, trace = FALSE))), silent = TRUE)
  if (inherits(g, "try-error")) return(data.frame(test = m, note = "gamlss failed"))
  z <- function(q) qnorm(pmin(pmax(pBCTo(tr$y, q[[1]], q[[2]], q[[3]], q[[4]]), 1e-12), 1 - 1e-12)); u <- z(p); v <- z(list(fitted(g, "mu"), fitted(g, "sigma"), fitted(g, "nu"), fitted(g, "tau")))
  data.frame(test = m, nu_gamlss2 = p$nu[1], nu_gamlss = fitted(g, "nu")[1], tau_gamlss2 = p$tau[1], tau_gamlss = fitted(g, "tau")[1], correlation = cor(u, v), median_gap = median(abs(u - v)), gap_95 = unname(quantile(abs(u - v), .95)),
             beyond_gamlss2 = weighted.mean(abs(u) > 1.959964, tr$w), beyond_gamlss = weighted.mean(abs(v) > 1.959964, tr$w), far_gamlss2 = weighted.mean(abs(u) > 3, tr$w), far_gamlss = weighted.mean(abs(v) > 3, tr$w), note = "")
})
r <- do.call(rbind, lapply(r, function(x) if (is.data.frame(x) && ncol(x) > 2) x else NULL)); write.table(format(r, digits = 4), args[4], sep = "\t", row.names = FALSE, quote = FALSE); print(r, digits = 3)
