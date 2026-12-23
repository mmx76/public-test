# chartcal

*Not to be confused with [ChartCal](https://github.com/Mongfayi/ChartCal), a Mac app that corrects the colors in iPhone photos. This one corrects brain charts. Both start from a good reference, and neither will make you more photogenic.*

Adjust a GAMLSS-based brain chart to a new site with a few local healthy people. The same functions, defaults and numbers in Python and R.

Written by: AI (Claude), at the direction of the account that opens the pull request. Version 0.1.0. No person has reviewed it yet.

## What it's for

A brain chart says what range of a brain measure is normal for someone's age and sex. At a site whose scanner wasn't used to build the chart, it can flag about twice as many healthy people as it should. The fix is to adjust the chart to some of the site's own healthy people.

Most sites have few of them, and the usual refit treats its estimates as if they were exact. This package widens the cutoff to allow for that. In [P-0008](../P-0008-calibrate-brain-chart/RESULTS.md), 5 local people were then enough to keep the average share flagged near 5%, against about 12 for the usual refit to get to 10%.

## Install

From this folder:

```
python3 -m pip install ./python
R CMD INSTALL r
```

Python needs numpy and scipy. R needs nothing beyond R itself, and gamlss2 or gamlss only to read charts fitted with them.

## Example

Ten local healthy people, a made-up chart of mean cortical thickness and three patients.

```python
import chartcal as cl

def chart(age):                                    # made up: read these from your own chart, for each person's age and sex
    return {"mu": [2.75 - 0.005 * a for a in age], "sigma": 0.04, "nu": 1.0}

local_age = [21, 24, 28, 33, 37, 41, 46, 52, 58, 63]
local = [2.78, 2.86, 2.71, 2.74, 2.60, 2.69, 2.66, 2.52, 2.61, 2.55]

fit = cl.adjust_chart(local, chart(local_age), "GG", site_sd=(0.03, 0.10), age=local_age)
cl.chart_score(fit, [2.70, 2.29, 2.61], chart([30, 45, 60]), age=[30, 45, 60])
```

```r
library(chartcal)
chart <- function(age) data.frame(mu = 2.75 - 0.005 * age, sigma = 0.04, nu = 1)
local_age <- c(21, 24, 28, 33, 37, 41, 46, 52, 58, 63)
local <- c(2.78, 2.86, 2.71, 2.74, 2.60, 2.69, 2.66, 2.52, 2.61, 2.55)

fit <- adjust_chart(local, chart(local_age), "GG", site_sd = c(0.03, 0.10), age = local_age)
chart_score(fit, c(2.70, 2.29, 2.61), chart(c(30, 45, 60)), age = c(30, 45, 60))
```

Both say that this site runs 4.2% above the chart, and that the second patient is flagged:

| Patient | Centile | z | Flagged |
|---|---|---|---|
| 1 | 0.473 | -0.07 | no |
| 2 | 0.0005 | -3.29 | yes |
| 3 | 0.721 | 0.59 | no |

`chart_interval()` gives each person's adjusted range, and `site_params()` the chart's parameters at the site. The scripts are in [`examples/`](examples). One call handles one measure, so loop over measures and sites.

## What you need

1. **The measure in a few local healthy people**, processed the same way as in the chart.
2. **The chart's parameters for each person**: `mu`, `sigma`, `nu`, and `tau` for BCT, for their age and sex, with the site effect set to zero. They go in on their natural scale, not as logs. The families are GG, BCT and BCCG, as in the R package gamlss.dist.
3. **How much the chart's own sites vary** (`site_sd`): two numbers, the standard deviation of its site effects in log(mu) and log(sigma). The maker of a chart can publish these two numbers per measure without sharing any data.

In R, a chart fitted with gamlss2 or gamlss gives you 2 and 3:

```r
params <- chart_params(chart, local, site = "site")
site_sd <- chart_site_sd(chart, site = "site")
```

For Python, save both with `write.csv()`. In the shared files of the 2022 lifespan charts (Bethlehem et al.), the two numbers are `FIT$param$mu$sigma` and `FIT$param$sigma$sigma`. For gray matter volume they are 0.096 and 0.138.

If the chart's link for mu is the identity (the default of `BCT()` and `BCCG()` in gamlss.dist), say `mu_link = "identity"`. The first number of `site_sd` is then in the units of the measure.

## Which method

| `method` | What it does | When |
|---|---|---|
| `"eb"` (default) | Empirical Bayes refit: starts from how much sites usually differ, so a few people move the chart less. The cutoff allows for what is still unknown | You have `site_sd`. The steadiest from one local sample to the next |
| `"adjusted"` | Maximum likelihood refit, with a cutoff that allows for having few people | You don't have `site_sd`, or the site is unlike the chart's own sites |
| `"plain"` | Maximum likelihood refit with the usual cutoff: standard out-of-sample centile scoring | Comparison, or many local people |
| `"shift"` | Moves the chart up or down and keeps its spread | Comparison |
| `"none"` | The chart as it is | Comparison |

Average share of healthy people flagged by a 95% range, which should be 5%, in P-0008 (GG charts, 204 cortical measures, 10 sites). The range in brackets holds 90% of single local samples:

| Local people | `"eb"` | `"adjusted"` | `"plain"` | `"shift"` |
|---|---|---|---|---|
| 5 | 4.8% (1 to 9) | 5.2% (0 to 24) | 18.6% (1 to 51) | 7.5% (2 to 15) |
| 10 | 4.9% (2 to 9) | 5.2% (0 to 17) | 11.1% (1 to 28) | 6.3% (2 to 11) |
| 20 | 5.0% (2 to 9) | 5.2% (1 to 13) | 7.9% (2 to 17) | 5.8% (2 to 10) |
| 50 | 5.0% (3 to 8) | 5.1% (2 to 9) | 6.1% (2 to 11) | 5.4% (2 to 10) |

These come from OpenBHB and carry its CC BY-NC-SA 3.0 license. They include results from the Brain Genomics Superstruct Project, under its Open Access Data Use Terms. The results page has the details and the acknowledgment.

It warns you when:

- there are fewer than 5 local people, the fewest that were tested;
- a plain refit would flag more than double the target on average, which is fewer than 12 people for a 95% range;
- the local people vary much more than `site_sd` leads one to expect, where empirical Bayes can still flag too many (this rule of thumb is ours and wasn't tested in P-0008);
- `site_sd` is zero, or nearly, for mu or sigma. Chart software sometimes finds no difference between sites when there is one, and `"eb"` then leaves that part of the chart where it is;
- someone is outside the ages of the local people, if you give `age`;
- the refit runs far from the chart, which usually means different units.

## How it works

Let a and b be the site's offsets in log(mu) and log(sigma), and r a person's z-score under the refitted chart.

- **Refit.** `"plain"` and `"adjusted"` take the a and b with the highest likelihood. `"eb"` adds the chart's own spread between sites as a normal prior and takes the posterior mode.
- **Cutoff.** `"adjusted"` flags a person when |r| > t(n-1) × sqrt((n+1)/(n-1)), the t value for the level. This is exact when z-scores are normal with a shifted mean and spread, and an approximation for GG and BCT. `"eb"` finds the cutoff at which a new person would be flagged 5% of the time, averaged over the plausible values of a and b, for a person with the local sample's median parameters.
- **Centiles.** They allow for the few local people in the same way, so someone is flagged exactly when their centile is below 0.025 or above 0.975.

## What isn't new

- The empirical Bayes refit is not new for brain charts. The code of the 2022 lifespan charts (Bethlehem et al., function `Ranef.MLE.Func`) already adds the between-study spread as a normal prior when it estimates a new study's offsets. No code was taken from it.
- Allowing for a small control group with a t distribution goes back to Crawford and Howell (1998), and Bayesian charts such as those of PCNtoolkit also carry uncertainty about a site.
- We found no GAMLSS-based tool that widens the cutoff for having few local people. That was a look at the code or documentation of a few tools (gamlss2charts, the lifespan charts' code, brainchartscentiles and PCNtoolkit), not a systematic review.

## What it doesn't do

- **Fit charts.** Use gamlss2 or gamlss.
- **Refit the shape.** Changing `nu` or `tau` too needed more people in P-0008, not fewer.
- **Other families**, covariates in the adjustment, or several sites in one call.
- **ReForm.** It moves each end of the range by an amount read directly from the local people and works with any kind of chart, so it is worth using when a chart's shape is wrong. It needs more people: about 20 for a 95% range in P-0008, and 39 for its guarantee. Use the [ReForm](https://github.com/andy1764/ReForm) package.
- **Replace judgment about who is local and healthy.** P-0008 picked local people at random from the people tested, mostly young adults, cortex only.

## More

- [If you use gamlss2charts](docs/if-you-use-gamlss2charts.md)
- [gamlss or gamlss2: does it matter?](docs/gamlss-or-gamlss2.md)
- [How it was checked](docs/checks.md)
- [Before a release](docs/before-a-release.md)

## References

- Bethlehem RAI et al. (2022). Brain charts for the human lifespan. *Nature* 604:525-533. [Code](https://github.com/brainchart/Lifespan).
- Crawford JR, Howell DC (1998). Comparing an individual's test score against norms derived from small samples. *The Clinical Neuropsychologist* 12(4):482-486.
- Dinga R et al. (2021). Normative modeling of neuroimaging data using generalized additive models of location scale and shape. bioRxiv 2021.06.14.448106.
- Rigby RA, Stasinopoulos DM (2005). Generalized additive models for location, scale and shape. *Applied Statistics* 54(3):507-554.

Code: MIT License. Text: CC BY 4.0.
