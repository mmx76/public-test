# Independent check in R (foreign::read.xport and least squares on the people themselves). Written by AI (Claude).
library(parallel); suppressMessages(library(foreign))
a <- commandArgs(TRUE); dir <- a[1]; out <- a[2]; REPS <- as.integer(a[3])
yrs <- seq(1999, 2017, 2); suf <- c("", paste0("_", LETTERS[2:10]))
lab <- c("LAB18", "L40_B", "L40_C", paste0("BIOPRO", suf[4:10]))
tests <- c(ALT="LBXSATSI", albumin="LBXSAL", alkaline.phosphatase="LBXSAPSI", AST="LBXSASSI", bicarbonate="LBXSC3SI", blood.urea.nitrogen="LBXSBU",
  calcium="LBXSCA", chloride="LBXSCLSI", creatinine="LBXSCR", GGT="LBXSGTSI", iron="LBXSIR", LDH="LBXSLDSI", phosphorus="LBXSPH",
  potassium="LBXSKSI", sodium="LBXSNASI", bilirubin="LBXSTB", total.protein="LBXSTP", uric.acid="LBXSUA")
rd <- function(f) read.xport(file.path(dir, paste0(f, ".xpt")))
D <- do.call(rbind, lapply(1:10, function(i) {
  d <- merge(rd(paste0("DEMO", suf[i]))[c("SEQN","RIDAGEYR","RIAGENDR","RIDRETH1","DMDEDUC2","INDFMPIR","WTMEC2YR","RIDEXPRG")], rd(paste0("BMX", suf[i]))[c("SEQN","BMXBMI")], all.x = TRUE)
  d <- merge(d, rd(paste0("SMQ", suf[i]))[c("SEQN","SMQ020","SMQ040")], all.x = TRUE); l <- rd(lab[i])
  v <- tests; if (i == 2) v <- ifelse(tests %in% names(l), tests, sub("LBX", "LBD", tests))
  l <- setNames(l[c("SEQN", v)], c("SEQN", names(tests))); d <- merge(d, l, all.x = TRUE)
  if (i == 1) d$creatinine <- .147 + 1.013 * d$creatinine; if (i == 4) d$creatinine <- -.016 + .978 * d$creatinine
  d$cyc <- i; d }))
D <- subset(D, RIDAGEYR >= 20 & RIDAGEYR <= 79 & WTMEC2YR > 0 & !(RIDEXPRG %in% 1))
D <- within(D, { age <- RIDAGEYR; sex <- as.numeric(RIAGENDR == 2); BMI <- BMXBMI; income <- INDFMPIR; edu <- ifelse(DMDEDUC2 <= 5, DMDEDUC2, NA)
  smoking <- ifelse(SMQ020 %in% 2, 0, ifelse(SMQ020 %in% 1 & SMQ040 %in% 1:3, as.numeric(SMQ040 %in% 1:2), NA))
  r1 <- as.numeric(RIDRETH1 == 1); r2 <- as.numeric(RIDRETH1 == 2); r4 <- as.numeric(RIDRETH1 == 4); r5 <- as.numeric(RIDRETH1 == 5)
  e1 <- as.numeric(edu <= 2); e3 <- as.numeric(edu >= 4) })
covs <- c("age","sex","r1","r2","r4","r5","e1","e3","income","smoking","BMI")
D <- D[complete.cases(D[covs]), ]
z90 <- qnorm(.975) + qnorm(.9); cr <- qnorm(.975)
rhs <- function(x, q) c(x, "age", "sex", if (q == "adjusted") setdiff(covs, c(x, "age", "sex")))
ls1 <- function(X, y, w) { s <- sqrt(w); f <- .lm.fit(X * s, y * s); k <- f$rank; R <- chol2inv(f$qr[1:ncol(X), 1:ncol(X), drop = FALSE])
  b <- f$coefficients; c(b[1], sqrt(sum(f$residuals^2) / (nrow(X) - k) * R[1, 1])) }
full <- function(d, x, q) { X <- as.matrix(cbind(d[rhs(x, q)], sapply(unique(d$cyc), function(i) as.numeric(d$cyc == i)))); X }
wt <- function(d) ave(d$WTMEC2YR, d$cyc, FUN = function(w) w / sum(w) * length(w))
miss <- function(n, b, v, vr) pnorm((cr - sqrt(n / v) * abs(b)) / sqrt(vr / v))
partA <- function(tn, x) { d <- D[!is.na(D[[tn]]) & D[[tn]] > 0, ]; d$y <- d[[tn]]
  e <- d[d$cyc <= 5, ]; l <- d[d$cyc > 5, ]
  s <- sapply(1:5, function(i) { g <- e[e$cyc == i, ]; ls1(cbind(as.matrix(g[rhs(x, "same")]), 1), g$y, wt(g)) })
  iv <- 1 / s[2, ]^2; B <- sum(iv * s[1, ]) / sum(iv); Vv <- nrow(e) / sum(iv)
  do.call(rbind, lapply(c("same","adjusted","older","log"), function(q) { f <- function(g) { if (q == "older") g <- g[g$age >= 60, ]; if (q == "log") g$y <- log(g$y); g }
    E <- f(e); L <- f(l); w <- wt(L); X <- full(L, x, q); m <- lm.wfit(X, L$y, w); r <- m$residuals
    b <- m$coefficients[1]; br <- solve(crossprod(X * sqrt(w))); v <- sum(w * r^2) / (nrow(X) - ncol(X)) * br[1, 1] * nrow(X)
    vr <- (br %*% crossprod(X * (sqrt(w) * r)) %*% br)[1, 1] * nrow(X)
    ne <- sum(tapply(L$WTMEC2YR, L$cyc, function(u) sum(u)^2 / sum(u^2)))
    raw <- ls1(full(E, x, q), E$y, wt(E)); vraw <- raw[2]^2 * nrow(E)
    n1 <- z90^2 * Vv / B^2; n2 <- z90^2 * vraw / raw[1]^2
    data.frame(test = tn, exposure = x, question = q, z = b / sqrt(vr / ne), n_estimate = n1, n_raw = n2, need = z90^2 * v / b^2,
      miss_estimate = ifelse(B * b > 0, miss(n1, b, v, vr), 1), miss_raw = ifelse(raw[1] * b > 0, miss(n2, b, v, vr), 1), b = b, v = v, vr = vr) })) }
G <- expand.grid(x = c("BMI","smoking","income"), tn = names(tests), stringsAsFactors = FALSE)
A <- do.call(rbind, mclapply(seq_len(nrow(G)), function(i) partA(G$tn[i], G$x[i]), mc.cores = 4)); A$eligible <- abs(A$z) >= z90
write.table(A, file.path(out, "check_part_a.tsv"), sep = "\t", row.names = FALSE, quote = FALSE)
# part B from people: 5 studies of 200, new random draws, fits on the drawn people
partB <- function(i) { set.seed(777 + i); tn <- G$tn[i]; x <- G$x[i]; d <- D[!is.na(D[[tn]]) & D[[tn]] > 0 & D$cyc <= 5, ]; d$y <- d[[tn]]
  tr <- A[A$test == tn & A$exposure == x, ]; S <- lapply(1:5, function(k) d[d$cyc == k, ]); res <- NULL
  for (q in c("same","adjusted")) for (null in c(TRUE, FALSE)) { t <- tr[tr$question == q, ]
    P <- lapply(S, function(g) { C <- cbind(1, as.matrix(g[rhs(x, q)[-1]])); f <- lm.wfit(C, g$y, g$WTMEC2YR); list(fit = drop(C %*% f$coefficients), r = f$residuals) })
    M <- replicate(REPS, { dr <- lapply(1:5, function(k) { g <- S[[k]]; p <- g$WTMEC2YR; i1 <- sample.int(nrow(g), 200, TRUE, p); h <- g[i1, ]
        if (null) h$y <- P[[k]]$fit[i1] + P[[k]]$r[sample.int(nrow(g), 200, TRUE, p)]; h })
      s <- sapply(dr, function(h) ls1(cbind(as.matrix(h[rhs(x, "same")]), 1), h$y, rep(1, 200))); sig <- abs(s[1, ] / s[2, ]) > cr
      po <- function(k) { if (!any(k)) return(c(0, Inf, NA)); iv <- 1 / s[2, k]^2; c(sum(iv * s[1, k]) / sum(iv), sum(iv)^-.5, 200 * sum(k) / sum(iv)) }
      ra <- function(k) { if (!any(k)) return(c(0, Inf, NA)); h <- do.call(rbind, dr[k]); X <- full(h, x, q); X <- X[, colSums(X != 0) > 0, drop = FALSE]; r <- ls1(X, h$y, rep(1, nrow(h))); c(r, r[2]^2 * nrow(h)) }
      e1 <- po(rep(TRUE, 5)); e2 <- po(sig); r1 <- ra(rep(TRUE, 5)); r2 <- ra(sig)
      ms <- function(p) if (is.na(p[3])) NA else if (p[1] * t$b <= 0) 1 else miss(z90^2 * p[3] / p[1]^2, t$b, t$v, t$vr)
      ans <- function(p) abs(p[1] / p[2]) > cr
      c(ans(e1), ans(e2), ans(r1), ans(r2), ms(e1), ms(e2), mean(!sig), any(sig)) })
    so <- M[8, ] == 1
    res <- rbind(res, data.frame(test = tn, exposure = x, question = q, null = null, eligible = t$eligible, est_all = mean(M[1, ]), est_sig = mean(M[2, ]), raw_all = mean(M[3, ]), raw_sig = mean(M[4, ]),
      miss_all = mean(M[5, so]), miss_sig = mean(M[6, so]), unshared = mean(M[7, ]))) }
  res }
if (REPS > 0) { B <- do.call(rbind, mclapply(seq_len(nrow(G)), partB, mc.cores = 4, mc.preschedule = FALSE))
  write.table(B, file.path(out, "check_part_b.tsv"), sep = "\t", row.names = FALSE, quote = FALSE) }
