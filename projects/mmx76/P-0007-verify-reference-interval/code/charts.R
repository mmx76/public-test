# Brain charts fitted without the target's study, then used at the target site as they are (plan, section 5.2).
# Usage: Rscript charts.R people.csv counts.tsv
#   people.csv comes from openbhb_load.py and stays outside the repository; counts.tsv has one row per
#   site, measure and family: how many people were scored and how many fell below or above the interval.
# Needs gamlss2 and gamlss.dist. test_charts.R runs it on made-up data with a stand-in for gamlss2.
MEASURES <- c("cortical_gmv", "mean_thickness", "rh_entorhinal_thickness")
MIN_SITE <- 100

chart_families <- function() list(                        # log links, as in the companion calibration plan
  BCT = gamlss.dist::BCTo(mu.link = "log", sigma.link = "log", nu.link = "identity", tau.link = "log"),
  GG = gamlss.dist::GG(mu.link = "log", sigma.link = "log", nu.link = "identity"))

FIXED <- c("(Intercept)", "s(age)", "sex")               # everything in the chart except the site effects

fit_chart <- function(train, family, more = FALSE) {      # random site effects in location and scale
  a <- list(y ~ s(age) + sex + s(site, bs = "re") | s(age) + sex + s(site, bs = "re"),
            data = train, family = family, trace = FALSE)
  if (more) a$maxit <- c(500, 50)
  do.call(gamlss2, a)
}

chart_limits <- function(fit, newdata) {                  # 2.5th and 97.5th percentiles for each person
  newdata$site <- fit$model$site[1]                       # any known site: its effect is left out by 'terms'
  par <- predict(fit, newdata = newdata, type = "parameter", terms = FIXED)
  sapply(c(.025, .975), function(p) family(fit)$quantile(par = par, p = rep(p, nrow(newdata))))
}

score_site <- function(d, site, measure, fam_name, family, fit = fit_chart, limits = chart_limits) {
  row <- data.frame(site = site, measure = measure, family = fam_name, n_site = sum(d$site == site),
                    n_train = NA, n = NA, below = NA, above = NA, note = "")
  target <- d[d$site == site, ]
  train <- d[!(d$study %in% unique(target$study)), ]      # nobody from the target's study
  r <- quantile(train$age, c(.01, .99))
  target <- target[target$age >= r[1] & target$age <= r[2], ]
  k <- mean(train[[measure]])                             # scale only, so results don't depend on units
  train$y <- train[[measure]] / k
  target$y <- target[[measure]] / k
  row$n_train <- nrow(train); row$n <- nrow(target)
  warned <- character()
  train$site <- factor(train$site)
  chart <- function() {
    b <- tryCatch(fit(train, family), error = function(e) NULL)
    if (is.null(b) || isTRUE(b$iterations >= 100)) {      # 100 is gamlss2's limit: one more try, then give up
      b <- fit(train, family, more = TRUE)
      if (isTRUE(b$iterations >= 500)) stop("did not converge")
    }
    limits(b, target)
  }
  L <- tryCatch(withCallingHandlers(chart(),
                  warning = function(w) { warned <<- c(warned, conditionMessage(w)); invokeRestart("muffleWarning") }),
                error = function(e) e)
  if (inherits(L, "error")) { row$note <- paste("failed:", conditionMessage(L)); return(row) }
  if (!all(is.finite(L)) || any(L[, 1] >= L[, 2])) { row$note <- "failed: limits not finite or crossed"; return(row) }
  row$below <- sum(target$y < L[, 1]); row$above <- sum(target$y > L[, 2])
  row$note <- gsub("[\t\n]", " ", paste(unique(warned), collapse = "; "))
  row
}

run_charts <- function(d, families, sites = NULL, ...) {
  d$sex <- factor(d$sex); d$site <- as.character(d$site); d$study <- as.character(d$study)
  if (is.null(sites)) sites <- names(which(table(d$site) >= MIN_SITE))
  if (!length(sites)) stop("no site has at least ", MIN_SITE, " people")
  jobs <- expand.grid(site = sites, measure = MEASURES, family = names(families), stringsAsFactors = FALSE)
  out <- parallel::mclapply(seq_len(nrow(jobs)), function(i)
    score_site(d, jobs$site[i], jobs$measure[i], jobs$family[i], families[[jobs$family[i]]], ...),
    mc.cores = max(1, parallel::detectCores() - 1))
  do.call(rbind, out)
}

if (sys.nframe() == 0) {
  library(gamlss2); library(gamlss.dist)                 # both attached: gamlss2 looks up dBCTo and dGG by name
  a <- commandArgs(TRUE)
  res <- run_charts(read.csv(a[1]), chart_families())
  write.table(res, a[2], sep = "\t", row.names = FALSE, quote = FALSE)
  cat(sum(grepl("^failed", res$note)), "of", nrow(res), "charts failed\n")
}
