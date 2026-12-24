# P-0008 amendment, 23 December 2026: the worst region

Written by: AI (Claude, for the account that opens the pull request).

The registered plan judges each method by its false positive rate (FPR) averaged over 204 regional measures.
An average can hide a region where a method fails.
A reviewer of the manuscript raised this, with an Alzheimer's disease researcher who studies the entorhinal cortex or the hippocampus as the example.
This amendment adds two secondary targets, the FPR of the worst region and of the worst 5% of regions, and reports those two structures by name.

## What had been seen

**This amendment comes after the results.**
The averages over regions, by type of measure and by site, were known for every method and number of controls, and so was the finding that shrinkage does worse where a site's spread is unusually large.
The uncalibrated rate of every region was also known.
It runs from 5% to 21% with GG charts, and the highest is the thickness of the right pericalcarine cortex.
Calibrated rates had not been compared between regions, and no table of them was published.
One had been reported as an example: at one site, the chart for left pericalcarine thickness went from 60% to 5% with 10 local controls and either prediction cutoff.
Checks of the code also computed calibrated rates for 24 and 16 of the regions, and reported only their averages.
The targets below are therefore secondary and exploratory, and no registered hypothesis or verdict changes.

## Definitions

A **region** here is one of the 204 measures: the thickness, area or volume of one of 68 cortical regions.
For method $m$, $n$ local controls, region $j$ and site $s$, let $p_{js}$ be the FPR averaged over the 1,000 calibration samples, as in the plan.
Let $\bar p_j$ be its average over sites, with equal weight.

| Target | Definition |
|---|---|
| **Worst region** | The largest $\bar p_j$ of the 204 |
| **Worst 5% of regions** | The mean of the 10 largest $\bar p_j$ (5% of 204 is 10.2) |
| 95th percentile | The 95th percentile of $\bar p_j$, the rate that 1 region in 20 exceeds |

These average over sites first, as the paper does.
A real site has only itself, so two more numbers are reported: the worst region at each site, averaged over sites, and the single highest $p_{js}$.

All six methods of the main analysis, all ten sizes from 5 to 50, and both chart types are reported.
For each target, **the answer for a method is the smallest $n$ at which it is at most 10%, there and at every larger $n$ tested.**
This is the plan's rule and limit, applied to the worst regions instead of the average.

## The entorhinal cortex and the hippocampus

A researcher with one region in mind doesn't need the average or the worst of 204, but that region's own rate.

- **Entorhinal cortex.** Its thickness, area and volume, left and right, are six of the 204 measures. Each is reported by name before and after calibration, for every method at 5, 10, 20 and 50 controls: the average over sites with its confidence interval, the highest site, and the range that holds 90% of single calibration samples.
- **Hippocampus.** OpenBHB's FreeSurfer tables cover the cortex only, so it is not among the 204. OpenBHB does have left and right hippocampal gray matter volumes from other software (CAT12), which the plan set aside. They are now run through the same charts, sites and calibration samples, and reported separately. They never enter the averages, the worst region or the by-luck values. If they can't be read or fitted, that is reported and nothing replaces them.

The uncalibrated rates of the six entorhinal measures were already public. They average 8% to 11%, near the middle of the 204, but reached 85% for one of them at one site. No hippocampal rate had been computed.

## The worst of 204 looks bad by luck

If every region had the same true rate, the highest of 204 estimates would still sit above it, because each site has a limited number of people.
Each target is therefore shown beside the value that luck alone would give.

- **By luck.** Made-up people replace the real ones at each site, in the same numbers and with the same calibration samples. Their z-scores are normal, and the correlation between regions is the one observed within sites. The chart is right in every region. Each method is applied to them, and the gap between the target and the average region is recorded over 200 repeats. The by-luck value is the method's real average plus the mean gap, with the range that holds 90% of repeats.
- **In other sites.** The worst region is picked using all groups of sites but one and its rate is read in the group left out, for each group in turn. Picking and measuring on different people removes most of the upward bias. The same is done for the worst 10.

A target above the 90% range is evidence that some regions really do worse than others.

**What luck alone should give.**
This was simulated before calibrated rates were compared between regions, with GG charts and the real site sizes.
The correlation between regions came from 567 ABIDE I controls processed with another FreeSurfer version, and the spread between sites from section 6 of the plan.
Some of those people are also in OpenBHB, but only the correlation was used, and no rate was computed from them.

| Worst of 204 regions, by luck alone | 5 controls | 10 | 20 | 50 |
|---|---|---|---|---|
| MLE | 19.1% (average 18.6%) | 11.6% (average 11.1%) | 8.5% (average 7.9%) | 6.9% (average 6.1%) |
| MLE + prediction | 5.7% (average 5.2%) | 5.8% (average 5.2%) | 5.8% (average 5.2%) | 5.9% (average 5.1%) |
| Shrinkage | 8.2% (average 6.8%) | 7.7% (average 6.4%) | 7.2% (average 6.1%) | 6.7% (average 5.6%) |
| Shrinkage + prediction | 5.9% (average 4.8%) | 6.0% (average 4.9%) | 6.1% (average 5.0%) | 6.1% (average 5.0%) |
| ReForm | 33.8% (average 33.3%) | 18.5% (average 18.2%) | 9.7% (average 9.5%) | 4.0% (average 3.9%) |

So a method can't be asked for a worst region of exactly 5%.
For shrinkage with the prediction cutoff and 10 controls, about 6% is what perfect charts would show.
At a single site luck does more: the worst of the 204 regions would read 8.4% on average.
The final by-luck values will use OpenBHB's own correlation and each chart's own spread between sites.

Confidence intervals resample the 7 groups of sites, as in the plan, and pick the worst region again each time.
With 7 groups they may be too narrow, and for a maximum they also lean upward.
The range with each group left out is given beside them.

## What would count against the paper's advice

The paper suggests shrinkage with the prediction cutoff, with at least 10 controls, and says that 5 met its limit.
For each of $n=5$ and $n=10$, and for both chart types:

- **The advice holds in every region** if the worst region is at most 10%.
- **It holds in most regions** if the worst region is above 10% and the worst 5% are at most 10%.
- **It fails in some regions** if the worst 5% are above 10%.

If GG and BCT charts disagree, the worse verdict is the one reported.
The reviewer's standard is stricter: a worst case still far above 5% means that the methods aren't good enough.
It has no number, so the answer gives three: how far the worst region is above 5%, how much of that luck explains, and how many region and site pairs stay above 10%.
Whatever the verdict, the abstract and recommendations will give the worst region beside the average.

## Which regions, and why

For each region and site, two things are measured from all of the site's people:

- **How unusual the site is:** its offsets in location and scale, divided by the standard deviation of the chart's random effects, as in the plan's secondary analysis 2.
- **How badly the shape fits:** the share of people outside the interval once both offsets are estimated from all of them, minus 5%. If only location and scale differ, this is near zero.

Rank correlations across regions say which of the two goes with a high rate for each method.
The ten worst regions are named for each method at 10 controls.

## What the plan promised for regions

Part 1 promised the uncalibrated rate of each region, with the same summaries as for sites.
The published table gives the mean, median and highest site only.
The quartiles, the 90th percentile and the number of sites above 10% were left out, and will be added.
Part 2 promised no results by region.

## Who did what

- **People:** the point that an average can hide regional failures, the two targets (the worst region and the worst 5%), and the entorhinal cortex and hippocampus as the examples to report.
- **AI (Claude):** the exact definitions, the by-luck comparison, the verdict rule, the two explanations tested, the use of CAT12 for the hippocampus, the code and this text. No person has checked them yet.

## Code

`regions.py` reads the output that `run.py` already saves for each region and site, so none of the 204 regions is refitted or recalibrated.
It stops if the averages it gets are not the published ones to within 0.001 percentage points.
`regions_luck.py` and `regions_why.py` need the charts as well.
`regions_named.py` reports the named regions, and `hippocampus.py` prepares the CAT12 volumes for `fit_charts.R`, which refits nothing else.
`test_regions.py` runs all of them on made-up sites where two regions are built to fail.
No individual-level data are saved.
