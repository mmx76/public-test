# How many samples does it take to verify a reference interval?

*Written by AI (Claude), with no human author.*
*Incomplete draft: the introduction, methods and sample-size results are written. The results on real transfers are not in it yet, and the OpenBHB analysis has not been run: its methods are written from the pre-registered plan.*

## Introduction

A reference interval is the range expected to contain the central 95% of healthy individuals, and it is the most widely used tool for deciding whether a measurement is unusual.
A laboratory reports a blood value against a reference interval, and a brain chart gives the interval expected for a person's age and sex.
Establishing an interval requires a large healthy sample, so most laboratories and clinics adopt one established elsewhere.

However, an adopted interval can be wrong for its new setting.
Populations, instruments and laboratory methods differ, and any of these can change the false positive rate (FPR), the proportion of healthy individuals who fall outside the interval.
A correct 95% interval has an FPR of 5%.
An interval with an FPR of 10% flags twice as many healthy individuals as intended.

Laboratories are therefore advised to verify an adopted interval in their own healthy individuals.
Under the CLSI EP28-A3c procedure, as described by Ozarda and colleagues, 20 individuals are tested and the interval is accepted if no more than 2 fall outside [@ozarda2019].
If 3 or 4 fall outside, 20 new individuals are tested and the same limit applies.
If 5 or more of the original 20 fall outside, the interval is rejected.
In simulations, this check often accepted intervals that were too narrow and could not reject intervals that were too wide [@beck2026].
An alternative is to skip the test and recalibrate the interval to the new sample [@chen2026].
To our knowledge, no study has reported the smallest sample that any verification of local healthy individuals needs, or compared it with the FPRs that occur when real intervals are transferred.

Here, we derive how many healthy individuals are needed to distinguish an FPR of 5% from any other FPR, for tests with a fixed sample size and for sequential tests that stop as soon as the answer is clear.
We consider both an alternative FPR named in advance and the more realistic case where none is named.
We then transfer reference intervals for 19 blood tests between survey cycles of the National Health and Nutrition Examination Survey (NHANES), including a cycle in which the laboratory and analyzer changed, and transfer brain charts between sites in OpenBHB.

## Methods

### Setting

Let $p$ be the total FPR at the new setting, that is, the proportion of healthy individuals below or above the interval.
The interval transfers correctly if $p = p_0 = 0.05$.
Our main comparison is with $p_1 = 0.10$, and we also consider every other rate.
A test rejects a correct interval with probability at most $\alpha = 0.05$ and accepts an interval with FPR $p_1$ with probability at most $\beta$, where $\beta = 0.20$ unless stated otherwise.

The local individuals provide more information than the number outside the interval, so a better test might seem possible.
However, consider a new population that differs from the source only in the proportion outside the interval.
For $n$ individuals with $S$ outside, the likelihood ratio is

$$
L_n = \left(\frac{p_1}{p_0}\right)^{S} \left(\frac{1-p_1}{1-p_0}\right)^{n-S},
$$

which depends on the data only through $S$.
No test at level $\alpha$ can therefore have higher power against this population than the best test based on $S$.
Tests that use the measured values can do better against other differences, such as a shift of the whole distribution.

### Fixed sample size

When $p_1$ is named, the most powerful test rejects for large $S$ if $p_1 > p_0$ and for small $S$ if $p_1 < p_0$.
We report the smallest $n$ at which this test, randomized so that its level is exactly $\alpha$, reaches 80% power.
This is a lower bound for every fixed-size test.
When no rate is named, power falls to $\alpha$ as $p$ approaches 5%, so no fixed $n$ is enough for every rate.
We report the uniformly most powerful unbiased two-sided test at each rate.

### Sequential tests

Let $N$ be the number of individuals used by a sequential test, and let

$$
\mathrm{kl}(a,b) = a \log\frac{a}{b} + (1-a) \log\frac{1-a}{1-b}.
$$

When $p_1$ is named, any test with these error rates satisfies [@wald1945]

$$
E_{p_1}(N) \ge \frac{\mathrm{kl}(1-\beta,\alpha)}{\mathrm{kl}(p_1,p_0)},
\qquad
E_{p_0}(N) \ge \frac{\mathrm{kl}(\alpha,1-\beta)}{\mathrm{kl}(p_0,p_1)}.
$$

Wald's sequential probability ratio test has the smallest average sample size at both $p_0$ and $p_1$ among tests with the same error rates [@wald1948].
We set its limits so that its exact error rates are at most $\alpha$ and $\beta$.

When no rate is named, we ask that the test eventually reject any $p \ne p_0$.
Its average sample size is then at least [@agrawal2025]

$$
E_p(N) \ge \frac{\log(1/\alpha)}{\mathrm{kl}(p,p_0)}.
$$

No single test reaches this bound at every rate.
We use the likelihood ratio averaged over a Beta(1, 19) distribution for the unknown rate,

$$
E_n(p_0) = \frac{B(1+S, 19+n-S)}{B(1,19) p_0^{S} (1-p_0)^{n-S}},
$$

where $B$ is the beta function.
The Beta(1, 19) distribution has a mean of 5% and the weight of 20 earlier individuals with 1 outside.
For a correct interval, the probability that $E_n(p_0)$ ever reaches $1/\alpha = 20$ is at most $\alpha$, however often it is checked.
The test rejects the interval when this happens.
We also compute the same quantity at 10%, and the interval is verified when $E_n(0.10)$ reaches 20 with fewer than 10% of individuals outside.
An interval with an FPR of 10% or more is verified with probability at most 5%.

### Transfers between NHANES cycles

NHANES measures the same biochemistry profile in a new national sample in each cycle [@nhanes].
We transferred intervals between three pairs of consecutive cycles.
From 2013-2014 to 2015-2016, the laboratory and method did not change.
From 2015-2016 to 2017-2018, both the laboratory and the make of analyzer changed.
From 2017-2018 to August 2021-August 2023, the analyzer was updated to a newer model from the same maker.
We included 19 analytes and excluded glucose, cholesterol and triglycerides, which NHANES advises against using from this profile, and two calculated values.

Healthy individuals were adults aged 20-79 who were not pregnant, reported no diagnosis of diabetes, cardiovascular disease, chronic obstructive pulmonary disease, kidney disease, cancer or current liver disease, and rated their health as good or better.
Laboratory values were not used to define health.
<!-- Add the sample sizes with the results. -->

For each analyte and sex, the reference interval was the survey-weighted 2.5th to 97.5th percentile in the source cycle.
We estimated the total FPR in the target cycle with a 95% Korn-Graubard confidence interval that accounts for the survey design.
We classified a transfer as doubled if the estimated FPR was at least 10% and its lower confidence limit was above 5%.
We classified it as halved if the estimate was at most 2.5% and the upper limit was below 5%.
Other transfers were close enough if the upper limit was below 10%.
The remaining transfers were undecided.
For each transfer, we calculated the sample size that each test would need at the estimated FPR.

### Transfers between OpenBHB sites

<!-- Written from the registered plan. Confirm against what is run, and add sample sizes. -->
OpenBHB combines healthy controls from ten public studies [@dufumier2022].
One of them is the Brain Genomics Superstruct Project [@holmes2015].
For each site with at least 100 participants, we fitted a brain chart to the other nine studies and applied its 95% reference interval to the site without adjustment.
Charts were fitted for total cortical gray matter volume, mean cortical thickness and right entorhinal thickness.
Each used a Box-Cox t distribution with a smooth term for age, a fixed effect of biological sex and a random effect of site in the location and scale [@chen2026].
The interval at a held-out site used a site effect of zero, the average of the sites in the chart.
We repeated the analysis with a generalized gamma distribution.

### Pre-registration

The sample-size definitions, both applications and three hypotheses were pre-registered before any NHANES or OpenBHB value was read.
A dated amendment later added random site effects to the brain charts, before any OpenBHB file was opened.
An earlier analysis of the same question used restricted brain imaging data that included some of OpenBHB's source studies, so the brain chart hypothesis was not blind to those results.

## Results

### Distinguishing 5% from 10% takes at least 164 individuals

With a fixed sample size, at least 164 individuals are needed to detect an FPR of 10% with 80% power, and 294 for 95% power (Table 1).
Without randomization, power first reaches 80% at 169 individuals and stays above it from 191.
A sequential test that names 10% in advance uses 96 individuals on average when the FPR is 10% and 83 when the interval is correct, close to the lower bounds of 92 and 80.

The 20-person check has a different profile.
It rejects a correct interval only 0.8% of the time, but it also rejects an interval with an FPR of 10% only 13.4% of the time.
Rejecting at once with 3 or more of 20 outside raises these rates to 7.5% and 32.3%.

**Table 1.** Healthy individuals needed to distinguish an FPR of 5% from each other rate. Fixed columns give the smallest sample size with 80% power at level 0.05. Sequential columns give the average number used when the FPR is the rate shown. Bounds are the smallest average that any sequential test with the same error rates can have; with no rate named, the test must eventually reject. The last column is the probability that the two-step 20-person check rejects the interval.

| True FPR | Fixed, rate named | Fixed, no rate named | Sequential bound, rate named | Sequential test, rate named | Sequential bound, no rate named | Sequential test, no rate named | 20-person check rejects |
|---|---|---|---|---|---|---|---|
| 1% | 113 | 135 | 77 | 79 | 121 | 160 | 0.0% |
| 2.5% | 359 | 454 | 238 | 248 | 375 | 498 | 0.0% |
| 7.5% | 565 | 725 | 332 | 343 | 522 | 837 | 4.6% |
| 10% | 164 | 211 | 92 | 96 | 145 | 233 | 13.4% |
| 12.5% | 80 | 106 | 45 | 47 | 70 | 117 | 26.7% |
| 15% | 50 | 66 | 27 | 29 | 43 | 75 | 42.3% |
| 20% | 26 | 37 | 14 | 15 | 21 | 42 | 70.7% |

### Not naming a rate requires more individuals

When no rate is named, the fixed-size test needs 211 individuals at an FPR of 10%, and the sequential test uses 233 on average.
Allowing the sequential test to stop when an FPR of 10% or more is ruled out gives an average of 220 individuals at an FPR of 10% and 215 for a correct interval.
It verifies a correct interval 99% of the time.

### Intervals that are too wide are hard to detect

An FPR below 5% means that the interval is too wide and may miss true abnormality.
Even if no healthy individual ever falls outside, no fixed-size test reaches 80% power with fewer than 55 individuals.
The 20-person check almost never rejects such an interval, because it rejects only when too many individuals fall outside.

<!-- Results on real transfers go here. -->

## Acknowledgments

Data were provided in part by the Brain Genomics Superstruct Project of Harvard University and the Massachusetts General Hospital, (Principal Investigators: Randy Buckner, Joshua Roffman, and Jordan Smoller), with support from the Center for Brain Science Neuroinformatics Research Group, the Athinoula A. Martinos Center for Biomedical Imaging, and the Center for Human Genetic Research.
20 individual investigators at Harvard and MGH generously contributed data to the overall project.

## Use of AI

This draft, the derivations and the code were written by Claude (Anthropic) at the direction of the account owner.
No person has checked the derivations or re-derived the numbers yet.
