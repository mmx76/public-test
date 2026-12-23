# Brain charts can be calibrated to a new site with few local controls

*Written by AI (Claude); see Use of AI.*
*Items in square brackets are left for the people who submit it.*

*Pre-registration: [P-0008](https://github.com/sci-commons/public-test/blob/main/projects/mmx76/P-0008-calibrate-brain-chart/PREREGISTRATION.md). Related: [P-0007](https://github.com/sci-commons/public-test/blob/main/projects/mmx76/P-0007-verify-reference-interval/PREREGISTRATION.md), [P-0016](https://github.com/sci-commons/public-test/blob/main/projects/mmx76/P-0016-update-lab-limits/PREREGISTRATION.md). (Temporary note, to move into its own section before submission.)*

## Abstract

Brain charts give the range of a brain measure expected for a person's age and sex, so that a new scan can be compared with a large reference.
However, differences between scanners and samples mean that a chart must first be calibrated to each new site with healthy local controls.
Current advice asks for 25 to 100 or more of them, which many sites do not have.
Here, we asked how many local controls keep the false positive rate (FPR) of a 95% interval from doubling its 5% target, and whether two established corrections for small samples lower that number.
We used charts of 204 regional cortical measures from 3,984 healthy people at 64 sites, and tested each chart at sites it had not seen.
Without calibration, the FPR averaged 9.7%, and 21.1% in the worst region.
Re-estimating a site's location and scale by maximum likelihood needed 12 local controls to bring the average FPR to 10% or less.
Widening the cutoff to allow for the small calibration sample brought it to 5.2% with only 5 controls.
Also shrinking the site's estimates toward the chart, using the spread between sites that the chart already contains, made single calibration samples far more consistent: with 10 controls, 90% of them gave an FPR between 1.7% and 9.1%, against 1.2% and 28.1% for maximum likelihood.
The average did not hide regions where this failed: with both corrections and 10 controls, the FPR was 6.9% in the worst of the 204 regions.
Neither correction needs extra data.
We recommend using both when a site has fewer than about 50 controls, and checking sites whose measures are unusually variable.

**Keywords:** brain charts; normative modeling; calibration; site effects; false positive rate; reference intervals

## 1 Introduction

Brain charts describe how a brain measure varies across people of a given age and sex, much as growth charts do for height [@bethlehem2022].
Scientists can use them to score a new scan against tens of thousands of others, which promises individual-level comparisons for studies and clinics that could never collect such a reference.

However, a chart rarely fits a new site as it stands.
Scanners, acquisition protocols and samples differ, and these site effects shift and stretch the distribution of most brain measures.
A 95% reference interval should flag 5% of healthy people, but at a new site it can flag many more [@chen2026].
The remedy is to scan healthy local controls and calibrate the chart to them.

How many controls are needed is a practical question, because many sites have few.
The authors of the first lifespan charts reported that more than 100 scans were "sufficient for stable and unbiased estimation of out-of-sample centile scores" [@bethlehem2022].
Later studies of other charts found that fit or log-score changed little beyond about 20 to 50 local controls [@gaiser2024; @elleaume2026; @sharma2026], and that offsets estimated from 100 or fewer can be unstable [@adamson2026].
ReForm, which calibrates an interval by conformal prediction, was recommended with 80 controls for a 95% interval [@chen2026].
These numbers answer different questions.
Apart from the last, none was chosen by how many healthy people would be wrongly flagged.

A small calibration sample causes false positives for a simple reason.
The site's shift and spread are estimated with error, and the usual cutoff treats them as known.
Statistics has two standard answers.
The first is to widen the cutoff, as a prediction interval does; neuropsychology has compared single patients with small control groups in this way for decades [@crawford1998].
The second is to borrow strength from other sites.
ComBat shrinks each site's estimates with empirical Bayes [@johnson2007], hierarchical Bayesian normative models use the sites they were trained on as a prior for a new one [@kia2020; @kia2022], and the public code of the lifespan charts adds the same kind of prior when it estimates a new study's offsets [@lifespancode].
PCNtoolkit's development version widens its intervals for part of this error (Appendix A).
To our knowledge, no published study has measured what either correction does to the FPR of a brain chart, or combined the two for charts built with generalized additive models for location, scale and shape (GAMLSS) [@rigby2005].

Here, we calibrated GAMLSS brain charts to unseen sites with 5 to 50 local controls and counted how many of the remaining healthy people were flagged.
We crossed two ways to estimate a site's offsets, maximum likelihood and shrinkage, with two cutoffs, the usual one and one that allows for a small sample, and compared all four with ReForm.
We found that the wider cutoff kept the average FPR near 5% with as few as 5 controls, and that adding shrinkage made the result of a single small sample much more dependable.
Shrinkage has a cost, which falls on sites whose measures are unusually variable.

## 2 Methods

### 2.1 Data and ethics

We used the public training and validation parts of OpenBHB, which combine T1-weighted scans of healthy people from ten studies, one scan per person, processed with one FreeSurfer pipeline [@dufumier2022].
This gave n=3,984 people at 64 sites (2,087 male, 1,897 female, aged 6-88, mean age 25), where a site is an acquisition site and scanner setting.
The measures were cortical thickness, surface area and gray matter volume in each of the 68 regions of the Desikan atlas [@desikan2006], 204 in all.
This study analyzed only de-identified data that are already public.
The source studies obtained consent and ethical approval, as described by OpenBHB and in their own publications.
[Ethics statement for the submitting institution.]

### 2.2 Brain charts

For each measure we fitted GAMLSS charts with two distributions used in earlier brain charts: the generalized gamma (GG) [@bethlehem2022] and the Box-Cox t (BCT) [@chen2026].
Location and scale each had a smooth effect of age, a fixed effect of sex and a random effect of site, on a log scale.
Models were fitted with the R package *gamlss2* [@gamlss2].

Every site was new to its chart.
We grouped sites by institution, or by study where a study's sites are not shared, divided the 37 groups into five folds, fitted each chart on four folds and tested it on the fifth.
People outside the 1st to 99th percentile of the chart's training ages were not scored, which left n=3,882.
We report GG charts in the main text and BCT charts in the Supplementary Material, and give both wherever they differ.

### 2.3 Calibration methods

A site's offsets are a shift $a$ in log location and a shift $b$ in log scale.
Once they are estimated from $n$ local controls, a new person's centile under the shifted chart is turned into a z-score, $z$, and the person is flagged when $|z|$ exceeds a cutoff.

**Two ways to estimate the offsets.**
Maximum likelihood (MLE) uses only the $n$ controls, as in the R package *gamlss2charts* [@gamlss2charts].
Shrinkage also uses the chart's random effects, which say how much sites usually differ:

$$
(\hat a, \hat b) = \arg\max_{a,b} \; \sum_{i=1}^{n} \log f(y_i \mid x_i, a, b) + \log N(a; 0, \tau_a^2) + \log N(b; 0, \tau_b^2)
$$

Here $f$ is the chart's density for control $i$, with age and sex $x_i$, and $\tau_a$ and $\tau_b$ are the standard deviations of the chart's random effects of site.
The prior pulls a small sample toward the chart and leaves a large one almost unchanged.

The first lifespan charts are an example of how close the two are.
Their supplement describes a conditional maximum likelihood estimate of a new study's random effects, based on "the likelihood as defined by the main model fit" (Supplementary Information 1.8 of [@bethlehem2022]).
That wording leaves open whether the density of the random effects is included.
The code released with the article includes it, which gives the shrinkage estimate above (file 301.functions.r, line 836, in the version public when the article appeared) [@lifespancode].
We confirmed that our shrinkage estimates match that formula (Supplementary Section S1).
People who used the released code have therefore had the more dependable of the two estimates in small samples (Section 3.2).
The supplement assesses uncertainty in these estimates by refitting the chart to bootstrap samples, which reflects uncertainty in the chart and not in having few local controls.

**Two cutoffs.**
The usual cutoff for a 95% interval is 1.96.
It is right when the offsets are known, and too small when they are estimated from few people.
For MLE, the prediction cutoff is

$$
c_n = t_{n-1,\,0.975} \sqrt{\frac{n+1}{n-1}}
$$

which is exact if the z-scores are normal apart from their shift and spread.
This is the interval of Crawford and Howell [@crawford1998], written for a standard deviation that divides by $n$, as maximum likelihood does.
It equals 3.40 for 5 controls, 2.50 for 10 and 2.20 for 20, and depends on nothing but $n$.
For shrinkage, the prediction cutoff is the value $c$ at which a new healthy person is flagged with probability 5%, averaged over what the controls and the prior leave unknown about $a$ and $b$.
We computed it by numerical integration.

**ReForm** moves each end of the uncalibrated interval by a conformal correction, an order statistic of the controls' own residuals [@chen2026].
It assumes nothing about the chart's shape, but it is rank-based, so it is expected to break down in small samples.
Each end of the interval is set by the rank of a single control, and a new healthy person falls beyond the most extreme of $n$ controls with probability $1/(n+1)$.
With fewer than 39 controls this exceeds 2.5%, so no rank is extreme enough for a 95% interval.
The package then uses the most extreme residual, and the average FPR is $2/(n+1)$ for any continuous measure.
The authors of ReForm recommend 80 controls for a 95% interval, so our results with fewer describe its use outside the range it was meant for.

Appendix A compares how existing software calibrates a chart to a new site.

### 2.4 Evaluation

We first counted the share of healthy people outside the uncalibrated interval at the 44 sites with at least 20 people.
We then took the 10 sites with at least 70 people, drew $n$ controls at random 1,000 times for $n$ from 5 to 50, calibrated the chart, and computed the FPR among the site's other people.
Averages are over measures and then over sites with equal weight.
Confidence intervals (CI) are 95% percentile intervals from resampling the groups of sites.

The target FPR was 5%, counting both tails, and the limit was double the target, 10%.
Doubling is a judgment and not a standard, although laboratories use a similar limit when they check a borrowed reference interval [@ozarda2019].

An average can hide luck, because a real site draws only one calibration sample.
We therefore estimated the range that holds 90% of single calibration samples, pooled over measures and sites, after removing the noise from testing on a finite number of people with a beta-binomial model.
We also report the average distance of a single sample's FPR from 5%.

The plan was registered before any OpenBHB file was opened.
The person directing the study had already seen results of an earlier, unshared analysis on restricted data, which may include some of the same people, so the hypotheses were not blind predictions.
It had four hypotheses, one on uncalibrated charts and three on the calibration methods, each judged on both chart types.
Shrinkage with the usual cutoff was a planned secondary analysis.
The number of controls at which 95% of single samples stay at or below 10% was not planned and is exploratory.

A researcher who studies one region needs the chart to work in that region, and an average over 204 can hide one where it does not.
After seeing the averages, we therefore added two exploratory targets: the FPR of the worst of the 204 regions and the mean of the worst 10 (5%), each averaged over sites.
The highest of many estimates is biased upward, so we compared each target with its value by luck alone.
That value comes from 200 simulated datasets in which the chart was right in every region, with the real site sizes and the observed correlation between regions.
We also picked the worst regions in all groups of sites but one and measured them in the group left out.
Finally, we report two structures of interest in Alzheimer's disease by name: the entorhinal cortex, which is among the 204, and the hippocampus, which is not.
Its volumes in OpenBHB come from other software (CAT12) [@gaser2024], and we ran them through the same charts, sites and calibration samples.

## 3 Results

### 3.1 Uncalibrated charts flag about twice as many healthy people as they should

The uncalibrated FPR averaged 9.7% over 44 sites (CI 8.4-11.1%), ranged from 4.1% to 20.0%, and exceeded 10% at 14 of them (Figure 1).
BCT charts gave 9.5% (CI 8.3-10.9%).
Whether the average exceeds double the target, our first hypothesis, was therefore inconclusive.
Cortical thickness was affected most, at 13.0%, against 7.3% for surface area and 8.7% for volume.
The average hid large differences between regions.
Averaged over sites, single regions ran from 5.4% to 21.1% (BCT 5.3% to 20.4%), and the thickness of the right pericalcarine cortex was the worst.
Of the 204 measures, 59 exceeded 10% (BCT 63), and 51 of those were thickness (BCT 48).

![**Figure 1. False positive rates of uncalibrated brain charts at new sites.** Each point is one of 44 sites, averaged over all 204 measures or over the 68 measures of one type, for (a) generalized gamma (GG) and (b) Box-Cox t (BCT) charts. Bars and numbers are averages over sites. The solid line is the 5% target and the dotted line is double the target.](figures/fig1-unadjusted.png)

### 3.2 A prediction cutoff keeps the average rate near 5% with 5 controls

With MLE and the usual cutoff, the average FPR was 18.6% with 5 local controls and 11.1% with 10, and it needed 12 to fall to 10% (Figure 2, Table 1).
The prediction cutoff alone brought it to 5.2% with 5 controls (CI 5.2-5.3%), and it stayed between 5.1% and 5.3% up to 50 controls (4.0% to 4.8% in BCT charts).
Both hypotheses about these two methods were supported.
Theory predicts these averages at any site if the chart's shape fits, so the new information is that the shape fitted well enough across 204 measures.

Shrinkage with the usual cutoff, as in the code released with the first lifespan charts, also did well, at 6.8% with 5 controls and 6.4% with 10.
Adding the prediction cutoff brought these to 4.8% and 4.9%.
ReForm broke down in small samples, as expected of a rank-based method: its average FPR was 33.3% with 5 controls and 18.2% with 10, which are the values $2/(n+1)$ predicts for any chart and any site.
It fell below 10% at 20 controls and to 4.9% at 40, once there were enough controls for its ranks to reach 2.5% at each end.

![**Figure 2. False positive rate by number of local controls.** Lines are averages over 204 measures and 10 sites, and shaded bands hold 90% of single calibration samples, for GG charts calibrated by (a) maximum likelihood (MLE) with the usual cutoff, (b) MLE with the prediction cutoff, (c) shrinkage with the usual cutoff, (d) shrinkage with the prediction cutoff and (e) ReForm. The solid line is the 5% target and the dotted line is double the target. Bands use the 7 to 10 sites with at least 60 people left to test. ReForm is rank-based and expected to break down in small samples: with fewer than 39 controls, no rank is extreme enough for a 95% interval.](figures/fig2-calibration-size.png)

**Table 1. Calibration methods compared.** False positive rates (FPR) in GG charts. Ranges in brackets hold 90% of single calibration samples. Where BCT charts gave a different number of controls, it follows a slash.

| | MLE | MLE + prediction | Shrinkage | Shrinkage + prediction | ReForm |
|---|---|---|---|---|---|
| FPR with 5 controls | 18.6% (1.0-50.6) | 5.2% (0.0-24.0) | 6.8% (2.6-12.9) | 4.8% (1.4-9.3) | 33.3% (7.7-65.7) |
| FPR with 10 controls | 11.1% (1.2-28.1) | 5.2% (0.1-16.8) | 6.4% (2.7-11.6) | 4.9% (1.7-9.1) | 18.2% (3.7-39.4) |
| FPR with 20 controls | 7.9% (1.6-17.3) | 5.2% (0.7-12.6) | 6.1% (2.8-10.5) | 5.0% (2.1-8.9) | 9.5% (1.8-21.7) |
| FPR with 50 controls | 6.1% (2.3-10.9) | 5.1% (1.8-9.5) | 5.6% (2.9-9.0) | 5.0% (2.5-8.3) | 3.9% (0.7-9.1) |
| Controls for an average of at most 10% | 12 | 5 | 5 | 5 | 20 |
| Controls for 95% of single samples at most 10% (exploratory) | 80 / 60 | 50 / 40 | 30 | 5 | 50 |

Five was the smallest number tested.

### 3.3 Shrinkage makes a single small sample dependable

The prediction cutoff fixes the average and not the luck of the draw.
With 10 controls and MLE, 90% of single calibration samples gave an FPR between 0.1% and 16.8% even with the prediction cutoff.
Adding shrinkage narrowed this to 1.7-9.1%.
A single sample then landed 1.8 percentage points from 5% on average, against 4.1 for MLE with the same kind of cutoff (difference 2.4, CI 2.2-2.5; Figure 3a), which supported our fourth hypothesis.
By the exploratory criterion, 95% of single samples stayed at or below 10% from 5 controls with shrinkage and the prediction cutoff, from 30 with shrinkage alone, and from 50 or more with MLE or ReForm.

It also cost less precision.
With 10 controls, intervals were 5% wider than the uncalibrated ones with shrinkage and the prediction cutoff, and 18% wider with MLE and the prediction cutoff (23% in BCT charts).

### 3.4 Shrinkage does worse at unusually variable sites

Shrinkage pulls every site toward the chart, including those that truly differ.
Where a site's spread was more than 2 standard deviations above that of the chart's training sites, 10 controls gave an FPR of 9.1% with shrinkage and the prediction cutoff, against 5.4% with MLE and the prediction cutoff (7.8% and 4.6% in BCT charts; Figure 3b).
Where the spread was unusually small, shrinkage flagged too few, at about 3%.
These sites were uncommon: 3% of site and measure pairs in GG charts were more than 2 standard deviations above, and 3% were as far below.

![**Figure 3. What shrinkage gains and what it costs.** (a) Average distance of a single calibration sample's false positive rate from 5%, by number of local controls. (b) False positive rate with 10 local controls by how far a site's spread lies from that of the chart's training sites, in standard deviations of the chart's random effect. GG charts. MLE, maximum likelihood.](figures/fig3-one-sample.png)

### 3.5 Calibration also holds in the worst regions

With shrinkage and the prediction cutoff, every one of the 204 regions stayed well below 10% at every sample size (Figure 4, Supplementary Table S5).
The worst region averaged 7.0% with 5 controls (CI 6.7-9.2%) and 6.9% with 10 (CI 6.6-8.8%), against 6.1% and 6.1% expected by luck alone (90% of simulations 5.8-6.6% and 5.8-6.5%).
Some regions therefore did slightly worse than others, but none came near the limit.
The worst 10 averaged 6.6% and 6.4%.
At the same 10 sites before calibration, the worst region averaged 27.0% and the worst 10 21.6%.
MLE with the prediction cutoff did as well, at 6.8% in the worst region with 10 controls.
With MLE and the usual cutoff, the worst region needed 20 controls to come down to 10%, instead of 12 for the average (15 in BCT charts).

![**Figure 4. The worst regions after calibration.** False positive rate by number of local controls for the worst of 204 regions, the worst 5% of regions and the average region, each averaged over 10 sites, for GG charts calibrated by (a) maximum likelihood (MLE) with the usual cutoff, (b) MLE with the prediction cutoff, (c) shrinkage with the usual cutoff, (d) shrinkage with the prediction cutoff and (e) ReForm. The gray band holds 90% of simulated worst regions when the chart is right in every region. ReForm lies above the top of the panel with 5 and 8 controls (33.8% and 22.7% for the worst region). The solid line is the 5% target and the dotted line is double the target. This analysis is exploratory.](figures/fig4-worst-region.png)

Which regions were worst depended on the site.
With shrinkage and the prediction cutoff, the region that was worst at some sites averaged 5.9% at the others with 10 controls, and the worst 10 averaged 4.9%, the same as all 204.
The failures that remained belonged to sites.
Of 2,040 pairs of a region and a site, 27 exceeded 10%, the highest at 14.0%, against 10.9% by luck.
In all 27, the site's spread in that region was more than 1 standard deviation above that of the chart's training sites, and 18 came from a single site.
No pair exceeded 10% with MLE and the prediction cutoff, although its single samples varied far more (Section 3.3).
With MLE, the thickness of the right precentral cortex was the worst region at most sample sizes, where about 2% more people than expected fell outside the interval even after both offsets were fitted to everyone at the site, a sign of heavier tails than the chart's.

With 10 controls, shrinkage and the prediction cutoff, the six entorhinal measures averaged 4.3% to 5.2%, and the left and right hippocampal volumes 4.9% and 4.7% (Figure 5, Supplementary Table S6).
The highest rate at any site was 10.7%, for the area of the right entorhinal cortex.
These sites already averaged 5.0% to 7.3% for the eight measures before calibration, although single sites reached 21.3%, and MLE with 10 controls and the usual cutoff raised them to about 11%.
The sites where uncalibrated charts did worst in these regions, flagging up to 85% of healthy people, had too few people to test calibration.

![**Figure 5. The entorhinal cortex and hippocampus before and after calibration.** False positive rate at the same 10 sites (a) without calibration, (b) with maximum likelihood (MLE) and the usual cutoff and (c) with shrinkage and the prediction cutoff, each with 10 local controls. Dots are averages over sites and lines end at the highest site. The solid line is the 5% target and the dotted line is double the target. Hippocampal volumes come from CAT12 and the other measures from FreeSurfer. GG charts. This analysis is exploratory.](figures/fig5-named-regions.png)

### 3.6 The ranking holds in secondary analyses

BCT charts gave the same ranking and the same answers for the average (Supplementary Figures S1 and S2).
Among existing tools that can calibrate our charts, average FPRs with 5 controls ranged from 6.8% to 33.3% (Appendix A, Figure A1).
Re-estimating skewness or tail weight as well needed 15 to 20 controls instead of 12, and never brought the FPR closer to 5% (Supplementary Figure S3).
Shifting location alone did better than MLE with the usual cutoff, at 7.5% with 5 controls, but levelled off at a rate set by the sites.
For 90% intervals every method needed fewer controls, and for 99% intervals the methods with a prediction cutoff still needed 5 while MLE needed 25 to 40 (Supplementary Table S2).
When the controls came from the younger half of a site and the people tested from the older half, or the reverse, the FPR rose by at most 0.4 percentage points for every method (Supplementary Table S3).

## 4 Discussion

We found that brain charts can be calibrated to a new site with far fewer local controls than is usually advised, if the calibration allows for how small the sample is.
A wider cutoff was enough to keep the average FPR near its target with 5 controls.
Adding shrinkage, which uses information that a chart with random effects of site already holds, made the result of any one sample dependable.
Neither idea is new in statistics.
Their use together in brain charts, and the evidence on false positives, are what we add.

Calibration held in the worst region as well as on average.
It matters to a researcher with one region in mind, such as the entorhinal cortex in Alzheimer's disease, for whom an average over 204 says little.
With both corrections and 10 controls, about 7% of healthy people were flagged in the worst region, instead of 27% without calibration.
The risk that remained lay in sites that vary more than usual, not in particular regions, so checking the local spread in the region under study is a better safeguard than avoiding certain regions.

Our results do not contradict earlier advice.
More than 100 scans were recommended for stable centile scores, a stricter aim than ours, and one that also serves comparisons between groups [@bethlehem2022].
Our results do suggest that the estimator in their released code already suits small samples much better than plain maximum likelihood, at 6.8% against 18.6% with 5 controls.
Studies that calibrated by maximum likelihood with fewer than about 20 controls may have flagged more healthy people than intended.
Apart from ReForm, no released tool we examined adjusts its cutoff for the number of controls, so this is a small change that existing software could adopt (Appendix A).
The companion package *chartcal* applies both corrections by default.

ReForm answers a different need.
Its guarantee does not depend on the chart having the right shape or on knowing how sites differ, and from about 40 controls its average FPR was at or below the target.
The price is that it cannot work in small samples, because ranks among a few controls say little about the extremes.
This limit applies to any rank-based interval, and the authors of ReForm recommend 80 controls for a 95% interval.
Our charts fitted these healthy samples fairly well, which favors the methods that rely on the chart's shape.
For a measure or population where that is in doubt, and with enough controls, ReForm remains the safer choice.

We suggest the following for a 95% interval.

- **With fewer than about 50 controls,** use shrinkage with a prediction cutoff. We suggest at least 10, although 5 met our limit.
- **Without access to the chart's random effects,** keep the maximum likelihood estimates and replace 1.96 with $c_n$, which needs only the number of controls.
- **If the local spread looks unusual** against the chart's training sites, prefer maximum likelihood with the prediction cutoff, or collect more controls. Make this check for the region under study, because a site can be unusual in one region and not in others.
- **With 80 or more controls,** the choice matters little, and ReForm needs the fewest assumptions.

There are several limitations.
First, only 10 sites from 7 groups were large enough to test calibration, so confidence intervals for those results may be too narrow, although leaving out any one group moved no average by more than 0.4 percentage points.
Second, local controls were drawn at random from the people tested, and real controls may differ from patients in more than age.
Third, the sample was young, covered only the cortex apart from hippocampal volumes from other software, and went through one processing pipeline, and sites that also differ in software may fit worse before calibration.
Fourth, we studied healthy people only.
A wider cutoff also flags fewer patients, and we did not measure that loss.
Fifth, shrinkage relies on the chart's estimate of how much sites differ, which here came from 45 to 59 sites and would be less certain in a chart built from few.

Altogether, a site with 10 healthy controls need not wait for 100 to use a brain chart, provided its intervals allow for how little those 10 can tell us.

## Data and Code Availability

OpenBHB is openly available at https://huggingface.co/datasets/benoit-dufumier/openBHB under CC BY-NC-SA 3.0 and the terms of its source studies.
The registered plan, all code, summary tables and a record of changes are in the folder projects/mmx76/P-0008-calibrate-brain-chart at https://github.com/sci-commons/public-test.
The four calibrations based on maximum likelihood and shrinkage are also available in *chartcal*, a companion package for Python and R in the folder projects/mmx76/chartcal of the same repository.
[Add its version and address once it is released.]
No data from individual people are shared.
Figures and tables here derive from OpenBHB and carry its license, and the Open Access Data Use Terms of the Brain Genomics Superstruct Project also apply to them.

## Use of AI

An AI system (Claude) wrote the plan, code, analyses, figures and this text at the direction of a person.
That person chose the question, the data, the chart types, the 10% limit and the methods to compare, suggested shrinkage, approved the plan before the data were opened, and asked for the comparison of existing software.
The main averages were recomputed in R with separate code and separate random draws, and the secondary results were checked the same way (Supplementary Section S2).
The analysis of the worst regions was added after a reviewer pointed out that an average can hide them.
No person has yet checked the numbers.
[To be updated by the authors before submission, here and in the cover letter.]

## Author Contributions

[To be completed before submission.]

## Declaration of Competing Interests

[To be completed before submission.]

## Funding

[To be completed before submission.]

## Acknowledgements

Data were provided in part by the Brain Genomics Superstruct Project of Harvard University and the Massachusetts General Hospital, (Principal Investigators: Randy Buckner, Joshua Roffman, and Jordan Smoller), with support from the Center for Brain Science Neuroinformatics Research Group, the Athinoula A. Martinos Center for Biomedical Imaging, and the Center for Human Genetic Research.
20 individual investigators at Harvard and MGH generously contributed data to the overall project [@holmes2015].
[Other acknowledgements.]

## Appendix A. Existing software for scoring people at a new site

This comparison was not in the registered plan and is exploratory.
We read the code of six implementations and recorded which offsets each one estimates, whether it uses a prior, and whether its scores allow for having few local controls (Table A1).
We took false positive rates (FPR) from the main analysis for tools whose method can be applied to our charts.
These are rates for the method each tool uses, computed with our code on the same charts, sites and calibration samples, and not runs of the packages themselves.
On 200 simulated samples, our maximum likelihood scores matched those of gamlss2charts to within 0.0001 of a z-score, and our ReForm corrections matched those of its package.
PCNtoolkit fits its own kinds of model, so its rates would reflect the model as well as the calibration, and we describe it without a rate.

**Table A1. How existing software calibrates a chart to a new site.** FPRs are for 95% intervals in GG charts with 5, 10 and 30 local controls. The BrainChart app would give the rates of gamlss2charts if its minimum were lowered.

| Software | Described as | Estimates | Prior | Allows for few controls | FPR |
|---|---|---|---|---|---|
| Lifespan brain charts, 2022 code [@lifespancode] | Maximum likelihood, over 100 scans | Each parameter with a study effect | Yes | No | 6.8%, 6.4%, 5.9% |
| gamlss2charts 0.1.1 [@gamlss2charts] | Out-of-sample scoring | Location and scale | No | No | 18.6%, 11.1%, 6.9% |
| BrainChart app 0.0.1 [@brainchartoos] | Offsets from a reference group | As gamlss2charts, each parameter with a site effect | No | Leaves sites under 100 unscored by default | As gamlss2charts |
| ReForm 0.1.0 [@chen2026] | Conformal, 80 controls | Each end of the interval | No | Yes, from 39; warns below | 33.3%, 18.2%, 6.5% |
| PCNtoolkit 1.4.1, linear [@pcntoolkit] | Transfer to new sites | Mean and standard deviation | No | No | Not computed |
| PCNtoolkit 1.4.1, hierarchical [@pcntoolkit; @kia2022] | Transfer with the model as prior | All parameters | Yes | No explicit step | Not computed |

The steps are in these places in the code.
The lifespan charts' prior is in 301.functions.r, line 836, in the version of February 2022 (commit cdd869e).
The *gamlss2charts* refit is in gamlss2charts.R, line 382, and the BrainChart app calls it in scoring.R, line 188.
ReForm chooses its order statistic in reform.R, lines 60-64.
PCNtoolkit's linear model rescales in blr.py, lines 535-544, and its hierarchical model is refitted in hbr.py, line 420, with z-scores averaged over posterior samples.

Three points stand out.
First, tools that share a purpose differ in their estimator, and this matters most in small samples: with 5 controls the prior in the lifespan charts' code separates an average FPR of 6.8% from one of 18.6% (Figure A1).
By 30 controls the three methods we could compare lie within 1 percentage point of each other on average, although single samples still vary less with the prior.
Second, tools differ in how they protect users from small samples.
The BrainChart scoring app does not score a site with fewer than 100 reference people unless the user lowers the minimum, and ReForm warns when its guarantee does not hold.
ReForm's rates of 33.3%, 18.2% and 6.5% are what its design predicts, $2/(n+1)$, because it is rank-based and fewer than 39 controls offer no rank extreme enough for a 95% interval.
Third, apart from ReForm, none of the released versions widens its cutoff when there are few controls.
The development version of PCNtoolkit (commit 2aa1bcf) multiplies the standard deviation by $\sqrt{1+1/n}$, which covers the error in the mean and not in the spread.
Its documentation reports that about 8% of healthy people exceed 1.96 with 10 controls, against 11% before the change, for a normal model.
The second number matches our 11.1% for maximum likelihood.

BCT charts gave rates within 1 percentage point of those in Table A1.
We did not include our own companion package, *chartcal*, which was written alongside this article and applies the combined method.
Software changes quickly, and these descriptions hold only for the versions named, which were read in December 2026.

![**Figure A1. False positive rates of existing calibration methods with few local controls.** (a) Average false positive rate and (b) range that holds 90% of single calibration samples, in GG charts. The lifespan charts' code is shrinkage with the usual cutoff, gamlss2charts is maximum likelihood with the usual cutoff, and the combined method of this study is shrinkage with the prediction cutoff. ReForm is rank-based and expected to break down with fewer than 39 controls. The solid line is the 5% target and the dotted line is double the target.](figures/figA1-existing-tools.png)

## Supplementary Material

### S1. Agreement of the shrinkage estimate with the released code

The code released with the first lifespan charts estimates a new study's offsets by maximizing the log-likelihood of its controls plus the log density of a normal distribution with mean zero and the chart's random-effect standard deviation.
We wrote that objective separately in R, with the same optimizer and starting values as the released code, and applied it to 60,032 calibration samples of 5 to 50 controls.
In 99.9% of them, both offsets were within 1% of the random effect's standard deviation of our shrinkage estimates.
The other 55 samples, 53 of them from one chart, differed by up to 71% in scale, most likely because one of the two optimizers stopped early.
The released code can also shrink an offset in skewness when the chart has a random effect there, which ours did not.

### S2. Checks of the numbers

The averages for the registered hypotheses were recomputed in R for 24 of the 204 measures, with separate code and separate random draws.
From 10 controls up they agreed to within 0.2 percentage points for every method, and to within 0.8 with 5 controls.
The secondary results used here were recomputed in the same way for 16 measures.
Averages of 90%, 95% and 99% intervals, and those for controls of a different age, agreed to within 0.5 percentage points for the methods in Table 1.
Refits of three or four parameters agreed to within 0.5 points with 20 or more controls, and to within 1.2 points with fewer in BCT charts.
In GG charts with 5 and 10 controls they did not agree: 20.5% and 12.5% in the main analysis against 29.2% and 14.9% in the check.
The cause is a limit that our code sets on the skewness offset, which small samples often push to extreme values; with the same limit, the check gave rates within 0.4 points of the main analysis on four of the measures.
The rates for three parameters with 5 to 10 controls therefore depend on that limit, and would be higher without it.
The rates of the worst regions were counted again from the saved output with separate code, for shrinkage with the prediction cutoff at 5, 10 and 50 controls, MLE at 10 and 20, and MLE with the prediction cutoff at 10, and agreed exactly.
The calibration itself was not repeated in R for all 204 measures.

Of the 2,070 chart fits, 103 had stopped at the software's default limit of 20 steps.
Refitted with a higher limit, all 103 finished, and replacing them moved no average in Table 1 by more than 0.01 percentage points and changed no conclusion.

### S3. Supplementary tables and figures

**Table S1. False positive rates in BCT charts.** Averages over 204 measures and 10 sites, with the range that holds 90% of single calibration samples.

| Local controls | MLE | MLE + prediction | Shrinkage | Shrinkage + prediction | ReForm |
|---|---|---|---|---|---|
| 5 | 17.7% (0.8-49.4) | 4.0% (0.0-20.0) | 6.7% (2.5-12.7) | 4.7% (1.4-9.2) | 33.3% (7.7-65.7) |
| 10 | 10.6% (1.1-27.2) | 4.5% (0.0-15.1) | 6.3% (2.6-11.3) | 4.8% (1.6-9.0) | 18.2% (3.7-39.4) |
| 20 | 7.5% (1.5-16.7) | 4.7% (0.6-11.8) | 5.9% (2.6-10.3) | 4.9% (2.0-8.7) | 9.5% (1.8-21.7) |
| 50 | 5.8% (2.2-10.6) | 4.8% (1.7-9.0) | 5.5% (2.8-8.9) | 4.9% (2.4-8.0) | 3.9% (0.7-9.1) |

**Table S2. False positive rates of 90% and 99% intervals in GG charts.** The targets are 10% and 1%, and the limits are 20% and 2%. Few sites can support large samples for a 99% interval, so those rows use sites simulated from the charts.

| Interval, local controls | MLE | MLE + prediction | Shrinkage | Shrinkage + prediction | ReForm |
|---|---|---|---|---|---|
| 90%, 5 | 25.0% | 10.2% | 12.2% | 9.6% | 33.3% |
| 90%, 8 | 19.0% | 10.2% | 11.8% | 9.7% | 22.3% |
| 90%, 10 | 17.0% | 10.1% | 11.6% | 9.7% | 18.2% |
| 90%, 20 | 13.3% | 10.0% | 11.1% | 9.8% | 9.5% |
| 99%, 5 | 10.5% | 1.1% | 1.9% | 1.0% | 33.3% |
| 99%, 10 | 4.7% | 1.2% | 1.8% | 1.1% | 18.2% |
| 99%, 20 | 2.7% | 1.2% | 1.7% | 1.1% | 9.5% |
| 99%, 30 | 2.1% | 1.2% | 1.6% | 1.2% | 6.5% |
| 99%, 40 | 1.9% | 1.2% | 1.5% | 1.2% | 4.9% |
| 99%, 50 | 1.7% | 1.2% | 1.5% | 1.2% | 3.9% |
| 99%, 100 (simulated) | 1.2% | 1.0% | 1.1% | 1.0% | 2.0% |
| 99%, 199 (simulated) | 1.1% | 1.0% | 1.1% | 1.0% | 1.0% |

**Table S3. Local controls of a different age.** GG charts, 30 controls, 9 sites with at least 80 people. Each site was split at its median age or at random. At six of the nine sites the two halves differed by less than 10 years on average, so this is a mild test.

| | MLE | MLE + prediction | Shrinkage | Shrinkage + prediction | ReForm |
|---|---|---|---|---|---|
| Random halves | 6.9% | 5.2% | 5.9% | 5.1% | 6.5% |
| Younger controls, older people tested | 7.1% | 5.3% | 6.0% | 5.2% | 6.9% |
| Older controls, younger people tested | 7.5% | 5.7% | 6.3% | 5.5% | 6.8% |
| Average rise, points (95% CI) | 0.4 (0.2 to 0.7) | 0.3 (0.1 to 0.6) | 0.3 (0.1 to 0.5) | 0.2 (0.1 to 0.4) | 0.4 (0.2 to 0.6) |

**Table S4. The 10 sites used to test calibration.** Sites in the same group were always left out of a chart together.

| Study | People | Group |
|---|---|---|
| GSP | 957 | 1 |
| GSP | 277 | 1 |
| IXI | 244 | 2 |
| MPI-Leipzig | 235 | 3 |
| Narratives | 166 | 4 |
| ABIDE I and ABIDE II | 153 | 5 |
| IXI | 150 | 2 |
| CoRR | 91 | 6 |
| ABIDE I and ABIDE II | 90 | 7 |
| GSP | 73 | 1 |

**Table S5. The worst region and the worst 5% after calibration.** GG charts, averages over 10 sites, by number of local controls. The value expected by luck alone is in brackets.

| | 5 controls | 10 | 20 | 50 |
|---|---|---|---|---|
| MLE, worst region | 19.2% (19.1%) | 12.2% (11.6%) | 9.3% (8.5%) | 7.8% (6.9%) |
| MLE + prediction, worst region | 6.6% (5.7%) | 6.8% (5.8%) | 6.9% (5.8%) | 7.0% (5.9%) |
| Shrinkage, worst region | 9.4% (9.7%) | 8.8% (8.4%) | 8.3% (7.4%) | 7.6% (6.7%) |
| Shrinkage + prediction, worst region | 7.0% (6.1%) | 6.9% (6.1%) | 7.0% (6.1%) | 7.0% (6.1%) |
| ReForm, worst region | 33.8% (33.8%) | 18.5% (18.5%) | 9.8% (9.7%) | 4.0% (4.0%) |
| MLE, worst 5% | 19.1% (19.0%) | 11.7% (11.5%) | 8.5% (8.3%) | 6.9% (6.7%) |
| MLE + prediction, worst 5% | 5.9% (5.6%) | 6.0% (5.7%) | 5.9% (5.7%) | 5.9% (5.7%) |
| Shrinkage, worst 5% | 9.2% (9.1%) | 8.2% (8.0%) | 7.3% (7.1%) | 6.7% (6.4%) |
| Shrinkage + prediction, worst 5% | 6.6% (5.7%) | 6.4% (5.7%) | 6.3% (5.8%) | 6.1% (5.8%) |
| ReForm, worst 5% | 33.7% (33.7%) | 18.5% (18.4%) | 9.7% (9.7%) | 4.0% (4.0%) |

**Table S6. The entorhinal cortex and hippocampus before and after calibration.** GG charts, averages over sites, with the highest site in brackets. Calibration used 10 local controls. The first column covers the 44 sites with at least 20 people, and the others the 10 sites with at least 70.

| | Uncalibrated, 44 sites | Uncalibrated, same 10 sites | MLE | MLE + prediction | Shrinkage + prediction |
|---|---|---|---|---|---|
| Entorhinal thickness, left | 11.2% (77.8%) | 6.6% (17.9%) | 11.6% (12.2%) | 5.6% (6.8%) | 4.6% (5.9%) |
| Entorhinal thickness, right | 10.9% (66.7%) | 6.4% (14.7%) | 11.3% (12.1%) | 5.5% (6.4%) | 4.3% (7.1%) |
| Entorhinal area, left | 7.8% (59.3%) | 5.5% (11.1%) | 10.6% (11.7%) | 4.7% (5.4%) | 4.6% (7.6%) |
| Entorhinal area, right | 7.7% (33.3%) | 5.7% (13.7%) | 11.0% (11.8%) | 5.1% (6.1%) | 4.9% (10.7%) |
| Entorhinal volume, left | 9.2% (85.2%) | 5.0% (9.4%) | 10.9% (11.8%) | 5.4% (6.7%) | 4.3% (6.4%) |
| Entorhinal volume, right | 9.2% (63.0%) | 7.3% (21.3%) | 11.2% (11.6%) | 5.4% (6.1%) | 5.2% (8.9%) |
| Hippocampal volume (CAT12), left | 8.3% (72.7%) | 5.6% (8.2%) | 11.2% (11.9%) | 5.1% (5.9%) | 4.9% (6.5%) |
| Hippocampal volume (CAT12), right | 7.9% (81.8%) | 5.4% (7.8%) | 10.9% (12.3%) | 5.0% (5.8%) | 4.7% (6.2%) |

![**Figure S1. False positive rate by number of local controls in BCT charts.** As Figure 2, for Box-Cox t (BCT) charts.](figures/figS1-calibration-size-bct.png)

![**Figure S2. What shrinkage gains and what it costs in BCT charts.** As Figure 3, for Box-Cox t (BCT) charts.](figures/figS2-one-sample-bct.png)

![**Figure S3. False positive rate by number of chart parameters re-estimated.** Maximum likelihood with the usual cutoff, for (a) GG and (b) BCT charts. Tail weight is a parameter of BCT charts only. In GG charts with 10 or fewer controls, the rate for three parameters depends on a limit set on skewness (Supplementary Section S2).](figures/figS3-parameters.png)

![**Figure S4. The worst regions after calibration in BCT charts.** As Figure 4, for Box-Cox t (BCT) charts.](figures/figS4-worst-region-bct.png)

## References
