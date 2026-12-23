# Write the 2022 charts' curves for the 101 main measures, and four global volumes, to a file OUTSIDE this repository, for chart_or_not.py. Their licence is CC BY-NC-ND 4.0: never commit that file.
# Usage: Rscript export_curves.R <path to a clone of brainchart/Lifespan> <output csv, outside the repository>
args <- commandArgs(FALSE); here <- dirname(sub("--file=", "", grep("--file=", args, value = TRUE))); source(file.path(here, "charts2022.R")); a <- commandArgs(TRUE)
R <- file.path(a[1], "Share/RefittedModels"); reg <- sub("FIT_CT_(.*).rds", "\\1", list.files(R, "^FIT_CT_.*rds$")); age <- seq(5, 90, .5)
f <- c(paste0("CT_", reg), paste0("SA_", reg), reg); f <- f[file.exists(file.path(R, paste0("FIT_", f, ".rds")))]; stopifnot(length(f) == 101)
f <- c(f, "GMV", "sGMV", "WMV", "Ventricles")                # the 101 main measures come first
write.csv(do.call(rbind, lapply(f, function(m) do.call(rbind, lapply(0:1, function(s) { p <- chart2022(file.path(R, paste0("FIT_", m, ".rds")), age, s)
  data.frame(measure = m, male = s, age = age, logmu = log(p$mu), sigma = p$sigma, nu = p$nu) })))), a[2], row.names = FALSE)
