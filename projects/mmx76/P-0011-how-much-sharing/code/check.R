# Independent check of the main analysis in base R. Shares no code with the Python. Written by AI (Claude).
# Rscript check.R <manylabs2018.rda> <output folder> <draws per experiment>
# Fresh random draws of five labs. Who shares isn't drawn at all: every combination of sharing labs is worked out and
# weighted by its chance at each sharing level.
a <- commandArgs(TRUE); e <- new.env(); load(a[1], envir = e); d <- e$manylabs2018; draws <- as.integer(a[3])
set.seed(4711); z <- qnorm(.975); zz <- z + qnorm(.9); levels <- seq(0, 1, .05)
masks <- as.matrix(expand.grid(rep(list(c(FALSE, TRUE)), 5)))
one <- function(x) {
  fit <- lm(yi_d ~ 1, data = x, weights = 1 / vi_d); w <- 1 / x$vi_d
  clear <- abs(coef(fit)) / (sqrt(sum((w * resid(fit))^2)) / sum(w)) >= zz
  tot <- numeric(length(levels)); used <- 0
  while (clear && used < draws) {
    k <- sample.int(nrow(x), 5); s <- x[k, ]; sig <- 2 * pnorm(-abs(s$yi_d) / sqrt(s$vi_d)) < .05
    if (!any(sig)) next
    used <- used + 1; rest <- x[-k, ]
    mu <- weighted.mean(rest$yi_d, 1 / rest$vi_d); sd1 <- sqrt(sum(rest$ni) / sum(1 / rest$vi_d))      # one person's SD
    for (i in seq_len(nrow(masks))) {
      m <- masks[i, ]; if (any(sig & !m)) next                                                       # significant labs always share
      b <- weighted.mean(s$yi_d[m], 1 / s$vi_d[m]); n <- zz^2 * (sum(s$ni[m]) / sum(1 / s$vi_d[m])) / b^2
      miss <- if (sign(b) == sign(mu)) 1 - pnorm(sqrt(n) * abs(mu) / sd1 - z) else 1
      tot <- tot + miss * levels^sum(m & !sig) * (1 - levels)^sum(!m)
    }
  }
  if (clear) tot / used
}
r <- do.call(rbind, parallel::mclapply(split(d, d$analysis, drop = TRUE), one, mc.cores = 4))
extra <- function(s) { x <- t.test(r[, which.min(abs(levels - s))] - r[, length(levels)]); c(x$estimate, x$conf.int) }
at <- function(v) cat(sprintf("%.1f%% (%.1f%% to %.1f%%)", 100 * v[1], 100 * v[2], 100 * v[3]))
sink(file.path(a[2], "check.md"))
cat("# Independent check in R\n\nExperiments with a clear effect: ", nrow(r), " of ", length(unique(d$analysis)), ". Draws per experiment: ", draws, ".\n\n", sep = "")
cat("- Extra missed at half (H1): "); at(extra(.5)); cat("\n- Extra missed at three quarters (H2): "); at(extra(.75))
cat("\n- Missed at 0%, 50%, 75% and 100%: "); cat(sprintf("%.1f%%", 100 * colMeans(r)[c(1, 11, 16, 21)]), sep = ", "); cat("\n"); sink()
write.table(data.frame(question = rownames(r), round(r[, c(1, 6, 11, 16, 21)], 4)), file.path(a[2], "check_questions.tsv"), sep = "\t", quote = FALSE, row.names = FALSE,
  col.names = c("question", "missed_0", "missed_25", "missed_50", "missed_75", "missed_100"))
