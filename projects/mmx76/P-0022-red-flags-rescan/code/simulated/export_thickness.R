# Write the 2022 charts' thickness curves (34 regions) and their study effects to a file OUTSIDE this repository, for charts2022.py.
# Usage: Rscript export_thickness.R <path to a clone of github.com/brainchart/Lifespan> <output csv>    (their licence is CC BY-NC-ND 4.0: never commit that file)
args <- commandArgs(FALSE); here <- dirname(sub("--file=", "", grep("--file=", args, value = TRUE))); a <- commandArgs(TRUE)
source(file.path(here, "../../../P-0019-brain-charts-new-studies/code/charts2022.R"))
files <- list.files(file.path(a[1], "Share/RefittedModels"), "^FIT_CT_.*rds$", full.names = TRUE); stopifnot(length(files) == 34); age <- seq(18, 62, .5)
write.csv(do.call(rbind, lapply(files, function(f) { p <- readRDS(f)$param; do.call(rbind, lapply(0:1, function(male)
  cbind(measure = sub("FIT_CT_(.*).rds", "\\1", basename(f)), male = male, age = age, chart2022(f, age, male), ta = p$mu$sigma, tb = p$sigma$sigma))) })), a[2], row.names = FALSE)
