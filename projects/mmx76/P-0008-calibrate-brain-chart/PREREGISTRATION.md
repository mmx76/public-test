# Pre-registration: How many samples does it take to calibrate a brain chart?

Question: [P-0008](../../../priorities/P-0008.md), "How many samples does it take to calibrate a brain chart?"

Written by: AI (drafted by Claude for the account that opens the pull request). No person has run any part of this plan yet.

Status of the data: no OpenBHB file has been downloaded, and no false positive rate has been computed from it. The predictions in section 6 come from probability theory and simulated data. Section 10 lists everything looked at before registration.

## 1. What the question means here

A brain chart gives the range of a brain measure expected in healthy people of a given age and sex. A 95% reference interval should flag 5% of healthy people. At a new site, a different scanner or sample can push that false positive rate (FPR) well above 5%.
The remedy is to calibrate the chart with some of the site's own healthy controls. This study asks two things, with equal weight:

1. **How bad is it?** What share of healthy people does an uncalibrated chart flag, site by site, across the major cortical measures from FreeSurfer's recon-all?
2. **How many local controls fix it?** For each calibration method, what is the smallest number that keeps the rate from doubling?

The target is 5% in total, counting both tails. **The limit is double the target:** an average total FPR above 10% counts as a problem. The answer for a method is therefore:

> the smallest number of local controls at which the average total FPR is at most 10%, there and at every larger number tested.

This is the primary outcome. Only the high side is capped. A rate below 5% flags too few people, not too many, and its cost shows up as a wider interval.

**The secondary target is exactly 5%.** We report how far each method lands from it, in either direction, at each number of controls. There is no pass or fail. A method that is often far too low or far too high does badly here even if its average looks right.

Doubling is a judgment, not a standard. It has a precedent in laboratory medicine: the usual check of a borrowed reference interval accepts it when at most 2 of 20 healthy people, 10%, fall outside, though the article that describes it gives no reason for that cutoff (Ozarda et al. 2019). It is also the main case in the companion plan, [P-0007](../../../priorities/P-0007.md). Limits on a laboratory's bias are stricter. The usual one, a quarter of the spread between people (Koerbin et al. 2014), would put only about 5.7% outside if values are normal. This is one reason for the secondary outcome.

An average hides luck: each site gets only one calibration sample. So the main figure shows the average at each sample size with a band that holds 90% of single calibration samples.

## 2. What is already known

- Bethlehem RAI et al. (2022). Brain charts for the human lifespan. *Nature* 604:525-533. Fits generalized gamma (GG) charts and scores new studies by estimating study offsets by maximum likelihood (out-of-sample, OOS, centile scoring). Recommends more than 100 scans for stable scores.
- Chen AA et al. (2026). Calibration of MRI-based reference intervals to new samples. *Imaging Neuroscience* (preprint doi 10.1101/2025.11.25.690453). Introduces ReForm, which recalibrates an interval by conformal prediction, with Box-Cox t (BCT) charts of one measure. Recommends 80 samples for a 95% interval.
- Sharma N et al. (2026). Transferable conditional brain charts link cortico-subcortical structure to Alzheimer's disease progression. arXiv 2610.21660. Re-estimates one, two or four parameters of a chart from 5 to 100 local people. Location alone gave the best overall fit at 20, and all four matched or beat it from about 50. It does not report FPR.
- Adamson C et al. (2026). *Human Brain Mapping* 47(3):e70476. Stabilizes OOS offsets in small samples with repeat scans, and notes unstable estimates at 100 or fewer.
- Ozarda Y, Higgins V, Adeli K (2019). Verification of reference intervals in routine clinical laboratories: practical challenges and recommendations. *Clin Chem Lab Med* 57(1):30-37, doi 10.1515/cclm-2018-0059. Describes the 20-person check in section 1.
- Koerbin G et al. (2014). Bias assessment of general chemistry analytes using commutable samples. *Clin Biochem Rev* 35(4):203-211. States the usual limits on laboratory bias.
- Crawford JR, Howell DC (1998). Comparing an individual's test score against norms derived from small samples. *The Clinical Neuropsychologist* 12(4):482-486. Compares one person with a small control group using a t distribution and a factor for the group's size. The prediction adjustment below is the same idea.
- Holmes AJ et al. (2015). Brain Genomics Superstruct Project initial data release with structural, functional, and behavioral measures. *Scientific Data* 2:150031, doi 10.1038/sdata.2015.31. Describes how the GSP data were collected.
- Kia SM et al. (2020). Hierarchical Bayesian regression for multi-site normative modeling of neuroimaging data. arXiv 2005.12055. Uses what a chart learned about its sites as the prior for a new site, the idea behind the empirical Bayes refit below. It doesn't report FPR or vary the size of the local sample.
- Kia SM et al. (2022). Closing the life-cycle of normative modeling using federated hierarchical Bayesian regression. *PLOS ONE*. Bayesian charts that adapt to new sites, another route to carrying uncertainty about a site.

In the GAMLSS-based papers above, and in the *gamlss2charts* package, we found no OOS centile scoring that widens the interval for having few local controls, or that uses the chart's own spread between sites to steady the offsets. That is a search of a few sources, not a systematic review.

## 3. Data

| Source | In `datasets/`? | Access and terms | Use |
|---|---|---|---|
| OpenBHB, the public training and validation parts: FreeSurfer measures by Desikan region, participant table, quality-control table, site labels | Not on the restricted list or the no-AI list | CC BY-NC-SA 3.0. Its Hugging Face page says that downloading means agreeing to the strictest data use agreement among its ten source studies. No page read mentions AI tools. The account owner accepts those terms before any download | All real-data analyses |

Before any file is opened, the source studies' own terms are checked, including what they say about AI tools. A study whose terms forbid them is left out, and the change is recorded in an amendment. No data are committed, only code and summary tables by site or group, which carry OpenBHB's CC BY-NC-SA terms.

**Brain Genomics Superstruct Project (GSP).** Its Open Access Data Use Terms (version of 22 April 2014) have been read. They don't mention AI tools. This study follows them in three ways:

- **No linking.** No one tries to identify a GSP participant, and GSP records are not matched to any other data, including the other source studies and any earlier dataset, even to look for duplicates.
- **Same terms for anything derived.** Any shared table with GSP results in it states the GSP terms beside OpenBHB's license.
- **Credit.** The manuscript and any other presentation of results carry the acknowledgment sentence the terms require and cite the project's methods paper (Holmes et al. 2015).

OpenBHB holds healthy controls only, one scan each: 5,330 people from 71 sites in 10 studies, with a mean age of 25. The public parts hold 3,984 of them.

### Sample

- Age, sex and site recorded, and every measure below present and positive.
- OpenBHB's own quality rule (Euler number above -217). No further rule is added.
- A **site** is OpenBHB's official label, a pair of acquisition site and scanner setting.
- At a target site, people outside the 1st to 99th percentile of the chart's training ages are left out.
- OpenBHB lists one scan per person. If its own participant table marks two records as the same person or as relatives, one is kept, because both break the assumption that people are exchangeable. Nobody is matched across source studies or to outside data to look for more, so any that remain are a limitation.

### Measures

- **Main set (204):** cortical thickness, surface area and gray matter volume in each of the 68 Desikan regions.
- **Global (3), reported separately:** mean cortical thickness (average over regions, weighted by area), total surface area and total cortical gray matter volume (sums over regions).

OpenBHB's FreeSurfer tables cover the cortex only. They have no subcortical, ventricular, white matter or intracranial volumes, so this study can't speak to those. OpenBHB's subcortical volumes come from other software (CAT12) and are not used. The curvature measures and the standard deviation of thickness are available but left out, because few brain charts use them.

### Which sites

| Use | Controls a site needs | Sites expected |
|---|---|---|
| Part 1, uncalibrated FPR | 20 | about 40 to 50 |
| Part 2, main analysis (5 to 50 local controls, at least 20 left to test) | 70 | about 12 to 17 |
| 80 local controls | 100 | about 10 to 12 |
| 120 local controls | 140 | about 5 to 7 |
| 199 local controls, ReForm's minimum for a 99% interval | 219 | about 3 to 6 |

OpenBHB's pages give no count per site, so these are estimates. For ABIDE I and II and CoRR they come from the studies' own participant tables, scaled by the public share of OpenBHB (75%). For the rest they come from published totals, with assumed splits between scanners where the split is unknown, so the last rows are the least certain.
The actual counts are posted in an amendment after the download and before any rate is computed. If fewer than 5 sites qualify for the main analysis of part 2, it is reported as a description without H2 to H4.

## 4. Charts

- **Families:** GG, as in Bethlehem et al. (2022), and BCT, as in Chen et al. (2026). Both are fitted to every measure, and neither is chosen over the other after seeing results.
- **Location and scale:** a smooth term for age, a fixed effect of sex and a random effect of site, each with a log link. A log link makes a site offset a percentage change.
- **Skewness (both families) and tail weight (BCT):** constant.
- **Software:** the R package *gamlss2*, with its default smooths, at commit `f34c742`, the one *gamlss2charts* pins.

Every chart in this study has the site random effect in both location and scale, secondary analyses included. This follows Bethlehem et al. (2022) and Chen et al. (2026), whose charts also had a random effect of site, set to zero at new sites. One experiment in Chen et al. used a single training site. Here every chart is fitted to many sites. Without the random effect, differences between sites would count as spread between people and widen every interval.

**Every site is new to its chart.** Sites are grouped so that no one's own institution helps build their chart: by institution for ABIDE I, ABIDE II and CoRR, which share several, and by study for the rest. The groups are split at random into five folds of similar size (seed 20261222). Each chart is fitted on four folds and used on the fifth with site effects set to zero.

A chart that doesn't converge is refitted once with more iterations. If it still fails, that measure is dropped for that family and listed.

## 5. Methods compared

Let F be the chart's distribution for a person's age and sex, and let n be the number of local controls used for calibration. The interval has a target rate of alpha = 5%.

**Unadjusted.** The interval runs from the chart's 2.5th to 97.5th percentile.

**OOS refit.** The chart is held fixed. The site's offsets in log location and log scale are estimated from the n controls by maximum likelihood. A person's centile under the refitted chart is turned into a z-score:

$$
r = \Phi^{-1}\left(\hat F_{\mathrm{site}}(y)\right)
$$

The plain version flags a person when |r| > 1.96. It treats the estimated offsets as if they were known.

**OOS refit with prediction adjustment.** The same offsets, with a cutoff that allows for estimating two of them from n people:

$$
|r| > t_{n-1,0.975} \sqrt{\frac{n+1}{n-1}}
$$

Here t is the 97.5th percentile of a t distribution with n - 1 degrees of freedom. The usual textbook factor is the square root of 1 + 1/n, for a standard deviation that divides by n - 1. Maximum likelihood divides by n, which gives the factor above. The cutoff is 3.40 at n = 5, 2.50 at n = 10, 2.20 at n = 20 and 2.07 at n = 40.
This is exact when the z-scores are normal with a shifted mean and spread. For GG and BCT it is an approximation, applied on the z-score scale and checked in section 6.

**Empirical Bayes refit.** The two refits above treat each new site as if nothing were known about how sites differ. The chart does know: its random effects give the spread of site offsets among the sites it was fitted on. With a and b the site's offsets in log location and log scale, that spread is the prior:

$$
a \sim N(0, \tau_a^2)
\qquad
b \sim N(0, \tau_b^2)
$$

The two variances are the ones *gamlss2* estimates for the chart in use. The new site and its whole group are in the held-out fold, so they never contribute to their own prior.
The offsets are set to their posterior mode, which pulls a small sample toward the chart and leaves a large one almost alone. The interval then allows for what is still unknown about them. A person is flagged when |r| > c, where r is the z-score at the posterior mode and c solves

$$
E \left[ P\left( |r_{\mathrm{new}}| > c \mid a, b \right) \right] = \alpha
$$

The average is over the posterior of a and b given the n controls, computed by numerical integration for a person of median age at the site. In simulation c is about 2.1 at n = 10, against 2.50 for the adjusted refit.
If a variance is estimated at zero, its offset stays at zero and the method runs as it stands. No floor is added, and the number of such charts is reported.

**ReForm.** Each bound of the unadjusted interval is moved by a conformal correction. With L and U the unadjusted bounds, the n controls give the residuals

$$
e_i^{L} = L(x_i) - y_i
\qquad
e_i^{U} = y_i - U(x_i)
$$

and each bound moves outward by the k-th smallest of its own residuals (inward if that is negative), where

$$
k = \min\left(\left\lceil (1-\alpha/2)(n+1) \right\rceil, n\right)
$$

A 2.5% tail needs at least 39 controls. Below that the largest residual is used, as in version 0.1.0 of the *ReForm* package, and the guarantee no longer holds.

## 6. What theory and simulation predict

If the local z-scores are normal apart from a shift and a change of spread, the average rate and its band can be computed. Each cell gives the average total FPR, with the range that holds 90% of single calibration samples in brackets:

| Local controls | Plain refit | Adjusted refit | ReForm |
|---|---|---|---|
| 5 | 18.5% (1.0 to 51.4) | 5.0% (0.0 to 24.9) | 33.3% (7.6 to 65.7) |
| 10 | 11.0% (1.4 to 28.7) | 5.0% (0.2 to 17.3) | 18.2% (3.7 to 39.4) |
| 20 | 7.8% (1.8 to 17.6) | 5.0% (0.8 to 12.8) | 9.5% (1.8 to 21.6) |
| 30 | 6.8% (2.1 to 13.9) | 5.0% (1.3 to 11.0) | 6.5% (1.2 to 14.9) |
| 40 | 6.3% (2.3 to 12.1) | 5.0% (1.6 to 10.1) | 4.9% (0.9 to 11.3) |
| 50 | 6.1% (2.5 to 11.1) | 5.0% (1.9 to 9.5) | 3.9% (0.7 to 9.1) |
| 80 | 5.6% (2.9 to 9.3) | 5.0% (2.4 to 8.4) | 4.9% (1.7 to 9.4) |
| **At most 10% from** | **12** | **any number** | **19** |

ReForm's average dips and recovers (2.5% at 78 controls, 5.0% at 79) because its correction moves in whole ranks.

**The adjustment under GG and BCT.** In simulated sites, with the same spread as the chart or 15% more, the adjusted refit averaged 4.8% to 5.2% with GG and 2.9% to 4.8% with BCT, for 5 to 35 controls. It is cautious with BCT in the smallest samples. The plain refit fell to 10% or less at 12 controls with both.

**The empirical Bayes refit.** Its average is also 5% when the prior is right. What it should change is luck. These are simulated averages at 10 and 30 controls, with the range that holds 90% of single calibration samples in brackets. Site offsets have a standard deviation of 0.6 of the spread between people in location, and 11% in spread:

| Simulated sites | Controls | Adjusted, GG | Empirical Bayes, GG | Adjusted, BCT | Empirical Bayes, BCT |
|---|---|---|---|---|---|
| Like the chart's own sites | 10 | 4.9% (0.2 to 16.8) | 5.0% (1.7 to 9.8) | 4.0% (0.2 to 13.5) | 5.0% (2.1 to 9.1) |
| Like the chart's own sites | 30 | 5.0% (1.4 to 10.9) | 5.1% (2.3 to 8.7) | 4.7% (1.4 to 10.1) | 5.1% (2.6 to 8.3) |
| Prior half as wide as it should be | 10 | 5.1% (0.2 to 18.2) | 5.9% (2.0 to 11.7) | 4.1% (0.2 to 14.8) | 5.8% (2.3 to 10.8) |
| Prior twice as wide as it should be | 10 | 5.0% (0.2 to 18.1) | 4.8% (1.2 to 10.8) | 4.1% (0.2 to 14.5) | 4.7% (1.5 to 10.0) |
| Location 3 SD from the average site | 10 | 4.9% (0.1 to 17.2) | 6.2% (3.2 to 11.6) | 4.0% (0.2 to 14.0) | 6.3% (3.6 to 11.0) |
| Spread 3 SD above the average site | 10 | 5.1% (0.1 to 18.2) | 12.6% (8.2 to 17.3) | 4.1% (0.2 to 14.4) | 11.8% (8.4 to 15.5) |
| Spread 3 SD above the average site | 30 | 4.9% (1.3 to 10.8) | 10.0% (6.5 to 14.1) | 4.7% (1.4 to 10.0) | 9.8% (6.8 to 13.2) |

So it is a trade. A typical site gets a much steadier result from few controls. A site whose spread is far above the others' is pulled toward them and keeps too many false positives, which no average over sites will show.

**ReForm's rate is fixed by arithmetic here.** When calibration and test people are a random split of the same site, the distribution of ReForm's rate depends only on n and the number tested, whatever the site or measure, unless values are tied. So its FPR results in part 2 check the code and are not evidence about brains. What the data can show for ReForm is how wide its intervals are and what happens when the calibration controls differ from the people tested (section 8).
The refits have no such guarantee. Their results depend on whether the chart's shape fits the site, which is the empirical question.

**Distance from 5%.** An average of 5% can hide rates that are far off on both sides. The secondary target is exactly 5%, so this table gives the average distance of a single calibration sample's rate from it, in percentage points. For the same simulated sites, "like the chart's own":

| Controls | Location only | Plain refit | Adjusted refit | Empirical Bayes | ReForm |
|---|---|---|---|---|---|
| 5 | 3.7, 3.2 | 15.0, 13.4 | 6.1, 5.1 | 2.2, 1.9 | 28.4 |
| 10 | 2.7, 2.3 | 7.5, 6.7 | 4.3, 3.8 | 2.0, 1.7 | 13.5 |
| 20 | 2.3, 1.9 | 3.9, 3.6 | 2.9, 2.7 | 1.7, 1.5 | 5.6 |
| 30 | 2.3, 1.9 | 2.9, 2.7 | 2.4, 2.2 | 1.6, 1.4 | 3.3 |
| 50 | 2.1, 1.8 | 2.1, 2.0 | 1.9, 1.8 | 1.4, 1.2 | 2.4 |

The first number in each cell is for GG and the second for BCT. ReForm's is from theory and is the same for both. With no calibration the distance is 5.0 to 5.4 points for GG and 3.8 to 4.1 for BCT.
So with few controls the adjusted refit is right on average but not reliably close, and changing location alone gets closer. That order depends on how much spread really differs between sites, which these simulations assume.

## 7. Outcomes and analysis

### Part 1: the uncalibrated chart

For each site with at least 20 controls, the total FPR is the share of its people outside the unadjusted interval, averaged over the 204 measures. Reported:

- the mean, median, interquartile range, 90th percentile and worst site;
- the number of sites above 10%;
- the same for each type of measure, for the global measures and for each region.

### Part 2: how many local controls

For each site with at least 70 controls, and for n = 5, 8, 10, 12, 15, 20, 25, 30, 40 and 50:

1. Draw n calibration controls at random 1,000 times. The rest of the site is the test set, of size m. All methods share the same draws.
2. For each draw, compute the share of the test set outside the interval. The site's total FPR at n is the mean over the draws.

This is averaged over the 204 measures within each site, and then over sites with equal weight. The same sites are used at every n, so the curve doesn't move because sites drop out. **The answer for a method is the smallest n at which this average is at most 10%, there and at every larger n tested.** If it isn't reached by 50, the answer is "more than 50". Sizes of 60, 80, 100 and 120 are reported for the sites that allow them.

**The band.** The rate for one draw is measured on few people, so its spread mixes real differences between calibration samples with luck in who is tested. The counts X over the 1,000 draws are fitted with a beta-binomial model, which separates the two:

$$
X \mid p \sim \mathrm{Binomial}(m, p)
\qquad
p \sim \mathrm{Beta}(a, b)
$$

The fitted distributions of p are pooled over measures and sites, with equal weight per site, and the band runs from the 5th to the 95th percentile of the pool. It therefore covers both kinds of luck: which controls a site draws, and which site it is. It uses only sites with at least 60 people left to test, because it came out too narrow with fewer in simulation (section 10). The average rate needs no such correction.

**Distance from exactly 5% (secondary outcome).** With the same fitted distributions, the distance for one site and measure at n controls is

$$
D = E\left| p - 0.05 \right|
$$

It is averaged over measures and then over sites, like the rate, and drawn as a curve over n with its confidence interval for every method. It has no cutoff and no pass or fail. It uses the same sites as the band, with at least 60 people left to test, so fewer sites count at larger n and the number is reported. Methods are compared at the same n, where they share the same sites. A change along one curve can come from sites dropping out.
In simulation it was right to within 0.1 points for the adjusted refit. It came out 0.1 to 0.6 points too high for location only and up to 0.5 too high for empirical Bayes, because a site's own small sample adds error that these two don't absorb. Comparisons that hang on a gap that small are not interpreted.

Confidence intervals for both parts are 95% percentile intervals from 10,000 bootstrap samples of the groups in section 4. Regions and sites within a group are kept together.

### Hypotheses and decision rules

- **H1 (uncalibrated charts are a problem).** The mean total FPR across sites is above 10%, double the target. Supported if the lower confidence limit is above 10%.
- **H2 (the adjusted refit works with very few controls).** With 5 local controls, the average rate of the adjusted refit is at most 10%. Supported if the upper confidence limit is at most 10%.
- **H3 (the plain refit does not).** With 5 local controls, the average rate of the plain refit is above 10%. Supported if the lower confidence limit is above 10%.
- **H4 (empirical Bayes lands closer).** With 10 local controls, the empirical Bayes refit is closer to 5% than the adjusted refit, and its average rate is at most 10%. Supported if the upper confidence limit of the difference in distance (empirical Bayes minus adjusted) is below zero and the upper limit of its average rate is at most 10%.

A hypothesis is supported only if its rule holds for both GG and BCT. If the opposite limit crosses the threshold in both, it is contradicted. Anything else is inconclusive. No correction is made across the four, and all are reported.

**What each one can tell us.** H1 is open: in simulated sites like those in section 6, uncalibrated charts averaged 8% to 10%. H2 and H3 use 5 controls because the two refits differ most there: theory gives 5% and 18.5%. At 10 controls the plain refit averages about 11%, too near the limit to test.
H4 uses distance because it needs no cutoff and counts misses on both sides. In simulation the gap is about 2 points, and the known error works against the hypothesis, not for it.

## 8. Secondary analyses

1. **One to four parameters.** Refits of location only; location and scale; plus skewness; plus tail weight (BCT only). These use the plain cutoff, since the adjustment is derived for two parameters. Location alone can't correct a wrong spread, so more controls bring it only to a rate set by the sites. In simulated sites like the chart's own that was 5.5% to 5.7%. No hypothesis is attached to it.
2. **Empirical Bayes in more detail.** The same refit with the plain cutoff of 1.96; and its rate at each site against how far that site's offsets, estimated from all its controls, lie from the average site. This is where it should do worse than the adjusted refit.
3. **Per tail.** Each tail against its own 2.5% target, with 5% as the limit.
4. **Width.** The mean width of each calibrated interval divided by the width of the unadjusted one, and how far each bound moves. Among methods within the limit at the same n, the narrower is preferred. With normal data and 50 controls, ReForm's interval should be about 12% wider than the adjusted refit's.
5. **Site by site.** The number of sites at or below 10% at each n, for each method.
6. **90% and 99% intervals,** with the limit again at double the target, as in the table below, and the distance from the target (10% or 1%) as the secondary outcome. Few sites can support the 99% interval, so it will rest partly on data simulated from the fitted charts.
7. **Controls who differ from the people tested.** At sites with at least 80 people, 30 controls are drawn from the younger half and tested on the older half, and the reverse. Random halves of the same size are the comparison. This is where ReForm's guarantee can fail.
8. **Agreement with theory.** The observed average and band at each n against section 6, by family.

The number of local controls predicted by theory for each interval, by the main rule:

| Interval | Target | Limit | ReForm's minimum | Plain refit | Adjusted or empirical Bayes refit | ReForm |
|---|---|---|---|---|---|---|
| 90% | 10% | 20% | 19 | 8 | any number | 9 |
| 99% | 1% | 2% | 199 | 27 | any number | 99 |

ReForm can stay within the limit below its minimum, where the guarantee no longer holds.

Anything else is exploratory and labelled so.

## 9. Code, checks and deviations

The analysis code is written and tested on simulated data before any OpenBHB rate is computed. It can be read on the public branch `code-P-0008` of the account's fork before this file is merged. The refits are repeated millions of times, so they use a fast version written for this study. It must match *gamlss2charts* to within 0.01 in z-score on 200 calibration samples, and the ReForm step must match the *ReForm* package. No package offers the empirical Bayes refit, so it is checked in two ways: with a very wide prior it must give the maximum likelihood offsets, and on simulated sites drawn from its prior it must average 5%.

**The offset bug.** *gamlss2* started adding offsets inside its `predict()` function in commit `b1fa169` (7 October 2026). With that version or a later one, *gamlss2charts* 0.1.1 counts them twice. Agreement with the package is therefore not enough, so three things guard against it:

- *gamlss2* is fixed at `f34c742`, and the scripts test how it treats offsets and stop if it adds them in `predict()`.
- A made-up site with a known shift is scored by *gamlss2charts* and by this study's own refits. Each must recover the shift once and flag about 5% of new people.
- The study's own refits take the chart's fitted values directly and never use `predict()` on a model with offsets.

On made-up data with the pinned version, both recovered the shift and flagged 4.8%, against 23% to 25% with no calibration. With a later version (`14b102a`), *gamlss2charts* flagged everyone, and the scripts stopped as intended.

Any change to this plan goes in a dated `AMENDMENT-YYYY-MM-DD.md` beside this file before the affected analysis is run. If *gamlss2* can't be installed, the replacement is named in an amendment before any chart is fitted.

**What will be shared.** In this folder, after this file is merged and locked: the code, the tests on simulated data, a README with the data source, download date and terms, and summary tables by site and method, with the OpenBHB and GSP terms stated beside them. No participant-level table is committed.

## 10. Work done before registration

- **An earlier version of this study exists and its results were seen.** The account owner ran a similar comparison of these methods with data from a restricted collection, not named here, whose terms don't allow its results to be shared. The prediction adjustment and an empirical Bayes refit were exploratory there and are planned here. The hypotheses were written knowing those results and are not blind predictions. No number, table or figure from it is used here.
- **Some people may be in both.** The restricted collection includes at least ABIDE, IXI, Narratives and the Brain Genomics Superstruct Project, all of them sources of OpenBHB. This study is not independent of the earlier one.
- **ABIDE has been used by this account.** The analysis for [P-0001](../../../priorities/P-0001.md) read FreeSurfer measures of ABIDE I and II. It computed no share outside a reference interval.
- **A companion plan uses the same data.** [P-0007](../../../priorities/P-0007.md), "How many samples does it take to verify a reference interval?", by the same account, uses OpenBHB to ask how many people it takes to notice that an interval doesn't transfer. This plan asks how many it takes to fix it. Both estimate the uncalibrated rate at some of the same sites, with different charts, so their results overlap.
- **Read:** OpenBHB's project, IEEE DataPort and Hugging Face pages, a paper that lists its FreeSurfer measures, the works in section 2 (some as abstracts or summaries only), and the GSP data use terms.
- **Counted:** healthy controls per site in the participant tables of ABIDE I, ABIDE II (16 of its 19 collections) and CoRR (34 of its 35), to estimate the number of usable sites. No brain measure was read.
- **Computed from theory or simulated data:** the predictions in section 6 and two checks of section 7. The table for the empirical Bayes refit used 2,500 simulated sites per row. The band was checked in simulated sites of 70, 110 and 200 people, 30 of each, with 400 draws. With 60 or more people left to test, its limits were within 1.5 points of the truth on average. With 20 left, they were off by up to 3.1 points. The distance table used 3,000 simulated sites per row, and the distance estimate was checked in 80 simulated sites each of 70, 110 and 200 people. The rule was checked in 60 simulated studies of 10 sites: the plain refit's answer came out at 12 or 15 in at least 9 of 10 studies.
- **The empirical Bayes refit was added late.** The first version of this plan was put on a public branch without it. The account owner then suggested it, and it was added with its own hypothesis (now H4) before this file was merged and before any OpenBHB file was downloaded.
- **The limit changed before registration.** A first draft, not published, judged methods by the chance that one calibration sample leaves the rate above 10%. The account owner replaced that with the average rate and a limit of 7%, and that version was put on the public branch. On 22 December 2026 the account owner changed the limit to double the target, 10%, because a two-point margin was arbitrary. The same day the account owner set exactly 5% as the secondary target, with no cutoff. The hypotheses were rewritten to match. No OpenBHB file had been opened at any of these points.
- **A hypothesis was dropped before registration.** Earlier versions, public on the branch, predicted that re-estimating location alone would keep the average rate above the limit or the target at every n. The account owner judged location alone not worth a hypothesis and dropped it on 22 December 2026, after simulations suggested the test would be inconclusive and before any OpenBHB file was opened. Location alone is still reported (section 8).
