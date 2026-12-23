# Why third_check.R and refit.py differ for three-parameter GG fits with 5 or 10 people. Usage: Rscript shape_limit.R charts_dir 2,2,15 people.csv
# same samples, three-parameter GG fit with and without the main code's limit on the offsets
suppressMessages({library(gamlss.dist); library(parallel)}); LIM <- as.numeric(strsplit(commandArgs(TRUE)[2], ",")[[1]]); d0 <- commandArgs(TRUE)[1]
who <- read.csv(commandArgs(TRUE)[3])[c("id", "site")]
ms <- c("lh_paracentral_area","rh_cuneus_volume","rh_insula_volume","lh_parsorbitalis_thickness")
J <- expand.grid(m = ms, k = 0:4, stringsAsFactors = FALSE)
one <- function(j) { set.seed(j); d <- merge(read.csv(file.path(d0, sprintf("%s.GG.%d.csv", J$m[j], J$k[j]))), who); out <- NULL
 for (s in split(d, d$site)) { N <- nrow(s); if (N < 70) next
  F <- function(x, o) pGG(x$y, x$mu * exp(o[1]), x$sigma * exp(o[2]), x$nu + o[3])
  fit <- function(cal, lim) { h <- function(o) { if (lim && any(abs(o) > LIM)) return(1e10); v <- tryCatch(suppressWarnings(-sum(dGG(cal$y, cal$mu * exp(o[1]), cal$sigma * exp(o[2]), cal$nu + o[3], log = TRUE))), error = function(e) Inf); if (is.finite(v)) v else 1e10 }
   o <- c(0, 0, 0); for (r in 1:3) o <- optim(o, h, control = list(reltol = 1e-11, maxit = 4000))$par; o }
  for (n in c(5, 10, 20)) for (b in 1:12) { i <- sample(N, n); for (lim in c(TRUE, FALSE)) { o <- fit(s[i, ], lim); p <- tryCatch(F(s[-i, ], o), error = function(e) NA); out <- rbind(out, data.frame(n, lim, fpr = mean(p < .025 | p > .975), nu = abs(o[3]))) } } }
 out }
r <- do.call(rbind, mclapply(1:nrow(J), one, mc.cores = 4, mc.preschedule = FALSE)); print(aggregate(cbind(fpr, nu > 10, nu > 50) ~ lim + n, r, mean))
