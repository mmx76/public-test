# The main numbers again, by a second route in R that shares no code with the main run. Written by AI (Claude).
#   Rscript recheck.R blood|brain D out_folder NHANES_folder
# D holds the main run's files. same_people.py names the draws to repeat, so that the two routes can be compared on the same people.
# What differs from the main run: NHANES is read and filtered here again; blood charts use the original gamlss package with
# natural splines; the site adjustment is found with optim() and averaged on a grid; the effective number of tests comes from
# numerical integration (mvtnorm); H1's interval comes from the survey package.
# Brain charts are read from the main run's files, since fitting 1,020 charts twice would add little.
suppressWarnings(suppressMessages({library(parallel); library(mvtnorm); library(foreign); library(splines)})); options(warn = 1)
a <- commandArgs(TRUE); what <- a[1]; dir <- a[2]; out <- file.path(a[3], paste0("recheck_", what, ".txt")); nh <- a[4]; same <- read.csv(file.path(dir, paste0("same_people_", what, ".csv")))
RNGkind("L'Ecuyer-CMRG"); set.seed(4711); n <- 39; cores <- 4
pick <- function(s, ids) { k <- same[same$site == s, ]; lapply(seq_len(nrow(k)), function(i) { v <- match(unlist(k[i, -(1:2)]), ids); list(local = v[1:n], new = v[-(1:n)][!is.na(v[-(1:n)])]) }) }
keep <- function(s, L) data.frame(site = s, draw = seq_along(L) - 1, usual = sapply(L, `[[`, "usual"), alarm_borrowed = sapply(L, function(o) o$alarmB[1]), alarm_conformal = sapply(L, function(o) o$alarmC[1]),
                                 borrowed = sapply(L, function(o) o$catchB[1]), conformal = sapply(L, function(o) o$catchC[1]), bonferroni = sapply(L, `[[`, "catchBonf"))

# ---- the Box-Cox t distribution, from its definition ------------------------------------------------------------------
bz <- function(y, m, s, v) (exp(v * log(y / m)) - 1) / (v * s)
loglik <- function(o, y, m, s, v, t) { m <- m * exp(o[1]); s <- s * exp(o[2]); sum(-v * log(m) - log(s) + dt(bz(y, m, s, v), t, log = TRUE) - pt(1 / (s * abs(v)), t, log.p = TRUE)) }
score <- function(y, m, s, v, t) {                             # z-score; both tails kept accurate
  z <- bz(y, m, s, v); b <- 1 / (s * abs(v)); cut <- if (v > 0) pt(-b, t) else 0; k <- pt(b, t)
  lo <- (pt(z, t) - cut) / k; up <- if (v > 0) pt(-z, t) / k else (pt(-z, t) - pt(-b, t)) / k
  ifelse(lo < .5, qnorm(pmax(lo, 1e-15)), -qnorm(pmax(up, 1e-15))) }
back <- function(z, m, s, v, t) { b <- 1 / (s * abs(v)); cut <- if (v > 0) pt(-b, t) else 0; x <- qt(cut + pnorm(pmin(pmax(z, -7.94), 7.94)) * pt(b, t), t); m * pmax(1 + v * s * x, 1e-9)^(1 / v) }   # probabilities kept above 1e-15, as in the main run
mode <- function(y, m, s, v, t, sd) optim(c(0, 0), function(o) -(loglik(o, y, m, s, v, t) - sum(o^2 / sd^2) / 2), method = "BFGS", control = list(reltol = 1e-10, parscale = pmax(sd, .02) / 3))$par
cloud <- function(y, m, s, v, t, sd) {                         # plausible site offsets on a grid, with their weights
  f <- function(o) loglik(o, y, m, s, v, t) - sum(o^2 / sd^2) / 2; o <- mode(y, m, s, v, t, sd)
  w1 <- min(1 / sqrt(length(y) / mean(s)^2 + 1 / sd[1]^2), sd[1]); w2 <- min(1 / sqrt(length(y) + 1 / sd[2]^2), sd[2])
  G <- as.matrix(expand.grid(o[1] + w1 * seq(-4.8, 4.8, .8), o[2] + w2 * seq(-4.8, 4.8, .8))); l <- apply(G, 1, f); w <- exp(l - max(l)); k <- w > 1e-5; list(o = G[k, , drop = FALSE], w = w[k] / sum(w[k])) }
pval <- function(y, half, m, s, v, t, cl) {                    # two-sided, averaged over the cloud
  up <- lo <- numeric(length(y))
  for (i in seq_along(cl$w)) { mm <- m * exp(cl$o[i, 1]); ss <- s * exp(cl$o[i, 2])
    lo <- lo + cl$w[i] * pnorm(score(y + half, mm, ss, v, t)); up <- up + cl$w[i] * pnorm(-score(pmax(y - half, 1e-9), mm, ss, v, t)) }
  pmin(2 * pmin(up, lo), 1) }

borrowed <- function(R) { set.seed(9); q <- qmvnorm(.95, tail = "both.tails", corr = R, algorithm = GenzBretz(maxpts = 2e5, abseps = 2e-4), interval = c(2, 6))$quantile; c(cut = q, effective = .05 / (2 * pnorm(-q))) }

# One draw. S: y, half (people x tests, tests), mu, sigma (people x tests), nu, tau (tests), sd (tests x 2), whole (tests x 2)
one <- function(S, local, new, cut, pushes = c(-3, 3)) {
  J <- ncol(S$y); P <- length(new); z0 <- zs <- NULL; p0 <- matrix(0, P, J); zn <- p0; zl <- array(0, c(P, n, J)); pp <- zz <- array(0, c(P, J, length(pushes))); zzl <- array(0, c(P, n, J, length(pushes)))
  for (j in seq_len(J)) {
    m <- S$mu[, j]; s <- S$sigma[, j]; v <- S$nu[j]; t <- S$tau[j]; y <- S$y[, j]; sd <- S$sd[j, ]; cl <- cloud(y[local], m[local], s[local], v, t, sd)
    W <- S$whole[j, ]; at <- function(x) back(score(y[new], m[new] * exp(W[1]), s[new] * exp(W[2]), v, t) + x, m[new] * exp(W[1]), s[new] * exp(W[2]), v, t)
    full <- function(yy) t(sapply(seq_len(P), function(i) { k <- c(local, new[i]); q <- c(y[local], yy[i]); o <- mode(q, m[k], s[k], v, t, sd); abs(score(q, m[k] * exp(o[1]), s[k] * exp(o[2]), v, t)) }))
    p0[, j] <- pval(y[new], S$half[j], m[new], s[new], v, t, cl); f <- full(y[new]); zn[, j] <- f[, n + 1]; zl[, , j] <- f[, 1:n]
    for (h in seq_along(pushes)) { yy <- at(pushes[h]); pp[, j, h] <- pval(yy, S$half[j], m[new], s[new], v, t, cl); f <- full(yy); zz[, j, h] <- f[, n + 1]; zzl[, , j, h] <- f[, 1:n] }
  }
  top <- apply(zl, 1:2, max); second <- function(M) apply(M, 1, function(r) sort(r, decreasing = TRUE)[2]); cc <- second(top); steps <- seq(1, 1.3, .005); zp <- function(p) -qnorm(p / 2)
  catchC <- matrix(0, J, length(steps))
  for (j in seq_len(J)) { rest <- apply(zl[, , -j, drop = FALSE], 1:2, max); for (h in seq_along(pushes)) { k <- second(pmax(rest, zzl[, , j, h])); catchC[j, ] <- catchC[j, ] + sapply(steps, function(a) mean(zz[, j, h] > k * a)) / length(pushes) } }
  list(usual = mean(apply(p0 < .05, 1, any)), alarmB = sapply(steps, function(a) mean(apply(zp(p0), 1, max) >= cut * a)), alarmC = sapply(steps, function(a) mean(apply(zn, 1, max) > cc * a)),
       bonf = mean(apply(p0 <= .05 / J, 1, any)), catchB = sapply(steps, function(a) mean(zp(pp) >= cut * a)), catchC = colMeans(catchC), catchBonf = mean(pp <= .05 / J))
}
fair <- function(M) which(colMeans(M) <= .05)[1]                # rows are sites
gather <- function(L) lapply(setNames(names(L[[1]]), names(L[[1]])), function(k) rowMeans(do.call(cbind, lapply(L, `[[`, k))))
wholes <- function(S) t(sapply(seq_len(ncol(S$y)), function(j) mode(S$y[, j], S$mu[, j], S$sigma[, j], S$nu[j], S$tau[j], S$sd[j, ])))
show <- function(x) { con <- file(out, "w"); for (k in names(x)) writeLines(paste(k, paste(format(x[[k]], digits = 6), collapse = " ")), con); close(con); print(x) }

if (what == "blood") {
  suppressMessages({library(gamlss.dist); library(gamlss); library(survey)}); R <- c("H", "I", "J", "L")
  V <- c("LBXSATSI", "LBXSAL", "LBXSAPSI", "LBXSASSI", "LBXSC3SI", "LBXSBU", "LBXSCA", "LBXSCLSI", "LBXSCK", "LBXSCR", "LBXSGTSI", "LBXSIR", "LBXSLDSI", "LBXSPH", "LBXSKSI", "LBXSNASI", "LBXSTB", "LBXSTP", "LBXSUA")
  told <- c("DIQ010", "MCQ160B", "MCQ160C", "MCQ160D", "MCQ160E", "MCQ160F", "MCQ160G", "MCQ160O", "MCQ160P", "KIQ022", "MCQ220", "MCQ170L")
  d <- do.call(rbind, lapply(R, function(r) {
    g <- function(f) { x <- read.xport(file.path(nh, paste0(f, "_", r, ".xpt"))); names(x) <- toupper(names(x)); x }
    x <- g("DEMO"); for (f in c("BIOPRO", "MCQ", "DIQ", "KIQ_U", "HUQ")) { y <- g(f); x <- merge(x, y[, c("SEQN", setdiff(names(y), names(x)))], by = "SEQN", all.x = TRUE) }
    no <- function(v, bad) if (v %in% names(x)) !(x[[v]] %in% bad) else TRUE
    k <- x$RIDAGEYR >= 20 & x$RIDAGEYR <= 79 & no("RIDEXPRG", 1) & no("HUQ010", 4:5); for (v in told) k <- k & no(v, 1)
    w <- if (r == "L") x$WTPH2YR else x$WTMEC2YR; k <- k & !is.na(w) & w > 0 & complete.cases(x[, V])
    data.frame(id = x$SEQN, round = r, age = x$RIDAGEYR, sex = factor(x$RIAGENDR), w = w, stratum = x$SDMVSTRA, psu = x$SDMVPSU, x[, V])[which(k), ] }))
  d$LBXSTB <- pmax(d$LBXSTB, .1); d$w1 <- d$w / ave(d$w, d$round); N <- table(d$round)
  steps <- c(1, .1, .01); half <- function(v) for (s in steps) if (mean(abs(v / s - round(v / s)) < 1e-3) >= .99) return(s / 2)
  fits <- mclapply(split(expand.grid(v = V, r = R, stringsAsFactors = FALSE), seq_len(76)), mc.cores = cores, function(g) {
    tr <- d[d$round != g$r, ]; te <- d[d$round == g$r, ]; tr$y <- tr[[g$v]]; tr$round <- factor(tr$round); q <- quantile(d$age, c(.25, .5, .75)); B <- c(20, 79)
    X <- function(x) model.matrix(~ sex * ns(age, knots = q, Boundary.knots = B), x)[, -1]; H <- contr.sum(3)[as.integer(tr$round), ]; colnames(H) <- c("r1", "r2")
    M <- cbind(X(tr), H); f <- gamlss(y ~ M, sigma.formula = ~ M, family = BCTo(mu.link = "log"), data = list(y = tr$y, M = M), weights = tr$w1, control = gamlss.control(trace = FALSE, n.cyc = 200))
    bm <- coef(f, "mu"); bs <- coef(f, "sigma"); Z <- cbind(1, X(te)); k <- ncol(Z); e <- function(b) { r <- b[k + 1:2]; c(r, -sum(r)) }
    s <- exp(drop(Z %*% bs[1:k])); list(mu = exp(drop(Z %*% bm[1:k])), sigma = s, nu = coef(f, "nu")[[1]], tau = min(exp(coef(f, "tau")[[1]]), 1e6), va = sum((e(bm) / mean(s))^2) / 2, vb = sum(e(bs)^2) / 2,
         z = score(tr$y, fitted(f, "mu"), fitted(f, "sigma"), coef(f, "nu")[[1]], min(exp(coef(f, "tau")[[1]]), 1e6))) })
  key <- expand.grid(v = V, r = R, stringsAsFactors = FALSE); res <- list(); x1 <- D1 <- NULL
  for (r in R) {
    F <- fits[key$r == r]; te <- d[d$round == r, ]; tr <- d[d$round != r, ]; get <- function(k) sapply(F, `[[`, k)
    S <- list(y = as.matrix(te[, V]), mu = get("mu"), sigma = get("sigma"), nu = get("nu"), tau = get("tau"), half = sapply(V, function(v) half(te[[v]])))
    S$sd <- cbind(sqrt(mean(get("va"))) * colMeans(S$sigma), sqrt(mean(get("vb")))); S$whole <- wholes(S); b <- borrowed(cov.wt(get("z"), wt = tr$w1, cor = TRUE)$cor)
    L <- mclapply(pick(c(H = "2013-2014", I = "2015-2016", J = "2017-2018", L = "2021-2023")[[r]], te$id), mc.cores = cores, function(w) {
      local <- w$local; o <- one(S, local, w$new, b[["cut"]])
      p <- sapply(seq_along(V), function(j) pval(S$y[, j], S$half[j], S$mu[, j], S$sigma[, j], S$nu[j], S$tau[j], cloud(S$y[local, j], S$mu[local, j], S$sigma[local, j], S$nu[j], S$tau[j], S$sd[j, ])))
      free <- !(seq_len(nrow(te)) %in% local); f <- apply(p < .05, 1, any); o$everyB <- sum((te$w * (apply(-qnorm(p / 2), 1, max) >= b[["cut"]]))[free]) / sum(te$w[free]); o$x <- ifelse(free, f, NA); o })
    x <- rowMeans(sapply(L, `[[`, "x"), na.rm = TRUE); x1 <- c(x1, x); L <- lapply(L, function(o) o[names(o) != "x"]); D1 <- rbind(D1, keep(c(H = "2013-2014", I = "2015-2016", J = "2017-2018", L = "2021-2023")[[r]], L)); res[[r]] <- c(gather(L), effective = b[["effective"]]); print(c(r, round(weighted.mean(x, te$w), 4), round(b, 3)))
  }
  write.csv(D1, file.path(a[3], "recheck_blood_draws.csv"), row.names = FALSE)
  des <- svydesign(~psu, strata = ~stratum, weights = ~w2, nest = TRUE, data = transform(d, x = x1, w2 = w / ave(w, round, FUN = sum))); m <- svymean(~x, des)
  G <- function(k) do.call(rbind, lapply(res, `[[`, k)); sB <- fair(G("alarmB")); sC <- fair(G("alarmC")); dif <- G("catchB")[, sB] - G("catchC")[, sC]
  show(list(H1 = coef(m)[[1]], H1_interval = as.numeric(confint(m, df = degf(des))), H2_blood = mean(dif), H2_by_round = dif, borrowed_false_alarms = mean(G("everyB")), conformal_false_alarms = mean(G("alarmC")[, 1]),
            effective = sapply(res, `[[`, "effective"), caught = c(borrowed = mean(G("catchB")[, 1]), conformal = mean(G("catchC")[, 1]), bonferroni = mean(G("catchBonf")))))
} else {
  p <- read.csv(file.path(dir, "brain_people.csv")); T <- readLines(file.path(dir, "m204.txt")); parts <- sort(unique(p$fold)); res <- Z <- list(); C <- 0; D1 <- NULL
  for (k in parts) {
    Q <- lapply(T, function(t) read.csv(file.path(dir, "charts_brain", sprintf("%s.BCT.%d.csv", t, k)))); R <- sapply(T, function(t) read.csv(file.path(dir, "charts_brain", sprintf("%s.BCT.%d.z.csv", t, k)))$z)
    get <- function(c) sapply(Q, `[[`, c); C <- C + cor(R) / length(parts); b <- borrowed(cor(R)); e <- p[match(Q[[1]]$id, p$id), ]
    A <- list(y = get("y"), mu = get("mu"), sigma = get("sigma")); nu <- get("nu")[1, ]; tau <- pmin(get("tau")[1, ], 1e6); sd <- cbind(get("sd_mu")[1, ], get("sd_sigma")[1, ]); sd <- pmax(sd, 1e-4)
    out1 <- mclapply(unique(e$site), mc.cores = cores, mc.preschedule = FALSE, function(s) {
      i <- which(e$site == s); S <- c(lapply(A, function(x) x[i, , drop = FALSE]), list(nu = nu, tau = tau, sd = sd, half = 0 * nu)); S$whole <- wholes(S)
      z <- sapply(seq_along(T), function(j) score(S$y[, j], S$mu[, j] * exp(S$whole[j, 1]), S$sigma[, j] * exp(S$whole[j, 2]), nu[j], tau[j])); z <- matrix(z, length(i))
      L <- if (length(i) >= 45) lapply(pick(s, e$id[i]), function(w) one(S, w$local, w$new, b[["cut"]]))
      list(site = s, group = e$group[i[1]], z = z, D = if (!is.null(L)) keep(s, L), L = if (!is.null(L)) gather(L)) })
    for (o in out1) { Z[[length(Z) + 1]] <- o[c("group", "z")]; if (!is.null(o$L)) { res[[as.character(o$site)]] <- c(o$L, list(group = o$group)); D1 <- rbind(D1, o$D) } }
    print(c(part = k, round(b, 3), sites = length(out1)))
  }
  write.csv(D1, file.path(a[3], "recheck_brain_draws.csv"), row.names = FALSE)
  G <- function(k) do.call(rbind, lapply(res, `[[`, k)); sB <- fair(G("alarmB")); sC <- fair(G("alarmC")); dif <- G("catchB")[, sB] - G("catchC")[, sC]; grp <- sapply(res, `[[`, "group"); u <- unique(grp)
  bt <- replicate(10000, { g <- sample(u, length(u), TRUE); mean(unlist(split(dif, grp)[g])) })
  # H3: panels of six, chosen and compared again
  six <- function(j) { o <- order(-abs(C[j, ])); a <- c(j, setdiff(o, j)[1:5]); S <- j; while (length(S) < 6) { w <- apply(abs(C[, S, drop = FALSE]), 1, max); w[S] <- Inf; S <- c(S, which.min(w)) }; list(sort(a), sort(S)) }
  K <- unlist(lapply(seq_along(T), six), recursive = FALSE); me <- unlist(mclapply(K, function(k) borrowed(C[k, k])[["effective"]], mc.cores = cores)); o <- order(me); use <- c(K[o[1:51]], K[rev(o)[1:51]])
  z <- do.call(rbind, lapply(Z, `[[`, "z")); g <- unlist(lapply(Z, function(o) rep(o$group, nrow(o$z)))); bon <- -qnorm(.05 / 12)
  edge <- function(z, D) sapply(use, function(k) { t <- apply(abs(z[, k]), 1, max); cut <- replicate(D, sort(t[sample(length(t), n)], decreasing = TRUE)[2]); b <- max(bon, quantile(t, .95)); x <- c(abs(z[, k] + 3), abs(z[, k] - 3)); F <- ecdf(x); mean(1 - F(cut)) - (1 - F(b)) })
  h <- function(v) mean(v[1:51]) - mean(v[52:102]); e0 <- edge(z, 5000); by <- split(seq_along(g), g)
  b3 <- unlist(mclapply(1:200, mc.cores = cores, function(i) h(edge(z[unlist(by[sample(length(by), replace = TRUE)]), ], 400))))
  show(list(H2_brain = mean(dif), H2_interval = as.numeric(quantile(bt, c(.025, .975))), H3 = h(e0), H3_interval = as.numeric(quantile(b3, c(.025, .975))), edges = c(related = mean(e0[1:51]), unrelated = mean(e0[52:102])), people = nrow(z), sites = length(res), groups = length(u),
            any_ordinary_flag = mean(G("usual")), borrowed_false_alarms = mean(G("alarmB")[, 1]), conformal_false_alarms = mean(G("alarmC")[, 1]), caught = c(borrowed = mean(G("catchB")[, 1]), conformal = mean(G("catchC")[, 1]), bonferroni = mean(G("catchBonf")))))
}
