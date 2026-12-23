# A second route to the NHANES results, sharing no code with the first: files read with foreign, survey errors from the
# survey package (the healthy group as a domain of the whole examined sample), classes, H1 and H2 worked out again.
# Usage: Rscript check_nhanes.R <folder with the .xpt files> out.tsv
suppressMessages({library(foreign); library(survey)}); options(survey.lonely.psu = "adjust")
a <- commandArgs(TRUE); cyc <- c("H", "I", "J", "L")
get <- function(f, s) { d <- read.xport(file.path(a[1], paste0(f, "_", s, ".xpt"))); names(d) <- toupper(names(d)); d }
tests <- c(ALT = "LBXSATSI", Albumin = "LBXSAL", `Alkaline phosphatase` = "LBXSAPSI", AST = "LBXSASSI", Bicarbonate = "LBXSC3SI",
  `Blood urea nitrogen` = "LBXSBU", Calcium = "LBXSCA", Chloride = "LBXSCLSI", `Creatine phosphokinase` = "LBXSCK", Creatinine = "LBXSCR",
  GGT = "LBXSGTSI", Iron = "LBXSIR", LDH = "LBXSLDSI", Phosphorus = "LBXSPH", Potassium = "LBXSKSI", Sodium = "LBXSNASI",
  `Total bilirubin` = "LBXSTB", `Total protein` = "LBXSTP", `Uric acid` = "LBXSUA")
one <- function(s) {
  m <- get("DEMO", s); b <- get("BIOPRO", s)
  yes <- function(f, v) { d <- get(f, s); v <- intersect(v, names(d)); d$SEQN[rowSums(d[v] == 1, na.rm = TRUE) > 0] }
  h <- get("HUQ", s)
  sick <- c(yes("DIQ", "DIQ010"), yes("MCQ", c("MCQ160B", "MCQ160C", "MCQ160D", "MCQ160E", "MCQ160F", "MCQ160G", "MCQ160O", "MCQ160P", "MCQ220", "MCQ170L")),
            yes("KIQ_U", "KIQ022"), h$SEQN[h$HUQ010 %in% 4:5], m$SEQN[m$RIDEXPRG %in% 1])
  m$ok <- m$RIDAGEYR >= 20 & m$RIDAGEYR <= 79 & !m$SEQN %in% sick
  i <- match(m$SEQN, b$SEQN); for (t in tests) m[[t]] <- b[[t]][i]
  m$w <- if (s == "L") get("BIOPRO", s)$WTPH2YR[i] else m$WTMEC2YR
  if (s == "L" && is.null(b$WTPH2YR)) stop("no phlebotomy weight")
  m$noresult <- m$ok & m$RIAGENDR == 2 & m$RIDAGEYR <= 44 & !m$RIDEXPRG %in% 1:2 & !is.na(m$LBXSCR)
  m[!is.na(m$w) & m$w > 0, ]
}
D <- setNames(lapply(cyc, one), cyc)
cat("women aged 20 to 44 kept without a pregnancy result:", sapply(D, function(m) sum(m$noresult)), "\n")
low <- function(x, w, q) { o <- order(x); x <- x[o]; x[which(cumsum(w[o]) >= q * sum(w) - 1e-9 * sum(w))[1]] }
rows <- list()
for (k in 1:3) for (t in names(tests)) for (sex in 1:2) {
  s <- D[[k]]; g <- D[[k + 1]]; v <- tests[[t]]
  s <- s[s$ok & s$RIAGENDR == sex & !is.na(s[[v]]), ]; L <- low(s[[v]], s$w, .025); U <- low(s[[v]], s$w, .975)
  g$out <- as.numeric(g[[v]] < L | g[[v]] > U); g$dom <- g$ok & g$RIAGENDR == sex & !is.na(g[[v]])
  des <- subset(svydesign(ids = ~SDMVPSU, strata = ~SDMVSTRA, weights = ~w, nest = TRUE, data = g), dom)
  p <- svyciprop(~out, des, method = "beta"); ci <- attr(p, "ci")
  rows[[length(rows) + 1]] <- data.frame(transfer = paste0("T", k), analyte = t, sex = c("male", "female")[sex], n_source = nrow(s), n_target = sum(g$dom),
    lower = L, upper = U, total = as.numeric(p), total_lo = ci[[1]], total_hi = ci[[2]])
}
r <- do.call(rbind, rows)
r$class <- with(r, ifelse(total >= .1 & total_lo > .05, "doubled", ifelse(total <= .025 & total_hi < .05, "halved", ifelse(total_hi < .1, "close enough", "undecided"))))
need <- function(p) for (n in 5:20000) { c <- qbinom(.95, n, .05); g <- (.05 - pbinom(c, n, .05, lower.tail = FALSE)) / dbinom(c, n, .05)
  if (pbinom(c, n, p, lower.tail = FALSE) + g * dbinom(c, n, p) >= .8) return(n) }
r$people_needed <- NA; d <- r$class == "doubled"; r$people_needed[d] <- sapply(r$total[d], need)
write.table(r, a[2], sep = "\t", quote = FALSE, row.names = FALSE); print(table(r$transfer, r$class))
set.seed(2); s <- split(r$people_needed, r$analyte)
b <- replicate(20000, median(unlist(s[sample(length(s), replace = TRUE)]), na.rm = TRUE))
cat("H1: tests with a doubled transfer", length(unique(r$analyte[d])), " median", median(r$people_needed[d]), " 95%", quantile(b, c(.025, .975), na.rm = TRUE), "\n")
gap <- tapply(abs(r$total - .05), list(r$analyte, r$transfer), mean)
cat("H2: median distance T1", median(gap[, 1]), " T2", median(gap[, 2]), " p", wilcox.test(gap[, 2], gap[, 1], paired = TRUE, alternative = "greater", exact = TRUE)$p.value, "\n")
