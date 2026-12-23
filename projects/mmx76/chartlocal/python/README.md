# chartlocal

Adjust a GAMLSS-based brain chart to a new site with a few local healthy people.

```python
import chartlocal as cl

fit = cl.adjust_chart(y_local, params_local, "GG", site_sd=(0.03, 0.10))   # your site's healthy people
scores = cl.chart_score(fit, y_new, params_new)                            # centile, z, flagged
ranges = cl.chart_interval(fit, params_new)                                # lower, upper
```

`params_local` and `params_new` are the chart's `mu`, `sigma`, `nu` (and `tau` for BCT) for each person's age and sex, with the site effect set to zero. `site_sd` is how much the chart's own sites vary, in log(mu) and log(sigma). `help(cl.adjust_chart)` explains the rest. An R package of the same name gives the same numbers.
