# Second route to the secondary numbers of the P-0007 article, sharing no code with the Python: the theory table, what each check
# does at the rates seen in real intervals, and the planned NHANES variations rebuilt from the raw files.
# Usage: Rscript check_secondary.R results_dir <folder with the .xpt files> out_dir
suppressMessages({library(foreign); library(survey)}); options(survey.lonely.psu = "adjust")
a <- commandArgs(TRUE); p0 <- .05; al <- .05
fixed <- function(p, pow = .8, q0 = p0, alpha = al) { up <- p > q0; for (n in 1:60000) {                # best one-sided test, randomized
  if (up) { c <- qbinom(1 - alpha, n, q0); g <- (alpha - pbinom(c, n, q0, lower.tail = FALSE)) / dbinom(c, n, q0); w <- pbinom(c, n, p, lower.tail = FALSE) + g * dbinom(c, n, p) }
  else { c <- qbinom(alpha, n, q0); g <- (alpha - pbinom(c - 1, n, q0)) / dbinom(c, n, q0); w <- pbinom(c - 1, n, p) + g * dbinom(c, n, p) }
  if (w >= pow) return(n) }; NA }
two_sided <- function(n, p) {                              # unbiased two-sided test: size alpha and E0(X phi) = alpha n p0
  x <- 0:n; f <- dbinom(x, n, p0); xf <- x * f; F <- cumsum(f); G <- cumsum(xf); m <- n * p0
  for (l in 0:floor(m)) { fl <- if (l > 0) F[l] else 0; gl <- if (l > 0) G[l] else 0
    u <- (max(l + 1, ceiling(m))):n; r0 <- al - fl - (1 - F[u + 1]); r1 <- al * m - gl - (m - G[u + 1])
    g2 <- (r1 - l * r0) / ((u - l) * f[u + 1]); g1 <- (r0 - g2 * f[u + 1]) / f[l + 1]
    k <- which(g1 >= -1e-9 & g1 <= 1 + 1e-9 & g2 >= -1e-9 & g2 <= 1 + 1e-9)
    if (length(k)) { k <- k[1]; h <- dbinom(x, n, p); return((if (l > 0) sum(h[1:l]) else 0) + g1[k] * h[l + 1] + g2[k] * h[u[k] + 1] + sum(h[x > u[k]])) } }
  NA }
unnamed <- function(p) { lo <- fixed(p); n <- lo; while (two_sided(n, p) < .8) n <- n + max(1, floor(n / 40)); s <- max(2, n - ceiling(n / 20) - 3); while (two_sided(s, p) < .8) s <- s + 1; s }
run <- function(p, low, high) { N <- length(low); s <- c(1, rep(0, max(high[is.finite(high)], 5) + 5)); up <- dn <- numeric(N); K <- seq_along(s) - 1   # exact law of a count rule
  for (n in 1:N) { s <- s * (1 - p) + c(0, s[-length(s)]) * p; h <- K >= high[n]; l <- K <= low[n]; up[n] <- sum(s[h]); dn[n] <- sum(s[l]); s[h | l] <- 0; if (sum(s) < 1e-12) break }
  t <- up + dn; list(mean = sum((1:N) * t) + N * (1 - sum(t)), up = sum(up), down = sum(dn), stop = t) }
wald <- function(p) { u <- log(p / p0); d <- log((1 - p) / (1 - p0)); best <- NULL                      # sequential test, rate named (above or below 5%)
  k1 <- p * u + (1 - p) * d; N <- ceiling(40 / k1 / 2 + 100); n <- 1:N
  for (A in seq(log(16) - .5, log(20), length.out = 16)) for (B in seq(log(.2 / .95) - .1, log(.2 / .95) + .5, length.out = 16)) {
    if (p > p0) { hi <- ceiling((A - n * d) / (u - d) - 1e-9); lo <- floor((B - n * d) / (u - d) + 1e-9) } else { lo <- floor((A - n * d) / (u - d) + 1e-9); hi <- ceiling((B - n * d) / (u - d) - 1e-9) }
    r0 <- run(p0, lo, hi); if ((if (p > p0) r0$up else r0$down) > al) next
    r1 <- run(p, lo, hi); if ((if (p > p0) r1$up else r1$down) < .8) next
    if (is.null(best) || r0$mean + r1$mean < best$sum) best <- list(sum = r0$mean + r1$mean, r0 = r0, r1 = r1) }
  best }
logE <- function(s, n, q) lbeta(1 + s, 19 + n - s) - lbeta(1, 19) - s * log(q) - (n - s) * log(1 - q)
NM <- 3000; hi5 <- lo10 <- lo5 <- numeric(NM)
for (n in 1:NM) { s <- 0:n; e <- logE(s, n, .05) >= log(20); h <- s[e & s > .05 * n]; hi5[n] <- if (length(h)) h[1] else Inf; l <- s[e & s < .05 * n]; lo5[n] <- if (length(l)) max(l) else -1
  l <- s[logE(s, n, .1) >= log(20) & s < .1 * n]; lo10[n] <- if (length(l)) max(l) else -1 }
usual <- function(p, steps) if (steps == 1) pbinom(2, 20, p) else pbinom(2, 20, p) + (dbinom(3, 20, p) + dbinom(4, 20, p)) * pbinom(2, 20, p)   # chance of accepting
kl <- function(a, b) a * log(a / b) + (1 - a) * log((1 - a) / (1 - b))
cat("Theory table\n"); th <- t(sapply(c(.01, .025, .075, .1, .125, .15, .2), function(p) { w <- wald(p); any <- run(p, lo5, hi5)
  c(rate = p, fixed = fixed(p), fixed95 = fixed(p, .95), unnamed = unnamed(p), floor = kl(.8, .05) / kl(p, .05), wald = w$r1$mean, wald_if_correct = w$r0$mean, floor_any = log(20) / kl(p, .05), any = any$mean, usual_rejects = 1 - usual(p, 2), usual1_rejects = 1 - usual(p, 1)) }))
print(round(th, 3)); r <- run(.1, lo10, hi5); r5 <- run(.05, lo10, hi5); cat("any-rate check: at 10%", r$mean, " at 5%", r5$mean, " verifies a correct interval", r5$down, "; a correct one is rejected by the usual rule", 1 - usual(.05, 2), 1 - usual(.05, 1), "\n")
cat("smallest n with 80% power at 0% outside:", { n <- 1; repeat { g <- min(1, al / .95^n); if (g >= .8) break; n <- n + 1 }; n }, "\n")
b <- read.delim(file.path(a[1], "openbhb_transfers.tsv")); L <- list(blood = read.delim(file.path(a[1], "nhanes_transfers.tsv")), BCT = b[b$family == "BCT", ], GG = b[b$family == "GG", ])
for (k in names(L)) { x <- L[[k]]; d <- x$total[x$cls == "doubled"]; ce <- x$total[x$cls == "close enough"]; w <- lapply(d, wald); f <- sapply(d, fixed); y <- lapply(d, run, low = lo10, high = hi5)
  cat("\n", k, ": doubled", length(d), "\n usual check passes them, two steps", mean(usual(d, 2)), " one step", mean(usual(d, 1)), " | rejects close-enough ones", mean(1 - usual(ce, 2)), mean(1 - usual(ce, 1)),
      "\n fixed, rate named", median(f), range(f), " for 95%", median(sapply(d, fixed, pow = .95)), range(sapply(d, fixed, pow = .95)), "\n fixed, not named", median(sapply(d, unnamed)),
      "\n one at a time, named", median(sapply(w, function(v) v$r1$mean)), " longer than fixed", median(mapply(function(v, n) 1 - sum(v$r1$stop[1:n]), w, f)),
      "\n one at a time, not named", median(sapply(y, `[[`, "mean")), " finds it, least", min(sapply(y, `[[`, "up")), " done by 80%", median(sapply(y, function(v) which(cumsum(v$stop) >= .8)[1])), "\n") }

# ---- the planned NHANES variations, from the raw files
get <- function(f, s) { d <- read.xport(file.path(a[2], paste0(f, "_", s, ".xpt"))); names(d) <- toupper(names(d)); d }
T0 <- read.delim(file.path(a[1], "nhanes_transfers.tsv")); V <- c(ALT = "LBXSATSI", Albumin = "LBXSAL", `Alkaline phosphatase` = "LBXSAPSI", AST = "LBXSASSI", Bicarbonate = "LBXSC3SI", `Blood urea nitrogen` = "LBXSBU", Calcium = "LBXSCA",
  Chloride = "LBXSCLSI", `Creatine phosphokinase` = "LBXSCK", Creatinine = "LBXSCR", GGT = "LBXSGTSI", Iron = "LBXSIR", LDH = "LBXSLDSI", Phosphorus = "LBXSPH", Potassium = "LBXSKSI", Sodium = "LBXSNASI", `Total bilirubin` = "LBXSTB", `Total protein` = "LBXSTP", `Uric acid` = "LBXSUA")
stopifnot(setequal(names(V), T0$analyte))
E <- list(T2 = list(ALT = c(-2.653, .9869), Albumin = c(-.0108, .9581), AST = c(-3.695, .9822), `Blood urea nitrogen` = c(-.4484, .9992), `Creatine phosphokinase` = c(-1.131, 1.068), Creatinine = c(.06608, .9515), GGT = c(-2.938, 1.243), Iron = c(4.597, 1.023), LDH = c(-2.407, 1.167), `Uric acid` = c(-.2495, 1.073), `Alkaline phosphatase` = "log"),
  T3 = list(`Alkaline phosphatase` = c(-.6745, 1.106), ALT = c(1.477, .9663), `Blood urea nitrogen` = c(-.09197, .9798), Bicarbonate = c(-1.341, .9788), `Creatine phosphokinase` = c(-.5307, 1.017), Chloride = c(-9.942, 1.088), GGT = c(-1.031, 1.059), Iron = c(1.693, 1.008), Potassium = c(-.2283, 1.083), LDH = c(-2.513, 1.021), Sodium = c(-60.07, 1.432), `Total bilirubin` = c(-.01772, .9881)))
one <- function(s) { m <- get("DEMO", s); b <- get("BIOPRO", s); yes <- function(f, v) { d <- get(f, s); v <- intersect(v, names(d)); d$SEQN[rowSums(d[v] == 1, na.rm = TRUE) > 0] }; h <- get("HUQ", s)
  sick <- c(yes("DIQ", "DIQ010"), yes("MCQ", c(paste0("MCQ160", c("B", "C", "D", "E", "F", "G", "O", "P")), "MCQ220", "MCQ170L")), yes("KIQ_U", "KIQ022"), h$SEQN[h$HUQ010 %in% 4:5], m$SEQN[m$RIDEXPRG %in% 1])
  m$ok <- m$RIDAGEYR >= 20 & m$RIDAGEYR <= 79 & !m$SEQN %in% sick; m$med <- m$SEQN %in% yes("RXQ_RX", c("RXDUSE", "RXQ033", "RXQ050")); i <- match(m$SEQN, b$SEQN); for (t in V) m[[t]] <- b[[t]][i]; m$w <- if (s == "L") b$WTPH2YR[i] else m$WTMEC2YR; m[!is.na(m$w) & m$w > 0, ] }
D <- lapply(c("H", "I", "J", "L"), one); pc <- function(x, w, q) { o <- order(x); x[o][which(cumsum(w[o]) >= q * sum(w) - 1e-9 * sum(w))[1]] }
again <- function(kind) { rows <- NULL; for (k in 1:3) for (t in names(V)) for (sx in 1:2) { s <- D[[k]]; g <- D[[k + 1]]; v <- V[[t]]; if (kind == "no_medicines") { s <- s[!s$med, ]; g$ok <- g$ok & !g$med }; if (kind == "unweighted") { s$w <- 1; g$w <- 1 }
  s <- s[s$ok & s$RIAGENDR == sx & !is.na(s[[v]]), ]; l <- c(pc(s[[v]], s$w, .025), pc(s[[v]], s$w, .975))
  if (kind == "converted") { e <- E[[paste0("T", k)]][[t]]; if (is.null(e)) next; l <- if (identical(e, "log")) 10^(.04288 + .9986 * log10(l)) else e[1] + e[2] * l }
  g$out <- as.numeric(g[[v]] < l[1] | g[[v]] > l[2]); g$dom <- g$ok & g$RIAGENDR == sx & !is.na(g[[v]]); p <- svyciprop(~out, subset(svydesign(ids = ~SDMVPSU, strata = ~SDMVSTRA, weights = ~w, nest = TRUE, data = g), dom), method = "beta"); ci <- attr(p, "ci"); p <- as.numeric(p)
  rows <- rbind(rows, data.frame(transfer = paste0("T", k), analyte = t, sex = c("male", "female")[sx], total = p, class = if (p >= .1 && ci[[1]] > .05) "doubled" else if (p <= .025 && ci[[2]] < .05) "halved" else if (ci[[2]] < .1) "close enough" else "undecided")) }; rows }
for (kind in c("converted", "no_medicines", "unweighted")) { r <- again(kind); o <- read.delim(file.path(a[1], paste0("nhanes_", kind, ".tsv"))); m <- merge(r, o, by = c("transfer", "analyte", "sex"))
  d <- r[r$class == "doubled", ]; g <- tapply(abs(r$total - .05), list(r$analyte, r$transfer), mean)
  cat("\nNHANES", kind, ": rows", nrow(r), nrow(o), " largest difference", max(abs(m$total.x - m$total.y)), " same class", sum(m$class == m$cls), "\n doubled", nrow(d), "in", length(unique(d$analyte)), "tests; median people", median(sapply(d$total, fixed)), "\n")
  if (kind != "converted") cat(" distance from 5%, T2 and T1:", median(g[, "T2"]), median(g[, "T1"]), " p", wilcox.test(g[, "T2"], g[, "T1"], paired = TRUE, alternative = "greater")$p.value, "\n")
  write.table(r, file.path(a[3], paste0("check_", kind, ".tsv")), sep = "\t", quote = FALSE, row.names = FALSE) }
