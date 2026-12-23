#' Read a chart fitted with gamlss2 or gamlss
#'
#' `chart_params()` gives a fitted chart's parameters for new people, with the site effect set to zero.
#' `chart_site_sd()` gives how much the chart's own sites vary, for the argument `site_sd` of [adjust_chart()].
#'
#' The chart needs a random effect of site, written `s(site, bs = "re")` in gamlss2 and `random(site)` in gamlss. A
#' fixed effect of site also works in `chart_params()`, which then uses the first site as the starting point. That is
#' fine for the refits without `site_sd`, but not for method `"eb"` or `"none"`.
#'
#' For a gamlss chart the original data aren't needed. Its smooth terms must be `pb()` or `random()`.
#'
#' @param object A chart fitted with `gamlss2::gamlss2()` or `gamlss::gamlss()`, with family GG, BCT or BCCG (or BCTo or
#'   BCCGo, the versions with a log link).
#' @param newdata A data frame with the chart's covariates, such as age and sex. It doesn't need the site.
#' @param site The name of the site variable in the chart.
#' @return `chart_params()`: a data frame with `mu`, `sigma`, `nu`, and `tau` for BCT, with the chart's `family` and
#'   `mu_link` as attributes. `chart_site_sd()`: two numbers, for `mu` and `sigma`, each on the scale of its link. One is
#'   zero when the chart has no random effect of site for that parameter.
#' @examples
#' \dontrun{
#' fit <- gamlss2::gamlss2(y ~ s(age) + sex + s(site, bs = "re") | s(age) + sex + s(site, bs = "re"),
#'                         data = reference, family = gamlss.dist::BCTo)
#' chart <- adjust_chart(local$y, chart_params(fit, local), "BCT", chart_site_sd(fit))
#' chart_score(chart, patients$y, chart_params(fit, patients))
#' }
#' @export
chart_params <- function(object, newdata, site = "site") {
  info <- chart_info(object); newdata <- as.data.frame(newdata)
  eta <- lapply(info$params, function(p) if (info$v2) linear_v2(object, p, newdata, site) else linear_v1(object, p, newdata, site))
  names(eta) <- info$params; par <- list()
  for (p in info$params) par[[p]] <- as.numeric(if (info$links[[p]] == "log") exp(eta[[p]]) else eta[[p]])
  structure(as.data.frame(par), family = info$family, mu_link = info$links[["mu"]])
}

#' @rdname chart_params
#' @export
chart_site_sd <- function(object, site = "site") {
  info <- chart_info(object)
  sd <- vapply(info$params, function(p) {
    if (info$v2) { s <- object$fitted.specials[[p]]; k <- which(mentions(names(s), site)) }
    else { s <- object[[paste0(p, ".coefSmo")]]; k <- which(mentions(colnames(object[[paste0(p, ".s")]]), site)) }
    if (!length(k)) return(0)
    v <- if (info$v2) 1 / sqrt(s[[k[1]]]$lambdas) else s[[k[1]]]$sigb
    if (length(k) > 1 || length(v) != 1) stop("the site effect in ", p, " isn't a single random intercept", call. = FALSE)
    as.numeric(v)
  }, 0)
  if (all(sd[c("mu", "sigma")] == 0)) stop("the chart has no random effect of '", site, "' in mu or sigma", call. = FALSE)
  if (any(sd[setdiff(info$params, c("mu", "sigma"))] > 0)) warning("The chart also has site effects in nu or tau. They are left at zero.", call. = FALSE)
  sd[c("mu", "sigma")]
}

chart_info <- function(object) {
  v2 <- inherits(object, "gamlss2")
  if (!v2 && !inherits(object, "gamlss")) stop("object must be a chart fitted with gamlss2 or gamlss", call. = FALSE)
  name <- if (v2) object$family$family else object$family[1]
  family <- c(GG = "GG", BCT = "BCT", BCTo = "BCT", BCCG = "BCCG", BCCGo = "BCCG")[name]
  if (is.na(family)) stop("the chart's family is ", name, ", but only GG, BCT and BCCG are supported", call. = FALSE)
  params <- if (v2) object$family$names else object$parameters
  links <- if (v2) object$family$links else vapply(params, function(p) object[[paste0(p, ".link")]], "")
  links <- stats::setNames(as.character(links), params)
  if (!links[["mu"]] %in% c("log", "identity") || links[["sigma"]] != "log" || links[["nu"]] != "identity" || !all(links %in% c("log", "identity")))
    stop("only charts with a log or identity link for mu, a log link for sigma and an identity link for nu are supported", call. = FALSE)
  list(v2 = v2, family = unname(family), params = params, links = links)
}

mentions <- function(labels, v) vapply(as.character(labels), function(s) v %in% all.vars(str2lang(s)), TRUE)

known_level <- function(data, v, levels) { if (!is.null(levels)) data[[v]] <- factor(levels[1], levels = levels); data }

# Linear predictor of one parameter with the site's terms left out.
linear_v2 <- function(object, p, newdata, site) {
  if (!requireNamespace("gamlss2", quietly = TRUE)) stop("this chart needs the package gamlss2", call. = FALSE)
  no_offset(all.names(object$formula))
  levels <- object$mf.xlevels[[site]]; if (is.null(levels)) levels <- object$xlevels[[p]][[site]]
  if (is.null(levels) && !is.null(object$model[[site]])) levels <- levels(factor(object$model[[site]]))
  newdata <- known_level(newdata, site, levels); smooth <- object$sterms[[p]]
  keep <- c(object$xterms[[p]], smooth[!mentions(smooth, site)])
  as.numeric(as.matrix(stats::predict(object, model = p, newdata = newdata, type = "link", terms = keep, nogrep = TRUE)))
}

linear_v1 <- function(object, p, newdata, site) {
  f <- object[[paste0(p, ".terms")]]; no_offset(all.names(stats::formula(f)))
  beta <- object[[paste0(p, ".coefficients")]]; smooth <- colnames(object[[paste0(p, ".s")]])
  levels <- object[[paste0(p, ".xlevels")]]; fixed <- setdiff(attr(f, "term.labels"), smooth)
  for (v in names(levels)) newdata <- if (v == site) known_level(newdata, v, levels[[v]]) else {
    new <- setdiff(as.character(newdata[[v]]), c(levels[[v]], NA))
    if (length(new)) stop(v, " has a level the chart doesn't know: ", paste(new, collapse = ", "), call. = FALSE)
    newdata[[v]] <- factor(newdata[[v]], levels = levels[[v]]); newdata }
  labels <- attr(f, "term.labels"); mixed <- vapply(fixed, function(l) any(c("pb", "random") %in% all.names(str2lang(l))), TRUE)
  if (any(mixed)) stop("the term ", fixed[mixed][1], " isn't supported. Get mu, sigma, nu and tau with predictAll() instead", call. = FALSE)
  design <- if (length(fixed)) stats::delete.response(f)[match(fixed, labels)] else stats::terms(~1)   # keeps the bases of poly() and ns()
  attr(design, "intercept") <- attr(f, "intercept")
  X <- stats::model.matrix(design, stats::model.frame(design, newdata, na.action = stats::na.pass), contrasts.arg = object[[paste0(p, ".contrasts")]])
  eta <- drop(X %*% beta[colnames(X)])
  for (k in seq_along(smooth)) if (!mentions(smooth[k], site)) {
    fit <- object[[paste0(p, ".coefSmo")]][[k]]; v <- all.vars(str2lang(smooth[k]))[1]
    kind <- sub("[(].*", "", smooth[k])
    if (kind == "pb") eta <- eta + beta[[smooth[k]]] * newdata[[v]] + fit$fun(newdata[[v]])
    else if (kind == "random") { b <- fit$coef[as.character(newdata[[v]])]; eta <- eta + ifelse(is.na(b), 0, b) }
    else stop("the term ", smooth[k], " isn't supported. Get mu, sigma, nu and tau with predictAll() instead", call. = FALSE)
  }
  as.numeric(eta)
}

no_offset <- function(names) if ("offset" %in% names) stop("charts with an offset() term aren't supported", call. = FALSE)
