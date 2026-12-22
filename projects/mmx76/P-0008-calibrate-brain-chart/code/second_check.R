# Second calculation of the main averages, in R with gamlss.dist and optim. It shares no calibration code, and no random draws, with run.py.
# Usage: Rscript second_check.R charts_dir people.csv out.csv n_measures draws cores
suppressMessages({library(gamlss.dist); library(parallel)})
a <- commandArgs(TRUE); who <- read.csv(a[2])[c("id", "site")]; nm <- as.integer(a[4]); B <- as.integer(a[5])
f <- list.files(a[1], "csv$"); info <- do.call(rbind, strsplit(sub("[.]csv$", "", f), ".", fixed = TRUE)); reg <- setdiff(unique(info[, 1]), c("mean_thickness", "total_area", "total_volume"))
set.seed(77); pick <- sort(sample(reg, min(nm, length(reg))))
P <- list(GG = function(y, p, o) pGG(y, p$mu * exp(o[1]), p$sigma * exp(o[2]), p$nu), BCT = function(y, p, o) pBCTo(y, p$mu * exp(o[1]), p$sigma * exp(o[2]), p$nu, p$tau))
D <- list(GG = function(y, p, o) dGG(y, p$mu * exp(o[1]), p$sigma * exp(o[2]), p$nu, log = TRUE), BCT = function(y, p, o) dBCTo(y, p$mu * exp(o[1]), p$sigma * exp(o[2]), p$nu, p$tau, log = TRUE))
Q <- list(GG = function(q, p, o) qGG(q, p$mu * exp(o[1]), p$sigma * exp(o[2]), p$nu), BCT = function(q, p, o) qBCTo(q, p$mu * exp(o[1]), p$sigma * exp(o[2]), p$nu, p$tau))
opt <- function(g, k) { h <- function(o) { v <- -g(c(o, 0)[1:2]); if (is.finite(v)) v else 1e10 }
  if (k == 1) c(optimize(h, c(-1, 1), tol = 1e-8)$minimum, 0) else { r <- optim(c(0, 0), h, control = list(reltol = 1e-12, maxit = 2000)); optim(r$par, h, control = list(reltol = 1e-12, maxit = 2000))$par } }
one <- function(j) {
  d <- merge(read.csv(file.path(a[1], f[j])), who); m <- info[j, 1]; fam <- info[j, 2]; set.seed(j); out <- NULL
  for (s in split(d, d$site)) { N <- nrow(s); if (N < 20) next
    z0 <- c(0, 0); lo0 <- Q[[fam]](.025, s, z0); hi0 <- Q[[fam]](.975, s, z0); out <- rbind(out, data.frame(site = s$site[1], n = 0, arm = "unadjusted", total = mean(s$y < lo0 | s$y > hi0)))
    if (N < 70 || !(m %in% pick)) next
    sd <- c(s$sd_mu[1], s$sd_sigma[1]); typ <- as.data.frame(lapply(s[intersect(c("mu", "sigma", "nu", "tau"), names(s))], median))
    for (n in c(5, 10, 20, 50)) { r <- matrix(NA, B, 5)
      for (b in 1:B) { i <- sample(N, n); cal <- s[i, ]; te <- s[-i, ]; L <- function(o) sum(D[[fam]](cal$y, cal, o))
        out_of <- function(o, cut) { p <- P[[fam]](te$y, te, o); mean(p < pnorm(-cut) | p > pnorm(cut)) }
        o1 <- opt(L, 1); o2 <- opt(L, 2); post <- function(o) L(o) - sum((o / sd)^2) / 2; oe <- opt(post, 2)
        se <- pmin(sd, c(median(cal$sigma), .75) / sqrt(n) * 1.2) * 4; G <- expand.grid(oe[1] + se[1] * seq(-1, 1, length.out = 15), oe[2] + se[2] * seq(-1, 1, length.out = 15))
        w <- apply(G, 1, post); w <- exp(w - max(w)); w <- w / sum(w)
        miss <- function(cc) { e <- Q[[fam]](pnorm(c(-cc, cc)), typ[c(1, 1), , drop = FALSE], oe); sum(w * (1 - apply(G, 1, function(g) diff(P[[fam]](e, typ[c(1, 1), , drop = FALSE], g))))) - .05 }
        ce <- if (b <= B / 2) uniroot(miss, c(1.5, 6), tol = 1e-5)$root else NA
        k <- min(ceiling(.975 * (n + 1) - 1e-9), n); cl <- sort(lo0[i] - cal$y)[k]; cu <- sort(cal$y - hi0[i])[k]
        r[b, ] <- c(out_of(o1, qnorm(.975)), out_of(o2, qnorm(.975)), out_of(o2, qt(.975, n - 1) * sqrt((n + 1) / (n - 1))), if (is.na(ce)) NA else out_of(oe, ce), mean(te$y < lo0[-i] - cl | te$y > hi0[-i] + cu)) }
      out <- rbind(out, data.frame(site = s$site[1], n = n, arm = c("loc", "plain", "adjusted", "eb", "reform"), total = colMeans(r, na.rm = TRUE))) } }
  if (!is.null(out)) cbind(out, measure = m, family = fam)
}
jobs <- which(info[, 1] %in% reg); r <- mclapply(jobs, one, mc.cores = as.integer(a[6]), mc.preschedule = FALSE)
bad <- vapply(r, inherits, TRUE, "try-error"); if (any(bad)) { print(r[[which(bad)[1]]]); stop(sum(bad), " charts failed") }
write.csv(do.call(rbind, r), a[3], row.names = FALSE); cat("measures", pick, "\n")
