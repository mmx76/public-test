# Reference intervals are hard to verify with 20 healthy people

*Written by AI (Claude); see Use of AI.*
*Items in square brackets are left for the people who submit it.*

*Pre-registration: [P-0007](https://github.com/sci-commons/public-test/blob/main/projects/mmx76/P-0007-verify-reference-interval/PREREGISTRATION.md). Related: [P-0016](https://github.com/sci-commons/public-test/blob/main/projects/mmx76/P-0016-update-lab-limits/PREREGISTRATION.md), [P-0008](https://github.com/sci-commons/public-test/blob/main/projects/mmx76/P-0008-calibrate-brain-chart/PREREGISTRATION.md). (Temporary note, to move into its own section before submission.)*

## Abstract

Most laboratories borrow their reference intervals and are advised to verify each one in about 20 healthy people.
A correct 95% interval has a false positive rate (FPR) of 5%, meaning that 5% of healthy people fall outside it.
Here, we asked how many people such a check needs to notice a wrong interval, and how wrong borrowed intervals are.
We derived the smallest sample for checks of a fixed size and for sequential checks, which test one person at a time.
We then moved 114 blood test intervals between cycles of a United States health survey, and 21 brain chart intervals between imaging sites.
Telling an FPR of 10% from 5% with 80% power takes at least 164 people.
The usual check rejects an interval with an FPR of 10% only 13% of the time.
Blood test intervals held up until the survey changed its laboratory and analyzer, when 11 of 38 clearly doubled their FPR.
Brain charts did so in 9 of 21 cases.
The usual check would accept these intervals 48% and 60% of the time.
Noticing them takes a median of 40 people for blood tests (95% confidence interval 29-54) and 61 for brain charts (46-124).
Sequential checks need about 40% fewer people on average, but only if the size of the error is named beforehand.
Passing a 20-person check is weak evidence that an interval is right.
Healthy samples may be better spent on calibrating the interval than on verifying it.

**Keywords:** reference intervals; verification; false positive rate; sample size; sequential testing; brain charts

## 1 Introduction

A reference interval is the range expected to hold the central 95% of healthy people, and it is how most laboratory results are judged.
Establishing one takes a large healthy sample, so most laboratories borrow an interval from a manufacturer, a study or another laboratory.
Brain charts, which give the interval of a brain measure for a person's age and sex, are borrowed in the same way.

However, a borrowed interval can be wrong for its new setting.
Populations, instruments and methods differ, and each can change the false positive rate (FPR), the proportion of healthy people who fall outside the interval.
A correct 95% interval has an FPR of 5%.
At 10%, it flags twice as many healthy people as intended.

Laboratories are therefore advised to verify a borrowed interval in their own healthy people.
In the usual check, 20 people are tested and the interval is accepted if at most 2 fall outside [@ozarda2019].
If 3 or 4 do, another 20 are tested under the same rule, and if 5 or more do, the interval is not accepted.

This check is known to be weak.
Goossens and colleagues examined its power and proposed samples of 60 or 100 instead [@goossens2014].
In simulations, it accepted an interval that was far too narrow 29% of the time and one that was too wide every time [@beck2026].
A recent review called its power inadequate and concluded that close to 100 people are needed [@hoffmann2026].
These studies examined particular checks.
To our knowledge, none has asked how few people any check could need, or how large the errors of borrowed intervals are when they are moved between real settings.

Here, we derived the smallest number of healthy people that a check needs to tell an FPR of 5% from any other, whether it tests a fixed number or one person at a time.
We then measured the FPR of borrowed intervals in two public datasets, one of blood tests and one of brain charts, and asked how many people would be needed to notice the wrong ones.
We found that a doubled FPR is usually out of reach of the usual check, which would accept about half of the wrong intervals in these data.

## 2 Methods

### 2.1 What a check has to decide

Let $p$ be the FPR at the new setting, counting healthy people both below and above the interval.
The interval is correct if $p = 5\%$, and our main comparison is with $p = 10\%$.
Unless stated otherwise, a check may reject a correct interval at most 5% of the time and must reject a wrong one at least 80% of the time (80% power).

The checks we consider count how many people fall outside.
A check could also use the measured values, and this can help when the whole distribution has moved.
It cannot help in every case.
If a new population differs from the old one only in how many people fall outside, the count holds all the information about $p$, so no check can do better there.

### 2.2 Checks with a fixed number of people

If the wrong rate is named beforehand, the most powerful check rejects when the count is too high, or too low for a rate below 5%.
We report the smallest number of people at which it reaches 80% power, allowing the decision at its limit to be randomized so that its error rate is exactly 5%.
This is a lower bound for every check that counts how many of a fixed number of people fall outside.
If no rate is named, we report the uniformly most powerful unbiased two-sided test.

### 2.3 Checks that test one person at a time

A sequential check looks at the result after every person and stops when the answer is clear.
If the wrong rate is named, Wald's sequential probability ratio test needs the fewest people on average among tests with the same error rates [@wald1945; @wald1948].
If none is named, we used a likelihood ratio averaged over the possible rates.
After $n$ people with $S$ outside, it is

$$
E_n = \frac{B(1+S,\ 19+n-S)}{B(1,19)\ 0.05^{S}\ 0.95^{n-S}},
$$

where $B$ is the beta function.
The weights are those of a Beta(1, 19) distribution, which has a mean of 5% and counts as much as 20 earlier people with 1 outside.
The check rejects the interval when $E_n$ reaches 20, which happens at most 5% of the time for a correct interval, however often it is examined.
It is also certain to reject a wrong interval eventually.
The average of any check with these two properties is at least $\log(20)/\mathrm{kl}(p, 0.05)$, where $\mathrm{kl}$ is the Kullback-Leibler divergence between two proportions [@agrawal2025].

### 2.4 Blood tests

The National Health and Nutrition Examination Survey (NHANES) runs the same biochemistry profile on a new national sample in each cycle [@nhanes].
We borrowed intervals from one cycle for the next in three steps.
From 2013-2014 to 2015-2016, the laboratory and method stayed the same.
From 2015-2016 to 2017-2018, the laboratory and the make of analyzer changed.
From 2017-2018 to August 2021-August 2023, a newer analyzer of the same make was used.

We included the 19 measured analytes that NHANES supports using from this profile, for women and men separately, which gave 114 borrowed intervals.
Healthy people were adults aged 20-79 who were not pregnant, reported no diabetes, cardiovascular, lung, kidney or current liver disease or cancer, and rated their health as good or better.
There were 1,005 to 1,671 of them per sex, analyte and cycle.
Each interval ran from the survey-weighted 2.5th to the 97.5th percentile of the earlier cycle.
We estimated its FPR in the later cycle with a Korn-Graubard confidence interval, which allows for the survey design [@korn1998].
NHANES publishes equations that convert values between analyzers, and we also applied them to the limits where they exist.

### 2.5 Brain charts

OpenBHB combines brain scans of healthy people from ten studies, processed with one pipeline [@dufumier2022; @holmes2015].
Its public parts include 3,984 people.
We used three measures: total cortical gray matter volume, mean cortical thickness and right entorhinal thickness.

At each of the 7 sites with at least 100 people, we fitted a chart to the other studies and applied its 95% interval to that site, which gave 21 borrowed intervals.
Charts were generalized additive models for location, scale and shape [@rigby2005], fitted with *gamlss2* [@gamlss2].
The location and scale each had a smooth term for age, a fixed effect of sex and a random effect of site.
The site effect was set to zero at the new site, as in earlier work [@chen2026].
The main charts used a Box-Cox t distribution, and we repeated the analysis with a generalized gamma distribution.
Confidence intervals for the FPR were Clopper-Pearson.

### 2.6 Analysis

We say that an interval had *doubled* its FPR if the estimate was at least 10% and its lower 95% confidence limit was above 5%.
For each doubled interval, we calculated how many people the best fixed-size check needs at the estimated FPR.
Confidence intervals for the median came from 10,000 bootstrap samples of analytes or sites.

We tested three hypotheses.
The first and third were that this median exceeds 40, the most that the usual check ever tests, for blood tests and for brain charts.
Each was supported only if the whole confidence interval lay above 40.
The second was that blood test intervals land further from 5% when the laboratory and analyzer change than when they do not, tested over the 19 analytes with a one-sided Wilcoxon signed-rank test.

The study was pre-registered before any data were opened.
Random site effects were added to the charts in a dated amendment, before the brain data were opened.
One rule was not in the plan: two site numbers appear in two studies each, and we treated each number as one site and left out both of its studies.
The brain chart hypothesis was not blind, because we had seen the results of an earlier study of the same question in restricted data.
Analyses that were not planned are called exploratory.
This study analyzed only de-identified data that are already public.

## 3 Results

### 3.1 Telling 10% from 5% takes at least 164 people

With a fixed number of people, at least 164 are needed to notice an FPR of 10% with 80% power, and 294 with 95% power (Table 1).
Larger errors take fewer, down to 26 people at an FPR of 20% (Figure 1).
Intervals that are too wide are hard to notice at any size.
Even if nobody at all falls outside, no check reaches 80% power with fewer than 55 people.

The usual check rejects an interval with an FPR of 10% only 13.4% of the time.
It rejects a correct interval 0.8% of the time, so a rejection means much more than an acceptance.
Rejecting at once with 3 or more of 20 outside raises these figures to 32.3% and 7.5%.

**Table 1. Healthy people needed to tell an FPR of 5% from other rates.** Sequential columns give averages when the FPR is the one shown. "Named" means that the check is built for that FPR beforehand. Power is 80% unless stated, and the sequential check with no rate named runs until it rejects.

| True FPR | Fixed, named | Fixed, named, 95% power | Fixed, not named | Sequential, named | Sequential, not named | Usual check rejects |
|---|---|---|---|---|---|---|
| 1% | 113 | 175 | 135 | 79 | 160 | 0.0% |
| 2.5% | 359 | 611 | 454 | 248 | 498 | 0.0% |
| 7.5% | 565 | 1,007 | 725 | 343 | 837 | 4.6% |
| **10%** | **164** | **294** | **211** | **96** | **233** | **13.4%** |
| 12.5% | 80 | 148 | 106 | 47 | 117 | 26.7% |
| 15% | 50 | 92 | 66 | 29 | 75 | 42.3% |
| 20% | 26 | 49 | 37 | 15 | 42 | 70.7% |

![**Figure 1. Healthy people needed to notice a wrong 95% interval.** Lines show the fixed-size check with 80% power and the averages of two sequential checks. The gray band is the range the usual check tests. Black marks at the bottom show the estimated FPR of the borrowed intervals that had doubled.](figures/fig1-people-needed.png)

### 3.2 Blood test intervals held up until the laboratory changed

None of the 76 intervals borrowed within one laboratory, with the same or a newer analyzer, had doubled its FPR (Figure 2).
After the change of laboratory and make of analyzer, 11 of 38 had.
They covered 6 of the 19 analytes: alanine and aspartate aminotransferase, albumin, bicarbonate, lactate dehydrogenase and sodium.

Intervals also landed further from 5% after that change, with a median distance of 2.6 percentage points against 0.8 when nothing changed (p = 0.001), which supports our second hypothesis.

For example, the lactate dehydrogenase interval for women was 88-178 before the change.
Afterward, 18.3% of healthy women fell outside it.
The usual check would accept this interval 38% of the time.

Converting the limits with the published equations fixed most of what it could.
Equations existed for 8 of the 11 doubled intervals, and after conversion 6 had an FPR shown to be below 10%, 1 was still doubled and 1 was undecided.
The other 3, for bicarbonate and sodium, had no equation because NHANES recommends no adjustment for them.
Conversion is not free of risk: in the last step, where no interval had doubled, it raised the FPR for alanine aminotransferase in women to 15.3%.

![**Figure 2. False positive rates of borrowed intervals.** Each dot is one interval, moved to a new survey cycle or imaging site. The solid line is the 5% target and the dotted line is double the target. Counts at the top are intervals that had doubled, which also requires a lower confidence limit above 5%.](figures/fig2-transfers.png)

### 3.3 Brain charts were wrong more often

At a new site, 9 of 21 brain chart intervals had doubled their FPR, at 5 of the 7 sites.
Four had an FPR shown to be below 10%, and 8 were undecided because the sites were too small to say.

### 3.4 The usual check would miss about half of the wrong intervals

The usual check would accept the doubled blood test intervals 48% of the time on average, and the doubled brain charts 60% of the time (Table 2).

For blood tests, the best fixed-size check needs a median of 40 people (95% confidence interval 29-54).
This is exactly the most that the usual check ever tests, so our first hypothesis was inconclusive.
It stayed inconclusive without people who took prescription medicines (47, 28-56) and without survey weights (70, 40-113).

For brain charts, the median was 61 people (46-124), which supports our third hypothesis, but this depends on two choices.
With generalized gamma charts the median was 60 (30-86), and when each study's part of a shared site number was treated as its own site it was 62 (35-118).
Both are inconclusive.

**Table 2. What it takes to notice the intervals that had doubled.** Values are medians with ranges, except the last two rows, which are averages. The fixed-size checks have 80% power unless stated.

| | Blood tests | Brain charts |
|---|---|---|
| Doubled intervals | 11 of 114 | 9 of 21 |
| Estimated FPR | 16.2% (11.4-22.4) | 14.0% (10.6-24.0) |
| People needed, fixed, FPR named | 40 (22-105) | 61 (17-135) |
| People needed, fixed, FPR named, 95% power | 77 (38-188) | 108 (34-243) |
| People needed, fixed, FPR not named | 55 (29-136) | 79 (26-176) |
| Average people needed, sequential, FPR named | 24 (11-61) | 34 (10-77) |
| Average people needed, sequential, FPR not named | 63 (34-148) | 88 (30-186) |
| Accepted by the usual check | 48% | 60% |
| Accepted if 3 or more of 20 outside means rejection | 34% | 44% |

### 3.5 Testing one person at a time saves people if the error is named

If the wrong rate is named beforehand, a sequential check needs about 40% fewer people on average: 96 instead of 164 when the FPR is 10%, and 82 when the interval is correct.
For the doubled intervals, the medians were 24 instead of 40 for blood tests and 34 instead of 61 for brain charts.
These are averages, and about 1 run in 7 takes longer than the fixed-size check.

If no rate is named, the saving disappears, but the check catches more.
It needed 63 people instead of 55 for blood tests and 88 instead of 79 for brain charts.
In return, it had at least a 97% chance of rejecting each doubled interval, against 80%.
We put these comparisons on the real intervals together after seeing the main results.

### 3.6 One end can fail while the total looks fine

Each end of a correct interval has 2.5% of healthy people beyond it.
In 9 of the 114 blood test intervals and 5 of the 21 brain charts, one end had clearly doubled this rate although the total had not doubled.
Telling 5% from 2.5% at one end takes at least 336 people.

In an exploratory analysis, noticing the end that failed in these intervals took a median of 176 people for blood tests and 100 for brain charts, if one knew which end to check.
Checking both ends took 217 and 127.

## 4 Discussion

We found that a reference interval is hard to verify with few healthy people, and that a better check can only do so much about it.
Telling an FPR of 10% from 5% takes at least 164 people with any fixed-size count.
Many errors in practice were larger than that, and 40 people would be enough for the best check to have 80% power for about half of the wrong blood test intervals.
The usual check, which tests 20 and sometimes 40, would still have accepted them about half of the time.

These results agree with earlier work on the usual check [@goossens2014; @beck2026; @hoffmann2026].
We add a limit that applies to every check of this kind, and evidence on how wrong borrowed intervals are.
That evidence is not all bad.
Within one laboratory, intervals held up from one survey cycle to the next, even with a newer analyzer.
The risk came with a new laboratory and a new make of analyzer, and with new imaging sites.

We suggest the following.

- **Do not read a passed 20-person check as proof.** It passes 87% of intervals that flag twice as many healthy people as they should.
- **After a change of laboratory or analyzer make, expect some intervals to fail.** Convert the limits if a comparison between the two methods is available, and still check the result.
- **If an interval must be verified, name the error that matters and test one person at a time.** Telling 10% from 5% this way takes about 80 to 100 people on average, and sometimes many more.

A small sample is better suited to a different task.
Verification has to prove that an interval is wrong before anything is done about it.
Calibration adjusts the interval to local people whether or not it was wrong, so it needs no such proof.
In a companion study of the same survey, borrowed blood test intervals had an average FPR above 10% for 34% of the samples after the laboratory change.
When each limit was moved to fit local healthy samples as they came in, this fell to 0.5% [@updatelimits].
From the first 20 samples on, moving the limits kept the average FPR at 10% or less.
In another, 5 local controls brought the average FPR of brain charts to 5.2% [@calibratecharts].
These are averages, and one small sample can still calibrate badly.
Both studies also relied on local samples known to be healthy, which verification needs as well.

There are several limitations.
First, all 11 doubled blood test intervals come from one change of laboratory and cover 6 analytes, and another change could look different.
Second, we treated each estimated FPR as the true one.
Intervals classed as doubled probably include some whose rate was overestimated, so the number of people needed may be larger than we report.
Third, only 7 imaging sites were large enough, and the brain chart result depended on the type of chart and on how two shared site numbers were handled.
Fourth, health was self-reported in the survey, and some people with undetected disease were probably included.
Fifth, the sequential results assume that the FPR stays the same while people are being tested.
Sixth, an interval can be wrong for a subgroup, such as an age range, while its overall FPR is 5%, and we did not study this.

Altogether, a borrowed interval is hard to verify and easier to calibrate.
A laboratory with 20 healthy samples can learn more from adjusting its interval than from asking whether the interval passes.

## Data and Code Availability

NHANES data are openly available from the National Center for Health Statistics at https://wwwn.cdc.gov/nchs/nhanes/.
OpenBHB is openly available at https://huggingface.co/datasets/benoit-dufumier/openBHB under CC BY-NC-SA 3.0 and the terms of its source studies.
The registered plan, its amendment, all code and summary tables are in the folder projects/mmx76/P-0007-verify-reference-interval at https://github.com/sci-commons/public-test.
No data from individual people are shared.
Figures and tables with brain chart results derive from OpenBHB and carry its license, and the Open Access Data Use Terms of the Brain Genomics Superstruct Project also apply to them.

## Use of AI

An AI system (Claude) wrote the plan, code, analyses, figures and this text at the direction of a person.
That person chose the question, the comparison of 5% with 10%, its extension to other rates and to sequential tests, the two datasets and the chart types.
They also decided that charts should have random site effects, approved the plan before the data were opened, and asked for the results at each end.
The main and secondary numbers were recomputed in R with separate code (Supplementary Section S1).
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

## Supplementary Material

### S1. Checks of the numbers

Separate code in R rebuilt the blood test results from the public survey files.
All 114 FPRs, their classes and the verdicts on the first two hypotheses matched, as did the results without people taking medicines, without weights and after conversion.
The sample sizes in Table 1 were recomputed the same way.
Fixed sample sizes and acceptance rates matched exactly.
Averages of the sequential test with a named rate were up to 4 people lower in the check, which searched more finely for the limits at which that test stops.

The brain charts were refitted with the original *gamlss* software.
The median number of people needed was 67 (43-108), with the same verdict, and 18 of the 21 intervals fell in the same class.

### S2. Sample sizes without randomization

A laboratory would not randomize its decision.
Without it, power rises and falls as people are added.
For an FPR of 10%, it first reaches 80% at 169 people and stays above 80% from 191.

### S3. Supplementary tables

**Table S1. Blood test intervals that had doubled their FPR.** All were borrowed from 2015-2016 for 2017-2018. Brackets hold 95% confidence intervals. Limits are in the units NHANES reports. People needed are for the best fixed-size check with 80% power.

| Analyte | Sex | Interval | FPR | People needed | Accepted by the usual check |
|---|---|---|---|---|---|
| Alanine aminotransferase | Women | 10-50 | 11.4% (9.1-14.1) | 105 | 79% |
| Alanine aminotransferase | Men | 14-73 | 14.4% (11.4-17.8) | 54 | 62% |
| Albumin | Women | 3.8-4.9 | 15.9% (12.0-20.4) | 44 | 52% |
| Albumin | Men | 4-5.1 | 17.0% (11.7-23.5) | 38 | 45% |
| Aspartate aminotransferase | Women | 15-42 | 22.4% (18.7-26.4) | 22 | 20% |
| Aspartate aminotransferase | Men | 17-54 | 16.0% (12.3-20.1) | 44 | 52% |
| Bicarbonate | Men | 20-28 | 16.2% (10.2-23.9) | 40 | 50% |
| Lactate dehydrogenase | Women | 88-178 | 18.3% (14.9-22.1) | 33 | 38% |
| Lactate dehydrogenase | Men | 89-181 | 13.8% (9.9-18.4) | 63 | 66% |
| Sodium | Women | 135-142 | 18.7% (11.2-28.6) | 29 | 36% |
| Sodium | Men | 135-142 | 21.0% (12.9-31.3) | 24 | 25% |

**Table S2. Brain chart intervals at each site.** Box-Cox t charts. Site numbers are those of OpenBHB. Brackets hold 95% confidence intervals.

| Site | Measure | People | FPR | Class | People needed |
|---|---|---|---|---|---|
| 3 | Gray matter volume | 277 | 10.8% (7.4-15.1) | Doubled | 124 |
| 3 | Mean thickness | 277 | 11.9% (8.3-16.3) | Doubled | 93 |
| 3 | Entorhinal thickness | 277 | 2.9% (1.3-5.6) | Close enough |  |
| 13 | Gray matter volume | 957 | 15.6% (13.3-18.0) | Doubled | 47 |
| 13 | Mean thickness | 957 | 12.3% (10.3-14.6) | Doubled | 84 |
| 13 | Entorhinal thickness | 957 | 5.6% (4.3-7.3) | Close enough |  |
| 30 | Gray matter volume | 50 | 24.0% (13.1-38.2) | Doubled | 17 |
| 30 | Mean thickness | 50 | 14.0% (5.8-26.7) | Doubled | 61 |
| 30 | Entorhinal thickness | 50 | 12.0% (4.5-24.3) | Undecided |  |
| 36 | Gray matter volume | 444 | 9.2% (6.7-12.3) | Undecided |  |
| 36 | Mean thickness | 444 | 10.6% (7.9-13.8) | Doubled | 135 |
| 36 | Entorhinal thickness | 444 | 7.2% (5.0-10.0) | Undecided |  |
| 38 | Gray matter volume | 235 | 8.1% (4.9-12.3) | Undecided |  |
| 38 | Mean thickness | 235 | 2.6% (0.9-5.5) | Close enough |  |
| 38 | Entorhinal thickness | 235 | 9.4% (6.0-13.8) | Undecided |  |
| 41 | Gray matter volume | 66 | 9.1% (3.4-18.7) | Undecided |  |
| 41 | Mean thickness | 66 | 6.1% (1.7-14.8) | Undecided |  |
| 41 | Entorhinal thickness | 66 | 1.5% (0.0-8.2) | Close enough |  |
| 55 | Gray matter volume | 166 | 15.7% (10.5-22.1) | Doubled | 46 |
| 55 | Mean thickness | 166 | 18.1% (12.5-24.8) | Doubled | 34 |
| 55 | Entorhinal thickness | 166 | 7.2% (3.8-12.3) | Undecided |  |

**Table S3. People needed to notice a failure at one end of an interval (exploratory).** Medians with ranges, for the best fixed-size check with 80% power.

| | Intervals | End known beforehand | Both ends checked |
|---|---|---|---|
| Blood tests, total also doubled | 11 | 24 (14-58) | 29 (19-75) |
| Blood tests, one end only | 9 | 176 (70-304) | 217 (85-385) |
| Brain charts, total also doubled | 9 | 37 (12-80) | 44 (15-104) |
| Brain charts, one end only | 5 | 100 (40-186) | 127 (47-237) |

## References
