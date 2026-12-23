# Third calculation, in R with gamlss.dist and optim: the secondary results the article uses. It shares no calibration code and no random draws with run.py or secondary.py.
# "shrunk" copies the estimator in the original brain charts' public code (Ranef.MLE.Func in github.com/brainchart/Lifespan, 301.functions.r): the offsets maximize
# log likelihood + log N(offset; 0, the chart's random-effect SD), found by Nelder-Mead from zero with optim's defaults, and are then plugged in with the usual cutoff.
# Usage: Rscript third_check.R charts_dir people.csv out.csv n_measures draws cores
suppressMessages({library(gamlss.dist); library(parallel)})
a <- commandArgs(TRUE); who <- read.csv(a[2])[c("id", "site", "age")]; nm <- as.integer(a[4]); B <- as.integer(a[5])
f <- list.files(a[1], "csv$"); info <- do.call(rbind, strsplit(sub("[.]csv$", "", f), ".", fixed = TRUE)); reg <- setdiff(unique(info[, 1]), c("mean_thickness", "total_area", "total_volume"))
set.seed(4242); pick <- sort(sample(reg, nm))
par4 <- function(p, o) list(mu = p$mu * exp(o[1]), sigma = p$sigma * exp(o[2]))
P <- list(GG = function(y, p, o) { q <- par4(p, o); pGG(y, q$mu, q$sigma, p$nu + o[3]) }, BCT = function(y, p, o) { q <- par4(p, o); pBCTo(y, q$mu, q$sigma, p$nu + o[3], pmin(p$tau, 1e5) * exp(o[4])) })
D <- list(GG = function(y, p, o) { q <- par4(p, o); dGG(y, q$mu, q$sigma, p$nu + o[3], log = TRUE) }, BCT = function(y, p, o) { q <- par4(p, o); dBCTo(y, q$mu, q$sigma, p$nu + o[3], pmin(p$tau, 1e5) * exp(o[4]), log = TRUE) })
Q <- list(GG = function(u, p, o) { q <- par4(p, o); qGG(u, q$mu, q$sigma, p$nu + o[3]) }, BCT = function(u, p, o) { q <- par4(p, o); qBCTo(u, q$mu, q$sigma, p$nu + o[3], pmin(p$tau, 1e5) * exp(o[4])) })
z4 <- function(o) c(o, rep(0, 4 - length(o)))
ml <- function(g, k, start = rep(0, k)) { h <- function(o) { v <- tryCatch(suppressWarnings(-g(z4(o))), error = function(e) Inf); if (is.finite(v)) v else 1e10 }
  r <- optim(start, h, control = list(reltol = 1e-11, maxit = 4000)); z4(optim(r$par, h, control = list(reltol = 1e-11, maxit = 4000))$par) }
tmp <- sub("[.]csv$", ".parts", a[3]); dir.create(tmp, showWarnings = FALSE)
one <- function(j) {
  if (file.exists(file.path(tmp, paste0(j, ".rds")))) return(TRUE)
  d <- merge(read.csv(file.path(a[1], f[j])), who); m <- info[j, 1]; fam <- info[j, 2]; set.seed(9000 + j); out <- NULL; est <- NULL
  for (s in split(d, d$site)) { N <- nrow(s); if (N < 70) next
    sd <- c(s$sd_mu[1], s$sd_sigma[1]); typ <- as.data.frame(lapply(s[intersect(c("mu", "sigma", "nu", "tau"), names(s))], median))
    calc <- function(cal, te, deep, levels) { n <- nrow(cal); L <- function(o) sum(D[[fam]](cal$y, cal, o)); post <- function(o) L(o) - sum((o[1:2] / sd)^2) / 2; r <- c()
      o2 <- ml(L, 2); oe <- ml(post, 2); h <- function(th) { v <- tryCatch(suppressWarnings(-(L(z4(th)) + sum(dnorm(th, 0, sd, log = TRUE)))), error = function(e) Inf); if (is.finite(v)) v else 1e10 }; os <- z4(optim(c(0, 0), h)$par)
      flag <- function(o, cut) { p <- P[[fam]](te$y, te, o); mean(p < pnorm(-cut) | p > pnorm(cut)) }
      if (deep) { se <- pmin(sd, c(median(cal$sigma), .75) / sqrt(n) * 1.2) * 4; G <- expand.grid(oe[1] + se[1] * seq(-1, 1, length.out = 13), oe[2] + se[2] * seq(-1, 1, length.out = 13)); w <- apply(G, 1, function(g) post(z4(g))); w <- exp(w - max(w)); w <- w / sum(w) }
      for (al in levels) { q <- qnorm(1 - al / 2); lo <- Q[[fam]](al / 2, s, rep(0, 4)); hi <- Q[[fam]](1 - al / 2, s, rep(0, 4)); i <- match(cal$id, s$id); t <- match(te$id, s$id)
        k <- min(ceiling((1 - al / 2) * (n + 1) - 1e-9), n); cl <- sort(lo[i] - cal$y)[k]; cu <- sort(cal$y - hi[i])[k]
        r <- c(r, setNames(c(flag(o2, q), flag(o2, qt(1 - al / 2, n - 1) * sqrt((n + 1) / (n - 1))), flag(os, q), mean(te$y < lo[t] - cl | te$y > hi[t] + cu)), paste(c("plain", "adjusted", "shrunk", "reform"), al)))
        r <- c(r, setNames(if (deep) { miss <- function(cc) { e <- Q[[fam]](pnorm(c(-cc, cc)), typ[c(1, 1), , drop = FALSE], oe); sum(w * (1 - apply(G, 1, function(g) diff(P[[fam]](e, typ[c(1, 1), , drop = FALSE], z4(g)))))) - al }; flag(oe, uniroot(miss, c(1.2, 6), tol = 1e-5, extendInt = "downX")$root) } else NA, paste("eb", al))) }
      if (identical(levels, c(.05, .1, .01))) { o3 <- ml(L, 3, o2[1:3]); r <- c(r, "three 0.05" = flag(o3, qnorm(.975))); if (fam == "BCT") r <- c(r, "four 0.05" = flag(ml(L, 4, o3), qnorm(.975))) }
      est <<- rbind(est, data.frame(fam, n, gap_mu = os[1] - oe[1], gap_sigma = os[2] - oe[2], sd_mu = sd[1], sd_sigma = sd[2])); r }
    add <- function(R, n, what) out <<- rbind(out, data.frame(site = s$site[1], analysis = what, n = n, arm = colnames(R), total = colMeans(R, na.rm = TRUE)))
    for (n in c(5, 10, 20, 50)) add(do.call(rbind, lapply(1:B, function(b) { i <- sample(N, n); calc(s[i, ], s[-i, ], b <= B / 4, c(.05, .1, .01)) })), n, "random")
    if (N >= 80) { o <- order(s$age, runif(N)); h <- N %/% 2; hs <- list(young = o[1:h], old = o[(h + 1):N])
      go <- function(p, q, what) add(do.call(rbind, lapply(1:B, function(b) { if (is.null(p)) { x <- sample(N); p <- x[1:h]; q <- x[(h + 1):N] }; calc(s[sample(p, 30), ], s[q, ], b <= B / 4, .05) })), 30, what)
      go(hs$young, hs$old, "young_to_old"); go(hs$old, hs$young, "old_to_young"); go(NULL, NULL, "halves") } }
  if (!is.null(out)) saveRDS(list(cbind(out, measure = m, family = fam), est), file.path(tmp, paste0(j, ".rds"))); TRUE
}
jobs <- which(info[, 1] %in% pick); r <- mclapply(jobs, one, mc.cores = as.integer(a[6]), mc.preschedule = FALSE)
bad <- vapply(r, inherits, TRUE, "try-error"); if (any(bad)) { print(r[[which(bad)[1]]]); stop(sum(bad), " charts failed") }
r <- lapply(list.files(tmp, "rds$", full.names = TRUE), readRDS)
write.csv(do.call(rbind, lapply(r, `[[`, 1)), a[3], row.names = FALSE); write.csv(do.call(rbind, lapply(r, `[[`, 2)), sub("csv$", "offsets.csv", a[3]), row.names = FALSE); cat("measures", pick, "\n")
