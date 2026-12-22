# Pre-registration: Should we continually update lab limits as samples come in?

Question: [P-0016](../../../priorities/P-0016.md), "Should we continually update lab limits as samples come in?"

Written by: AI (drafted by Claude for the account that opens the pull request). No person has run any part of this plan yet.

Status of the data: no laboratory value, brain measure or scan date has been downloaded or analysed for this plan. NHANES files that this plan uses have already been analysed for two companion studies, P-0007 and P-0011, by separate AI sessions. The P-0007 results from NHANES are the ones that bear on this plan. Nobody who wrote or directed it had seen them when its hypotheses were settled, and the AI session that wrote it still hasn't (section 11). No rate of any method has been estimated by simulation. The code was written before registration and tested on tiny made-up inputs. The numbers in sections 4 and 7 come from probability theory alone (`code/theory.py`). Section 11 lists everything looked at before registration.

## 1. What the question means here

A 95% reference interval should flag 5% of healthy people. A site usually borrows one, then collects its own samples one at a time. This study asks how to learn the site's own interval from those samples and keep it right, in three settings:

1. **Healthy only.** Every new sample is from a healthy person and nothing changes.
2. **Contaminated.** An unknown share of the new samples comes from unhealthy people.
3. **Scanner change.** The samples are healthy, but at some point the measuring device changes. In the blood test data below, the change is a new laboratory and analyzer.

The settings pull in different directions. While nothing changes, every sample helps. After a change, the old samples make the interval wrong. So a method needs a way to learn limits and a rule for which samples to keep.

"Lab limits" here means a reference interval, whether it comes from a laboratory or a scanner. An interval that is borrowed and never updated is the baseline in every setting. Three hypotheses test updating against never updating, one for each setting (section 8). How to update, and whether to adjust for age, are planned comparisons reported as estimates, without a test (section 9). The answer can differ by setting, because the borrowed interval may start out nearly right. Updating then can't gain much until something changes, so what matters is that it does little harm.

The false positive rate (FPR) is the total share of healthy people outside the interval in use, below or above it. The target is 5%. Two outcomes are followed everywhere:

- **Primary: has the FPR doubled?** An average FPR above 10% is treated as a problem. **Close** means an average of at most 10%.
- **Secondary: exactly 5%.** The target is an FPR of exactly 5%. The outcome is the average distance from it, in either direction, with no pass or fail. It also shows an interval that has become too wide, which in setting 2 means missed disease and which a limit at 10% can't see.

Doubling is the account owner's judgment of what matters, and it has a precedent. The usual check of a borrowed interval accepts it when at most 2 of 20 healthy people, 10%, fall outside. Ozarda et al. (2019), who describe that rule, give no reason for the cutoff. Laboratory quality goals for bias are stricter: a bias at the edge of the weakest of three grades leaves about 6.7% outside (1.0% on one side and 5.7% on the other), and at the middle grade 5.8% (Fraser 2009). A short search found no source that sets a limit from the harm of false positives. That is why the distance from exactly 5% is reported beside every 10% result.

An average hides luck, because each site gets only one stream of samples. So every curve is shown with a band that holds 90% of single streams.

This is about an interval for a population. Personalized reference intervals, which update one person's range from that person's own earlier results, answer a different question.

## 2. What is already known

- Chen AA et al. (2026). Calibration of MRI-based reference intervals to new samples. *Imaging Neuroscience*, doi 10.1162/IMAG.a.1290. Introduces ReForm, which corrects a borrowed interval with one fixed set of local samples by conformal prediction. Recommends 80 samples for a 95% interval. It names changes over the course of a study as a risk and leaves them to future work.
- Ozarda Y, Higgins V, Adeli K (2019). Verification of reference intervals in routine clinical laboratories. *Clin Chem Lab Med* 57(1):30-37, doi 10.1515/cclm-2018-0059. Describes the 20-person check.
- Fraser CG (2009). Biological variation data for setting quality specifications. Essay, Westgard QC. Gives the share of people outside each limit at three grades of bias, following Gowans et al. (1988), which was not read.
- Wei Y, Pere A, Koenker R, He X (2006). Quantile regression methods for reference growth charts. *Stat Med* 25(8):1369-1382, doi 10.1002/sim.2271. Fits age-specific limits directly, without assuming a distribution.
- Romano Y, Patterson E, Candès E (2019). Conformalized quantile regression. arXiv 1905.03222. Corrects quantile regression limits with conformal prediction, for one fixed set of samples.
- Thienpont LM, Stöckl D (2018). Percentiler and Flagger. *J Lab Med* 42(6):289-296, doi 10.1515/labmed-2018-0030. Tracks each laboratory's patient medians and the share of results flagged. It watches a fixed interval and doesn't update it.
- A pipeline for the fully automated estimation of continuous reference intervals using real-world data (2023). *Sci Rep* 13, doi 10.1038/s41598-023-40561-3. Estimates intervals from routine patient results in one fixed batch. "Continuous" there means across age.
- A parametric empirical Bayes approach to personalized reference intervals and reference change values (2025). *Clin Chem* 71(11):1147-1157, doi 10.1093/clinchem/hvaf092. An example of the within-person question.
- Gibbs I, Candès E (2021). Adaptive conformal inference under distribution shift. arXiv 2106.00170. Angelopoulos A, Candès E, Tibshirani R (2023). Conformal PID control for time series prediction. arXiv 2307.16895. Nudge the limits after every sample, so that the long-run rate is right whatever changes.
- Vovk V et al. (2021). Retrain or not retrain: conformal test martingales for change-point detection. arXiv 2102.10439. Shin J, Ramdas A, Rinaldo A (2022). E-detectors. arXiv 2203.03532. Signal a change from ranks, with a limit on how often false alarms occur. The monitor in section 3 is built from these.
- Han E, Huang C, Wang K (2024), arXiv 2406.06516, and Liang J, Ren Z, Chen Y, arXiv 2602.16537. Choose the window, or restart, by detecting drift, for prediction intervals in general.
- Clarkson J et al. (2024). Split conformal prediction under data contamination. arXiv 2407.07700. Shows when contaminated calibration samples make conformal intervals too wide or too narrow.

To our knowledge, no study has tested how a population reference interval should update itself as samples arrive, with the rate among healthy people followed at every sample size. That rests on a search of a few sources, not a systematic review.

## 3. Methods

### Two ways to learn the limits

Let L(x) and U(x) be the borrowed limits for a person with age and sex x, and let n be the number of local samples in the set being learned from. Alpha is 5%.

Every interval in this study is a pair of quantiles, with no distribution assumed. Without age and sex they are sample percentiles. With age and sex they come from **quantile regression**, which fits the 2.5% and 97.5% limits directly as

$$
q_\tau(x) = \beta_{\tau,0} + \beta_{\tau,1} \mathrm{sex} + \beta_{\tau,2} s_1(\mathrm{age}) + \beta_{\tau,3} s_2(\mathrm{age})
$$

where s₁ and s₂ are a natural cubic spline with two degrees of freedom (knots at 20, 50 and 80 years).

**Conformal prediction (lead method).** The borrowed limits keep their shape, and each is moved by a constant. This is conformalized quantile regression with a separate correction for each limit, as in ReForm. The residuals of the n samples are

$$
e_i^{L} = L(x_i) - y_i
\qquad
e_i^{U} = y_i - U(x_i)
$$

and each limit moves outward by the k-th smallest of its own residuals (inward if that is negative), where

$$
k = \min\left(\left\lceil (1-\alpha/2)(n+1) \right\rceil, n\right)
$$

**Refitted quantiles (comparison).** The 2.5% and 97.5% quantiles are estimated again from the n samples, and the borrowed interval is not used. Without age and sex these are the sample quantiles: the sample at rank ⌈0.975 n⌉ for the upper limit, and the same rank counted from the top for the lower limit. With age and sex, all four coefficients of each limit are fitted again by quantile regression. When several solutions fit equally well, the solver's is used.

So the two differ in how much is learned from local samples: one number per limit, or all four.

### Three rules for which samples to keep

- **All samples.** Every local sample so far.
- **Last 79.** A sliding window. This is ReForm's recommended 80 samples, less one, because 79 is where the average rate is exactly 5% (section 4).
- **Restart after a change.** Every sample since the last detected change, found by the monitor below.

Two ways to learn and three rules give six methods. The baseline is the **borrowed interval, never updated**. Main figures show the three conformal versions and the baseline, with refitted quantiles in their own figure.

**Start.** Every method uses the borrowed interval until 20 local samples have arrived. Below 39 samples each conformal limit rests on the most extreme sample and the average total rate is 2/(n + 1). That is exactly 10% at 19 samples and 9.5% at 20, the first size that is clearly close.

### The monitor

Each new sample is ranked among the samples kept so far, using its position within the borrowed limits, (y - L(x)) / (U(x) - L(x)), or its raw value without age and sex. Ties are broken at random. The rank gives a number u between 0 and 1 that is uniform as long as nothing changes, whatever the distribution. With z the normal score of u and φ the standard normal density, four bets are placed on what a change would look like:

$$
f_b(u) = \frac{g_b(z)}{\varphi(z)}, \qquad z = \Phi^{-1}(u)
$$

where g is a normal density with mean +1, mean -1, spread 1.5 or spread 1/1.5. Each bet's evidence starts at 0 and is updated as

$$
R_{b,t} = \left(1 + R_{b,t-1}\right) f_b(u_t)
$$

The alarm sounds when the average of the four reaches A = 1,000. While nothing changes, the average wait for the first false alarm is at least 1,000 samples, and the chance of one within the first t samples is at most t/A, however often anyone looks.

At an alarm, the change is dated to the starting point that gives the leading bet its largest product of f up to now. Samples before it are dropped, but the last 20 are always kept. The monitor then starts again.

### When the change is known

A site often knows the day its scanner changed. Restarting on that day, with the interval then in use kept until 20 new samples have arrived, is run as a benchmark in setting 3. It shows what the monitor loses by having to find the change.

### Left out

- *A Bayesian blend of the borrowed interval and local samples.* Its answer depends on how much weight the borrowed interval gets, which is a separate question.
- *Indirect methods* that separate healthy from unhealthy results statistically. They are the natural next step if setting 2 shows a large problem, but they work on large batches.

## 4. Where the two ways of learning agree

This part is mathematics, not a hypothesis.

**Without age and sex they are nearly the same.** Subtracting a fixed limit doesn't change the order of the samples. So the conformal upper limit is simply the k-th smallest sample, and the refitted one is the sample at rank ⌈0.975 n⌉. The two ranks are equal or differ by one:

$$
\left\lceil 0.975(n+1) \right\rceil - \left\lceil 0.975 n \right\rceil \in \{0, 1\}
$$

They differ by one at 39 of every 40 sample sizes, so conformal prediction is the refitted quantile, moved out by one sample. With age and sex, the same holds for a quantile regression that keeps the borrowed slopes and re-estimates only its intercept.

That one sample matters most between about 40 and 100 samples, but never enough to double the rate. With c = n + 1 - k, the true rate for continuous data follows a Beta(2c, n + 1 - 2c) distribution. Each cell gives the average rate, with the range that holds 90% of single samples in brackets:

| Local samples | Conformal | Refitted |
|---|---|---|
| 20 | 9.5% (1.8 to 21.6) | 9.5% (1.8 to 21.6) |
| 28 | 6.9% (1.3 to 15.9) | 6.9% (1.3 to 15.9) |
| 39 | 5.0% (0.9 to 11.6) | 5.0% (0.9 to 11.6) |
| 40 | 4.9% (0.9 to 11.3) | 9.8% (3.5 to 18.3) |
| 60 | 3.3% (0.6 to 7.7) | 6.6% (2.3 to 12.4) |
| 79 | 5.0% (1.7 to 9.5) | 5.0% (1.7 to 9.5) |
| 80 | 4.9% (1.7 to 9.4) | 7.4% (3.3 to 12.7) |
| 100 | 4.0% (1.4 to 7.6) | 5.9% (2.6 to 10.2) |
| 200 | 5.0% (2.7 to 7.7) | 6.0% (3.5 to 8.9) |
| 500 | 4.8% (3.3 to 6.5) | 5.2% (3.7 to 6.9) |
| **At most 10% from** | **19** | **19** |

**With age and sex they differ.** Conformal prediction keeps the shape of the borrowed curve and moves it. Refitting learns every coefficient again, which costs samples. For a refit with d coefficients per limit and continuous data, the average total rate satisfies

$$
\left| E[\mathrm{FPR}] - 5\% \right| \le \frac{2d}{n+1}
$$

This follows from the argument that a new person above the limit fitted without them is still on or above it when it is fitted with them (compare Gibbs, Cherian and Candès 2023, arXiv 2305.12616). With d = 4 the upper limit is 15% at 79 samples and 10% at 159. Fitted limits can also cross at some ages when n is small, and then everyone of that age counts as outside. In return, a refit can follow a site whose age curve has a different shape. Conformal prediction then still gives 5% overall, but can be wrong at particular ages.

**Looking after every sample.** From 39 samples on, the conformal average is at most 5% at each n, for the next healthy person, however many times the interval has been updated. It is an average over possible samples, not a promise about one site. It no longer holds exactly after an alarm, because the restart point is chosen by looking at the data. Setting 3 measures how much that costs.

## 5. Simulated streams

Each stream is simulated 10,000 times. Quantile regression is slow, so refitted quantiles with age and sex are refitted at 20 samples and then at every 10th, in 2,000 streams, and are compared with conformal prediction in the same streams at the same sample counts. The FPR of the interval in use is computed exactly from the known healthy distribution after every sample, so there is no test-set noise.

| Setting | Main case | Other cases |
|---|---|---|
| 1. Healthy only | 1,000 healthy samples | none |
| 2. Contaminated | 1,000 samples, 20% from unhealthy people whose values are shifted up by 2 SD | Shares of 5%, 10% and 50%; shifts split evenly up and down |
| 3. Scanner change | 200 samples, then an upward shift that takes a correct interval from 5% to 20% outside (1.11 SD), then 500 more | 15% and 40% outside (0.91 and 1.71 SD); spread 1.53 times larger (20% outside); spread 25% smaller; the main shift spread evenly over 200 samples; 500 samples before the change |

Every case is run on two kinds of data:

- **No age or sex:** standard normal values, with a correct borrowed interval at the start.
- **With age and sex:** ages uniform from 20 to 80 and half of each sex. The mean is 100 at age 50, rises by 0.2 a year and is 3 higher in one sex. The SD is 10 at age 50 and rises by 0.05 a year. Values around the mean are either normal or skewed (a gamma distribution with shape 4, which has a skewness of 1). Every percentile is then a straight line in age, so quantile regression has the right form. The borrowed interval is the exact pair of 2.5% and 97.5% lines, which is what quantile regression would give in a very large source sample. A scanner shift adds the same amount to everyone, and shifts and spread changes are sized to give the same rates outside as above. Unhealthy people are moved up by 2 SD for their age. These are made-up round numbers, not estimates from any dataset.

In this main case the borrowed lines have the right shape, which favors conformal prediction. In one extra case the site's mean rises by 0.4 a year instead of 0.2, matched at age 50, so the borrowed shape is wrong. The rate is then also reported by age third. This is where refitted quantiles should win.

## 6. Real data

| Source | In `datasets/`? | Access and terms | Use |
|---|---|---|---|
| NHANES, four cycles: 2013-2014, 2015-2016, 2017-2018 and August 2021-August 2023. Standard biochemistry profile, demographics and questionnaire files | Not on the restricted list or the no-AI list | Public files, no account. The data user agreement allows statistical reporting and analysis only, and forbids identifying anyone. It says nothing about AI tools | Main real-data analysis, all three settings |
| IXI: demographics table with a scan date for each person, and FreeSurfer tables of cortical regions already computed by the *brainnet* R package | Not on the restricted list or the no-AI list | CC BY-SA 3.0 on the project's page, no account mentioned. The page doesn't mention AI tools. The package is under an MIT licence | Second analysis: real scan dates and a real scanner change |

No data are committed, only code and summary tables.

### 6.1 NHANES: real blood tests, real diagnoses and a real change of analyzer

NHANES releases no exam dates, only the two-year cycle and a six-month season without the year. So the order between cycles is real, and the order within a cycle is random.

**Analytes, healthy people, weights and intervals** are those of the companion plan [P-0007](../P-0007-verify-reference-interval/PREREGISTRATION.md), section 5.1: 19 analytes, separate intervals for women and men, and adults aged 20 to 79 without the listed diagnoses, pregnancy or fair or poor self-rated health. No laboratory value is used to define health. The borrowed interval is the weighted 2.5th to 97.5th percentile in 2013-2014. P-0007 uses sex only. This plan also adjusts for age, as described next.

**Two kinds of limits, on the same streams.** Women and men have separate streams.

- **With age (main).** The borrowed limits are the 2.5% and 97.5% weighted quantile regressions on age among healthy people in 2013-2014, with an intercept and the two spline terms, so three coefficients per limit. Conformal prediction moves each limit by a constant. Refitting learns all three coefficients again.
- **Sex only (comparison).** The weighted percentiles, the same at every age.

Age is given in whole years at screening. In all four cycles everyone aged 80 or over is recorded as 80, so 80 isn't a real age. Nobody recorded as 80 is in this sample, which stops at 79, and the spline's outer knot at 80 rests on no top-coded values.

**Streams.** Each cycle's weighted distribution of healthy people is treated as the truth for that period. Samples are drawn from it at random with replacement, with probability proportional to the survey weight, and the FPR is computed exactly from the same distribution. Each stream is drawn 2,000 times for each analyte and sex, and each drawn person brings their own age and value. Refitting on age is slow, so it is done at 20 samples and then at every 10th, in the first 500 healthy streams and the first 200 streams of the main contaminated case and the timeline. It is compared with conformal prediction in the same streams at the same sample counts. This keeps the real shapes, rounding and size of change. It doesn't add independent people.

- **Healthy only:** 500 healthy people from 2015-2016.
- **Contaminated:** the same, with 20% of samples drawn from adults of the same sex and cycle who fail the health rules. Pregnant women are left out altogether. Shares of 5%, 10% and 50% are also run. By the companion plan's estimate, about half of adults fail the rules, so 50% is close to taking everyone who walks in.
- **Timeline with two changes:** 200 healthy people from 2015-2016, then 500 from 2017-2018, then 500 from 2021-2023, in the real order of the cycles. In 2017-2018 the laboratory changed and the analyzers went from Beckman Coulter to Roche. In 2021-2023 the laboratory was the same, with a newer analyzer model. The interval is borrowed from 2013-2014, as in the other streams.

**Why both changes are in one stream.** Few blood tests move far enough in one change to double the FPR. A rough calculation used only the conversion equations printed in the NHANES documentation and typical adult limits from general knowledge (`code/documented_changes.py`). It suggests about 3 blood tests above 10% after the first change, and about 7 of 19 in at least one of the two later cycles. Several of them are borderline, so these counts could easily be off by two or three. With one change, H1 would probably have had too few to test.

An analyte and sex is used if every cycle in the stream has at least 400 healthy people with the measurement. Adjusting for age loses nobody, because everyone's age is recorded. Results by age group (20 to 39, 40 to 59 and 60 to 79) also need at least 100 healthy people in each group in every cycle. The counts by age aren't known yet, and the oldest group will be the smallest, because more of its people fail the health rules.

### 6.2 IXI: real scan dates and a real scanner change

IXI holds nearly 600 healthy people scanned at three London hospitals, on a Philips 1.5T (Guy's), a Philips 3T (Hammersmith) and a GE 1.5T scanner. It is the only open set of healthy people with real dates that the search found.

**Measures.** Thickness, surface area and gray matter volume in each of the 68 cortical regions, so 204 measures. They serve as many examples of a measurement that depends on age and sex. No brain chart is used.

**Starting interval.** No second dataset is needed. The first half of the people at Guy's, by scan date, plays the part of the earlier sample. Quantile regression with age and sex is fitted to them for each measure, and gives the starting limits. Those limits can average up to 10% outside with 160 people in that half, and up to 13% with 100 (section 4), so the stream also shows how quickly each method corrects a rough start.

**Stream.** The second half of Guy's in order of scan date, then everyone at Hammersmith in order of scan date. People scanned on the same day are ordered by their ID. The two hospitals may have scanned over the same months, so joining them imitates a scanner upgrade and isn't a record of one. Each new person is judged by the interval in use before they are added. The outcome is the share flagged, averaged over the 204 measures, in blocks of 20 people.

**Does the real order matter?** Within the Guy's part of the stream, the share flagged from the 40th person on, with conformal prediction on all samples, is compared with the same share in 1,000 random orders. A share above 95% of them is a sign of drift that random-order studies miss.

The files are opened only after this plan is merged. If the dates are missing for more than 10% of people, or fewer than 200 people at Guy's or 100 at Hammersmith remain, the IXI analysis is reported as a description only.

## 7. Outcomes

After each sample, the outcome is the FPR of the interval in use. All rates are totals over both tails.

- **Setting 1, getting close.** The average rate and its 90% band at each n, and the smallest n from which the average stays at or below 10%. Also the share of single streams whose own rate is above 10%.
- **Setting 2, missed abnormality.** The FPR among healthy people alone is misleading here, because unhealthy people push the limits outward and the rate can look fine or too low. So the main outcome is the share of unhealthy people flagged, computed exactly from the distribution the unhealthy samples are drawn from, next to the share flagged by the correct healthy interval. The healthy FPR and the movement of each limit in SD are reported beside it.
- **Setting 3, recovery.** The number of samples after the change until the average rate is back at or below 10% and stays there for the rest of the stream. If it never happens, the answer is "more than 500". Also the share of the samples after the change at which the average rate was above 10%.
- **In every setting, the distance from exactly 5%.** The average distance is reported beside each result above, as the secondary outcome.
- **What age adjustment gains and costs (NHANES).** The limits with age and the sex-only limits are compared on three things:
  - *Fairness across ages.* The **age gap** is the distance between an age group's average rate and 5%, averaged over the three groups.
  - *Samples.* The number of samples needed to get close with each kind of limits, and the number from which refitted limits have a smaller age gap than conformal ones.
  - *Disease found.* The share of unhealthy people flagged in each age group, and how far it exceeds the share of healthy people of the same age group flagged, weighted by the ages of the unhealthy people.

**What theory predicts.** With very many samples and unhealthy people shifted up by 2 SD, a correct interval flags 52% of them. An interval learned with 20% contamination flags 12%, while its healthy FPR falls to 3.2%. At 50% contamination the healthy FPR is 5.0% and 5% of unhealthy people are flagged, so the usual check would see nothing wrong.

For the main shift in setting 3, conformal prediction is close again after:

| Samples before the change | All samples | Last 79 |
|---|---|---|
| 200 | 43 | 14 |
| 500 | 110 | 14 |
| 1,000 | 221 | 14 |

So the more a site has collected, the longer keeping everything holds it back. A restart at a known change is close from 20 samples, by construction. The window gets there sooner because its lower limit still rests on old samples, which leaves that tail nearly empty. How soon the monitored restart recovers has no simple formula and has not been computed.

**What theory says about age.** An interval that ignores age can be right overall and wrong at most ages. Take the made-up population of section 5 for one sex, with normal values, a correct sex-only interval and unhealthy people moved up by 2 SD for their age. Limits with age flag 5% of healthy people and 52% of unhealthy people at every age. Sex-only limits, which also flag 5% of healthy people overall, flag:

| Rise in the mean per year | Healthy, 20-39 | Healthy, 40-59 | Healthy, 60-79 | Unhealthy, under 50 | Unhealthy, 50 and over |
|---|---|---|---|---|---|
| None | 2.8% | 4.9% | 7.3% | 44% | 56% |
| 0.1 | 3.2% | 4.6% | 7.2% | 35% | 59% |
| 0.2 (section 5) | 4.0% | 3.9% | 7.0% | 26% | 60% |
| 0.4 | 5.9% | 2.2% | 6.9% | 11% | 58% |

(The first row still differs by age because the spread grows with age.) So in this example, where values rise with age and disease raises them further, ignoring age mostly costs the young. Their disease is missed, while some older people are flagged only for being older. If unhealthy people are mostly older, adjusting for age can lower the share of them flagged and still be the better interval. That is why the comparison with healthy people of the same age is reported.

The price depends on how the limits are updated:

- **Conformal prediction costs no extra samples.** Its average overall rate follows section 4 whatever the starting limits are, so it is close from 19 samples with or without age. What it relies on is the borrowed age pattern: if that is wrong at the new site, the overall rate is still right and the rates by age are not.
- **Refitting costs samples.** With three coefficients the average rate can be as high as 12.5% at 79 samples and is only sure to be at most 10% from 119. In return it learns the site's own age pattern.

## 8. Hypotheses and decision rules

There are three hypotheses, one for each setting. Updating means conformal prediction with the monitored restart. Never updating means keeping the borrowed interval. Both use limits with age, on the same NHANES streams.

- **H1 (after a change, updating helps).** Over the 1,000 samples after the 2017-2018 analyzer change, which include the second change, the average rate is above 10% for a smaller share of samples with updating than without.
- **H2 (while nothing changes, updating does little harm).** With healthy people only, over all 500 samples, a single stream's own rate is above 10% in at most 5 percentage points more of the samples with updating than without.
- **H3 (with unhealthy people mixed in, updating hides disease).** With 20% contamination, after 500 samples, updating flags a smaller share of unhealthy people than never updating.

**Test.** For H1 the average rate over replicates is taken at each sample first, and then the share of samples above 10%. For H2 and H3 the outcome is averaged over replicates. Each is then averaged over the two sexes, giving one paired difference per analyte. For H2, the 5 points are first subtracted from each difference. A one-sided Wilcoxon signed-rank test over the analytes is used, with p < 0.04 for H1 and H2 and p < 0.01 for H3. "Yes" needs both H1 and H2, and the warning needs H3, so the chance that either statement is made wrongly is at most about 5%. H3 gets the smaller share because its effect should be large. Analytes with a difference of exactly zero are dropped from the test, and their number is reported. Analytes measured in the same people are correlated, so the p-values are approximate.

**Estimates.** Each result is reported with the median and the mean difference over the analytes, each with a 95% interval from 10,000 bootstrap samples of analytes, and the number of analytes on each side of zero. Both are given because an analyzer change may double the rate for only some blood tests, and then the median difference can be exactly zero. For H1 and H2 the difference in the average distance from exactly 5%, the secondary outcome, is reported in the same way, with no pass or fail.

**When H1 can't be tested.** Updating can only help where a change moved the rate. If the borrowed interval has an average rate above 10% after either change for fewer than 5 analytes, the smallest number that can reach p < 0.04, H1 is reported as untestable, and that is the finding. By the rough calculation in section 6.1 it should be testable, but not by much. The secondary outcome needs no such count, so it is reported either way.

**What to expect.** These are not blind guesses. H1 depends on the monitor, which hasn't been tested. H3 is likely to hold, because theory already shows how far contamination pushes the limits. H2 is less certain. With continuous data and a borrowed interval that is exactly right, theory puts the share at 1.2% when every healthy sample is kept and at 4.2% with the last 79, against the margin of 5. The restart should fall between them if false alarms are rare. H2 looks at single streams because an average can't show the harm that updating does while nothing changes, which is bad luck at one site. A margin on the average distance would mean less: doubling is a distance of 5 points, and theory puts the extra distance at 1.3 to 2.0 points, so that test couldn't fail.

**The answer to the question:**

| H1, after a change | H2, while nothing changes | Answer when samples are known to be healthy |
|---|---|---|
| Supported | Supported | Yes, keep updating |
| Supported | Not supported | Only after a change, not routinely |
| Not supported | Either | No evidence that updating is worth it. Keep the interval and verify it |
| Untestable | Either | Not answered by these data. The estimates are reported |

H3 decides the answer when some samples may come from unhealthy people. If it is supported, the answer there is no, whatever the table says: don't update unless the people are known to be healthy. If it isn't, that is not proof that updating is safe, and the estimate is reported without a recommendation. The same three comparisons are reported from the simulations as estimates.

## 9. Planned secondary analyses

None of these has a test or a verdict, and none changes the answer in section 8.

### 9.1 How to update, and whether to adjust for age

In NHANES, each comparison is one paired difference per analyte, reported as in section 8 under "Estimates". In simulation, the average rate at each sample count has a 95% interval from the spread between streams, and a number of samples is given with the numbers at the two ends of that interval. The first four use limits with age, and all but the first use conformal prediction.

| Comparison | Data | What is reported |
|---|---|---|
| Refitting or conformal prediction | Simulated setting 1 with age and sex, for normal and for skewed values. NHANES, healthy only | Samples needed before the average rate stays at or below 10%, keeping all samples. A method that isn't close by 500 samples in NHANES counts as 510, and in simulation as "more than 1,000" |
| Monitored restart or all samples | NHANES timeline, the 1,000 samples after the first change | Share of samples with an average rate above 10%, and how many analytes the changes moved above 10% |
| Monitored restart or the last 79 | NHANES, healthy only, samples 401 to 500 | Average distance from exactly 5% |
| Learning with or without contamination | NHANES, 20% contamination, after 500 samples, keeping all | Share of unhealthy people flagged |
| Limits with age or sex only | NHANES, healthy only, after 500 samples, keeping all | Age gap (section 7) |

The second, third and fourth are also reported with sex-only limits.

**Recommendations.** They rest on these estimates, by rules fixed here. They are descriptive: an estimate can point the wrong way by chance, so each is given with its interval.

- **How to update.** Conformal prediction with a monitored restart is the default if three things hold. The mean difference favors it over keeping all samples in the timeline. The mean difference favors it over the last 79 in the healthy stream. And in the main simulated change it recovers within twice the number of samples needed when the change is known. Otherwise the recommendation is the rule that did best in each setting, with its cost.
- **Age.** Limits with age are recommended if their mean age gap is smaller than that of sex-only limits. The report then says for which blood tests they matter, by the change in the age gap, and what they do to the share of disease found. If fewer than 10 analytes have enough people in every age group, no recommendation is made.
- **Refitting on age** is recommended only from the number of samples at which its average rate is close and its age gap is smaller than conformal prediction's. If that isn't reached by 500, the answer is "more than 500".

### 9.2 Other analyses

1. **Dropping flagged people.** The obvious fix for contamination is to leave out anyone the current interval flags. That also removes 5% of healthy people, which narrows the next interval, which removes more. With healthy people only and no sampling error, theory puts the healthy FPR at 26% after 1,000 samples when all are kept and at 75% with the last 79. This is simulated for healthy and contaminated streams, with every rule for keeping samples, and run in NHANES. A person who is left out isn't seen by the monitor either.
2. **Online conformal prediction.** Quantile tracking keeps only the two limits. After each sample a limit moves out by 0.975 of a step if the person fell beyond it, and in by 0.025 of a step otherwise. The step is 0.3 SD, where the SD is the borrowed interval's average width divided by 3.92. It is the largest of five tried in theory (0.1 to 0.5) whose long-run 95th percentile (9.0%) is no higher than the window's (9.5%).
3. **Refitted quantiles** with all three rules in settings 2 and 3, in simulation and in NHANES, with age and without.
4. **Other settings of the rules:** windows of 39, 119 and 199, and alarm limits of 200 and 5,000.
5. **False restarts** in setting 1 and in contaminated streams, the delay until the alarm, and the error in dating the change.
6. **Per tail,** each against its own 2.5%, with 5% as the limit. After an upward shift the lower tail empties, which the total can hide.
7. **Width** of each interval relative to the correct one.
8. **The other cases** in section 5.

Anything else is exploratory and labelled so.

## 10. Code, checks and deviations

The code is in `code/`, and `code/test_code.py` tests it on tiny made-up inputs: ranks against section 4, the monitor and every rule for keeping samples against a slow, direct version, quantile regression against a second formulation, the made-up populations against their definitions, and the decision rules against small examples worked out by hand. The NHANES table is built with P-0007's code, so the health rules are the same.

Two checks need full simulations, so they run first after this plan is merged and before any other result: the rates in setting 1 without age and sex against the Beta distribution of section 4, and the monitor's average wait for a false alarm against A.

Any change goes in a dated `AMENDMENT-YYYY-MM-DD.md` beside this file before the affected analysis is run. The terms of the IXI tables, and the FreeSurfer version behind them, are checked at the source before download.

**What will be shared.** The code written so far is public with this plan. After this file is merged and locked, this folder also gets the remaining code, a README with sources, download dates and terms, and summary tables by setting, method and analyte. No participant-level table is committed.

## 11. Work done before registration

- **Earlier results on monitoring were seen.** In work by AI agents for the account owner in December 2026, not published in this repository, a simulation asked how to monitor a site after its chart was adapted. Adapting on 20 controls and then monitoring as if the adaptation were exact raised a false alarm at 73% of well-calibrated sites. Ranking each new control among the site's own earlier ones stayed valid (3% to 4%), but took a median of 208 controls to notice a change that made the lower tail four times too large. A monitor fixed to the first 40 to 300 controls was valid and slower still. The monitor in section 3 uses ranks, and restarts its evidence at every sample, because of those results. They concern detection only. How the interval performs after a restart was not studied.
- **An earlier study with restricted data was seen.** The account owner ran analyses of verifying and calibrating brain charts with a restricted collection, not named here, whose terms don't allow its results to be shared. The companion plans describe them, and neither describes any result on updating. No number from them is used here. The collection includes IXI, so the IXI analysis is not independent of it.
- **Companion plans.** "How many samples does it take to verify a reference interval?" (P-0007), by the same account, uses the same NHANES cycles. "How many samples does it take to calibrate a brain chart?" (P-0008) asks how many local samples correct a brain chart. This plan uses neither its data nor its charts.
- **The NHANES data were analysed for P-0007 before this plan was registered.** A separate AI session did this on 2026-12-22, started by the AI session that coordinates this work and not by the account owner. Times are UTC, as that session reported them:
  - P-0007 was locked on the main branch before the session started (00:40).
  - 00:42: it downloaded seven files for each of the four cycles (demographics, biochemistry, medical conditions, diabetes, kidney, health status and prescriptions). It counted health answers, and healthy people per test, sex and cycle.
  - 00:43: it computed healthy-only 95% intervals for the 19 blood tests by sex, the share of people outside them (total and per tail) for each step from one cycle to the next, and P-0007's H1 and H2. It repeated this with converted limits, unweighted, and without prescription users.
  - It did not compute anything on people with diagnoses beyond counts, or anything on updating, conformal prediction, monitoring or contamination.
- **What that means for H1.** Those results show how far the 2015-2016 sex-only intervals land from 5% in 2017-2018. Limits with age will usually move for the same blood tests. So the P-0007 session in effect already knows much about whether H1 can be tested (at least 5 analytes above 10%, after either change). No P-0007 result had reached the AI session that wrote this plan, the coordinating sessions or the account owner by 16:31 UTC, when the last change below was chosen. That rests on what the P-0007 and coordinating sessions found in their own records. Two things that aren't results were reported to them at about 00:42 to 00:44: the range of healthy people per sex, blood test and cycle, with word that it was enough to use every interval, and what had been computed, with word that the P-0007 session had seen results bearing on what was then H2 (a restart beats keeping all samples after a change), without saying what they were.
- **NHANES was also analysed for P-0011.** "What is the least a study can share so that the next one does as well as if it had the raw data?", by the same account, uses 18 of the same 19 blood tests in ten cycles up to 2017-2018. It asks how exposures relate to them, not how many people fall outside an interval. Its results were published in this repository at 16:47 UTC, after this plan's hypotheses were settled at 16:31. The AI session that wrote this plan has read its plan, and has since been told only which of its hypotheses were supported. It has also been told the verdict of P-0007's brain chart half, which uses other data. Neither changed anything here.
- **What changed while this was drafted.** All of it was on 2026-12-22, after the P-0007 analysis had run, and before any data were opened or any part of the study was run for this plan. In order:
  - *The code was written.* That corrected one number about a made-up brain chart that is no longer used, and showed details the draft had left open: how the lower refitted limit is ranked, the spline's knots, how often quantile regression is refitted, how unhealthy people are defined with age and sex, the size of the tracking step, what the monitor sees when flagged people are left out, zero differences in the signed-rank test, and scans on the same day.
  - *Brain charts were taken out,* because the account owner preferred quantile regression. The earlier draft borrowed limits from charts fitted to another brain imaging dataset (OpenBHB).
  - *Age was added to the NHANES limits* at the account owner's request. The earlier draft used sex-only limits there.
  - *The question was reworded* by the account owner as "Should we continually update lab limits as samples come in?", and updating was tested against never updating for the first time. Those three tests are now H1 to H3. They were called H6a to H6c.
  - *The threshold moved from 7% to 10%.* The account owner found 2 points above 5% arbitrary, and chose doubling as the primary outcome and the distance from exactly 5% as the secondary one. The starting size went from 28 to 20 samples, one simulated change from 10% to 15% outside, and the margin of what is now H2 from 2 points of distance to 5 points in the share of samples with a doubled rate. The rough calculation from the NHANES documentation then showed that few blood tests would pass 10% after one change, so the two changes were put in one stream and the levels of the three tests were divided differently.
  - *Five hypotheses were dropped.* The account owner found the plan had too many, the coordinating AI session suggested keeping the three that answer the question, and the account owner chose that. The other five compared ways of updating with each other: refitting needs at least twice the samples of conformal prediction, a restart beats keeping all samples after a change, a restart beats the last 79 while nothing changes, contamination lowers the share of unhealthy people flagged, and limits with age have a smaller age gap than sex-only limits. The same comparisons are still run and reported, as estimates without a test (section 9.1). The recommendations that rested on those tests now rest on the estimates. The mean difference was added beside the median. The tests, margin, levels and answer table of the three that stay didn't change.
- **What the tests ran.** The tests follow streams of at most 110 made-up samples and compare the code with a second version of the same rule. Six healthy streams of 1,000 made-up samples were also run, only to time the code, and so were a few streams from a made-up table the size of NHANES. No rate from any of these was looked at. At that speed the NHANES streams take about 5 hours on four processor cores.
- **Computed from theory:** the numbers in sections 4 and 7, the size of each shift, the window of 79, the step of 0.3 SD, the feedback in section 9 and the shares and distances quoted for H2, all in `code/theory.py`. The four bets and A = 1,000 were chosen by judgment, without trying others.
- **NHANES.** Read: documentation pages only. For this plan these were the demographics files of all four cycles (for how age is recorded) and the 2021-2023 blood count file, the conversion equations in the 2017-2018 and 2021-2023 biochemistry files, and the companion plan's notes on the rest. No data file was opened for this plan, and no share outside any interval was computed for it.
- **IXI.** Read: the project's page and the source code and file list of the *brainnet* package, which show the scan date column and the FreeSurfer tables. No data file was opened.
- **Also considered:** a published set of 5,526 daily, weekly and monthly series from UK hospital records with labelled change points (Zenodo 7331161). It has real dates, but only summaries of patients, and its page gives no licence. It is not used.
- **Literature** in section 2: some works were read as abstracts, stored copies or summaries only.
