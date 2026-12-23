# A second route to the OpenBHB results, sharing no code with the first: measures rebuilt from the raw tables in
# base R, charts fitted with the original gamlss package (P-splines for age, random() for site), and the classes,
# sample sizes and H3 worked out again. Usage: Rscript check_openbhb.R <folder with the four tables> out.tsv
suppressMessages({library(gamlss); library(gamlss.dist)})
a <- commandArgs(TRUE)
f <- do.call(rbind, lapply(c("train", "val"), function(s) read.csv(file.path(a[1], s, "desikan_roi_features.csv"), check.names = FALSE)))
p <- read.delim(file.path(a[1], "participants.tsv"))
stopifnot(!anyDuplicated(f$participant_id), setequal(f$participant_id, p$participant_id))
p <- p[match(f$participant_id, p$participant_id), ]
col <- function(k) f[, sort(grep(k, names(f), value = TRUE, fixed = TRUE))]
A <- as.matrix(col("_surface_area_mm^2")); V <- as.matrix(col("_gray_matter_volume_mm^3")); H <- as.matrix(col("_average_thickness_mm"))
stopifnot(ncol(A) == 68, ncol(V) == 68, ncol(H) == 68, sub("_.*", "", colnames(A)) == sub("_.*", "", colnames(H)))
d <- data.frame(site = factor(p$site), study = p$study, age = p$age, sex = factor(p$sex), cortical_gmv = rowSums(V),
                mean_thickness = rowSums(A * H) / rowSums(A), rh_entorhinal_thickness = f[["rh-entorhinal_average_thickness_mm"]])
sites <- names(which(table(d$site) >= 100)); jobs <- expand.grid(site = sites, m = names(d)[5:7], stringsAsFactors = FALSE)
one <- function(site, m) {
  g <- d[d$site == site, ]; b <- d[!d$study %in% g$study, ]; q <- quantile(b$age, c(.01, .99)); g <- g[g$age >= q[1] & g$age <= q[2], ]
  k <- mean(b[[m]]); b$y <- b[[m]] / k; b$site <- droplevels(b$site); assign("b", b, envir = globalenv())
  fit <- gamlss(y ~ pb(age) + sex + random(site), sigma.formula = ~ pb(age) + sex + random(site), family = BCTo(), data = b,
                control = gamlss.control(n.cyc = 100, trace = FALSE))
  part <- function(what) {                                   # the predictor without its site part, carried to new ages by interpolation
    t <- predict(fit, what = what, type = "terms"); eta <- attr(t, "constant") + t[, 1] + t[, 2]
    e <- numeric(nrow(g))
    for (s in levels(b$sex)) { i <- b$sex == s; j <- g$sex == s; if (any(j)) e[j] <- approx(b$age[i], eta[i], g$age[j], rule = 2, ties = mean)$y }
    e }
  mu <- exp(part("mu")); sg <- exp(part("sigma")); nu <- fitted(fit, "nu")[1]; ta <- fitted(fit, "tau")[1]; y <- g[[m]] / k
  data.frame(site, measure = m, n = nrow(g), below = sum(y < qBCTo(.025, mu, sg, nu, ta)), above = sum(y > qBCTo(.975, mu, sg, nu, ta)), converged = fit$converged)
}
r <- do.call(rbind, parallel::mclapply(seq_len(nrow(jobs)), function(i) one(jobs$site[i], jobs$m[i]), mc.cores = 4))
r$total <- (r$below + r$above) / r$n
ci <- t(mapply(function(k, n) binom.test(k, n)$conf.int, r$below + r$above, r$n))
r$class <- ifelse(r$total >= .1 & ci[, 1] > .05, "doubled", ifelse(r$total <= .025 & ci[, 2] < .05, "halved", ifelse(ci[, 2] < .1, "close enough", "undecided")))
need <- function(p) for (n in 5:5000) {                      # best one-sided test for a rate above 5%, randomized to a level of exactly 5%
  c <- qbinom(.95, n, .05); g <- (.05 - pbinom(c, n, .05, lower.tail = FALSE)) / dbinom(c, n, .05)
  if (pbinom(c, n, p, lower.tail = FALSE) + g * dbinom(c, n, p) >= .8) return(n) }
r$people_needed <- NA; k <- r$class == "doubled"; r$people_needed[k] <- sapply(r$total[k], need)
write.table(r, a[2], sep = "\t", quote = FALSE, row.names = FALSE); print(r, digits = 3)
set.seed(1); s <- split(r$people_needed, r$site)
b <- replicate(20000, median(unlist(s[sample(length(s), replace = TRUE)]), na.rm = TRUE))
cat("sites with a doubled transfer:", length(unique(r$site[k])), " median:", median(r$people_needed, na.rm = TRUE), " 95%:", quantile(b, c(.025, .975), na.rm = TRUE), "\n")
