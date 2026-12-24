# Sample size requirements for verifying transferred reference intervals in laboratory medicine and neuroimaging

*Written by AI (Claude); see Use of AI.*

## Abstract

Laboratories and imaging sites often transfer reference intervals from an external source, and can verify them by counting how many local healthy individuals fall outside.
Guidelines for laboratories describe a procedure that starts with about 20 people.
However, the sample size that verification requires, and the errors that it needs to detect in practice, remain unclear.
Here, we derived the smallest sample for verifying a 95% interval, which is correct if it has a false positive rate (FPR) of 5%, meaning that 5% of healthy individuals fall outside it.
We then measured the FPR of 114 blood test intervals transferred between cycles of a United States health survey and 21 brain chart intervals transferred between imaging sites.
Detecting an FPR of 10% with 80% power requires at least 164 people with a fixed sample size, and an average of 96 with a sequential procedure.
The 20-person procedure, with its usual second round, detects it 13% of the time.
No blood test interval doubled its FPR while the survey kept its laboratory, but 11 of 38 did when the laboratory and make of analyzer changed.
Brain charts did so at a new site in 9 of 21 cases.
Detecting errors of the size found in these intervals would require a median of 40 people for blood tests and 61 for brain charts, although the latter rests on only 5 sites.
The 20-person procedure would reject these intervals only about half of the time.
We recommend choosing the sample size from the smallest error that matters, testing sequentially where practical, and prioritizing verification after a change of laboratory, analyzer make or imaging site.

**Keywords:** reference intervals; verification; false positive rate; sample size; sequential testing; brain charts

## 1 Introduction

A reference interval is the range expected to hold the central 95% of healthy individuals, and it is how most laboratory results are judged.
Establishing one takes at least 120 healthy individuals for each group, such as women and men [@clsi2010; @ozarda2019], so most laboratories transfer an interval from a manufacturer, a study or another laboratory.
Brain charts, which give the interval of a brain measure for a person's age and sex, are transferred in the same way.

However, a transferred interval can be incorrect for its new setting.
Populations, instruments and methods differ, and each can change the false positive rate (FPR), the proportion of healthy individuals who fall outside the interval.
A correct 95% interval has an FPR of 5%.
At 10%, it flags twice as many healthy individuals as intended.
In one example from brain imaging, an interval built from one study's scanner flagged more than half of the healthy individuals scanned at a higher field strength in another [@chen2026].

Laboratories are therefore advised to verify a transferred interval in local healthy individuals.
The guideline of the Clinical and Laboratory Standards Institute (CLSI) offers a judgment that the two settings are comparable, a test in about 20 people, or a larger sample of fewer than 120 [@clsi2010; @ozarda2019].
Routine laboratories mostly use the 20-person procedure [@ozarda2019].
The interval is accepted if at most 2 of 20 people fall outside it.
If 3 or 4 do, another 20 are tested under the same limit, and if 5 or more do, the interval is rejected.
CLSI's more recent implementation guide shows a single round, in which more than 2 outside means that the interval is not verified [@clsi2022].

Larger samples can improve on this procedure.
Goossens and colleagues drew its power curves, showed that the second round lowers power, and suggested samples of 60 or 100 instead [@goossens2014].
In simulations, it rejected an interval that covers only 80% of healthy individuals 71% of the time, and never rejected one that covers 99.8% [@beck2026].
A recent review called its power inadequate and put the sample needed for shifted or narrow intervals at close to 100 [@hoffmann2026].
These studies examined particular procedures and assumed errors.
To our knowledge, none has determined the sample size that the most powerful procedure requires, or how large the errors are when intervals are transferred between real settings.

Here, we derived the smallest number of healthy individuals that a procedure needs to distinguish an FPR of 5% from any other, with a fixed sample size or sequentially.
We then measured the FPR of transferred intervals in two public datasets, one of blood tests and one of brain charts, and estimated the sample size needed to detect the incorrect ones.
We found that at least 164 people are required to detect a doubled FPR with a fixed sample size, and that sequential testing reduces this by about 40% on average.
Errors of this size were common after a change of laboratory or imaging site, which indicates when verification matters most.
The 20-person procedure would have rejected only about half of the intervals with such errors, and no rule for judging a count of 20 or 40 people detects a doubled FPR reliably.

## 2 Methods

### 2.1 Verification of a transferred interval

Let $p$ be the FPR at the new setting, counting healthy individuals both below and above the interval.
The interval is correct if $p = 5\%$, and our main comparison is with $p = 10\%$.
Doubling is a judgment, as in our study of calibrating brain charts [@calibrateplan], and the 20-person procedure itself allows up to 10% outside.
Unless stated otherwise, a procedure may reject a correct interval at most 5% of the time and must reject an incorrect one at least 80% of the time (80% power).

The procedures we consider count how many people fall outside.
A procedure could also use the measured values, and needs fewer people when the whole distribution has moved in a way that it is built to detect.
This requires the distribution behind the transferred interval, and not only its two limits.
A new population can also differ from the old one only in how many people fall outside.
In that case, the count holds all the information about $p$, and no procedure can do better (Appendix A).
The sample sizes below are therefore the smallest for two kinds of procedure: those that count people outside, and those of any kind that must detect a given FPR however it arises.

### 2.2 Fixed-size procedures

If the incorrect FPR is specified beforehand, the most powerful procedure rejects when the count is too high, or too low for an FPR below 5%.
We report the smallest number of people at which it reaches 80% power, allowing the decision at its limit to be randomized so that its error rate is exactly 5%.
If no FPR is specified, we report the uniformly most powerful unbiased two-sided test.

We compared these with the 20-person procedure in two forms, the two rounds that Ozarda and colleagues describe [@ozarda2019] and the single round of the CLSI implementation guide [@clsi2022].

### 2.3 Sequential procedures

A sequential procedure evaluates the result after every person and stops when the evidence is sufficient.
If the incorrect FPR is specified, Wald's sequential probability ratio test needs the fewest people on average among tests with the same error rates [@wald1945; @wald1948].
We chose its two limits by exact calculation from a grid of values, keeping the pair that met both error rates with the smallest average size.
The result is close to the best possible (Supplementary Section S1).

If no FPR is specified, we used a likelihood ratio averaged over the possible rates.
After $n$ people with $S$ outside, it is

$$
E_n(p_0) = \frac{B(1+S,\ 19+n-S)}{B(1,19)\ p_0^{S}\ (1-p_0)^{n-S}},
$$

where $p_0$ is the rate being tested and $B$ is the beta function.
The weights are those of a Beta(1, 19) distribution, which has a mean of 5% and counts as much as 20 earlier people with 1 outside.
The procedure rejects the interval when $E_n(5\%)$ reaches 20, which by Ville's inequality happens at most 5% of the time for a correct interval, however often it is examined.
On a correct interval it would rarely stop, so it can also end by verifying the interval: when $E_n(10\%)$ reaches 20 with fewer than 10% outside, an FPR of 10% or more is ruled out with the same error rate.

### 2.4 Blood test data

The National Health and Nutrition Examination Survey (NHANES) runs the same biochemistry profile on a new national sample in each cycle [@nhanes].
We transferred intervals from each cycle to the next in three steps.
From 2013-2014 to 2015-2016, the laboratory and methods stayed the same, and a second analyzer of the same make was added.
From 2015-2016 to 2017-2018, the laboratory changed, and so did the make of analyzer, from Beckman Coulter to Roche.
From 2017-2018 to August 2021-August 2023, a newer Roche analyzer was used.

We included the 19 measured analytes that NHANES supports using from this profile, for women and men separately, which gave 114 transferred intervals.
Healthy individuals were adults aged 20-79 who were not pregnant, reported no diabetes, cardiovascular, lung, kidney or current liver disease or cancer, and rated their health as good or better.
There were 1,005 to 1,671 of them per sex, analyte and cycle.
Each interval ran from the survey-weighted 2.5th to the 97.5th percentile of the earlier cycle, and a value exactly on a limit counted as inside.
Many analytes are reported in rounded values, so an interval had a median of 4.0% of healthy individuals outside in its own cycle (range 1.1-4.9%).
We estimated its FPR in the later cycle with a Korn-Graubard confidence interval, which adapts the exact binomial interval to the survey design [@korn1998].
NHANES publishes equations that convert values between analyzers, and we also applied them to the limits where they exist.

### 2.5 Brain chart data

OpenBHB combines brain scans of healthy individuals from ten studies, processed with one pipeline [@dufumier2022; @holmes2015].
Its public parts include 3,984 people.
We used three measures: total cortical gray matter volume, mean cortical thickness and right entorhinal thickness.

At each of the 7 sites with at least 100 people, we fitted a chart to the other studies and applied its 95% interval to that site, which gave 21 transferred intervals.
Charts were generalized additive models for location, scale and shape [@rigby2005], fitted with the R package *gamlss2* [@gamlss2].
The location and scale each had a smooth term for age, a fixed effect of sex and a random effect of site.
The site effect was set to zero at the new site.
People outside the 1st to 99th percentile of the chart's training ages were not counted.
The main charts used a Box-Cox t distribution, and we repeated the analysis with a generalized gamma distribution.
Confidence intervals for the FPR were Clopper-Pearson.

### 2.6 Statistical analysis

An interval was classified as having *doubled* its FPR if the estimate was at least 10% and its lower 95% confidence limit was above 5%.
It was classified as having *halved* its FPR if the estimate was at most 2.5% and its upper limit was below 5%.
For each doubled interval, we took the estimated FPR as the true one and calculated how many people the best fixed-size procedure needs and how often the 20-person procedure would reject the interval.
Confidence intervals (CI) for the median number of people are 95% intervals from 10,000 bootstrap samples of analytes or sites.

We tested three hypotheses.
The first and third were that this median exceeds 40, the most that the 20-person procedure ever tests, for blood tests and for brain charts.
Each was supported only if the whole CI lay above 40, and needed at least 5 analytes or sites with a doubled interval.
The second was that the FPRs of blood test intervals deviate more from 5% when the laboratory and make of analyzer change than in the step before, tested over the 19 analytes with a one-sided Wilcoxon signed-rank test.

The study was pre-registered before any data were opened.
A dated amendment then added random site effects to the charts, because the plan had described the source model incorrectly.
It was made before the brain data were opened, but after the blood test results were known.
The plan did not settle two details of the brain chart analysis.
Two site numbers appear in two studies each, and we treated each number as one site and left out both of its studies.
We also applied the minimum of 100 people before the age limits, which left 50 and 66 people to count at these two sites.
The brain chart hypothesis was not blind, because we had seen the results of an earlier study of the same question in restricted data, which also shaped what we expected of the blood tests.
The second hypothesis had an expected answer, because the published conversion equations show which analytes moved.
An earlier draft of ours derived the same kind of bound for one end of an interval, and compared procedures by simulation [@earlierdraft].
We use none of its simulations here.
Analyses that were not planned are called exploratory.

In one of these, decided on after the results were known, we ran the sequential procedure on real people.
For each doubled blood test interval, we drew healthy NHANES participants of the later cycle in random order and tested them one at a time until the procedure stopped.
Each person was used at most once, with a chance of being drawn in proportion to their survey weight, so that the expected FPR matched our estimate.
We did this 20,000 times, with the procedure built to detect an FPR of 10%, which a laboratory could choose beforehand, and with the one built for the interval's own FPR.
We compared the runs with the calculated values, which assume that people are independent and share one FPR.
A random order makes both true by design.
We therefore repeated the runs with one survey location tested after another, using the groups of about 40 people that NHANES publishes to represent its locations.

The same survey is used in our study of updating laboratory limits [@updatelimits], and the same brain scans in our study of calibrating brain charts [@calibratecharts], so the three are not independent.
This study analyzed only de-identified data that are already public.

## 3 Results

### 3.1 Sample size requirements

With a fixed number of people, at least 164 are needed to detect an FPR of 10% with 80% power (Figure 1), and 294 with 95% power (Table 1, Supplementary Table S1).
A sequential procedure reaches 80% power with 96 people on average.
Single runs vary, however, and the middle 80% of them require about 30 to 190 people.
Larger errors require fewer people, down to 26 at an FPR of 20% with a fixed size and 15 on average with a sequential procedure (Supplementary Figure S1a).
Intervals that are too wide also require large samples.
Even if no one falls outside, no fixed-size procedure based on the count reaches 80% power with fewer than 55 people.

The 20-person procedure tests 20 people in one round, or up to 40 in two, whatever the error, so its power depends on the FPR (Supplementary Figure S1b).
It rejects an interval with an FPR of 10% 13.4% of the time with two rounds and 32.3% with one (Figure 1).
Two rounds often stop at 20 people, and the procedure tests 26 people on average at an FPR of 10%, and 28 at 20%.
The single round has higher power but more false rejections, rejecting 7.5% of correct intervals against 0.8% with two rounds.
A more powerful procedure of the same size would offer little improvement: the best one detects an FPR of 10% only 24% of the time with 20 people and 38% with 40.

**Table 1. Sample sizes for verifying a 95% interval, by the false positive rate (FPR) to be detected.** Both procedures have 80% power and are built for the FPR shown. The last column shows how often the 20-person procedure, with two rounds, rejects such an interval. Supplementary Table S1 gives more rates and procedures.

| FPR to detect | Fixed sample size | Sequential, average | Rejected by the 20-person procedure |
|---|---|---|---|
| 2.5% | 359 | 243 | 0.0% |
| 7.5% | 565 | 338 | 4.6% |
| **10%** | **164** | **96** | **13.4%** |
| 15% | 50 | 28 | 42.3% |
| 20% | 26 | 15 | 70.7% |

![**Figure 1. Probability of detecting a doubled false positive rate (FPR), by the number of people tested.** The interval has an FPR of 10% at the new setting instead of 5%. The blue curve is the best procedure of each fixed size, and the orange curve is the sequential procedure, shown by its average size. Its probability counts runs of every length. Filled dots mark the sizes with 80% power. Open circles are the CLSI 20-person procedure. With one round it tests 20 people, and it lies above the fixed-size curve only because it rejects 7.5% of correct intervals, against at most 5% for the other procedures. With two rounds it often stops at 20 people, and the circle is its average of 26. Bars show how much the number of people varies between single runs, and not the uncertainty of an average: the middle 80% of runs for the sequential procedure, and the range of 20 to 40 for the CLSI procedure with two rounds.](figures/fig1-sample-size.png)

### 3.2 False positive rates of transferred blood test intervals

None of the 76 intervals transferred within one laboratory, on the same make of analyzer, had doubled its FPR (Figure 2).
After the change of laboratory and make of analyzer, 11 of 38 had (Figure 2b).
They covered 6 of the 19 analytes: alanine and aspartate aminotransferase, albumin, bicarbonate, lactate dehydrogenase and sodium (Supplementary Table S2).
Another 9 of the 114 had halved their FPR, 7 of them without a change of laboratory, and the 20-person procedure would almost never reject these.

Deviations from 5% were also larger after that change, with a median of 2.6 percentage points against 0.8 in the step before (p = 0.001), which supports our second hypothesis.
It was also supported without people who took prescription medicines and without survey weights.

For example, the lactate dehydrogenase interval for women was 88-178 U/L before the change.
Afterward, 18.3% of healthy women fell outside it, nearly all of them above.
The 20-person procedure would reject this interval 62% of the time.

Converting the limits with the published equations corrected most of the intervals for which equations existed.
These were 8 of the 11 doubled intervals, and after conversion 6 had an FPR shown to be below 10%, 1 was still doubled and 1 was undecided.
The other 3, for bicarbonate and sodium, had no equation because NHANES recommends no adjustment for them.
Conversion could also increase error: in the last step, where no interval had doubled, it raised the FPR for alanine aminotransferase in women from 6.4% to 15.3%.
This analyte is reported in whole numbers, and conversion moved its lower limit from 8 to 9.2, past two common values.

![**Figure 2. False positive rates of transferred blood test intervals.** Each interval was transferred from one survey cycle to the next: (a) from 2013-2014 to 2015-2016, (b) from 2015-2016 to 2017-2018 and (c) from 2017-2018 to August 2021-August 2023. Bars are 95% confidence intervals. The solid line is the 5% target and the dotted line is double the target. Colors show the intervals that had doubled or halved their rate, as defined in Section 2.6.](figures/fig2-blood-tests.png)

### 3.3 False positive rates of transferred brain chart intervals

At a new site, 9 of 21 brain chart intervals had doubled their FPR, at 5 of the 7 sites (Figure 3, Supplementary Table S3).
Four had an FPR shown to be below 10%, and 8 were undecided.

![**Figure 3. False positive rates of transferred brain chart intervals.** Each row is an imaging site that was left out of the chart, with the number of people within the chart's age limits. Bars are 95% confidence intervals. The solid line is the 5% target and the dotted line is double the target.](figures/fig3-brain-charts.png)

### 3.4 Verification of the intervals that had doubled their false positive rate

With two rounds, the 20-person procedure would reject the doubled blood test intervals 52% of the time on average, and the doubled brain charts 40% of the time (Figure 4b, Supplementary Table S4).
With one round, it would reject 66% and 56%.
It rarely rejected intervals with an FPR shown to be below 10%: 0.9% of the time for blood tests and 0.4% for brain charts with two rounds, and 7% and 3% with one.

For blood tests, the best fixed-size procedure needs a median of 40 people (CI 29-54).
This is exactly the most that the 20-person procedure ever tests, so our first hypothesis was inconclusive (Figure 4a).
It stayed inconclusive without people who took prescription medicines (47, CI 28-56) and without survey weights (70, CI 40-113).
Intervals that had not doubled would require far more people (Supplementary Table S5).

For brain charts, the median was 61 people (CI 46-124), which supports our third hypothesis, but this rests on three choices.
With generalized gamma charts the median was 60 (CI 30-86), and with each study's part of a shared site number treated as its own site, an analysis that was not planned, it was 62 (CI 35-118).
Both are inconclusive.
Exactly 5 sites had a doubled interval, the fewest that the hypothesis allowed, and one of them was a site with 50 people left after the age limits.
If the minimum of 100 people applied after the age limits, that site would drop out and the hypothesis could not be tested.

![**Figure 4. Sample size and power for the intervals that had doubled their false positive rate (FPR).** Each dot is one interval, 11 for blood tests and 9 for brain charts. (a) Healthy individuals required by each procedure, with 80% power unless stated. Sequential sizes are averages, and the sequential procedure with no FPR specified also stops when it verifies the interval. Numbers on the right are medians. (b) Probability of rejecting each interval. Numbers on the right are means.](figures/fig4-doubled-intervals.png)

### 3.5 Sequential procedures

If the incorrect FPR is specified beforehand, a sequential procedure needs about 40% fewer people on average (Figure 1): 96 instead of 164 when the FPR is 10%, and 82 when the interval is correct.
For the doubled intervals, the medians were 24 instead of 40 for blood tests and 34 instead of 61 for brain charts (Figure 4a).
These are averages, and at an FPR of 10% about 1 run in 7 requires more people than the fixed-size procedure.
For an FPR between the two rates the average is higher, up to 121 people at 7.5%.

If no FPR is specified, the procedure can both reject and verify, and it verified a correct interval 99% of the time after an average of 215 people.
However, it no longer reduces the sample size.
For the doubled intervals it needed a median of 63 people instead of 55 for blood tests and 88 instead of 79 for brain charts, and it had at least a 97% chance of rejecting each one, against 80% for the fixed-size procedure.
The comparison with fixed-size procedures on the real intervals is exploratory.

When real people were tested in random order, the procedure behaved as calculated (Figure 5, exploratory).
Built to detect an FPR of 10%, it tested 42 people on average, as calculated (medians over the 11 intervals).
The middle 80% of runs tested 16 to 73 people, against 16 to 75 calculated.
Built for each interval's own FPR, it tested 24 people, also as calculated (Supplementary Figure S3).
The averages had to be close, because the same people gave the FPR.
What the runs confirm is how much the number of people varies.

Testing one location after another made the decision less certain.
The procedure built for an FPR of 10% then rejected these intervals in a median of 96% of runs, against 99% in random order.
The difference was largest for sodium and bicarbonate, which it rejected in 79% to 81% of runs, against more than 99%.
For these analytes the FPR differed between locations, and a run depends mostly on the first one or two.

![**Figure 5. The sequential procedure run on real people (exploratory).** Healthy NHANES participants were tested one at a time, 20,000 times for each blood test interval that had doubled its false positive rate (FPR), with the procedure built to detect an FPR of 10%. The estimated FPR of each interval is in brackets. (a) Average number of people tested, with bars for the middle 80% of runs. (b) Percentage of runs that rejected the interval. The dotted line is 80%, the power for which the procedure was built at an FPR of 10%. The calculated values assume that people are independent and share one FPR.](figures/fig5-real-people.png)

### 3.6 Failures at one end of the interval

Each end of a correct interval has 2.5% of healthy individuals beyond it.
In 9 of the 114 blood test intervals and 5 of the 21 brain charts, one end had clearly doubled this rate although the total had not doubled (8 with generalized gamma charts; Supplementary Figure S2).
Distinguishing 5% from 2.5% at one end requires at least 336 people if the end is specified in advance, and 423 if both are tested.

In an exploratory analysis, detecting the failed end of these intervals took a median of 217 people for blood tests and 127 for brain charts when both ends were tested (Supplementary Table S6).

## 4 Discussion

We determined the sample sizes required to verify a transferred reference interval by counting the healthy individuals outside it.
Detecting an FPR of 10% requires at least 164 people with a fixed-size procedure and an average of 96 with a sequential one.
Many errors in practice were larger than that and could be detected with smaller samples: 40 people would give the best procedure 80% power for 6 of the 11 incorrect blood test intervals but only 2 of the 9 incorrect brain charts.
The 20-person procedure would have rejected about half of these intervals with two rounds, and about 6 in 10 with one.
Its power is limited by the number of people and not by the rule for judging the count, so a larger sample is the way to improve it.

These results extend earlier work on the low power of the 20-person procedure [@goossens2014; @beck2026; @hoffmann2026], and at an FPR of 20% our calculation gives the same rejection rate of 71% as earlier simulations [@beck2026].
What we add is the smallest sample that counting allows, and evidence on the size of the errors in transferred intervals.
The bound is a standard result about binomial counts, applied to this question.
Appendix A of the CLSI guideline (EP28-A3c) also covers how well statistical tests detect an incorrect interval [@clsi2010].
We have not read that appendix, because only an excerpt of the guideline is public, so part of our calculation may already be there.

Within one laboratory, no blood test interval doubled its FPR from one survey cycle to the next, even with a newer analyzer, although some became too wide.
Doubling came with a new laboratory and make of analyzer, and with new imaging sites.
These changes are known in advance, so laboratories and imaging sites can plan verification around them.

In every doubled interval, most people outside were at one end, as they would be if the whole distribution had shifted.
A procedure that uses the measured values can detect a shift with far fewer people.
For a normal measure with a known mean and standard deviation, a shift that raises the FPR to 10% can be detected with 83% power in 20 people.
Such a procedure needs more than the two limits that laboratories usually transfer, and one designed for shifts can miss other changes.
We did not test it on real intervals.

We suggest the following for laboratories and imaging sites.

- **Choose the sample size from the smallest error that matters** (Table 1). Without randomization, testing 191 people and rejecting the interval when 16 or more fall outside has 80% power for an FPR of 10%.
- **Consider sequential testing where it is practical.** The same comparison then requires about 80 to 120 people on average, and sometimes many more. Supplementary Section S2 gives the rule. People should come from several locations, because testing one location after another made the decision less certain.
- **Prioritize verification after a change of laboratory, analyzer make or imaging site.** Convert the limits if a comparison between the two methods is available, and verify the converted interval too, above all for analytes reported in coarse units.
- **Treat the 20-person procedure as a screen for large errors only.** With two rounds it rejects 13% of intervals with an FPR of 10%. A rejection is informative, because fewer than 1% of correct intervals are rejected.

Alternatives exist when few healthy individuals are available.
Procedures that use routine patient results need no healthy volunteers and can reject intervals that are too wide [@beck2026; @hoffmann2026].
Calibration moves the interval toward local people whether or not it was incorrect, and we study how many people that takes in companion papers [@updatelimits; @calibratecharts].

There are several limitations.
First, all 11 doubled blood test intervals come from one change of laboratory and cover 6 analytes, and another change could look different.
Second, we treated each estimated FPR as the true one.
Intervals classed as doubled probably include some whose FPR was overestimated, so the number of people needed may be larger than we report.
Third, the calculated sample sizes assume independent people, and some intervals were rejected less often when real people were tested one location after another.
We ran this only for the doubled blood test intervals.
Fourth, the brain chart result rests on 5 of only 7 imaging sites, the fewest that the hypothesis allowed, and depended on the choices described above.
Fifth, an interval can be incorrect for a subgroup, such as an age range, while its overall FPR is 5%, and we did not study this.
Sixth, we judged one interval at a time, while a laboratory verifies many.
How red flags add up over a whole panel of tests is the subject of a separate plan [@panelplan].

Altogether, reference intervals can be verified by counting local healthy individuals outside them, provided that the sample size matches the error that matters.
A laboratory or imaging site that wants to rule out a doubled FPR in this way should plan for 200 to 300 people, or for fewer on average with a sequential procedure.
A sample of 20 can detect large errors, but an interval that is not rejected may still be incorrect.

## Data and Code Availability

NHANES data are openly available from the National Center for Health Statistics at https://wwwn.cdc.gov/nchs/nhanes/.
OpenBHB is openly available at https://huggingface.co/datasets/benoit-dufumier/openBHB under CC BY-NC-SA 3.0 and the terms of its source studies.
The [pre-registration](https://github.com/sci-commons/public-test/blob/main/projects/mmx76/P-0007-verify-reference-interval/PREREGISTRATION.md) (P-0007), its amendment, the analysis code and summary tables are in the folder projects/mmx76/P-0007-verify-reference-interval at https://github.com/sci-commons/public-test.
No data from individual people are shared.
Figures and tables with brain chart results derive from OpenBHB and carry its license, and the Open Access Data Use Terms of the Brain Genomics Superstruct Project also apply to them.

## Use of AI

An AI system (Claude) wrote the plan, code, analyses, figures and this text at the direction of a person.
That person chose the question, the comparison of 5% with 10%, its extension to other rates and to sequential tests, the two datasets and the chart types.
They also decided that charts should have random site effects, approved the plan before the data were opened, and asked for the results at each end and for the runs on real people.
Separate code recomputed the sample sizes and the blood test results, and other software refitted the brain charts (Supplementary Section S1).
The CLSI documents were read only in the publisher's public excerpts, without Appendix A of EP28-A3c, and the review by Hoffmann and colleagues only as its abstract.
No person has yet verified the numbers.

## Acknowledgements

Data were provided in part by the Brain Genomics Superstruct Project of Harvard University and the Massachusetts General Hospital, (Principal Investigators: Randy Buckner, Joshua Roffman, and Jordan Smoller), with support from the Center for Brain Science Neuroinformatics Research Group, the Athinoula A. Martinos Center for Biomedical Imaging, and the Center for Human Genetic Research.
20 individual investigators at Harvard and MGH generously contributed data to the overall project [@holmes2015].

## Appendix A. Derivation of the sample size bounds

Let $P$ be the population in which the interval is correct, so that a proportion $p_0 = 5\%$ falls outside.
For another rate $p_1$, let $Q$ be the population that draws from the part of $P$ outside the interval with probability $p_1$ and from the part inside it otherwise.
$Q$ has an FPR of $p_1$, and differs from $P$ in nothing else.

**Sufficiency of the count.** The density of $Q$ relative to $P$ is $p_1/p_0$ outside the interval and $(1-p_1)/(1-p_0)$ inside it.
For $n$ independent people with $S$ outside, the likelihood ratio is therefore

$$
L_n = \left(\frac{p_1}{p_0}\right)^{S} \left(\frac{1-p_1}{1-p_0}\right)^{n-S},
$$

which depends on the measured values only through $S$.

**Fixed size.** Take any procedure that rejects a correct interval at most 5% of the time, whatever it does with the measured values.
It is a test of $P$ against $Q$ at the 5% level, so by the Neyman-Pearson lemma its power against $Q$ is at most that of the test that rejects for extreme values of $L_n$, and hence of $S$.
This is the best fixed-size procedure of Section 2.2, with $S$ binomial.
A procedure that detects every population with an FPR of $p_1$ must detect $Q$, and so needs at least as many people.
A procedure that detects only some of them, such as a shift of the whole distribution, can need fewer.

**Sequential.** Let a sequential procedure stop after $N$ people, reject a correct interval with probability at most $\alpha$ and accept $Q$ with probability at most $\beta$, where $\alpha + \beta < 1$.
Write $\mathrm{kl}(a,b) = a\log(a/b) + (1-a)\log\{(1-a)/(1-b)\}$.
By Wald's identity the average of $\log L_N$ under $Q$ is $E_Q[N]\,\mathrm{kl}(p_1,p_0)$, and it is at least the divergence between the two distributions of the final decision, so

$$
E_{Q}[N] \ge \frac{\mathrm{kl}(1-\beta,\,\alpha)}{\mathrm{kl}(p_1,\,p_0)}
\qquad \text{and} \qquad
E_{P}[N] \ge \frac{\mathrm{kl}(\alpha,\,1-\beta)}{\mathrm{kl}(p_0,\,p_1)}.
$$

For $p_1 = 10\%$, $\alpha = 5\%$ and $\beta = 20\%$, these floors are 92 people if the interval is incorrect and 80 if it is correct.
The sequential procedure in Table 1 needs 96 and 82, and the best limits we found need 93 and 81.
A procedure that specifies no rate and is certain to reject an incorrect interval in the end has $\beta = 0$, and the first floor becomes $\log(1/\alpha)/\mathrm{kl}(p_1,p_0)$, or 145 people at 10% [@agrawal2025].
No single procedure reaches this floor at every rate close to 5% [@agrawal2025], and ours needs 233.

## Supplementary Material

### S1. Verification of the numerical results

Separate code in R rebuilt the blood test results from the public survey files.
Separate code in Python later did the same, and also rebuilt the results without people taking medicines, without weights and after conversion, with the conversion equations read from the survey's web pages.
Both matched all 114 FPRs, their classes and the verdicts on the first two hypotheses.
After conversion only 2 analytes still had a doubled interval, too few to test the first hypothesis there.

The fixed sample sizes and rejection rates in Table 1 and Supplementary Table S1 were recomputed with separate code and matched exactly.
Simulations of 20,000 runs at five of the rates agreed with the averages of the sequential procedure with no FPR specified, and with its results for a correct interval.
The averages of the sequential procedure with a specified FPR depend slightly on how finely its limits are searched.
A finer search lowered them by at most 4 people, to 93 at an FPR of 10% and 334 at 7.5%, and the registered plan, which used a coarser one, gave values up to 5 people away from those here.

The runs on real people were repeated 3,000 times with separate code, for the procedure built to detect an FPR of 10%.
The averages agreed within 3%, and the percentages of runs that rejected the interval within 2 percentage points.

The brain charts were refitted with the original *gamlss* software.
The median number of people needed was 67 (CI 43-108), with the same verdict, and 18 of the 21 intervals fell in the same class.

### S2. Decision rules for laboratories

**Fixed size.** In practice, the decision would not be randomized.
Without randomization, power rises and falls as people are added.
For an FPR of 10%, it first reaches 80% at 169 people, rejecting when 14 or more fall outside, and stays above 80% from 191 people, rejecting when 16 or more do.

**Sequential.** To distinguish an FPR of 10% from 5%, count the people outside, $S$, after each person $n$.
Reject the interval as soon as $S \ge 3.48 + 0.0724\,n$, and accept it as soon as $S \le 0.0724\,n - 2.07$.
The earliest possible decisions are to reject after 4 people with 4 outside, and to accept after 29 with none.
This rule rejects a correct interval 4.7% of the time and one with an FPR of 10% 80.2% of the time, after an average of 82 and 96 people.
About 1 run in 5 requires more than 112 people for a correct interval, and more than 141 for one with an FPR of 10%.

### S3. Supplementary figures and tables

![**Figure S1. Sample size and power over the full range of false positive rates (FPR).** (a) Healthy individuals required for 80% power by a fixed-size procedure and two sequential ones, for which averages are shown. The gray band is the number that the 20-person procedure tests, not the number required for 80% power. (b) Probability of rejecting the interval, for the fixed-size and sequential procedures built to detect an FPR of 10% and for the CLSI 20-person procedure. Each curve is a single procedure, and the probability for the sequential one counts runs of every length. Solid vertical lines are the FPR of a correct interval (5%), and the dotted vertical line is double that.](figures/figS1-all-rates.png)

![**Figure S2. False positive rates at the two ends of each interval.** Each dot is one interval. Solid lines are the target of 2.5% at each end, and dotted lines are double the target.](figures/figS2-two-ends.png)

![**Figure S3. The sequential procedure run on real people, built for each interval's own false positive rate (exploratory).** As Figure 5, but the procedure was built to detect the FPR in brackets, as in Figure 4 and Table S4.](figures/figS3-real-people-own-rate.png)

**Table S1. Sample sizes required to distinguish a false positive rate (FPR) of 5% from other rates.** Sequential columns give averages when the FPR is the one shown. "Specified" means that the procedure is built for that FPR beforehand. Power is 80% unless stated, and the sequential procedure with no FPR specified runs here until it rejects. The last two columns show how often the 20-person procedure rejects the interval.

| True FPR | Fixed, specified | Fixed, specified, 95% power | Fixed, not specified | Sequential, specified | Sequential, not specified | 20-person procedure, two rounds | 20-person procedure, one round |
|---|---|---|---|---|---|---|---|
| 1% | 113 | 175 | 135 | 80 | 160 | 0.0% | 0.1% |
| 2.5% | 359 | 611 | 454 | 243 | 498 | 0.0% | 1.3% |
| 7.5% | 565 | 1,007 | 725 | 338 | 837 | 4.6% | 18.6% |
| **10%** | **164** | **294** | **211** | **96** | **233** | **13.4%** | **32.3%** |
| 12.5% | 80 | 148 | 106 | 46 | 118 | 26.7% | 46.5% |
| 15% | 50 | 92 | 66 | 28 | 75 | 42.3% | 59.5% |
| 20% | 26 | 49 | 37 | 15 | 42 | 70.7% | 79.4% |

**Table S2. Blood test intervals that had doubled their FPR.** All were transferred from 2015-2016 for 2017-2018. Brackets hold 95% confidence intervals. Limits are in the units NHANES reports: U/L for the enzymes, g/dL for albumin and mmol/L for bicarbonate and sodium. People needed are for the best fixed-size procedure with 80% power.

| Analyte | Sex | Interval | FPR | People needed | Rejected by the 20-person procedure, two rounds |
|---|---|---|---|---|---|
| Alanine aminotransferase | Women | 10-50 | 11.4% (9.1-14.1) | 105 | 21% |
| Alanine aminotransferase | Men | 14-73 | 14.4% (11.4-17.8) | 54 | 38% |
| Albumin | Women | 3.8-4.9 | 15.9% (12.0-20.4) | 44 | 48% |
| Albumin | Men | 4-5.1 | 17.0% (11.7-23.5) | 38 | 55% |
| Aspartate aminotransferase | Women | 15-42 | 22.4% (18.7-26.4) | 22 | 80% |
| Aspartate aminotransferase | Men | 17-54 | 16.0% (12.3-20.1) | 44 | 48% |
| Bicarbonate | Men | 20-28 | 16.2% (10.2-23.9) | 40 | 50% |
| Lactate dehydrogenase | Women | 88-178 | 18.3% (14.9-22.1) | 33 | 62% |
| Lactate dehydrogenase | Men | 89-181 | 13.8% (9.9-18.4) | 63 | 34% |
| Sodium | Women | 135-142 | 18.7% (11.2-28.6) | 29 | 64% |
| Sodium | Men | 135-142 | 21.0% (12.9-31.3) | 24 | 75% |

**Table S3. Brain chart intervals at each site.** Box-Cox t charts. Site numbers are those of OpenBHB, and people are those within the chart's age limits. Brackets hold 95% confidence intervals. An interval is close enough if its upper confidence limit is below 10%, and undecided if it is neither that nor doubled.

| Site | Measure | People | FPR (95% CI) | Class | People needed |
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

**Table S4. Sample size requirements and probabilities of rejection for the intervals that had doubled their FPR.** Values are medians with ranges, except the last two rows, which are averages. The fixed-size procedures have 80% power unless stated. The sequential procedure with no FPR specified also stops when it verifies the interval. FPR, false positive rate.

| | Blood tests | Brain charts |
|---|---|---|
| Doubled intervals | 11 of 114 | 9 of 21 |
| Estimated FPR | 16.2% (11.4-22.4) | 14.0% (10.6-24.0) |
| People needed, fixed, FPR specified | 40 (22-105) | 61 (17-135) |
| People needed, fixed, FPR specified, 95% power | 77 (38-188) | 108 (34-243) |
| People needed, fixed, FPR not specified | 55 (29-136) | 79 (26-176) |
| Average people needed, sequential, FPR specified | 24 (11-61) | 34 (10-77) |
| Average people needed, sequential, FPR not specified | 63 (34-148) | 88 (30-186) |
| Rejected by the 20-person procedure, two rounds | 52% | 40% |
| Rejected by the 20-person procedure, one round | 66% | 56% |

**Table S5. Sample sizes required to detect the error, by class of interval.** Medians with ranges, for the best fixed-size procedure with 80% power. An interval with an FPR close to 5% has nothing to detect, so some have no limit.

| Class | Blood tests: intervals | Blood tests: people | Brain charts: intervals | Brain charts: people |
|---|---|---|---|---|
| Doubled | 11 | 40 (22-105) | 9 | 61 (17-135) |
| Halved | 9 | 231 (119-330) | 0 |  |
| Undecided | 5 | 240 (167-433) | 8 | 307 (92-2,839) |
| Close enough | 89 | 2,471 (363-no limit) | 4 | 455 (160-7,493) |

**Table S6. Sample sizes required to detect a failure at one end of an interval (exploratory).** Medians with ranges, for the best fixed-size procedure with 80% power.

| | Intervals | End known beforehand | Both ends checked |
|---|---|---|---|
| Blood tests, total also doubled | 11 | 24 (14-58) | 29 (19-75) |
| Blood tests, one end only | 9 | 176 (70-304) | 217 (85-385) |
| Brain charts, total also doubled | 9 | 37 (12-80) | 44 (15-104) |
| Brain charts, one end only | 5 | 100 (40-186) | 127 (47-237) |

## References
