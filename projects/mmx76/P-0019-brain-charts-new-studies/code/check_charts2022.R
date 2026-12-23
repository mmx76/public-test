# Does charts2022.R give the same population centiles as the Lifespan repository's own code, on made-up people?
# Usage: Rscript check_charts2022.R <path to a clone of brainchart/Lifespan>
# Their code needs the gamlss package. Where it isn't installed, small stand-ins for its link functions and the generalized gamma are used,
# so the linear part is checked against their code, and the distribution against numerical integration of its density.
args <- commandArgs(FALSE); here <- dirname(sub("--file=", "", grep("--file=", args, value = TRUE))); source(file.path(here, "charts2022.R")); repo <- commandArgs(TRUE)[1]
real <- requireNamespace("gamlss", quietly = TRUE); theirs <- new.env()
if (!real) {
  theirs$library <- function(...) invisible(NULL)
  theirs$checklink <- function(which.link, which.dist, link, link.List) { l <- as.character(link)
    if (l == "log") list(link = "log", linkfun = log, linkinv = exp, mu.eta = exp) else list(link = "identity", linkfun = identity, linkinv = identity, mu.eta = function(x) rep(1, length(x))) }
  theirs$dGG <- function(x, mu, sigma, nu, log = FALSE) { th <- 1 / (sigma^2 * nu^2); z <- (x / mu)^nu
    d <- base::log(abs(nu)) + th * base::log(th) + th * base::log(z) - th * z - lgamma(th) - base::log(x); if (log) d else exp(d) }
  theirs$pGG <- function(q, mu, sigma, nu) pgg(q, mu, sigma, nu); theirs$qGG <- theirs$rGG <- function(...) stop("not needed")
}
old <- setwd(repo); for (f in c("102.gamlss-recode.r", "301.functions.r")) sys.source(f, theirs); setwd(old)
set.seed(1); n <- 400; age <- runif(n, 5, 90); male <- rbinom(n, 1, .5)
files <- c(list.files(file.path(repo, "Share/OriginalModels"), "^FIT_.*rds$", full.names = TRUE), list.files(file.path(repo, "Share/RefittedModels"), "^FIT_.*rds$", full.names = TRUE))
worst <- 0
for (f in files) {
  fit <- readRDS(f); new <- data.frame(AgeTransformed = log(age * 365.245 + 280), sex = factor(ifelse(male == 1, "Male", "Female"), levels = c("Female", "Male")))
  t <- theirs$Apply.Param(NEWData = new, FITParam = fit$param, Pred.Set = NULL, Add.Moments = FALSE, Add.Derivative = FALSE)
  o <- chart2022(f, age, male); d <- max(abs(log(o$mu) - t$mu.pop), abs(log(o$sigma) - t$sigma.pop), abs(o$nu - t$nu.pop)); worst <- max(worst, d)
  if (d > 1e-8) cat("DIFFERENT", basename(f), d, "\n")
}
cat(length(files), "files, largest difference in any parameter:", signif(worst, 2), "| real gamlss:", real, "\n")
dgg <- if (real) gamlss.dist::dGG else theirs$dGG; w <- 0
for (nu in c(-2, .5, 1, 3, 8)) for (s in c(.05, .15)) { g <- seq(max(1e-3, 1 - 12 * s), 1 + 12 * s, length.out = 200001); f <- dgg(g, mu = 1, sigma = s, nu = nu); step <- g[2] - g[1]
  cum <- cumsum((f[-1] + f[-length(f)]) / 2) * step; at <- c(20000, 60000, 100000, 120000, 150000); w <- max(w, abs(cum[at] - pgg(g[at + 1], 1, s, nu))) }
cat("centile against the integrated density, largest difference:", signif(w, 2), "\n")
