# Average curves of the BrainChart thickness models at ages 20 to 60, for charts.py. Holds no one's data.
# Usage: Rscript export_models.R MODELS_FOLDER GAMLSSTOOLS_FOLDER OUT_CSV
#   MODELS_FOLDER: models_to_share of github.com/BGDlab/sex_mod_braincharts, commit cf68a51
#   GAMLSSTOOLS_FOLDER: github.com/BGDlab/gamlssTools, commit 6a37935. Its own prediction code is run, with the scanner term dropped as BrainChart does.
# Keep OUT_CSV outside the repository: the models' licence is CC BY-NC-ND 4.0.
a <- commandArgs(TRUE)
for (f in list.files(file.path(a[2], "R"), full.names = TRUE)) try(source(f), silent = TRUE)
coef.gamlss <- function(object, what = "mu", ...) object[[paste0(what, ".coefficients")]]        # stands in for the gamlss package, which this file doesn't need
new <- expand.grid(age = 20:60, sexEffect = c(-1, 1)); new$logAge_days <- log10(new$age * 365.25 + 280); new$fs_version_CT <- "FS7_T1"
sd_site <- function(m, p) 1 / sqrt(as.numeric(sub(".*lambda = ([0-9.e+-]+)\\).*", "\\1", grep("^random", attr(terms(m[[paste0(p, ".formula")]]), "term.labels"), value = TRUE))))
files <- list.files(a[1], pattern = "^[lr]h[.]CT[.].*totalFALSE")
write.csv(do.call(rbind, lapply(files, function(f) {
  m <- readRDS(file.path(a[1], f)); stopifnot(m$family[1] == "BCTo", !grepl("study_site", deparse1(m$nu.formula)), !grepl("study_site", deparse1(m$tau.formula)))
  data.frame(region = sub("_split.*", "", f), split = sub(".*_split(.)_.*", "\\1", f), new[c("age", "sexEffect")],
             as.data.frame(.predictAll_nodata_gamlss(m, new, drop.term = "study_site", type = "link")), ta = sd_site(m, "mu"), tb = sd_site(m, "sigma"))
})), a[3], row.names = FALSE)
