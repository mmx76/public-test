# Charts that stopped at gamlss2's iteration limit (20 by default), refitted with up to 500 iterations. Written by AI (Claude).
# P-0008's check looks for 100 iterations, so it never catches these. Usage: Rscript refit_stopped.R brain|blood private_dir P0008_code_dir [cores]
# Writes private_dir/charts2 and ref2, and prints how far the z-scores of the people who are scored moved.
a <- commandArgs(TRUE); keep <- a; here <- dirname(sub("^--file=", "", grep("^--file=", commandArgs(), value = TRUE)[1]))
commandArgs <- function(...) c("", "", tempdir(), keep[3], "1")
for (x in parse(file.path(here, "fit_blood.R"))) if (is.call(x) && identical(x[[1]], as.name("if"))) NULL else eval(x, globalenv())
dir <- keep[2]; brain <- keep[1] == "brain"; for (s in c("charts2", "ref2")) dir.create(file.path(dir, s), showWarnings = FALSE)
f <- list.files(file.path(dir, "charts")); it <- vapply(f, function(x) read.csv(file.path(dir, "charts", x), nrows = 1)$iterations, 0); f <- f[it >= 20]; cat(length(f), "charts stopped at the limit\n")
d <- read.csv(file.path(dir, if (brain) "people.csv" else "blood.csv")); d$sex <- factor(d$sex)
cdf <- function(y, q, fam) if (fam == "BCT") pBCTo(y, q$mu, q$sigma, q$nu, pmin(q$tau, 1e5)) else pGG(y, q$mu, q$sigma, q$nu)
r <- mclapply(f, mc.cores = as.integer(if (length(keep) > 3) keep[4] else 1), mc.preschedule = FALSE, function(x) {
  p <- strsplit(sub("[.]csv$", "", x), ".", fixed = TRUE)[[1]]; m <- p[1]; fam <- p[2]; k <- p[3]; old <- read.csv(file.path(dir, "charts", x)); new <- old
  tr <- droplevels(d[(if (brain) d$fold else d$round) != k, ]); tr$y <- tr[[m]] / old$unit[1]; te <- d[match(old$id, d$id), ]
  if (brain) { tr$site <- factor(tr$site); b <- fit_one(tr, fam, TRUE); te$site <- tr$site[1]; q <- predict(b, newdata = te, type = "parameter", terms = FIXED); new$sd_mu <- site_sd(b, "mu"); new$sd_sigma <- site_sd(b, "sigma")
  } else { tr$round <- factor(tr$round); b <- fit_blood(tr, fam, TRUE); te$round <- levels(tr$round)[1]; q <- to_par(average_round(b, te, levels(tr$round))) }
  new[names(q)] <- q; new$iterations <- b$iterations; new$second_fit <- TRUE; write.csv(new, file.path(dir, "charts2", x), row.names = FALSE)
  if (fam == "BCT") { s <- to_par(as.matrix(predict(b, newdata = tr, type = "link"))); write.csv(data.frame(id = tr$id, z = qnorm(cdf(tr$y, s, fam))), file.path(dir, "ref2", sprintf("%s.%s.csv", m, k)), row.names = FALSE) }
  z0 <- qnorm(cdf(old$y, old, fam)); z1 <- qnorm(cdf(new$y, new, fam)); g <- abs(z1 - z0)
  data.frame(chart = x, iterations = b$iterations, median_move = median(g), move_95 = unname(quantile(g, .95)), largest = max(g),
             sd_mu = if (brain) new$sd_mu[1] / old$sd_mu[1] else NA, sd_sigma = if (brain) new$sd_sigma[1] / old$sd_sigma[1] else NA)
})
bad <- !vapply(r, is.data.frame, NA); if (any(bad)) print(r[bad]); r <- do.call(rbind, r[!bad]); print(r, digits = 3); write.csv(r, file.path(dir, "refit_stopped.csv"), row.names = FALSE)
