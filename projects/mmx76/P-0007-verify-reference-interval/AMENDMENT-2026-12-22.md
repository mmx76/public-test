# Amendment, 2026-12-22: random site effects in every brain chart

Amends: [PREREGISTRATION.md](PREREGISTRATION.md), section 5.2 (OpenBHB) and the parts of sections 7 and 8 that use its charts. The NHANES analysis is not changed.

Written by: AI (drafted by Claude at the direction of the account owner, who decided on the change).

Made before any OpenBHB file was downloaded or opened.

## What changes

**The chart.** The registered chart had a smooth term for age and a fixed effect of sex in the location and the scale, and no site term. Every chart now also has a random effect of site in both the location and the scale. This replaces the registered chart, for the Box-Cox t (BCT, still the main version) and the generalized gamma (GG). No chart is fitted without site effects.

**The interval at a new site.** Nobody from the target site's study is used to fit its chart, so the chart has no estimate of that site's effect. The interval uses a site effect of zero in both the location and the scale, which is the average of the sites the chart was fitted on. No local data adjust it.

**Details the plan left open.**

- The location and scale have log links, so a site effect is a percentage change. The skewness and tail weight stay constant.
- All sites in the other nine studies are used to fit the chart, including those too small to be targets.
- A chart that fails or stops at gamlss2's iteration limit is refitted once with more iterations. If it still fails, that transfer is left out and listed.

In R, with the *gamlss2* package:

```r
gamlss2(y ~ s(age) + sex + s(site, bs = "re") | s(age) + sex + s(site, bs = "re"), family = BCTo)
```

## Why

**The plan described its source wrongly.** Section 5.2 of the plan calls a chart with no site term "the model of Chen et al. (2026)". That is a mistake, made by the AI that drafted the plan. The paper's charts had a random effect of site, set to zero at new sites, and one of its experiments used a single training site. The amended chart therefore matches the paper's approach, and the registered one did not.

**A chart with no site term gives the wrong width.** Testing the code on made-up data showed what happens when sites differ. The chart counts differences between sites as spread between people, so its interval is too wide for any one site.

In made-up data where two sites had shifted by 8% and 10%, the other sites had about 2.4% of people outside, against 5.9% when the two shifted sites were left out of the data. In OpenBHB this could make transfers look safer than they are. It would also blur the question, because the interval would partly allow for the site differences that the check is meant to find.

Random site effects are also the approach of Bethlehem et al. (2022), and of this account's plan on calibrating brain charts.

## What this does to H3

The hypothesis, its cut-off of 40 people, the unit of the bootstrap (sites) and the rule for when it can't be tested all stay as registered.

The result may well change. Without the extra width, more transfers will probably be classified as doubled, so H3 is more likely to be testable. It doesn't follow that H3 is more likely to be supported: the sites that become doubled may be only just past 10%, which takes many people to detect, or far past it, which takes few.

H3 was not blind when it was registered, for the reasons in section 9 of the plan, and it still isn't.

## Checks on made-up data

- **Site effects enter once.** At a site the chart was fitted on, the full prediction equals the fixed part plus that site's effect, to within rounding error. The interval for a new site is the same whichever site label is given, so no site's effect gets into it.
- **No offsets.** The code uses no regression offsets and doesn't use the *gamlss2charts* package. With versions of *gamlss2* from October 2026 on, that package's scoring step can count a site's adjustment twice. Nothing here goes through that step, and the version used here is an earlier one.
- **Rates at held-out sites.** In 16 made-up collections of 32 sites with their own location and scale, the BCT chart put an average of 6.7% of people at held-out sites outside the interval. The true average for an interval at the average site was 6.5%. It is above 5% because each site sits some way from the average.
- **Against the registered chart.** In one larger made-up example, the same held-out sites averaged 8.4%, 19.6% and 7.7% outside for the three measures with site effects, and 6.0%, 6.8% and 5.9% without them (BCT). The true values were 7.1%, 16.7% and 6.6%.

Software: R 4.3.3; *gamlss2* at commit f34c742, the same as in the plan on calibrating brain charts; *gamlss.dist* 6.1-11; *gamlss* 5.5-5; *mgcv* 1.9-1.

## What had been seen when this was written

- **OpenBHB:** nothing beyond the pages listed in section 9 of the plan. No file had been downloaded or opened.
- **NHANES:** the registered analysis had been run after the plan was locked, and its results had not been published. They played no part in this change, which came from the made-up data tests above.
