# Borrowed reference intervals are easy to recalibrate, if the samples come from healthy people

*Pre-registration: [P-0016](https://github.com/sci-commons/public-test/blob/main/projects/mmx76/P-0016-update-lab-limits/PREREGISTRATION.md). Related: [P-0007](https://github.com/sci-commons/public-test/blob/main/projects/mmx76/P-0007-verify-reference-interval/PREREGISTRATION.md), [P-0008](https://github.com/sci-commons/public-test/blob/main/projects/mmx76/P-0008-calibrate-brain-chart/PREREGISTRATION.md). (Temporary note, to move into its own section before submission.)*

*Written by AI (Claude); see Use of AI.*
*Items in square brackets are left for the people who submit it.*

## Abstract

**Background:** Most laboratories borrow their reference intervals and keep them for years, although a change of analyzer can make them wrong.
We asked whether a laboratory should instead keep adjusting a borrowed interval with its own samples.

**Methods:** We borrowed age-specific 95% intervals for 19 blood tests from the 2013-2014 National Health and Nutrition Examination Survey (NHANES).
We then drew people one at a time from three later surveys, during which NHANES changed its laboratory and analyzer.
Updating moved each limit by conformal prediction and started afresh when a monitor detected a change.
Three hypotheses were registered in advance, with a false positive rate (FPR) above 10%, double its 5% target, as the problem to avoid.

**Results:** After the change, the borrowed interval's FPR was above 10% for 34% of samples, averaged over tests, against 0.5% with updating (p = 0.003).
Every test was back at 10% or less within 23 healthy samples.
While nothing changed, updating put a single laboratory above 10% for 1.7 percentage points more of its samples in the median test, within our 5-point margin (p<0.001).
When one sample in five came from an unhealthy person, updating flagged fewer unhealthy people, 6.4% against 7.8% (p<0.001).
In simulations with a larger effect of disease, that loss was from 52% to 12%.

**Conclusions:** A borrowed interval is easy to recalibrate with samples from people known to be healthy.
It should not be updated with samples whose health status is unknown.

## Impact Statement

Laboratories that change analyzers need to know whether their reference intervals still hold.
This study shows that about 20 samples from healthy people are enough to bring a borrowed interval's average false positive rate back to an acceptable level, and that about 50 make the result dependable for a single laboratory.
It also shows a danger: the same procedure, fed with samples from people whose health is unknown, widens the interval and hides disease.
Patients benefit from fewer false alarms after an analyzer change and from abnormal results that are not missed.

**Keywords:** reference intervals; calibration; conformal prediction; analyzer change; false positive rate; NHANES

## Introduction

A reference interval marks which results are unusual.
A 95% interval is meant to flag 5% of healthy people, and that share is its false positive rate (FPR).
Making an interval calls for at least 120 healthy people, which is out of reach for most laboratories [@ozarda2016].
Most therefore borrow one from a manufacturer, a publication or a multicenter study [@ozarda2019].

However, a borrowed interval can stop fitting.
Analyzers are replaced, methods differ and populations are not the same, and each can shift results past a limit that has not moved.
The usual safeguard is to test 20 local healthy people and to accept the interval if no more than 2 fall outside [@ozarda2019].
Such a check can only accept or reject.
It says nothing about how to repair an interval that fails, and there is no agreement on how often to repeat it [@ozarda2019].

A laboratory could instead use its healthy samples to correct the interval.
Conformal prediction does this simply: it keeps the shape of a borrowed interval and moves each limit until the right share of local samples falls outside [@romano2019].
ReForm applies this to reference intervals with one fixed set of local samples [@chen2026].
Samples keep arriving, however, and the correction could keep following them.

Continual updating has risks as well as promise.
Old samples mislead after a change, new ones bring random error, and samples that come from unhealthy people could teach the interval to accept disease.
Existing tools address parts of this.
Some track patient medians or the share of results flagged, without changing the interval [@thienpont2018; @loh2020].
Indirect methods estimate intervals from routine results in one large batch [@ammer2021; @ammer2023].
Adaptive ranges follow one person over time and not a population [@roshan2025].
To our knowledge, no study has tested how a population's reference interval should update itself as samples arrive.

Here, we followed borrowed intervals for 19 blood tests through a real change of laboratory and analyzer, with and without updating.
We found that updating corrected the intervals within about 20 healthy samples and did little harm while nothing changed.
We also found that it hid disease when unhealthy people were mixed in, which sets a firm limit on when it should be used.

## Materials and Methods

### Data and ethics

We used four cycles of the National Health and Nutrition Examination Survey (NHANES), which recruits new participants in every cycle: 2013-2014, 2015-2016, 2017-2018 and August 2021 to August 2023.
From 2015-2016 to 2017-2018 the biochemistry profile moved to a new laboratory, and from Beckman Coulter to Roche analyzers [@nhanes2017].
In 2021-2023 it was run on a newer Roche model [@nhanes2021].
We analyzed 19 blood tests from this profile (Supplemental Table 1).

Adults aged 20-79 counted as healthy if they reported none of a list of diagnoses (diabetes; heart, kidney, liver or chronic lung disease; stroke; cancer), were not pregnant and did not rate their health as fair or poor.
We call the other non-pregnant adults unhealthy.
The four cycles had 11,390 healthy and 7,990 unhealthy adults with at least one result, and every test had at least 1,005 healthy people of each sex in each cycle.
No laboratory value was used to define health.

These data are public and de-identified.
The Ethics Review Board of the National Center for Health Statistics approved NHANES, and participants gave consent.
[Ethics statement for the submitting institution.]

### Borrowed intervals

The borrowed limits were the weighted 2.5% and 97.5% quantile regressions on age among healthy people in 2013-2014, fitted separately for women and men with a natural spline [@wei2006].

### Updating

**Moving the limits.**
Let $L(x)$ and $U(x)$ be the borrowed limits at age $x$.
From $n$ local samples, the upper limit moves by the $k$-th smallest value of $y_i - U(x_i)$, where

$$
k = \min\left(\lceil 0.975\,(n+1) \rceil,\; n\right)
$$

and the lower limit moves in the same way in the other direction.
If the samples are healthy and nothing changes, theory gives the average FPR at every $n$, whatever the distribution: 9.5% at 20 samples and at most 5% from 39.
We therefore kept the borrowed interval until 20 samples had arrived.

**Starting afresh.**
A monitor ranks each new sample among those kept so far.
While nothing changes these ranks are random, so a run of unusually high, low or scattered ranks is evidence of a change [@vovk2021; @shin2022].
The alarm was set so that false alarms come at least 1,000 samples apart on average.
At an alarm, samples from before the estimated date of the change are dropped, but the last 20 are always kept.

"Updating" below means both steps together.
As alternatives, we kept all samples, kept only the last 79, or estimated a new interval from the local samples alone by the same quantile regression.

### Three settings

People were drawn at random from a cycle, in proportion to their survey weights, and arrived one at a time.
After each arrival we computed the FPR exactly, as the weighted share of all healthy people in that cycle outside the interval in use.
Each test and sex had 2,000 such streams.

- **A change of analyzer:** 200 healthy people from 2015-2016, then 500 from 2017-2018 and 500 from 2021-2023.
- **No change:** 500 healthy people from 2015-2016.
- **Unhealthy people mixed in:** as the second, with 20% of samples from unhealthy people. Shares of 5%, 10% and 50% were also run.

Because NHANES does not release examination dates, only the order of the cycles is real.
The order of people within a cycle was random.

### Hypotheses and analysis

The plan was registered before any data were opened for this study.
It named three hypotheses, each comparing updating with never updating.
The problem to avoid was an FPR above 10%, double the target.
Doubling is a judgment and not a standard, but the usual check accepts the same share, 2 of 20.

- **H1:** after the change, the average FPR is above 10% for a smaller share of the 1,000 samples.
- **H2:** while nothing changes, a single stream's FPR is above 10% for at most 5 percentage points more of the samples.
- **H3:** with 20% of samples from unhealthy people, a smaller share of unhealthy people is flagged after 500 samples.

Each was averaged over the two sexes and tested over the 19 blood tests with a one-sided Wilcoxon signed-rank test, at p<0.04 for H1 and H2 and p<0.01 for H3.
Tests with no difference were left out of the ranking.
The blood tests come from the same people and are correlated, so p-values are approximate.
Confidence intervals (CI) are 95% bootstrap intervals over blood tests.

All other results are estimates, with no test.
They were planned, except where we call them exploratory.
We also simulated streams of normal values in which the truth is known.
In the main simulated change, a shift puts 20% of healthy people outside a correct interval, and unhealthy people have values 2 SD higher.
Lastly, we followed 204 measures of the cortex in healthy people scanned at two London hospitals, in the real order of their scan dates (Supplemental Material).

One amendment was made after the first run.
The registered code counted some values that lay exactly on a limit as outside it, because of rounding.
A separately written program exposed the mistake, and we corrected it and ran every NHANES stream again.
All three verdicts were the same before and after.

## Results

### A change of analyzer made borrowed intervals flag too many healthy people

Before the change, the borrowed intervals worked, with an average FPR of 5.4% over the 19 tests (target 5%).
In 2017-2018, after the change of laboratory and analyzer, it was 9.4% (Figure 1a).
The average hides large differences.
For 7 of the 19 tests the FPR exceeded 10% after at least one of the two changes, and it reached 26.9% for chloride and 24.7% for lactate dehydrogenase (Supplemental Table 1).

![**Figure 1. False positive rate before and after two changes of analyzer.** (a) Borrowed intervals that are never updated and (b) the same intervals with updating. Thin lines are the 19 blood tests, averaged over 2,000 streams and both sexes, and thick lines are their average. Dashed vertical lines mark the changes. The solid horizontal line is the 5% target and the dotted line is double the target. Updating starts at 20 samples. The regular steps in (b) come from the rank of the sample that sets each limit, which can only change by whole samples.](figures/fig1-analyzer-change.png)

### Updating corrected them within about 20 healthy samples

Over the 1,000 samples after the change, the average FPR was above 10% for 34.2% of samples without updating and for 0.5% with it, which supported H1 (Table 1, Figure 1b).
The average FPR over those samples was 9.2% without updating and 4.5% with it.
For every test, in women and in men, it was back at 10% or less within 23 samples.
No test did worse with updating, and 9 did the same, because their borrowed interval had never exceeded 10%.

The second change, to a newer analyzer from the same maker, never pushed an updated interval above 10% on average.

**Table 1. The three registered hypotheses.** Differences are updating minus never updating, in percentage points, over 19 blood tests.

| | Never updated | Updated | Mean difference (95% CI) | Median difference (95% CI) | p | Verdict |
|---|---|---|---|---|---|---|
| **H1.** After the change: samples with an average FPR above 10% | 34.2% | 0.5% | -33.7 (-51.9 to -16.8) | -23.3 (-49.2 to 0.0) | 0.003 | Supported |
| **H2.** No change: samples with a single stream above 10% | 2.6% | 1.7% | -1.0 (-6.1 to 1.6) | 1.7 (1.4 to 1.7) | <0.001 | Supported (margin 5 points) |
| **H3.** 20% unhealthy samples: unhealthy people flagged | 7.8% | 6.4% | -1.4 (-2.0 to -0.8) | -1.0 (-1.4 to -0.5) | <0.001 | Supported |

### Updating did little harm while nothing changed

An interval learned from a laboratory's own samples depends on the luck of those samples.
With no change of analyzer, a single stream was above 10% for 1.7 percentage points more of its samples with updating in the median test, well within the margin of 5, which supported H2.
The mean difference favored updating, because the borrowed interval for chloride was already wrong for one sex.
The price of updating was an FPR that lay 0.3 points further from 5% on average (CI -0.1 to 0.6).

### Updating hid disease when unhealthy people were mixed in

With one sample in five from an unhealthy person, updating flagged 6.4% of unhealthy people after 500 samples, against 7.8% for the borrowed interval, which supported H3.
The more unhealthy people there were among the samples, the fewer were flagged (Figure 2a).
Part of the gap had another cause: updating on healthy samples alone flagged 7.3%, because it also corrected intervals that had been flagging too many people.

The difference is small because these tests separate the two groups poorly.
Even an interval fitted to all healthy people of the same survey flagged only 7.9% of the unhealthy.
In simulations where disease shifts values by 2 SD, a correct interval flagged 52% of unhealthy people, and one updated on 20% unhealthy samples flagged 12% (Figure 2b).
As few as 5% unhealthy samples lowered it to 32%.

![**Figure 2. Unhealthy people flagged after 500 samples, by the share of samples that came from unhealthy people.** (a) Average over 19 blood tests in NHANES. (b) Simulated values that disease shifts upward by 2 standard deviations (SD). The vertical scales differ. An updated interval learns from everyone it is given, so it widens to include disease.](figures/fig2-unhealthy-mixed-in.png)

Leaving out the people whom the interval flags is not a remedy.
It also removes healthy people with high or low values, so each round narrows the interval.
After 500 samples from healthy people only, such an interval flagged 21% of healthy people when all other samples were kept, and 39% when the last 79 were.

### How to update: adjust, and start afresh after a change

These results are estimates.

**Adjusting needed fewer samples than starting over.**
In the median test, moving the borrowed limits kept the average FPR at or below 10% from 20 samples, where updating began (Figure 3a).
Estimating a new age-specific interval took 60.
From about 210 samples, the new interval fitted each age group better.

**Twenty samples fix the average, and about 50 make a single laboratory safe.**
With 20 healthy samples, theory puts 39% of laboratories above 10%, although their average is 9.5%.
From 46 samples on, fewer than 5% are (exploratory).

**The longer a laboratory has collected, the more a fresh start matters.**
In NHANES, where only 200 samples came before the change, keeping every sample did almost as well as starting afresh, with an average FPR above 10% for 1.1% of samples against 0.5%.
In simulations with 500 samples before the change, recovery took 110 samples when all were kept and 12 with the monitor (Figure 3b).
Keeping only the last 79 also recovered quickly, in 14, but its FPR varied more from one laboratory to the next while nothing changed.
The monitor raised 0.7 false alarms per 1,000 samples.

![**Figure 3. How to update.** (a) Average false positive rate (FPR) over 19 blood tests by number of healthy samples, for a borrowed interval that is adjusted and for a new interval estimated from local samples alone, with all samples kept. (b) Average FPR after a simulated change that puts 20% of healthy people outside the interval, following 500 samples without a change. Solid horizontal lines are the 5% target and dotted lines are double the target.](figures/fig3-how-to-update.png)

**Brain scans gave a similar picture.**
In 180 people scanned at a second hospital, 12.8% of measurements fell outside the starting intervals and 5.7% fell outside the updated ones (Supplemental Table 2).

## Discussion

We found that a borrowed reference interval is easy to recalibrate with samples from healthy people.
After a real change of laboratory and analyzer, about 20 samples brought every blood test we studied back to an acceptable average FPR.
While nothing changed, updating cost little.
The same procedure hid disease when some samples came from unhealthy people.

Recalibrating asks less of the data than verifying does.
To verify an interval is to decide whether it is right, and telling an FPR of 5% from one of 10% takes at least 164 healthy people for 80% power [@p0007].
To recalibrate is to move each limit to where the local samples say it should be, which needs no such decision.
Laboratories that already collect 20 or more healthy samples to check an interval could therefore use the same samples to correct it.

The word "easy" has limits.
It describes adjusting an interval whose shape over age is roughly right, and building a new one took three times as many samples.
It describes the average laboratory at 20 samples, and a single one only from about 50.
It does not hold at all when nobody knows who is healthy, which is the usual state of routine results.
Methods made for mixed results, such as refineR [@ammer2021], address that problem with large batches, and combining them with updating is a natural next step.

We suggest the following.

- **After a change of analyzer,** adjust the borrowed interval with at least 20 healthy samples, and preferably 50. If the day of the change is known, start afresh on that day.
- **If healthy samples keep arriving,** keep updating, with a monitor for changes that nobody announced.
- **With about 200 healthy samples or more,** consider estimating a new interval, which can follow the local pattern over age.
- **If health status is unknown,** do not update, and never screen samples with the interval that is being updated.

There are several limitations.
First, only the order of the survey cycles was real, and in the brain scans, where dates were known, there were signs of drift within one hospital.
Second, the evidence on analyzer changes comes from one survey program that changed its laboratory once and its analyzer twice.
Third, "unhealthy" was broad, and many of these people have normal blood tests, so our estimate of hidden disease in NHANES is probably lower than a hospital would see.
Fourth, health status was self-reported, and some people we called healthy will have had undiagnosed disease.
Fifth, the 10% limit is a judgment, and laboratories with stricter goals would need more samples.
Finally, we studied how often people are flagged, and not what happens to them afterwards.

Altogether, a laboratory that knows who is healthy need not wait for a large study to correct a borrowed interval, and one that does not know should leave it alone.

## Data and Code Availability

NHANES files are public at https://wwwn.cdc.gov/nchs/nhanes/.
The IXI brain scan tables come from the *brainnet* R package (https://github.com/dfsp-spirit/brainnet, commit e60cef5) and the IXI project (https://brain-development.org), under CC BY-SA 3.0.
The registered plan, its amendment, all code and summary tables are in the folder projects/mmx76/P-0016-update-lab-limits at https://github.com/sci-commons/public-test.
No data from individual people are shared.

## Use of AI

An AI system (Claude) wrote the plan, code, analyses, figures and this text at the direction of a person.
That person asked the question, proposed conformal prediction, chose the three settings, the age-specific intervals and the 10% limit, reduced the plan to three hypotheses, and approved it before the data were opened.
AI chose the monitor, the statistical tests and the 5-point margin.
The same NHANES files had been analyzed for a companion study by a separate AI session, whose results were not known here until the three verdicts were fixed.
The main results and the secondary results quoted here were recomputed with separately written code (Supplemental Material).
No person has yet checked the numbers.
[To be updated by the authors before submission, here and in the cover letter.]

## Author Contributions

[To be completed before submission.]

## Declaration of Competing Interests

[To be completed before submission.]

## Funding

[To be completed before submission.]

## Acknowledgments

[To be completed before submission.]

## Supplemental Material

### S1. Results for each blood test

**Supplemental Table 1. The 19 blood tests.** False positive rates (FPR) are for borrowed intervals that are never updated, averaged over women and men. "Samples above 10%" is the share of the 1,000 samples after the 2017-2018 change at which the average FPR was above 10%. "Unhealthy flagged" is the share of unhealthy people flagged after 500 samples, 20% of them from unhealthy people.

| Blood test | FPR in 2015-2016 | FPR in 2017-2018 | FPR in 2021-2023 | Samples above 10%, never updated | Samples above 10%, updated | Unhealthy flagged, never updated | Unhealthy flagged, updated |
|---|---|---|---|---|---|---|---|
| Alanine aminotransferase (ALT) | 4.9% | 16.2% | 17.8% | 100.0% | 2.0% | 8.3% | 6.9% |
| Aspartate aminotransferase (AST) | 3.9% | 14.8% | 14.4% | 100.0% | 1.7% | 8.7% | 8.1% |
| Albumin | 6.0% | 7.8% | 8.6% | 50.0% | 0.9% | 7.1% | 5.9% |
| Alkaline phosphatase | 4.8% | 9.2% | 12.9% | 75.0% | 0.0% | 8.9% | 6.2% |
| Bicarbonate | 5.7% | 10.2% | 8.1% | 50.0% | 1.6% | 11.0% | 6.5% |
| Blood urea nitrogen | 6.0% | 5.3% | 4.6% | 0.0% | 0.0% | 8.0% | 7.0% |
| Calcium | 6.3% | 9.9% | 6.1% | 25.0% | 0.0% | 6.9% | 6.0% |
| Chloride | 8.8% | 26.9% | 19.3% | 100.0% | 0.6% | 9.8% | 7.0% |
| Creatine kinase | 4.7% | 5.6% | 6.1% | 0.0% | 0.0% | 6.0% | 5.5% |
| Creatinine | 6.1% | 4.5% | 4.2% | 0.0% | 0.0% | 11.6% | 8.2% |
| Gamma-glutamyl transferase | 3.4% | 6.1% | 5.3% | 0.0% | 0.0% | 6.9% | 7.5% |
| Iron | 5.0% | 4.9% | 5.9% | 0.0% | 0.0% | 5.8% | 5.4% |
| Lactate dehydrogenase | 4.5% | 19.1% | 24.7% | 100.0% | 1.0% | 7.6% | 6.8% |
| Phosphorus | 5.4% | 5.5% | 5.9% | 0.0% | 0.0% | 5.6% | 5.3% |
| Potassium | 5.2% | 6.0% | 3.8% | 0.0% | 0.0% | 7.0% | 6.5% |
| Sodium | 4.8% | 10.2% | 4.1% | 25.0% | 1.8% | 7.4% | 6.1% |
| Total bilirubin | 6.5% | 7.6% | 6.3% | 25.0% | 0.0% | 7.6% | 4.3% |
| Total protein | 5.8% | 4.1% | 6.2% | 0.0% | 0.0% | 6.9% | 5.7% |
| Uric acid | 4.3% | 5.4% | 6.1% | 0.0% | 0.0% | 7.5% | 7.3% |
| **Average** | 5.4% | 9.4% | 9.0% | 34.2% | 0.5% | 7.8% | 6.4% |

### S2. Brain scans in the order of their dates

The blood tests have no dates, so we added one stream in which the order is real.
IXI is a public set of healthy people scanned at three London hospitals.
We used everyone at two of them, Guy's and Hammersmith, who had a scan date, age and sex, and 204 measures of the cortex for each person: thickness, area and volume in 68 regions.
The starting interval came from the first 156 people at Guy's by scan date.
The next 157 there, and then 180 at Hammersmith on a different scanner, were judged one at a time.
The two hospitals may have scanned over the same months, so joining them imitates a change of scanner and is not a record of one.

**Supplemental Table 2. Share of brain measurements outside the interval.** The target is 5%.

| | Rest of Guy's (157 people) | Hammersmith (180 people) |
|---|---|---|
| Never updated | 10.2% | 12.8% |
| Updated | 5.4% | 5.7% |
| Updated, keeping all samples | 5.5% | 6.5% |
| Updated, keeping the last 79 | 5.6% | 5.6% |

The interval that was never updated started out poorly, because 156 people are few for limits that depend on age and sex.
From the 40th person on, keeping all samples, 5.0% of measurements at Guy's fell outside in the real order.
That was more than in 99.6% of 1,000 random orders, where 4.0% was typical, which is a sign of drift.

### S3. Checks of the numbers

The three hypotheses were recomputed with separately written code, which read the NHANES files again, rebuilt every step in another way and used other random numbers.
The p-values for H1 and H2 were the same, that for H3 was below 0.001 in both, and all three outcomes agreed to within 0.2 percentage points for every blood test.
The longest time that any test took to return to 10% was 22 samples in the main analysis and 23 in the check.
The secondary results quoted here were recomputed in the same way (Supplemental Table 3).
The figure of 46 samples comes from the exact distribution of the FPR in theory, and was not in the plan.
The 14 samples for keeping the last 79 follow from theory in the plan, and the rows for keeping all samples and the last 79 in Supplemental Table 2 were computed once.

**Supplemental Table 3. Secondary results computed twice.**

| | Main analysis | Separate code |
|---|---|---|
| Average FPR after the change, never updated and updated | 9.2%, 4.5% | 9.2%, 4.5% |
| Samples above 10% after the change, keeping all samples | 1.1% | 1.1% |
| Unhealthy people flagged, updated on 0%, 5%, 10%, 20% and 50% unhealthy samples | 7.3%, 7.1%, 6.8%, 6.4%, 5.4% | 7.3%, 7.1%, 6.8%, 6.4%, 5.4% |
| Flagged by an interval fitted to the same survey, unhealthy people | 7.9% | 7.9% |
| Healthy people flagged after leaving out flagged people, keeping all others and the last 79 | 21%, 39% | 21%, 39% |
| Samples needed in the median test, adjusted and new interval | 20, 60 | 20, 60 |
| Samples from which a new interval fits age groups better | 210 | 220 |
| Simulated: samples to recover after 500, keeping all and starting afresh | 110, 12 | 109, 13 |
| Simulated: false alarms per 1,000 samples | 0.7 | 0.7 |
| Simulated: unhealthy people flagged, updated on 5% and 20% unhealthy samples | 32.2%, 11.5% | 32.2%, 11.5% |
| Brain scans at Hammersmith outside, never updated and updated | 12.8%, 5.7% | 12.8%, 5.8% |

New intervals were rechecked in 100 streams per test and sex at selected sample sizes, and the rest in 2,000.

## References
