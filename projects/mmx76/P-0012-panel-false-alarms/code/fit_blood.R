# Blood charts: BCT (and GG as a check), a smooth age curve for each sex, fitted on three survey rounds with the survey weights and used on the fourth.
# Usage: Rscript fit_blood.R blood.csv tests.txt out_dir P0008_code_dir [cores]     Written by AI (Claude). See ../PREREGISTRATION.md, section 3.
# Each round has its own level and spread (location and scale, log links). The chart for the held-out round uses the average of the three.
a <- commandArgs(TRUE); source(file.path(a[4], "fit_charts.R")); source(file.path(a[4], "offset_guard.R")); stop_if_offsets_added()
F_BLOOD <- y ~ sex + round + s(age, by = sex) | sex + round + s(age, by = sex)

fit_blood <- function(tr, fam, more = FALSE) {
  x <- list(F_BLOOD, data = tr, family = FAMS[[fam]], weights = quote(w), trace = FALSE); if (more) x$maxit <- c(500, 50)
  do.call(gamlss2, x)
}
average_round <- function(b, new, rounds) {                        # links averaged over the rounds the chart was fitted on
  L <- lapply(rounds, function(r) { new$round <- factor(r, levels = rounds); as.matrix(predict(b, newdata = new, type = "link")) })
  Reduce(`+`, L) / length(rounds)
}
to_par <- function(L) { L[, "mu"] <- exp(L[, "mu"]); L[, "sigma"] <- exp(L[, "sigma"]); if ("tau" %in% colnames(L)) L[, "tau"] <- exp(L[, "tau"]); as.data.frame(L) }

one <- function(d, m, fam, h, out) {
  f <- file.path(out, "charts", sprintf("%s.%s.%s.csv", m, fam, h)); if (file.exists(f)) return("done")
  tr <- droplevels(d[d$round != h, ]); te <- d[d$round == h, ]; s <- mean(tr[[m]]); tr$y <- tr[[m]] / s; rounds <- levels(tr$round)
  b <- try(fit_blood(tr, fam), silent = TRUE); again <- inherits(b, "try-error") || !converged(b)
  if (again) b <- try(fit_blood(tr, fam, TRUE), silent = TRUE)
  if (inherits(b, "try-error")) return("failed")
  te$round <- rounds[1]; p <- to_par(average_round(b, te, rounds))
  if (fam == "BCT") {
    q <- to_par(as.matrix(predict(b, newdata = tr, type = "link"))); z <- qnorm(pBCTo(tr$y, q$mu, q$sigma, q$nu, pmin(q$tau, 1e5)))
    write.csv(data.frame(id = tr$id, z = z), file.path(out, "ref", sprintf("%s.%s.csv", m, h)), row.names = FALSE)
  }
  one_person <- tr[rep(1, length(rounds)), ]; one_person$round <- factor(rounds, levels = rounds)          # how far each round sits from their average
  e <- as.matrix(predict(b, newdata = one_person, type = "link"))[, c("mu", "sigma")]; e <- sweep(e, 2, colMeans(e))
  write.csv(data.frame(test = m, family = fam, held_out = h, round = rounds, location = e[, 1], scale = e[, 2], sigma = exp(weighted.mean(log(to_par(as.matrix(predict(b, newdata = tr, type = "link")))$sigma), tr$w))),
            file.path(out, "rounds", sprintf("%s.%s.%s.csv", m, fam, h)), row.names = FALSE)
  x <- data.frame(id = te$id, y = te[[m]] / s, p, unit = s, iterations = b$iterations, second_fit = again)
  write.csv(x, paste0(f, ".tmp"), row.names = FALSE); file.rename(paste0(f, ".tmp"), f); "ok"
}

if (sys.nframe() == 0) {
  d <- read.csv(a[1]); ms <- readLines(a[2]); out <- a[3]; for (s in c("charts", "ref", "rounds")) dir.create(file.path(out, s), showWarnings = FALSE, recursive = TRUE)
  d$sex <- factor(d$sex); d$round <- factor(d$round); g <- expand.grid(m = ms, f = c("BCT", "GG"), h = levels(d$round), stringsAsFactors = FALSE)
  r <- mclapply(seq_len(nrow(g)), mc.cores = if (length(a) > 4) as.integer(a[5]) else detectCores(), mc.preschedule = FALSE, function(i) one(d, g$m[i], g$f[i], g$h[i], out))
  g$result <- vapply(r, function(z) if (is.character(z)) z[1] else "failed", ""); print(table(g$f, g$result)); print(g[!g$result %in% c("ok", "done"), ])
}
