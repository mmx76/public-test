# The 2022 charts' parameters on a grid of ages for each sex, in mm, mm2 and mm3, written to a private folder. Never commit the output: CC BY-NC-ND 4.0.
# Usage: Rscript grid2022.R path_to_Lifespan private_out_folder        (reads the charts with charts2022.R, beside this file)
a <- commandArgs(FALSE); source(file.path(dirname(sub("--file=", "", grep("--file=", a, value = TRUE))), "charts2022.R")); a <- commandArgs(TRUE); dir.create(a[2], showWarnings = FALSE)
g <- expand.grid(age = seq(5, 90, by = .1), male = 0:1); reg <- readLines(file.path(a[2], "..", "regions.txt"))
glob <- c(total_volume = "GMV", mean_thickness = "meanCT2", total_area = "totalSA2", subcortical_gray = "sGMV", white_matter = "WMV", ventricles = "Ventricles", cortex_and_white = "TCV")
put <- function(name, dir, file, v) { f <- file.path(a[1], "Share", dir, sprintf("FIT_%s.rds", file)); if (!file.exists(f)) { cat("no chart:", name, v, "\n"); return() }
  p <- readRDS(f)$param; x <- cbind(g, chart2022(f, g$age, g$male)); x$mu <- x$mu * 1e4; num <- function(z) if (is.null(z)) NA else unname(z)
  x$sd_mu <- num(p$mu$sigma); x$sd_sigma <- num(p$sigma$sigma); write.csv(x, file.path(a[2], sprintf("%s.%s.csv", name, v)), row.names = FALSE) }
for (r in reg) { put(paste0("CT_", r), "RefittedModels", paste0("CT_", r), "2022"); put(paste0("SA_", r), "RefittedModels", paste0("SA_", r), "2022")
  put(paste0("GV_", r), "RefittedModels", r, "2022"); put(paste0("GV_", r), "OriginalModels", r, "2022orig") }
for (n in names(glob)) put(n, "RefittedModels", glob[[n]], "2022")
cat(length(list.files(a[2])), "files\n")
