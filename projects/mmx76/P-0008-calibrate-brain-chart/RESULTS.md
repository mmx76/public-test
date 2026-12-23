# Results: How many samples does it take to calibrate a brain chart?

Question: [P-0008](../../../priorities/P-0008.md). Plan: [PREREGISTRATION.md](PREREGISTRATION.md), locked on 2026-12-22 before any OpenBHB file was opened. The [site counts](AMENDMENT-2026-12-22.md) were posted before any rate was computed.

Written by: AI (Claude). No person has checked these numbers yet.

## Correction, 23 December 2026

The plan says that we found no earlier scoring method for GAMLSS brain charts that uses the chart's own spread between sites to steady a new site's estimates. That was wrong, and the plan is locked, so the correction is here.

The code released with the first lifespan charts (Bethlehem et al. 2022) already does this. Their article and supplement describe a conditional maximum likelihood estimate. Their released code adds the chart's spread between sites to that likelihood ([301.functions.r, line 836](https://github.com/brainchart/Lifespan/blob/cdd869e84d06798669431e55b49c6ecf6d1461a4/301.functions.r#L836), in the version public when the article appeared).

- **What it changes:** our "empirical Bayes" refit isn't new to brain charts in that respect. Its version with the usual cutoff is what the released code computes, and it flagged 6.8% with 5 local people and 6.4% with 10. The part we found nowhere for these charts is the wider cutoff that allows for having few local people.
- **What it doesn't change:** no number, prediction or verdict on this page.

This page also called the plain refit the usual way to score people from a new site. That line is corrected below.

## Correction, 23 December 2026: chart fits that stopped early

This page said that all 2,070 chart fits converged. That was never really checked. Our test looked for fits that ran 100 steps, but the software stops at 20 by default, so the test could not fail.

We counted again. 103 of the 2,070 fits had stopped at 20 steps, 79 of them GG charts and 24 BCT. With a higher limit, all 103 finished, the slowest in 175 steps.

**It changes no verdict and no conclusion.** We ran the study again with the 103 refitted charts in place. No average moved by more than 0.006 percentage points, and the number of local people each method needs stayed the same. With 10 local people, no region's average moved by more than 0.12 points. Before adjusting, the largest move for one region was 0.5 points.

The tables here still come from the original fits. `code/check_limit.R` repeats the count and the refits, and `results/chart-step-limit.csv` lists the 103 charts. The adjustments to local people use different code, and giving them ten times as many steps changed none of the 308,000 we checked.

## The question

A brain chart says what range of a brain measure is normal for someone's age and sex. A 95% range should flag 5% of healthy people as unusual. At a hospital whose scanner wasn't used to build the chart, it can flag many more. The fix is to scan some healthy local people and adjust the chart to them. How many do you need?

## How we tested it

OpenBHB is a public collection of MRI scans of healthy people from many sites. We used 3,984 people at 64 sites and 204 measures: the thickness, area and gray matter volume of 68 regions of the cortex.

We built each chart without the site being tested, and without anyone from the same institution. Then we counted how many healthy people it flagged there. Next we picked a few of the site's own people at random, adjusted the chart to them, and counted again among the rest. We repeated that 1,000 times for each number of people, from 5 to 50.

We called a chart good enough if it flagged at most 10% on average, twice the 5% it should. We also measured how far each single attempt landed from exactly 5%, because a real site gets only one.

We compared five ways to adjust a chart:

- **Shift only:** move the chart up or down.
- **Plain refit:** move it, and make its range wider or narrower. This is what the *gamlss2charts* package does. (Corrected on 23 December 2026: this line first called it the usual way to score people from a new site.)
- **Adjusted refit:** the same, with a slightly wider cutoff that allows for having few local people.
- **Empirical Bayes refit:** the same, but starting from how much sites usually differ. A few local people then move the chart less.
- **ReForm:** move each end of the range by an amount read directly from the local people.

**An example.** At one site with 235 healthy people, the chart for the thickness of the left pericalcarine cortex flagged 60% of them, all as too thick. After adjusting it to 10 local people, the plain refit flagged 10% on average, the adjusted refit 5%, empirical Bayes 5% and ReForm 18%. We picked this example because it shows the problem clearly. Most regions and sites are far less extreme.

## What we found

- **Without local people, charts flag about twice as many as they should.** The average over 44 sites was 9.7%. Sites ranged from 4% to 20%, and 14 of the 44 were above 10%. Thickness was worst, at 13%, against 7% for area and 9% for volume.
- **The plain refit needs about 12 local people.** ReForm needs about 20.
- **With the adjusted cutoff, 5 people were enough on average.** The same was true of empirical Bayes, and of shifting alone.
- **An average hides luck.** With 10 people, the adjusted refit flagged 5% on average, but single attempts ran from 0% to 17%. Empirical Bayes ran from 2% to 9%, the steadiest of the five.
- **Empirical Bayes has a weak spot.** Where a site's spread was far larger than usual for that measure, it still flagged 8% to 9% with 10 people. The adjusted refit stayed at 5%.

## Added 23 December 2026: does the average hide regions where it fails?

A reviewer of the article asked this. It wasn't in the plan, and the averages were already known, so it is exploratory. The [amendment](AMENDMENT-2026-12-23.md) set the definitions before anyone compared adjusted regions, and is published together with these results.

**Before adjusting, yes.** At the 10 sites we could test, the chart should flag 5 of every 100 healthy people. In the worst of the 204 regions it flagged 27.

**After adjusting to 10 local people, no.** With empirical Bayes, the worst region flagged 7 of every 100. The highest of 204 numbers looks bad even when nothing is wrong, so the last column shows what luck alone would give. The worst region was a little above it.

| With 10 local people | Average region | Worst 5% of regions | Worst region | Worst region by luck alone |
|---|---|---|---|---|
| Not adjusted, same sites | 8.4% | 21.6% | 27.0% | |
| Plain refit | 11.1% | 11.7% | 12.2% | 11.6% |
| Adjusted refit | 5.2% | 6.0% | 6.8% | 5.8% |
| Empirical Bayes | 4.9% | 6.4% | 6.9% | 6.1% |

- **Does the advice of 5 to 10 people hold in every region?** Yes, for empirical Bayes and for the adjusted refit, with both kinds of chart. With 5 people and empirical Bayes the worst region flagged 7.0%.
- **The plain refit needs more people for its worst region:** 20 with GG charts and 15 with BCT, instead of 12.
- **The worst regions changed from site to site.** We picked the worst region at some sites and measured it at the others. There it flagged 5.9%, and the worst 10 flagged 4.9%, the same as the average.
- **Unusual sites are what's left.** With empirical Bayes and 10 people, 27 of the 2,040 region and site pairs were still above 10%, up to 14%. All 27 were where the site's people varied more than usual, and 18 were at one site.
- **The entorhinal cortex** flagged 4.3% to 5.2% with empirical Bayes and 10 people, for its thickness, area and volume on each side. **Hippocampal volume**, measured with other software, flagged 4.9% on the left and 4.7% on the right. Both were already between 5% and 7% at these sites before adjusting. The plain refit with 10 people made them worse, at about 11%.
- **What we couldn't test.** The site where the chart failed most for the entorhinal cortex flagged 85% of healthy people for its left volume. It had 27 people, too few to adjust the chart and test it on the rest.

Two things were decided after the numbers were seen. A site's spread is compared with how much the chart's own sites differ, and some charts put that difference near zero, so we held the comparison within 5 standard deviations before averaging it. We also added the unadjusted rates at the same 10 sites and the count of regions above 10% at each site.

The plan had promised quartiles, the 90th percentile and the number of sites above 10% for each region before adjusting. They were left out at first and are now in `results/uncalibrated-by-measure-full.csv`.

## Our predictions, one by one

The brackets are 95% intervals. We fitted two kinds of chart, GG and BCT, and a prediction counts only if both agree.

| | What we predicted | GG charts | BCT charts | The line | Verdict |
|---|---|---|---|---|---|
| **H1** | Uncalibrated charts flag more than 10% on average | 9.7% (8.4 to 11.1) | 9.5% (8.3 to 10.9) | 10% | Inconclusive |
| **H2** | With 5 local people, the adjusted refit flags at most 10% | 5.2% (5.2 to 5.3) | 4.0% (3.9 to 4.1) | 10% | **Supported** |
| **H3** | With 5 local people, the plain refit flags more than 10% | 18.6% (18.5 to 18.7) | 17.7% (17.6 to 17.8) | 10% | **Supported** |
| **H4** | With 10 local people, empirical Bayes lands closer to 5% than the adjusted refit, and flags at most 10% | 2.4 points closer (2.2 to 2.5), and 4.9% (4.5 to 5.4) | 2.2 points closer (2.1 to 2.3), and 4.8% (4.4 to 5.3) | 0 points, and 10% | **Supported** |

**Read H2 to H4 with care.** Only 10 sites had enough people, and they come from 7 independent groups, so these intervals may be too narrow. Leaving out any one group changed no average by more than 0.4 points, and none of these three verdicts.

H2 and H3 also had little room to fail. For a refit that moves the chart and changes its spread, theory already gives the average rate, whatever the site, as long as the chart's shape fits. Theory says 5.0% and 18.5% with 5 people. What the data add is that the shape does fit well enough, across 204 measures.

ReForm's average is fixed by arithmetic when local people are picked at random, so its 20 is a check of the code and not a finding about brains.

## How many local people each method needs

The average share of healthy people flagged, with GG charts. The range in brackets holds 90% of single attempts.

| Local people | Shift only | Plain refit | Adjusted refit | Empirical Bayes | ReForm |
|---|---|---|---|---|---|
| 5 | 7.5% (2 to 15) | 18.6% (1 to 51) | 5.2% (0 to 24) | 4.8% (1 to 9) | 33.3% (8 to 66) |
| 10 | 6.3% (2 to 11) | 11.1% (1 to 28) | 5.2% (0 to 17) | 4.9% (2 to 9) | 18.2% (4 to 39) |
| 12 | 6.1% (2 to 11) | 10.0% (1 to 24) | 5.2% (0 to 15) | 4.9% (2 to 9) | 15.4% (3 to 34) |
| 15 | 5.9% (2 to 11) | 8.9% (1 to 21) | 5.2% (0 to 14) | 5.0% (2 to 9) | 12.5% (2 to 28) |
| 20 | 5.8% (2 to 10) | 7.9% (2 to 17) | 5.2% (1 to 13) | 5.0% (2 to 9) | 9.5% (2 to 22) |
| 30 | 5.6% (2 to 10) | 6.9% (2 to 14) | 5.1% (1 to 11) | 5.0% (2 to 9) | 6.5% (1 to 15) |
| 50 | 5.4% (2 to 10) | 6.1% (2 to 11) | 5.1% (2 to 9) | 5.0% (3 to 8) | 3.9% (1 to 9) |
| **At most 10% from** | **5** | **12** | **5** | **5** | **20** |

Five was the smallest number we tried. BCT charts gave the same answers.

How far a single attempt lands from exactly 5%, on average, in percentage points:

| Local people | Shift only | Plain refit | Adjusted refit | Empirical Bayes | ReForm |
|---|---|---|---|---|---|
| 5 | 3.5 | 14.8 | 5.9 | 1.9 | 28.4 |
| 10 | 2.3 | 7.4 | 4.1 | 1.8 | 13.5 |
| 20 | 2.0 | 4.1 | 2.9 | 1.6 | 5.6 |
| 30 | 1.9 | 3.0 | 2.4 | 1.5 | 3.3 |
| 50 | 1.8 | 2.2 | 1.8 | 1.3 | 2.4 |

With few local people, shifting alone lands closer to 5% than the adjusted refit, even though its average is a little higher.

## Other questions the plan asked

None of these had a prediction attached. They were first computed once. A separate calculation was added on 23 December 2026 (see Checks). Where they overlap with the main run, they agree with it.

**Do 90% and 99% ranges need more people?** The 99% range does. The limit is again double the target: 20% for a 90% range, and 2% for a 99% range.

| Range | Shift only | Plain refit | Adjusted refit | Empirical Bayes | ReForm |
|---|---|---|---|---|---|
| 90% | 5 | 8 | 5 | 5 | 10 |
| 95%, the main result | 5 | 12 | 5 | 5 | 20 |
| 99% | 5 to 8 | 25 to 40 | 5 | 5 | about 100 |

Where two numbers are given, BCT charts gave the first and GG charts the second. Few sites can test a 99% range with many local people, so ReForm's 100 also rests on data simulated from the charts. With GG charts, the adjusted refit flagged about 1.2% instead of 1%, even with 120 local people. That suggests the real tails are a little heavier than the chart's.

**Does it help to refit the chart's shape too?** No. A refit that also changes skewness needed 15 people with BCT charts and 20 with GG. Changing tail weight as well (BCT only) needed 15. The plain refit needed 12. The simpler refit was also closer to 5% at every size up to 120.

**What if the local people are a different age?** It made little difference here. At 9 sites we adjusted the chart to 30 people from the younger half and tested it on the older half, then the reverse. Every method flagged 0.2 to 0.4 points more than when the halves were random. ReForm went from 6.5% to 6.9%. This is a mild test: at six of the nine sites, the two halves differed by less than 10 years on average.

**Is one end of the range worse than the other?** Hardly. The two ends differed by at most 0.4 points for every method except shifting alone, where the gap was 0.8 points with 5 people.

**How wide do the ranges get?** With 50 people, ReForm's range was 13% to 14% wider than the adjusted refit's. With 10 people, the adjusted refit's range was 18% to 23% wider than the original chart's, and empirical Bayes' was 5% wider.

**Did any single site stay above 10%?** All 10 sites were at or below 10% from 5 people for the adjusted refit and empirical Bayes, from 8 for shifting alone, from 15 for the plain refit and from 20 for ReForm.

**Does empirical Bayes need its wider cutoff?** It helps. With the usual cutoff it flagged 6.8% with 5 people and 5.6% with 50, against 4.8% and 5.0%.

**Does theory predict these averages?** Yes, closely. For the plain and adjusted refits with GG charts, and for ReForm, every average was within 0.3 points of the plan's prediction. With BCT charts the two refits flagged 0.8 to 1 point less than theory says with 5 people. The plan's simulations had suggested this for the adjusted refit.

## What differed from the plan

- **Fewer sites.** 10 sites were large enough for the main comparison, not the 12 to 17 expected.
- **A numerical limit.** In 79 of the 1,035 BCT charts, the estimated tail was as light as a normal curve's and its parameter was too large to compute with. It was capped at 100,000. On made-up data, a higher cap gave the same rates to within 0.02 points.
- **Faster code.** The calibration was rewritten to run faster before any rate was computed. On made-up sites it gave the same rates as the version tested before the plan was locked.

Nothing else changed. (Corrected on 23 December 2026: this line first said that all 2,070 chart fits converged.)

## What this can't tell you

- The local people were picked at random from the same site as the people tested. Real local controls may differ from patients in age or in other ways.
- OpenBHB's people are mostly young, with an average age of 25, and all scans went through one processing pipeline. Differences in software between hospitals could make uncalibrated charts worse than shown here.
- It covers the cortex only.
- The account behind this study had already seen results of an earlier version on restricted data, as the plan discloses.

## Checks

We computed the main numbers a second time in R, with separate code and separate random draws. The other questions got the same check on 23 December 2026.

- **Uncalibrated charts:** the two agreed exactly for every site and region.
- **Adjusted charts:** we repeated 24 of the 204 measures. From 10 local people up, the averages agreed to within 0.2 points for every method. With 5 people, the largest gap was 0.8 points. That looks like chance in the smaller second run: it was the same size for ReForm, whose right answer there is known (33.3%), and the main run gave it.
- **The other questions:** we repeated 16 measures ([table](results/third-calculation.csv)). The 90%, 95% and 99% ranges and the age test agreed to within 0.5 points for every method we repeated, which was all but shift only. Refits of the chart's shape agreed to within 0.5 points from 20 local people up. With 5 or 10 people and GG charts, they didn't: refitting skewness flagged 20.5% and 12.5% in the main run, against 29.2% and 14.9% in the check. Our code limits how far skewness can move, and small samples often hit that limit. Its answers above don't change, but its rates with 5 or 10 people would be higher without the limit.
- **The gamlss2 offset bug** named in the plan can't affect these numbers. The scripts stop if they find a version that has it.

## Data, code and tables

- [Tables](results/) and [code](code/README.md). `figures.py` draws the figures. The repository doesn't take pictures here.
- Data: OpenBHB, public training and validation parts, downloaded on 2026-12-22, CC BY-NC-SA 3.0. No one's individual data are in this folder. These results carry the same license. They include results from the Brain Genomics Superstruct Project (GSP), so its Open Access Data Use Terms (22 April 2014) apply to them too.
- Data were provided in part by the Brain Genomics Superstruct Project of Harvard University and the Massachusetts General Hospital, (Principal Investigators: Randy Buckner, Joshua Roffman, and Jordan Smoller), with support from the Center for Brain Science Neuroinformatics Research Group, the Athinoula A. Martinos Center for Biomedical Imaging, and the Center for Human Genetic Research. 20 individual investigators at Harvard and MGH generously contributed data to the overall project. The project's methods are described in Holmes et al. (2015), *Scientific Data* 2:150031.
