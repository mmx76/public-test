# If you use gamlss2charts

gamlss2charts 0.1.1 has one function, `predict_score()`. It scores new people with a chart fitted by gamlss2 or gamlss, after refitting the site's offsets. chartlocal splits that into reading the chart, adjusting it and scoring people. This guide compares it with the `dev` branch of gamlss2charts as of 23 December 2026.

## The same scores

```r
# before
predict_score(chart, newdata = patients, refdata = controls, rm.term = "site", type = "quantile")

# now
fit <- adjust_chart(controls$y, chart_params(chart, controls), "BCT", method = "plain")
chart_score(fit, patients$y, chart_params(chart, patients))$z
```

`"BCT"` stands for the chart's own family here, and `"plain"` gives the same maximum likelihood refit as `predict_score()`. On made-up data the two agreed to within 0.000001 in z-score, for GG, BCT and BCCG charts from both gamlss2 and gamlss.

## What changes if you use the defaults

The default is `method = "eb"`, which needs `site_sd = chart_site_sd(chart)`. It differs from `predict_score()` in two ways: the chart's own spread between sites steadies the offsets, and the cutoff and centiles allow for having few local people. So scores are less extreme, most of all below about 20 local people. `method = "adjusted"` makes only the second change.

## Each argument and output

| gamlss2charts | chartlocal | |
|---|---|---|
| `predict_score()` on a gamlss2 or gamlss chart | `chart_params()`, `adjust_chart()`, `chart_score()` | Kept, in three steps |
| `predict_score()` on a list of parameters | Pass the parameters to `adjust_chart()` | Kept. They go in on their natural scale, not on the scale of the links |
| `refdata`, `newdata` | The people in `adjust_chart()`, the people in `chart_score()` | Kept. The local healthy people always have to be named; they no longer default to everyone being scored |
| `rm.term` | `site` in `chart_params()` | Renamed |
| `type = "cent"` | `centile` | Renamed, still 0 to 1 |
| `type = "quantile"` | `z` | Renamed |
| `type = "parameter"` | `site_params()` | Renamed |
| `type = "logLik"` | `fit$loglik` | Kept for the local people, not for new ones |
| `type = "model"` | The result of `adjust_chart()` | The offsets are `fit$mu_shift` and `fit$sigma_shift` |
| `type = "resid"` | `y - site_params(fit, params)$mu` | Dropped: one line |
| `type = "zscore"` | None | Dropped: (y - mu) / sigma is a z-score only for normal charts. Use `z` |
| `adjust = FALSE` | `method = "none"` | Renamed |
| `which.params` | `method = "shift"` for mu alone, otherwise mu and sigma | Reduced: refitting nu or tau too needed more people in [P-0008](../../P-0008-calibrate-brain-chart/RESULTS.md), not fewer |
| `newformula` | None | Dropped: no covariates or several sites in one adjustment. Loop over sites |
| Any gamlss family | GG, BCT and BCCG, with a log or identity link for mu | Reduced: the cutoffs were tested with GG and BCT |
| `traindata` for a gamlss chart | Not needed | Smooth terms must be `pb()` or `random()`. For others, get the parameters with `predictAll()` |

By default `predict_score()` refits only the parameters that had the site in them. chartlocal always refits mu and sigma, except with `"shift"`. With `"eb"`, a parameter without a random effect of site has a `site_sd` of zero, so it stays where the chart has it.

New here: reference ranges (`chart_interval()`), the between-site spread (`chart_site_sd()`), warnings, and the Python version.

## Offsets count once

gamlss2 has added offsets inside `predict()` since October 2026 (commit `b1fa169`), and with such a version gamlss2charts 0.1.1 counts the site's shift twice. chartlocal does its own refit and never predicts from a model with offsets, so the version of gamlss2 doesn't matter for this. A test checks that a known shift is recovered once.

For gamlss charts, `chart_params()` keeps the basis that the chart was fitted with, for terms such as `poly()` and `ns()`.
