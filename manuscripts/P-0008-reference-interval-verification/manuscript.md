# Verifying a transferred reference interval takes hundreds of local individuals

*Written by AI (Claude) at the direction of a person, with no human author.*
*No number here has yet been re-derived by a person; see Use of AI.*

## Abstract

Reference intervals, the range expected to contain the central 95% of healthy individuals, are often established in one population and then used in another laboratory or clinic.
Laboratory guidelines recommend verifying a transferred interval on 20 local healthy individuals, and recent studies have shown that this check has low power.
However, it is unclear how many individuals any check would need, or how many are needed to confirm that an interval is acceptable rather than simply not reject it.
Here, we derive the smallest sample size at which any statistical test can detect, or rule out, a doubling of the proportion of healthy individuals below or above the interval.
No test detects every such doubling with 80% power using fewer than 336 local individuals, or 417 when both tails are checked.
No test confirms that even one tail of a correct interval is acceptable with 80% probability using fewer than 359, and exact confidence bounds need about 480 to 550 for both tails.
Contrary to our expectations, the guideline rule has most of the power possible at its sample size and error rate, so the limit is the sample size and not the rule.
In simulations, a 50% increase in spread was usually detected with 40 individuals, whereas failures close to the tolerance were often missed even with 80.
We recommend treating a passed verification as a screen for large failures, and reporting an upper confidence bound on the proportion of healthy individuals in each tail.

## Introduction

Reference intervals are the most widely used tool for deciding whether a measurement is unusual.
A laboratory reports a blood value against its reference interval, and a pediatrician plots height on a growth chart.
Brain charts give the centile of a brain volume for a person's age and sex [@bethlehem_brain_2022].
The proportion of healthy individuals outside the interval is its false-positive rate, and the interval is useful only if that rate is close to its nominal 5%.

Reference intervals are expensive to establish, so most are transferred from another setting.
However, instruments, methods and populations differ, and a transferred interval can be wrong for its new setting.
In brain imaging, differences between scanners have led to methods that adjust an interval using local healthy individuals [@bayer_accommodating_2022; @chen_calibration_2026].
Laboratory medicine instead asks the receiving laboratory to verify the interval.
The CLSI EP28-A3c guideline recommends testing 20 local healthy individuals and accepting the interval if no more than 2 fall outside it [@clsi_2008; @ozarda_verification_2019].
If 3 or 4 fall outside, a second group of 20 is tested and the interval is accepted if no more than 2 of these fall outside.

This rule is known to have low power.
Power curves have been published [@goossens_2014].
A recent review concluded that 20 individuals give inadequate power, and that sample sizes approaching 100 are needed to detect shifted or narrow intervals [@hoffmann_2026].
Another recent study found that the rule cannot reject intervals that are too wide and accepts 29% of intervals that cover only 80% of healthy individuals [@beck_2026].
To our knowledge, no study has asked how many local individuals any test needs, or how many are needed to confirm that an interval is acceptable.

Here, we call a transfer unacceptable when the proportion of local healthy individuals below or above the interval reaches a tolerance, by default twice the nominal 2.5%.
We derive the smallest sample size at which any test can detect the hardest unacceptable transfer, and the smallest at which any test can confirm a correct one.
We then compare the guideline rule with the best possible test, and use simulation to show which failures are found with tens of individuals.

## Methods

### Setting

A reference interval $[L(x), U(x)]$ is intended to contain the central 95% of healthy individuals with covariates $x$, such as age and sex, so that a proportion $\tau = 0.025$ falls in each tail.
The interval is fixed; it is not estimated from the local data.
A receiving site measures $n$ independent healthy individuals from its own population.
We write $\pi_{lo}$ and $\pi_{hi}$ for the proportions of local healthy individuals below and above the interval.
The transfer is correct if $\pi_{lo} = \pi_{hi} = \tau$, and unacceptable if either proportion is at least a tolerance $h$.
Our default is $h = 0.05$, so that the false-positive rate of at least one tail has doubled.

Verification can answer two questions.
*Detection* asks whether either proportion is above nominal; its null hypothesis is $\pi_{lo} \le \tau$ and $\pi_{hi} \le \tau$.
*Confirmation* asks whether the transfer is acceptable; its null hypothesis is $\pi_{lo} \ge h$ or $\pi_{hi} \ge h$, as in an equivalence test.
Passing a detection test does not confirm that the interval is acceptable.

### Tests

The *binomial test* rejects a transfer when too many individuals fall in either tail.
The cutoff is the smallest count that a tail of a correct interval reaches with probability at most 0.025, which keeps the overall level at or below 0.05.
For confirmation, we compute a one-sided 95% Clopper–Pearson upper bound for each tail [@clopper_use_1934] and confirm the transfer if both bounds are below $h$.
This intersection–union test has level 0.05 without a multiplicity correction [@casella_2002].

The *CLSI two-stage rule* is described above.
We also report its single-stage version, which rejects when 3 or more of 20 individuals fall outside.

The *z-score test* applies when the interval comes from a model of the full distribution, such as a brain chart, so that each local value can be converted to a z-score.
It combines a t-test of the mean and a chi-squared test of the variance, each at level 0.025.
Its null hypothesis is that the z-scores have mean 0 and variance 1, which is not the same as correct tail proportions.

### Simulation

The healthy source population was uniform in age from 20 to 90 years.
Its mean was a quadratic function of age plus a sex effect, its standard deviation increased linearly with age, and its errors followed a skewed sinh-arcsinh distribution [@jones_pewsey_2009].
We fit a sinh-arcsinh model with B-splines in age and a sex effect, for both location and log scale, to 3,000 simulated individuals [@rigby_generalized_2005].
We repeated this 50 times and took the 2.5th and 97.5th centiles of each fit as a reference interval.
Receiving sites differed from the source by a location shift of 0.25 or 0.5 standard deviations (SD), a scale factor of 1.25 or 1.5, a reversed skewness, or contamination, in which a random 10% of individuals were shifted down by 3 SD.
We also included no shift and a scale factor of 0.8.
We estimated the tail proportions of each fitted interval from 200,000 simulated individuals and computed the power of the binomial test and the CLSI rule exactly from them.
For the z-score test we simulated 40 sites per fit, or 2,000 sites per setting.
Intervals in brackets are 95% bootstrap intervals over the 50 fits.

This simulation was planned, before any result was seen, as a comparison of nine verification tests under more shifts, including a location shift of 0.75 SD.
We predicted that a conformal rank test, which ranks each local individual among 1,000 held-out individuals from the source population, would need the fewest individuals.
The sample size bounds and the comparisons below were added later, so we report all results as exploratory.

## Results

### Detection

The hardest unacceptable transfer raises the proportion of individuals in one tail to $h$ and changes nothing else.

**Proposition 1.** Let $P$ be a source population in which the interval is correct, and let $T$ be the set of values above the interval, so that $P(T) = \tau$.
Let $Q$ be the population that draws from $P$ restricted to $T$ with probability $h$, and from $P$ restricted to the complement of $T$ otherwise.
Then the transfer to $Q$ is unacceptable, and no level-0.05 detection test has higher power at $Q$ than the most powerful test of a binomial probability $\tau$ against $h$ with $n$ trials.

*Proof.* Any level-0.05 detection test is a level-0.05 test of $P$ against $Q$.
The likelihood ratio of $Q$ to $P$ is $h/\tau$ on $T$ and $(1-h)/(1-\tau)$ elsewhere, so for $n$ independent individuals it increases with the number in $T$, which is binomial with probability $\tau$ under $P$ and $h$ under $Q$.
The result follows from the Neyman–Pearson lemma [@casella_2002].
The same argument holds for the lower tail.

The bound applies to every test, including tests that use the full distribution of the measurement.
The best possible power is 0.17 with 20 individuals, 0.24 with 40 and 0.41 with 100, and it reaches 0.80 at 336 (Figure 1a).
When only one tail is used, as for low brain volume, a randomized binomial test of that tail attains the bound, and the ordinary binomial test needs 339 to 405.
When both tails are checked, the site does not know which tail has changed, and no test has 80% power against both one-tail changes with fewer than 417 individuals.
The binomial test needs 426 to 470, so it is close to the best possible.

This is much harder than the shifts usually assumed in power calculations.
If the z-scores are normal, the smallest unacceptable location shift is 0.315 SD and the smallest unacceptable scale factor is 1.192, and the best tests against them need 63 and 98 individuals.

![**Figure 1. Best possible power to detect an unacceptable transfer, and probability of confirming a correct one.** The nominal tail is 2.5% and the tolerance is 5%. (a) Power of the best level-0.05 test against the hardest unacceptable transfer (solid), which reaches 0.80 at 336 individuals, and against the smallest unacceptable normal location shift (dashed) and scale increase (dotted). (b) Probability that a correct transfer is confirmed by 95% Clopper–Pearson bounds for both tails (solid) or one tail (dashed), and by the best possible level-0.05 test for one tail (dotted). The gray line marks 0.80. Horizontal axes use a log scale.](figures/fig-bound.png)

### Confirmation

**Proposition 2.** No level-0.05 confirmation test confirms a correct transfer with probability 0.80 or more using fewer than 359 individuals, even if only one tail must be confirmed.

*Proof.* The population $Q$ above lies in the confirmation null hypothesis, so any level-0.05 confirmation test is a level-0.05 test of $Q$ against $P$.
The most powerful such test rejects for a small number of individuals in $T$, and its power, computed exactly, first reaches 0.80 at 359.

The Clopper–Pearson test confirms both tails of a correct interval with probability 0.19, 0.44, 0.63, 0.76 and 0.85 with 200, 300, 400, 500 and 600 individuals (Figure 1b).
This probability first reaches 0.80 at 482 and stays above it from 554; it is not monotone because the largest acceptable count increases in steps.
With no individual outside the interval, confirmation is possible only from 59.

The required sample size depends on the tolerance (Table 1).
Of the settings we considered, only a tripling of a 5% tail can be detected and confirmed with fewer than 100 individuals.

**Table 1. Local individuals needed to verify a transferred reference interval.** Detection is the smallest sample size at which the best level-0.05 test has 80% power against the hardest unacceptable transfer in one tail. Best test is the smallest at which any level-0.05 test confirms one tail of a correct interval with probability 0.80. The Clopper–Pearson columns give the first sample size with probability 0.80 and, in brackets, the size from which it stays there.

| Nominal tail | Tolerance | Detection | Confirmation: best test, one tail | Confirmation: Clopper–Pearson, one tail | Confirmation: Clopper–Pearson, both tails |
|---|---|---|---|---|---|
| 1% | 2% | 849 | 930 | 969 (1,091) | 1,271 (1,390) |
| 1% | 3% | 262 | 299 | 303 (392) | 392 (478) |
| 2.5% | 3.75% | 1,165 | 1,217 | 1,232 (1,353) | 1,652 (1,770) |
| 2.5% | 5% | 336 | 359 | 361 (434) | 482 (554) |
| 2.5% | 7.5% | 104 | 117 | 120 (138) | 155 (173) |
| 5% | 10% | 164 | 175 | 179 (203) | 239 (263) |
| 5% | 15% | 50 | 57 | 59 (68) | 76 (85) |

### The guideline rule

The CLSI two-stage rule rejects a correct interval 0.8% of the time and uses 21.5 individuals on average.
Against the hardest unacceptable transfer, under which 7.4% of healthy individuals fall outside the interval, it rejects 4.5% of the time.
The best possible test with 20 individuals and the same false rejection rate has power 5.0%, so the rule attains 88% of what is achievable, or 84% when compared with a test that uses its average of 23 individuals.
The single-stage version rejects a correct interval 7.5% of the time and the hardest unacceptable transfer 18% of the time.
This is 79% of the power of the best test with 20 individuals at that error rate.

### Simulation

With no shift, the binomial test rejected 2.9% to 5.2% of sites, the CLSI two-stage rule 1.0%, and the z-score test 5.4% to 5.7% (target 5%).

Transfers close to the tolerance were often missed by every test (Figure 2).
A location shift of 0.25 SD put 5.5% of individuals above the interval.
With 80 individuals, the binomial test detected it with probability 0.28 (0.26, 0.29) and the z-score test with probability 0.55 (0.53, 0.57).
A reversed skewness put 5.6% above the interval and was detected with probability 0.29 (0.28, 0.30) and 0.17 (0.15, 0.19), respectively.

Larger failures were detected when they affected both tails.
A scale factor of 1.5 put 9.1% of individuals below the interval and 11.9% above.
With 40 individuals, the binomial test detected it with probability 0.87 (0.87, 0.88) and the z-score test with probability 0.96 (0.95, 0.97).
A location shift of 0.5 SD and contamination each put about 10% of individuals in one tail only.
The binomial test then had power 0.59 (0.58, 0.61) and 0.61 (0.60, 0.61) with 40 individuals, and 0.83 (0.82, 0.84) and 0.84 (0.84, 0.85) with 80.

With 20 or more individuals, the z-score test had higher power than the binomial test for location and scale shifts. However, it also rejected intervals that were acceptable by our definition.
A scale factor of 0.8 reduces both tails to below 1%, and the z-score test rejected it with probability 0.35 (0.33, 0.37) with 40 individuals.

Contrary to our original prediction, the conformal rank test did not need the fewest individuals.
Its power with 40 individuals, averaged over the six unacceptable shifts in Figure 2 and the 0.75 SD location shift, was 0.53, compared with 0.62 for the z-score test.

![**Figure 2. Probability that each test rejects the transferred interval, by type of shift.** Titles give the proportions of local healthy individuals below and above the 95% interval; every shift shown is unacceptable at a 5% tolerance. The CLSI two-stage rule is plotted at its average sample size. Bars are 95% bootstrap intervals over 50 fitted reference intervals. The gray line marks 80% power.](figures/fig-power.png)

## Discussion

We have shown that verifying a transferred reference interval with tens of local individuals will rarely confirm that its false-positive rate is acceptable.
For a tolerance of twice a 2.5% tail, no test detects the hardest unacceptable transfer with 80% power using fewer than 336 individuals.
No test confirms even one tail of a correct interval with 80% probability using fewer than 359.
These bounds hold for any test and any fixed interval, whether it comes from a laboratory, a growth chart or a brain chart.

Our results agree with recent studies showing that 20 individuals are too few [@hoffmann_2026; @beck_2026], and add that a better test would not solve the problem.
The guideline rule attains most of the power achievable at its sample size and error rate, so it remains reasonable as a screen for large failures.
However, a laboratory that passes the rule learns little about its false-positive rate and should not describe the pass as evidence that the interval is correct.

There are several limitations.
First, the bounds describe the worst case, and specific shifts are easier to detect.
A site that expects a location shift, for example from a new scanner, needs fewer individuals.
Second, the bounds assume an interval that is exactly correct in its source population, and an interval estimated from a small source sample has additional error.
Third, our definition of an unacceptable transfer counts only false positives.
An interval that is too wide misses true abnormality, and a definition that includes sensitivity would need its own sample size analysis.
Fourth, we did not use real data, so our results do not show how often transfers fail in practice.

Altogether, we recommend that laboratories and clinics treat a passed verification as a screen for large failures and report the upper confidence bound on each tail proportion.
Those that need to confirm that a transferred interval is acceptable should plan for several hundred local individuals, or consider indirect methods that use routine patient data [@hoffmann_2026; @beck_2026].

## Use of AI

AI agents (Claude) derived the bounds, wrote the code, ran the simulations and wrote this text at the direction of a person, who chose the question.
A separate agent then re-derived every exact number with its own code, checked the simulated powers with an independent simulation, and corrected errors in an earlier draft; its report is in `verifications/`.
The CLSI guideline and Goossens et al. were not read in full and are cited as described by Ozarda et al. and Hoffmann et al.
No person has yet checked the proofs, the code or the text.

## Data and code availability

This study uses no participant data.
The code and simulated results are in `projects/mmx76/P-0008-reference-interval-verification`, and `check_numbers.py` there re-derives the exact numbers with the Python standard library.

## References
