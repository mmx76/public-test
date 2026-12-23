# gamlss or gamlss2: does it matter?

Written by: AI (Claude), 23 December 2026. Versions: gamlss 5.5-5, gamlss.dist 6.1-11 and gamlss2 at commit `f34c742`, the version P-0008 used.

**Hardly.** The same model fitted with both packages gave nearly the same chart. Once the chart was adjusted to a few local people, the share of healthy people flagged differed by at most 0.2 points on average. chartlocal reads charts from either.

## What is the same

| | gamlss | gamlss2 |
|---|---|---|
| GG and BCT, and their links | gamlss.dist | The same functions, from gamlss.dist |
| What is fitted | Penalized likelihood, one parameter at a time, repeated until it settles (the RS algorithm) | The same |
| Site random effect | `random(site)`, normal | `s(site, bs = "re")`, normal |

## What differs

| | gamlss | gamlss2 |
|---|---|---|
| Age curve | `pb(age)`: P-splines | `s(age)`: a smooth from mgcv |
| How smooth the curve is | Local maximum likelihood | Corrected AIC |
| Spread between sites | Local maximum likelihood | Corrected AIC, like any smooth |

These are the defaults for the two ways of writing the model that we compared. Both choose the amount of smoothing from the data, by different rules.

## How much it moves the 5%

**Made-up data.** 20 reference samples of about 1,200 people at 30 sites, for each family, fitted with both packages. The truth is known, so the rates are exact. Averages:

| | GG, gamlss | GG, gamlss2 | BCT, gamlss | BCT, gamlss2 |
|---|---|---|---|---|
| Flagged at new sites, chart as it is | 9.03% | 9.01% | 7.83% | 7.92% |
| Flagged after `"eb"` with 10 people | 5.49% | 5.45% | 5.43% | 5.47% |
| Flagged after `"adjusted"` with 10 people | 4.88% | 4.89% | 3.95% | 4.01% |
| Spread between sites in log(mu), truly 0.05 | 0.049 | 0.049 | 0.049 | 0.049 |
| Spread between sites in log(sigma), truly 0.10 | 0.082 | 0.089 | 0.080 | 0.084 |

On average the two charts disagreed by 0.02 to 0.03 in z-score, at the middle and at both ends of the range. All 80 fits converged.

**Real data.** Six of P-0008's measures (two each of thickness, area and volume), for both families and all five folds, about 3,200 people per chart. The rates below are averages over the same people for both packages:

| | GG, gamlss | GG, gamlss2 | BCT, gamlss | BCT, gamlss2 |
|---|---|---|---|---|
| Flagged at 44 sites, chart as it is | 8.3% | 8.7% | 8.1% | 8.4% |
| Flagged after `"eb"` with 5 people | 4.6% | 4.8% | 4.6% | 4.7% |
| Flagged after `"eb"` with 10 people | 4.6% | 4.6% | 4.6% | 4.7% |
| Flagged after `"adjusted"` with 5 people | 5.1% | 5.2% | 4.1% | 4.2% |
| Flagged after `"plain"` with 10 people | 10.6% | 10.7% | 10.3% | 10.2% |

So charts from gamlss2 flagged 0.3 to 0.4 points more before any adjustment, and the gap was at most 0.2 points after `"eb"` or `"adjusted"`. That is too small to change a verdict in [P-0008](../../P-0008-calibrate-brain-chart/RESULTS.md), judging from these six measures. gamlss estimated a smaller spread between sites in log(sigma) than gamlss2 did (0.08 against 0.12 for GG).

One of the 60 gamlss fits stopped with an error inside gamlss and was left out for both packages. All the gamlss2 fits converged. These rates come from OpenBHB (CC BY-NC-SA 3.0) and include results from the Brain Genomics Superstruct Project, under its Open Access Data Use Terms.

## The one thing to watch

Both packages sometimes find no difference in spread between sites when there is one: in 5 of 40 made-up samples with gamlss and 3 of 40 with gamlss2, although the true value was 0.10. `"eb"` then leaves the spread of the chart alone. In the two GG samples where only gamlss did this, the choice of package mattered most, by up to 0.7 points for `"eb"` in one sample. `adjust_chart()` warns when it happens, and `"adjusted"` doesn't depend on it.

## Against the original paper

The GAMLSS paper is Rigby and Stasinopoulos (2005). We could open only its summary, not the full text, so this rests on that and on the same authors' 2007 paper about the gamlss package.

- **Model and fit.** The summary describes a response whose every parameter can depend on smooth functions and random effects, fitted by maximum penalized likelihood. Both packages do that.
- **Smoothing and spread between sites.** The 2007 paper points to an appendix of the 2005 paper for ways to estimate these. We couldn't read that appendix, so we can't say which package's default is closer to it.
- **New sites.** Neither the summary nor the 2007 paper, as far as we read it, says how to score people at a site the chart has never seen. That comes from the brain chart papers.

## References

- Rigby RA, Stasinopoulos DM (2005). Generalized additive models for location, scale and shape. *Applied Statistics* 54(3):507-554. doi 10.1111/j.1467-9876.2005.00510.x
- Stasinopoulos DM, Rigby RA (2007). Generalized additive models for location scale and shape (GAMLSS) in R. *Journal of Statistical Software* 23(7).
