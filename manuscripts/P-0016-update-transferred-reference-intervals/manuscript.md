# Continual updating of transferred reference intervals with local samples: evaluation in a national health survey

*Written by AI (Claude); see Use of AI.*
*Items in square brackets are left for the people who submit it.*

*Pre-registration: [P-0016](https://github.com/sci-commons/public-test/blob/main/projects/mmx76/P-0016-update-lab-limits/PREREGISTRATION.md), with [one amendment](https://github.com/sci-commons/public-test/blob/main/projects/mmx76/P-0016-update-lab-limits/AMENDMENT-2026-12-22.md). Related: [P-0007](https://github.com/sci-commons/public-test/blob/main/projects/mmx76/P-0007-verify-reference-interval/PREREGISTRATION.md), [P-0008](https://github.com/sci-commons/public-test/blob/main/projects/mmx76/P-0008-calibrate-brain-chart/PREREGISTRATION.md), [P-0012](https://github.com/sci-commons/public-test/blob/main/projects/mmx76/P-0012-panel-false-alarms/PREREGISTRATION.md). (Temporary note, to move into its own section before submission.)*

## Abstract

Most laboratories adopt their reference intervals from elsewhere and keep them for years, although analyzers and populations change.
An interval can instead be updated with every new local sample, but there is little evidence on how to do this safely.
Here, we evaluated continual updating of transferred 95% reference intervals in three settings: after a change of analyzer, while nothing changes, and when some samples come from unhealthy people.
We took age-specific intervals for 19 blood tests from one cycle of a United States health survey, and followed them as people were drawn one at a time from the next three cycles, which include a change of laboratory and analyzer.
Updating began after 20 local samples, moved each limit to fit them by conformal prediction, and started afresh when a monitor detected a change.
A correct interval has a false positive rate (FPR) of 5%, and we called a rate above 10% a problem.
After the change, the average FPR of updated intervals was above 10% for only 0.5% of the samples, against 34% for intervals that were never updated, and every test was back at 10% or less within 22 healthy samples.
While nothing changed, updating did little harm to a single laboratory.
Updating depends on samples from healthy people.
When one sample in five came from an unhealthy person, updated intervals flagged fewer unhealthy people, 6.4% against 7.8%, and leaving out the people whom the interval flagged made it far too narrow.
We recommend that laboratories update their intervals continually with samples from people known to be healthy, and keep them fixed when only unscreened patient samples are available.

**Keywords:** reference intervals; transference; false positive rate; analyzer change; conformal prediction; change detection; laboratory medicine

## 1 Introduction

A reference interval is the range expected to hold the central 95% of healthy people, and most laboratory results are read against one.
Few laboratories can establish their own, so most adopt, or transfer, intervals from manufacturers, publications or multicenter studies [@ozarda2019].
A correct interval has a false positive rate (FPR) of 5%, meaning that 5% of healthy people fall outside it.

However, an interval that was once correct may not stay correct.
When one hospital laboratory changed its analyzers in 2022 and adopted the new manufacturer's intervals, more results than expected were flagged for some tests, and it had to calculate its own [@martinriera2026].
The standard for medical laboratories, ISO 15189, asks that intervals be reviewed periodically [@diazgarzon2026], but there is no agreement on how often [@ozarda2019].
Between reviews, a wrong interval stays in use.

Laboratories already watch their results as they arrive.
Patient-based quality control follows the mean or median of patient results to detect analytical errors [@badrick2019], and the share of results flagged can be tracked in the same way [@thienpont2018; @xiang2026].
These tools warn that something has moved, but they leave the interval as it was.
Indirect methods estimate a new interval from routine patient results, usually from one large batch [@jones2019; @ammer2021].
Clinical prediction models face the same problem, and detecting when their calibration drifts has been proposed as the trigger for updating them [@davis2020].

The statistical tools for updating an interval exist.
Conformal prediction adjusts the limits of an interval so that they hold for new people from the same population, without assuming a distribution [@romano2019].
ReForm uses it to move a transferred interval to a new site with one fixed set of local samples, and its authors note that the samples could stop being representative if data collection changes during a study [@chen2026].
Other work adapts conformal prediction to data that change over time [@gibbs2021; @han2024; @liang2026], or asks what happens when some samples come from another population [@clarkson2024].
To our knowledge, no study has followed the FPR of a population reference interval that updates itself sample by sample.
Personalized intervals, which use one person's own earlier results [@roys2025], answer a different question.

Here, we asked whether a transferred reference interval should keep updating as local samples arrive.
We used 19 blood tests from a survey that changed its laboratory and analyzer, and compared an updated interval with one that was never updated in three settings: after the change, while nothing changed, and with unhealthy people among the samples.
We found that updating with healthy samples corrected the interval quickly after the change and did little harm before it.
When some samples came from unhealthy people, however, updating hid part of their disease.

## 2 Methods

### 2.1 Updating an interval

Let $L(x)$ and $U(x)$ be the transferred limits for a person of age and sex $x$, and let $y_1, \dots, y_n$ be the local samples in use.

**Moving the transferred interval.**
Our main method keeps the shape of the transferred limits over age and moves each one by a constant, as in ReForm [@chen2026].
The residuals of the local samples are

$$
e_i^{L} = L(x_i) - y_i, \qquad e_i^{U} = y_i - U(x_i)
$$

and each limit moves outward by the $k$-th smallest of its own residuals, or inward if that residual is negative, where

$$
k = \min\left(\left\lceil 0.975\,(n+1) \right\rceil,\ n\right)
$$

This is conformalized quantile regression with a separate correction for each limit [@romano2019].
For a continuous measure in a stable population, its average FPR is at most 5% from 39 samples on, however often the limits have been updated, although this no longer holds exactly after a false alarm of the monitor described below.
With fewer samples each limit rests on the most extreme one, and the average FPR is $2/(n+1)$, or 9.5% with 20 samples, as a companion study of brain charts with few local controls also describes [@calibratecharts].
We therefore kept the transferred interval until 20 local samples had arrived.

**Refitting the interval.**
For comparison, we also estimated the interval again from the local samples alone, by quantile regression on age.
This learns the site's own age pattern, but has more to estimate.

**Three rules for which samples to use.**
The first rule uses every local sample so far.
The second uses only the last 79, the size recommended for ReForm (80) less one, at which the average FPR is exactly 5%.
The third starts afresh after a change, and uses every sample since the last change that a monitor detected.
Unless stated otherwise, *updating* means moving the transferred interval under this third rule.

**The monitor.**
Each new sample is ranked among the samples in use by its position within the transferred limits.
While nothing changes, this rank is uniform whatever the distribution of the measure, which is the basis of conformal tests for a change [@vovk2021].
We compared the rank with four patterns that a change would leave: values that move up, move down, spread out or draw together.
The evidence for each pattern was updated after every sample with a Shiryaev-Roberts recursion, and the alarm sounded when the average of the four reached 1,000.
While nothing changes, the average wait for a false alarm is then at least 1,000 samples [@shin2023].
At an alarm, the change was dated to the point where the evidence for the leading pattern began, and earlier samples were dropped, except that the last 20 were always used.

### 2.2 Blood tests

The National Health and Nutrition Examination Survey (NHANES) measures the same biochemistry profile in a new national sample in each cycle.
We used the cycles 2013-2014, 2015-2016, 2017-2018 and August 2021-August 2023.
In 2017-2018 the laboratory changed and the analyzers went from Beckman Coulter to Roche [@biopro2017], and in 2021-2023 the same laboratory used a newer Roche analyzer [@biopro2021].

We studied 19 blood tests, listed in Table S1, in women and men separately.
Healthy people were adults aged 20-79 who were not pregnant, reported no diabetes, cardiovascular, lung, kidney or current liver disease or cancer, and rated their health as good or better.
There were 1,005 to 1,671 of them for each blood test, sex and cycle.
Unhealthy people were the other adults of the same ages, without pregnant women, and there were 719 to 1,147 of them.
No blood test was used to define health.

The transferred limits were the 2.5% and 97.5% limits in healthy people in 2013-2014.
We fitted them by survey-weighted quantile regression [@wei2006] on a natural cubic spline of age with two degrees of freedom.

### 2.3 Streams of samples

NHANES does not release the date of each visit, so the order of the cycles is real and the order of people within a cycle is not.
We treated each cycle's survey-weighted distribution as the truth for that period, and drew people from it at random, one at a time, with replacement.
This also let us calculate the FPR of the interval in use exactly after every sample.
Each stream was drawn 2,000 times for each blood test and sex, or 200 to 500 times where limits were refitted.

- **After a change:** 200 healthy people from 2015-2016, then 500 from 2017-2018 and 500 from 2021-2023.
- **No change:** 500 healthy people from 2015-2016.
- **Unhealthy people among the samples:** the same, with 20% of the samples from unhealthy people in that cycle. We also used 5%, 10% and 50%.

### 2.4 Outcomes and tests

The FPR counts healthy people outside either limit.
The target was 5%, and we called a rate above 10%, double the target, a problem.
Doubling is a judgment, although the usual check of a transferred interval also accepts it when up to 2 of 20 healthy people fall outside [@ozarda2019].
We report two kinds of FPR.
The average over streams shows how a method does in general, and the FPR of a single stream shows what one laboratory would get from its own samples.

We tested one hypothesis for each setting.

1. **After the change,** the average FPR is above 10% for a smaller share of the 1,000 samples with updating than without.
2. **While nothing changes,** a single stream's FPR is above 10% for at most 5 percentage points more of the 500 samples with updating than without.
3. **With 20% unhealthy samples,** after 500 samples, updating flags a smaller share of unhealthy people than never updating.

Each difference was averaged over women and men, and tested over the 19 blood tests with a one-sided Wilcoxon signed-rank test, at a level of 0.04 for the first two hypotheses and 0.01 for the third.
Confidence intervals (CI) are 95% percentile intervals from 10,000 bootstrap samples of the blood tests.
Results of the same people on different tests are correlated, so the p-values are approximate.
Comparisons between ways of updating were planned as estimates, without a test.

We added one exploratory calculation, which was not in the plan: how many samples a single laboratory needs for a dependable interval.
While nothing changes, the FPR of a transferred interval moved to fit $n$ healthy samples of a continuous measure follows a beta distribution with parameters $2r$ and $n+1-2r$, where $r = n+1-k$, as the probability outside two order statistics does.
From this we took the share of laboratories whose FPR would be above 10%.

### 2.5 Simulated samples

We simulated streams in which the transferred interval is exactly right at the start and the size of each change is known.
Values were normal, or normal or skewed around a line in age and sex, and each case was run 10,000 times, or 2,000 times where limits were refitted or the transferred interval had the wrong shape over age.
The main change moved everyone's value up, so that 20% of healthy people fell outside the transferred interval, after 200 samples.
In the simulated setting with unhealthy people, their values were 2 standard deviations (SD) higher.

### 2.6 Brain scans

To see one real stream in its real order, we used the IXI dataset of healthy adults scanned at London hospitals [@ixi], with FreeSurfer tables from the R package *brainnet* [@brainnet].
The measures were the thickness, surface area and gray matter volume of 68 cortical regions [@desikan2006], 204 in all.
Quantile regression on age and sex in the first 156 people scanned at Guy's Hospital gave the starting intervals.
The next 157 people there, and then 180 at Hammersmith Hospital on a different scanner, were judged one at a time in order of scan date.
We report the share of measurements outside the interval, as a description without a test.

### 2.7 Registration and ethics

The study was pre-registered before any data were opened for it, with these hypotheses, tests and rules for recommendations.
It was not fully blind.
The same NHANES cycles had been analyzed for a companion study of how to verify an interval [@verifyintervals], whose results were not known to those who set the hypotheses, and theory already suggested that the third would hold.
An earlier, unshared simulation of ours informed the design of the monitor, and the IXI scans are part of a restricted collection that we had used before.
One amendment corrected the code after a first run, because rounding errors had placed some people whose value equaled a limit outside it.
All three conclusions were the same before and after.
This study analyzed only de-identified data that are already public.
[Ethics statement for the submitting institution.]

## 3 Results

### 3.1 False positive rates after a change of analyzer

In 2015-2016, with the same laboratory as when they were made, the transferred intervals had an average FPR of 5.4%.
After the change of laboratory and analyzer it was 9.4%, and with the newer analyzer 9.0% (Figure 1a).
The averages hide large differences between tests.
For 7 of the 19 the FPR rose above 10% in at least one of the two later cycles, up to 26.9% for chloride and 24.7% for lactate dehydrogenase (Table S1).
Three more rose above 10% in one sex only.

Intervals that were never updated had an average FPR above 10% for 34.2% of the samples after the change, against 0.5% with updating (Table 1).
The difference was 33.7 percentage points (95% CI 16.8-51.9; p = 0.003), which supported our first hypothesis.
This p-value is a normal approximation, because 9 of the differences were zero. All 10 others favored updating, for which the exact p-value is 0.001.
Updating did better for 10 of the 19 blood tests and worse for none.
The other 9 never rose above 10% with either method.
With updating, every test was back at 10% or less within 22 healthy samples, in women and in men.

The interval for alanine aminotransferase (ALT), an enzyme that marks liver injury, illustrates the change clearly.
The transferred interval had an average FPR of 4.9% in 2015-2016, 16.2% after the change and 17.8% with the newer analyzer (Figure 2a).
With updating it was back below 10% after 21 healthy samples, and at 4.7% after 100 (Figure 2d).
Single laboratories varied around this average: after 100 samples, 90% of streams had an FPR between 0.9% and 10.1%, averaging the ranges for women and men.

![**Figure 1. False positive rates before and after a change of laboratory and analyzer.** Each thin line is the average false positive rate of one blood test over 2,000 streams, women and men combined, when the transferred interval was (a) never updated or (b) updated with every healthy sample. The thick line is the average of the 19 tests. The solid horizontal line is the 5% target and the dotted line is double the target. Vertical lines mark the start of the 2017-2018 and 2021-2023 cycles. Labels in (a) name the tests that ended above 10%. ALP, alkaline phosphatase; ALT, alanine aminotransferase; AST, aspartate aminotransferase; LDH, lactate dehydrogenase.](figures/fig1-after-a-change.png)

![**Figure 2. False positive rate of the interval for alanine aminotransferase under four rules.** Lines are the average false positive rate, and shaded bands hold 90% of single streams, for an interval that was (a) never updated, or moved to fit (b) all samples so far, (c) the last 79 or (d) those since the last detected change. Lines and bands are averaged over women and men. The solid horizontal line is the 5% target and the dotted line is double the target. Vertical lines mark the start of the 2017-2018 and 2021-2023 cycles.](figures/fig2-one-test.png)

**Table 1. Never updating compared with updating in three settings.** Values are averages over 19 blood tests, women and men combined. Differences are updated minus never updated, in percentage points, with 95% confidence intervals over blood tests. FPR, false positive rate.

| Setting | Outcome | Never updated | Updated | Mean difference | Median difference | p |
|----------|------------------|--------|--------|--------------|--------------|-------|
| After the change | Samples with an average FPR above 10% | 34.2% | 0.5% | -33.7 (-51.9 to -16.8) | -23.3 (-49.2 to 0.0) | 0.003 |
| No change | Samples with a single stream's FPR above 10% | 2.6% | 1.7% | -1.0 (-6.1 to 1.6) | 1.7 (1.4 to 1.7) | <0.001* |
| 20% unhealthy samples | Unhealthy people flagged | 7.8% | 6.4% | -1.4 (-2.0 to -0.8) | -1.0 (-1.4 to -0.5) | <0.001 |

*Test of whether updating adds less than 5 percentage points.

### 3.2 False positive rates in the absence of change

A laboratory gets only one stream of samples, and an unlucky one can make a correct interval worse.
Over 500 healthy samples with no change, updating put a single stream's FPR above 10% for a median of 1.7 percentage points more of the samples than never updating (95% CI 1.4-1.7), well within the 5 points that we allowed (p < 0.001).
This supported our second hypothesis.
On average it was 1.0 point less, because the transferred interval for chloride was already wrong in one sex and updating corrected it.

The FPR of a single stream was 0.3 percentage points further from 5% with updating while nothing changed (95% CI 0.1 closer to 0.6 further), and 3.1 points closer after the change (0.9-5.6).
The mean gain after the change reflects a few tests with large errors, as the median was only 0.6 points (95% CI 2.3 closer to 0.3 further).

The number of samples matters more for a single laboratory than for the average.
With 20 healthy samples the average FPR is 9.5%, but 39% of laboratories would have one above 10%.
From 46 samples on, fewer than 5% of them would (exploratory).

### 3.3 Effect of unhealthy people among the samples

With one unhealthy person in five samples, updated intervals flagged 6.4% of unhealthy people and the transferred ones 7.8% (Figure 3a).
The difference was 1.4 percentage points (95% CI 0.8-2.0; p < 0.001), which supported our third hypothesis, and updating flagged fewer for 18 of the 19 tests.

Not all of this difference is due to the unhealthy samples.
Updating on healthy samples alone also lowered the share of unhealthy people flagged, to 7.3%.
With every sample in use, learning with unhealthy samples flagged 0.9 points fewer unhealthy people than learning without them (95% CI 0.7-1.1), and fewer for all 19 tests.
The loss grew with the share of unhealthy samples, and at 50% updated intervals flagged 5.4% of unhealthy people (Figure 3b).

These losses are small in absolute terms because these tests separate the two groups poorly.
Limits taken from all healthy people in the same cycle would flag only 7.9% of the unhealthy.
In simulated samples with a larger effect of disease, 2 SD, a correct interval flagged 51.6% of unhealthy people, and an interval updated with 20% unhealthy samples flagged 11.5%.
The FPR gives no warning of this.
It fell to 3.1% in that simulation, and with half of the samples from unhealthy people it was 4.7%, close to the target, while only 4.8% of unhealthy people were flagged.

**Excluding flagged people.**
A simple remedy would be to leave out everyone whom the interval in use flags.
Even with healthy people only, this removes the 5% outside, which narrows the interval, which removes more.
After 500 healthy samples, the updated interval flagged 24% of healthy people, 21% when all the remaining samples were kept, and 39% with the last 79.

![**Figure 3. Flagging of unhealthy people when some samples come from unhealthy people.** (a) Share of unhealthy people flagged after 500 samples, of which 20% came from unhealthy people, by blood test. (b) Share of unhealthy people (solid) and healthy people (dashed) flagged after 500 samples, by the share of samples from unhealthy people. The horizontal line is 5%.](figures/fig3-unhealthy-samples.png)

### 3.4 Comparison of updating methods

Moving the transferred interval kept the average FPR at 10% or less from 20 samples, the first size at which it was used.
Refitting the interval on age, which we did at every 10th sample, needed about 40 more (95% CI 40-41).
Refitted intervals became the better choice later: from 210 samples on, they were closer to 5% within age groups, and after 500 samples they were 0.5 points from it in a typical age group, against 1.2 for moved intervals (Figure S1).

Among the rules for which samples to use, starting afresh after a change met the three conditions that we had set in advance for recommending it.
It did better than using every sample after the change, did better than the last 79 while nothing changed, and recovered quickly in simulated streams.
Its advantage in the blood tests was small.
Using every sample left the average FPR above 10% for 1.1% of the samples after the change, against 0.5% when starting afresh (difference 0.6 points, 95% CI 0.2-1.0).
The last 79 samples did as well as starting afresh after the change, at 0.4%, but while nothing changed a single stream was 0.8 points further from 5% over samples 401-500 (95% CI 0.7-0.8).

The rules differ more when a laboratory has more samples from before the change.
In simulated streams, using every sample needed 43 new samples to bring the average FPR back to 10% after the main change when there were 200 old ones, and 110 when there were 500 (Figure 4).
Starting afresh needed 12 in both cases.
The monitor sounded a median of 14 samples after the change, and gave 0.34 false alarms per 500 samples while nothing changed.

![**Figure 4. Samples needed to correct an interval after a change in simulated streams.** Number of healthy samples after the change until the average false positive rate is at 10% or less for good, by the rule for which samples are used. The percentage is the share of healthy people outside the old interval after the change. Fewer is better. Table S7 has the numbers.](figures/fig4-samples-after-a-change.png)

Limits that depend on age were closer to 5% within age groups than limits for women and men only, by 0.4 points (95% CI 0.2-0.7), and did better for 14 of the 19 tests (Table S4).

### 3.5 Application to brain scans

The starting intervals, made from only 156 people, had 10.2% of measurements outside in the later people at Guy's Hospital and 12.8% at Hammersmith Hospital.
With updating these were 5.4% and 5.7% (Table S5, Figure S2).
The real order of the scans gave slightly more flags than a random one.
From the 40th person on at Guy's Hospital, 5.0% of measurements were outside an interval updated with every sample, more than in 99.6% of 1,000 random orders of the same people, where 4.0% was typical.

## 4 Discussion

We found that a transferred reference interval can be kept close to its target by updating it with every new healthy sample.
About 20 healthy samples corrected the average FPR of every test after a change of laboratory and analyzer, about 50 are needed for a single laboratory to rely on the result, and updating cost little while nothing changed.
The benefit depends on who is sampled.
When unhealthy people were among the samples, updated intervals adapted to them and hid part of their disease.

Both results have the same cause.
An updated interval learns whatever it is given, so that about 5% of the people it is given fall outside.
If they are healthy, that is the aim.
If some are not, the interval widens toward their values, as earlier work on intervals from one fixed sample also found [@horn2001].
This is why a laboratory could not rely on its flagging rate to notice the problem: an interval that updates on all of its patients will always flag about 5% of them.

Leaving out the people outside the interval is not a solution, because it treats the healthy 5% as unhealthy and the error feeds on itself.
Indirect methods avoid this by estimating what was cut off [@hoffmann2024] or by modeling healthy and unhealthy results together [@ammer2021].
Another method leaves people out by their results on other tests [@ozarda2016].
These methods were built for one large batch, and whether they can work sample by sample is a question for future work.

The choice of method mattered less than the choice of samples.
Using every healthy sample did almost as well as starting afresh in the blood tests, probably because our streams had only 200 samples from before the change of laboratory.
A laboratory that has collected for years has many more, and in simulated streams old samples then held the interval back.
If the day of the change is known, no monitor is needed, and the laboratory can simply start again from that day.
Correcting an interval also takes fewer samples than verifying one.
A companion study found that at least 164 healthy people are needed to tell an FPR of 10% from one of 5% with 80% power [@verifyintervals], so samples collected to verify an interval may do more good if they are also used to correct it.

We suggest the following for a 95% interval.

- **With samples from people known to be healthy,** keep updating. Begin moving the transferred interval at 20 samples, expect a dependable result from about 50, and start afresh when the analyzer or laboratory changes.
- **With routine patient samples,** keep the interval fixed. Watch the flagging rate for a sign of change, and then collect healthy samples or use an indirect method on a large batch.
- **Do not leave out people because the interval flagged them.** Decide who is healthy from information other than the test itself.
- **With about 200 healthy samples or more in each sex,** refit the interval on age.

There are several limitations.
First, the order of people within a survey cycle was simulated, and we drew repeatedly from the same people, so slow drift and seasonal patterns within a cycle are missing.
The brain scans, where the real order did slightly worse than a random one, suggest that such drift exists.
Second, the analyzer results rest on one change of laboratory and one newer analyzer, and changes elsewhere may be larger or smaller.
Third, health was self-reported.
Many of the people we called unhealthy had normal blood tests, and hospital patients, whose results are further from normal, could distort an updated interval more.
Fourth, the 10% limit is a judgment, and for 9 of the 19 tests updating made no difference by this measure.
Fifth, we did not study how often limits can change before clinicians and patients are confused by them.
A laboratory might release updated limits at intervals, which would slow the repair.
We also judged each blood test alone.
A healthy person who takes a whole panel will often have at least one result outside, even if every interval is right, and how to combine the results of a panel is the subject of a separate registered plan [@panelplan].

Altogether, a laboratory that can collect a steady supply of samples from healthy people can keep its reference intervals close to their target by updating them continually, and one that cannot should keep them fixed until it can.

## Data and Code Availability

NHANES data are openly available from the National Center for Health Statistics at https://wwwn.cdc.gov/nchs/nhanes/.
The IXI dataset is available at https://brain-development.org/ixi-dataset/ under CC BY-SA 3.0, and the tables of cortical measures are in *brainnet* at https://github.com/dfsp-spirit/brainnet.
The registered plan, its amendment, all code and summary tables are in the folder projects/mmx76/P-0016-update-lab-limits at https://github.com/sci-commons/public-test.
No data from individual people are shared.

## Use of AI

An AI system (Claude) wrote the plan, code, analyses, figures and this text at the direction of a person.
That person asked the question and chose its wording, proposed updating by conformal prediction, picked the three settings, asked for limits that depend on age, set the 10% limit, and cut the plan to three hypotheses.
The AI worked out the rest of the plan, including the monitor, the tests and the 5-point margin.
The main numbers were recomputed with separately written code, and the blood test analysis was run again for this article (Supplementary Section S1).
No person has yet checked the numbers.
[To be updated by the authors before submission, here and in the cover letter.]

## Author Contributions

[To be completed before submission.]

## Declaration of Competing Interests

[To be completed before submission.]

## Funding

[To be completed before submission.]

## Acknowledgements

[To be completed before submission.]

## Supplementary Material

### S1. Checks of the numbers

The blood test results were computed twice from the original NHANES files, with separately written programs that used different random draws.
The two programs picked the same people, and for every blood test the three main outcomes agreed to within 0.2 percentage points.
The three conclusions and p-values were the same.
For this article we also ran the registered program again from new downloads of the files.
It reproduced the results for the three hypotheses, the 19 blood tests and the comparisons in Table S3 exactly.
A separate AI session, with its own code, then checked about 550 numbers in the text and tables against the result files, and its corrections are included.
Before any result was computed, 10,000 simulated streams were compared with the exact distribution of the FPR at 11 sample sizes from 20 to 1,000, and matched it.
In 4,000 further streams with no change, the average wait for a false alarm was 1,621 samples, above the promised 1,000.

### S2. Choices that the plan did not settle

The amendment is described in Section 2.7.
Before it, the mean differences for the three hypotheses were 36, 3.5 and 1.7 percentage points in favor of the same conclusions, and they are now 33.7, 1.0 and 1.4.
Two other choices were made while the study ran.
First, refitting with age and sex in simulated samples used a faster program for quantile regression, which finds an exact solution as the registered one does.
In about 1 problem in 200 there are several solutions that fit equally well, and the two programs can choose different ones.
The blood tests used the registered program.
Second, for the brain scans we used everyone with a scan date, age and sex, a choice made before looking at any measurement, and left out two people whose identifier had two different records.

The plan also included results that we do not describe here: windows of other sizes, other alarm limits for the monitor, limits that are adjusted by a small step after every sample, and the two sides of the interval separately.
They are in the repository.

### S3. Transferred intervals with a different shape over age

Moving an interval corrects its position, but not its shape over age.
In simulated streams where the transferred limits followed age wrongly, moving them still gave an FPR of 5% overall.
With skewed values, however, 8.2% of the youngest third and 3.0% of the middle third were outside.
This is why refitted intervals became the better choice in larger samples (Figure S1).

### S4. Supplementary tables and figures

**Table S1. Results by blood test.** Percentages, averaged over women and men. "Above 10% after the change" is the share of the 1,000 samples after the change at which the average false positive rate (FPR) was above 10%. "Single stream above 10%" is the average share of 500 samples with no change at which one stream's FPR was above 10%. "Unhealthy flagged" is for streams with 20% unhealthy samples. GGT, gamma-glutamyl transferase; other abbreviations as in Figure 1.

| Blood test | FPR, 2015-2016 | FPR, 2017-2018 | FPR, 2021-2023 | Above 10% after the change, never updated | Above 10% after the change, updated |
|------------------------|--------------|--------------|--------------|--------------|--------------|
| ALT | 4.9 | 16.2 | 17.8 | 100.0 | 2.0 |
| AST | 3.9 | 14.8 | 14.4 | 100.0 | 1.7 |
| Albumin | 6.0 | 7.8 | 8.6 | 50.0 | 0.9 |
| Alkaline phosphatase | 4.8 | 9.2 | 12.9 | 75.0 | 0.0 |
| Bicarbonate | 5.7 | 10.2 | 8.1 | 50.0 | 1.6 |
| Blood urea nitrogen | 6.0 | 5.3 | 4.6 | 0.0 | 0.0 |
| Calcium | 6.3 | 9.9 | 6.1 | 25.0 | 0.0 |
| Chloride | 8.8 | 26.9 | 19.3 | 100.0 | 0.6 |
| Creatine phosphokinase | 4.7 | 5.6 | 6.1 | 0.0 | 0.0 |
| Creatinine | 6.1 | 4.5 | 4.2 | 0.0 | 0.0 |
| GGT | 3.4 | 6.1 | 5.3 | 0.0 | 0.0 |
| Iron | 5.0 | 4.9 | 5.9 | 0.0 | 0.0 |
| LDH | 4.5 | 19.1 | 24.7 | 100.0 | 1.0 |
| Phosphorus | 5.4 | 5.5 | 5.9 | 0.0 | 0.0 |
| Potassium | 5.2 | 6.0 | 3.8 | 0.0 | 0.0 |
| Sodium | 4.8 | 10.2 | 4.1 | 25.0 | 1.8 |
| Total bilirubin | 6.5 | 7.6 | 6.3 | 25.0 | 0.0 |
| Total protein | 5.8 | 4.1 | 6.2 | 0.0 | 0.0 |
| Uric acid | 4.3 | 5.4 | 6.1 | 0.0 | 0.0 |
| **Average** | 5.4 | 9.4 | 9.0 | 34.2 | 0.5 |

| Blood test | Single stream above 10%, never updated | Single stream above 10%, updated | Unhealthy flagged, never updated | Unhealthy flagged, updated |
|------------------------|--------------|--------------|--------------|--------------|
| ALT | 0.0 | 1.6 | 8.3 | 6.9 |
| AST | 0.0 | 1.4 | 8.7 | 8.1 |
| Albumin | 0.0 | 1.2 | 7.1 | 5.9 |
| Alkaline phosphatase | 0.0 | 1.7 | 8.9 | 6.2 |
| Bicarbonate | 0.0 | 1.2 | 11.0 | 6.5 |
| Blood urea nitrogen | 0.0 | 1.6 | 8.0 | 7.0 |
| Calcium | 0.0 | 1.7 | 6.9 | 6.0 |
| Chloride | 50.0 | 3.6 | 9.8 | 7.0 |
| Creatine phosphokinase | 0.0 | 1.7 | 6.0 | 5.5 |
| Creatinine | 0.0 | 1.7 | 11.6 | 8.2 |
| GGT | 0.0 | 1.6 | 6.9 | 7.5 |
| Iron | 0.0 | 1.8 | 5.8 | 5.4 |
| LDH | 0.0 | 1.7 | 7.6 | 6.8 |
| Phosphorus | 0.0 | 1.7 | 5.6 | 5.3 |
| Potassium | 0.0 | 1.7 | 7.0 | 6.5 |
| Sodium | 0.0 | 1.3 | 7.4 | 6.1 |
| Total bilirubin | 0.0 | 1.0 | 7.6 | 4.3 |
| Total protein | 0.0 | 1.7 | 6.9 | 5.7 |
| Uric acid | 0.0 | 1.7 | 7.5 | 7.3 |
| **Average** | 2.6 | 1.7 | 7.8 | 6.4 |

**Table S2. People flagged after 500 samples, by the share of samples from unhealthy people.** Averages over 19 blood tests. Updated intervals started afresh after a detected change.

| Samples from unhealthy people | Unhealthy flagged, never updated | Unhealthy flagged, updated | Healthy flagged, never updated | Healthy flagged, updated |
|---|---|---|---|---|
| None | 7.8% | 7.3% | 5.4% | 4.4% |
| 5% | 7.8% | 7.1% | 5.4% | 4.3% |
| 10% | 7.8% | 6.8% | 5.4% | 4.2% |
| 20% | 7.8% | 6.4% | 5.4% | 4.0% |
| 50% | 7.8% | 5.4% | 5.4% | 3.5% |
| Limits from all healthy people in the cycle | 7.9% | | 4.5% | |

**Table S3. Planned comparisons between ways of updating.** Differences are in percentage points, except the first, which is in samples. Brackets hold 95% confidence intervals over blood tests.

| Comparison (first minus second) | Outcome | Mean difference | Median difference | Tests lower, higher, equal |
|------------------|------------------|------------|------------|--------|
| Refitting against moving the transferred interval | Samples until the average FPR stays at 10% or less | 41 (40 to 41) | 40 (40 to 40) | 0, 19, 0 |
| Starting afresh against using all samples | Samples after the change with an average FPR above 10% | -0.6 (-1.0 to -0.2) | 0.0 (-0.6 to 0.0) | 7, 0, 12 |
| The same, limits by sex only | As above | -0.3 (-0.5 to -0.1) | 0.0 (-0.3 to 0.0) | 6, 0, 13 |
| Starting afresh against the last 79 | Distance of a single stream from 5%, samples 401-500, no change | -0.8 (-0.8 to -0.7) | -0.8 (-0.8 to -0.8) | 19, 0, 0 |
| The same, limits by sex only | As above | -0.5 (-0.6 to -0.4) | -0.5 (-0.7 to -0.3) | 18, 1, 0 |
| 20% unhealthy samples against none | Unhealthy people flagged after 500 samples, using all | -0.9 (-1.1 to -0.7) | -0.8 (-1.2 to -0.5) | 19, 0, 0 |
| The same, limits by sex only | As above | -1.0 (-1.3 to -0.7) | -0.8 (-1.2 to -0.5) | 19, 0, 0 |
| Limits with age against limits by sex only | Distance from 5% in each age group after 500 samples | -0.4 (-0.7 to -0.2) | -0.4 (-0.7 to -0.1) | 14, 5, 0 |

**Table S4. People flagged by age group.** Moved intervals after 500 healthy samples with no change, using all samples. Averages over 19 blood tests.

| People and limits | 20-39 | 40-59 | 60-79 |
|------------------------|------|------|------|
| Healthy, limits depend on age | 4.6% | 4.2% | 5.1% |
| Healthy, limits for women and men only | 4.0% | 3.4% | 4.5% |
| Unhealthy, limits depend on age | 6.9% | 7.3% | 7.7% |
| Unhealthy, limits for women and men only | 5.8% | 6.4% | 7.4% |

**Table S5. Share of cortical measurements outside the interval in the IXI scans.** The starting interval came from the first 156 people at Guy's Hospital.

| Method | Rest of Guy's Hospital | Hammersmith Hospital |
|--------------------|----------|----------|
| Never updated | 10.2% | 12.8% |
| Moved, starting afresh | 5.4% | 5.7% |
| Moved, last 79 | 5.6% | 5.6% |
| Moved, all samples | 5.5% | 6.5% |
| Moved, starting afresh on the day of the change | 5.5% | 5.5% |
| Refitted, all samples | 12.4% | 9.2% |

**Table S6. Moved and refitted intervals in the blood tests.** Averages over 19 tests, calculated at every 10th sample. Limits depend on age.

| Outcome | Moved, starting afresh | Refitted, all samples | Refitted, starting afresh | Refitted, last 79 |
|--------------------|--------|--------|--------|--------|
| Sample counts after the change with an average FPR above 10% | 0.7% | 2.8% | 2.9% | 3.6% |
| Healthy people flagged after 500 samples, no change | 4.5% | 5.1% | 5.5% | 8.5% |
| Unhealthy people flagged after 500 samples, 20% unhealthy | 6.4% | 7.1% | 7.7% | 11.8% |

**Table S7. Samples needed after a change in simulated streams.** Number of healthy samples after the change until the average false positive rate is at 10% or less for good. The percentage is the share of healthy people outside the old interval after the change. The first rows of each change are for normal values without age or sex, as in Figure 4, and the others are for values around a line in age and sex.

| Change | Values | All samples | Last 79 | Starting afresh |
|--------------------|----------------|-------|-------|-------|
| Values rise, after 200 samples (20% outside) | No age or sex | 43 | 14 | 12 |
| Values rise, after 200 samples (20% outside) | With age and sex, normal | 43 | 14 | 12 |
| Values rise, after 200 samples (20% outside) | With age and sex, skewed | 28 | 12 | 9 |
| Values rise, after 500 samples (20% outside) | No age or sex | 110 | 14 | 12 |
| Values rise, after 500 samples (20% outside) | With age and sex, normal | 110 | 14 | 12 |
| Values rise, after 500 samples (20% outside) | With age and sex, skewed | 85 | 12 | 9 |
| Smaller rise (15% outside) | No age or sex | 22 | 10 | 11 |
| Smaller rise (15% outside) | With age and sex, normal | 22 | 10 | 11 |
| Smaller rise (15% outside) | With age and sex, skewed | 18 | 9 | 8 |
| Larger rise (40% outside) | No age or sex | 57 | 18 | 10 |
| Larger rise (40% outside) | With age and sex, normal | 56 | 18 | 10 |
| Larger rise (40% outside) | With age and sex, skewed | 51 | 17 | 9 |
| Values spread out (20% outside) | No age or sex | 134 | 32 | 30 |
| Values spread out (20% outside) | With age and sex, normal | 133 | 32 | 30 |
| Values spread out (20% outside) | With age and sex, skewed | 131 | 31 | 31 |

![**Figure S1. Moving the transferred interval or refitting it.** Averages over 19 blood tests in healthy samples with no change. (a) False positive rate. The solid horizontal line is the 5% target and the dotted line is double the target. (b) Average distance of the false positive rate from 5% within three age groups.](figures/figS1-move-or-refit.png)

![**Figure S2. Brain scans in order of scan date.** Share of 204 cortical measurements outside the interval, in blocks of about 20 people. The vertical line marks the change of hospital and scanner. The solid horizontal line is the 5% target and the dotted line is double the target.](figures/figS2-brain-scans.png)

## References
