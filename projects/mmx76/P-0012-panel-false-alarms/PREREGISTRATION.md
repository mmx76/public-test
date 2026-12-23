# Pre-registration: After a panel of tests, how do we synthesize multiple red flags?

Question: [P-0012](../../../priorities/P-0012.md), "After a panel of tests, how do we synthesize multiple red flags?"

Written by: AI (drafted by Claude for the account that opens the pull request). A person chose the direction, and section 9 says who decided what. No person has run any part of this plan yet.

Status of the data: nothing in this plan has been computed on real data. Both datasets were analysed before for other questions, and section 8 lists what is known from that. The numbers in section 4 come from made-up data.

## In short

A blood panel has about 20 tests, and a brain scan gives hundreds of measures. Each has its own normal range, which 5% of healthy people fall outside by design. So a healthy person tested many times will probably get a red flag somewhere.

This study asks how to keep false alarms down across the whole panel and still catch a test that is really off. The recipe is: **adjust the chart to your site, then correct for the number of tests.**

It doesn't say whether a person is healthy. It gives a doctor a shorter list of flags, and the doctor interprets them.

Three predictions:

1. **Red flags as used now cry wolf.** More than half of healthy people get at least one on a 19-test blood panel.
2. **Conformal catches more than Bonferroni** on a panel of 204 brain measures, when both keep false alarms at 5%.
3. **Correlation is why.** Conformal's edge is larger when the tests move together.

## 1. What is already known

- **The inflation is known.** For 20 unrelated tests it is 64% (Doles et al. 2025). In a large study of brain scans, 72% of healthy controls had at least one unusually thin region, and 79% at least one region with unusually large area (Haas et al. 2024). Neither figure follows real blood panels at a laboratory that borrowed its ranges.
- **Joint ranges exist.** Box-shaped ranges that hold a whole panel at once, and so allow for correlation, have been worked out for normal data (*Journal of Biopharmaceutical Statistics* 2023, 33(2):191-209; Garcia and Lucagbo 2024) and without assuming a distribution (Young and Mathew 2020; Liu, Bretz and Cortina-Borja 2024). The examples we found have a few tests, and use one laboratory's own large sample.
- **The tools are old.** The largest result across a panel as the score (Westfall and Young 1993), Benjamini-Hochberg (1995), conformal p-values (Bates et al. 2023) and the largest conformal rank across many outcomes (Timans et al. 2025) are all established. This study applies them. It proposes no new theory.
- **Brain chart studies are divided.** One corrected each person's map with Benjamini-Hochberg as a check (Wolfers et al. 2020). Another chose not to, because the cutoff would differ between people (*Nature Neuroscience* 2023, s41593-023-01404-6).
- **An effective number of tests** can be computed from correlations. The quick formulas (Nyholt 2004, Li and Ji 2005, Galwey 2009) are often wrong: the last two let through too many false alarms (Halle et al. 2016).

**What is still open.** We found no study that compared these methods on real panels when the ranges are borrowed, adjusted to a new site with a few local people, and then corrected for the number of tests. Nor did we find one that says which method to use when. This rests on a targeted search, not a systematic review. Several works were read as abstracts or summaries only.

## 2. Data

| | Blood tests | Brain measures |
|---|---|---|
| Source | NHANES, four survey rounds: 2013-2014, 2015-2016, 2017-2018 and 2021-2023 | OpenBHB, public training and validation parts |
| Tests | 19 blood tests from the standard biochemistry profile | 204: thickness, area and volume of 68 cortical regions |
| People | Healthy adults aged 20 to 79, by the health rules of [P-0007](../P-0007-verify-reference-interval/PREREGISTRATION.md), with all 19 results. Roughly 2,300 to 3,000 a round | Healthy people, by the sample rules of [P-0008](../P-0008-calibrate-brain-chart/PREREGISTRATION.md). 3,882 in all |
| A "site" | One survey round. The laboratory changed between the second and third | One of the 18 scanning sites with at least 45 people, in 12 independent groups |
| Terms | Public files, for statistical reporting only. No one may be identified | CC BY-NC-SA 3.0, plus the GSP Open Access Data Use Terms (22 April 2014). No linking of people |

Neither source is on the restricted or no-AI list, and none of the terms read mentions AI tools. No data are committed, only code and summary tables.

## 3. Methods

**The chart.** For each test, a chart gives the distribution of values in healthy people of each age and sex. It is always built without the site being tested.

- *Brain:* P-0008's charts. BCT, with a random effect of site, fitted on the other groups' sites.
- *Blood:* the same kind of chart (BCT, a smooth age curve for each sex), fitted on the other three rounds with the survey weights. Each round has its own level and spread, and the chart uses their average.

**Adjusting to the site.** The chart is moved, and its spread changed, using **39 healthy local people**, by the empirical Bayes refit of P-0008. That method starts from how much sites usually differ, so a few people don't move the chart too far. For blood tests, three rounds are too few to learn this for each test, so one typical difference is learned from all 19 together.

**The p-value.** The probability of a value as high as the one observed or higher, if the adjusted chart is right. Low values matter too, so the main analysis is two-sided: twice the smaller of the two tails. It averages over what is still uncertain about the site after only 39 people. A rounded value counts as anything it could have been rounded from.

**Four ways to flag.**

| Method | A test is flagged when | Uses correlation? |
|---|---|---|
| **Ordinary flags** | its p-value is below 0.05. The number of tests is ignored | No |
| **Bonferroni** | its p-value is at most 0.05 divided by the number of tests | No |
| **Benjamini-Hochberg (BH)** | it passes the usual step-up rule at 5% | No |
| **Conformal** | it is more extreme than the panel cutoff learned from the local people | Yes |

**The conformal cutoff.** Each local person gets one score: their most extreme result across the whole panel, in chart SDs. The cutoff is the second highest of the 39 scores. A new healthy person passes it in 2 of 40 cases, exactly 5%, whatever the correlations and even if the chart's shape is wrong. It still names the tests that crossed the line.

The same 39 people adjust the chart and set the cutoff. That is valid because the new person joins them before the chart is adjusted, so all 40 are treated alike (full conformal prediction). The 5% is an average over possible sets of local people. One hospital's own rate would be between 0.9% and 11.6% in 9 of 10 cases.

**Why 39 people, and not 19.** Nineteen is the fewest that can give 5%, but then the cutoff is simply the highest score, which varies a lot. In made-up data it caught 4 to 5 points fewer of the off tests than Bonferroni did on unrelated tests, against 2 points with 39. Results for 19 and 79 are reported too.

**Left out.**

- *Fisher, Stouffer and Mahalanobis distance.* Each gives one answer per person and doesn't say which test is off.
- *Counting flags.* It ignores how far off each test is.
- *Conformal p-values test by test.* With n local people a two-sided one can't go below 2/(n + 1), so Bonferroni on 19 tests would need at least 759 local people before it could flag anything. One score per person avoids that.

**What the correction controls.** In a person whose tests are all normal, every flag is false. There, BH and Bonferroni make the same promise: at most a 5% chance of any flag. (For BH this is proven for unrelated and some positively related tests.) They part ways once some tests are truly off. Bonferroni and conformal still hold the chance of any false flag at 5%. BH holds the expected share of flags that are false at 5%, so it catches more and lets more false ones through. The main target here is the chance of any false flag, and BH's results show both.

## 4. Which method should win when: made-up data

**Pushed panels.** To see what a method misses, we take a real healthy person's panel and push one test up or down by a known amount, 3 SD. This is called a plasmode: real data with one part of the truth known (Schreck et al. 2023). The other tests keep their real values and correlations, and no one needs a health label.

**The effective number of tests.** Two tests that rise and fall together are almost one. We count how many unrelated tests would need the same cutoff as the panel, by drawing panels with the reference sample's correlations. Dividing by the real number gives the panel's **share of separate tests**. Unrelated tests give 1. Identical tests give almost 0.

We simulated 135 cases before registration, with panels of 6, 19 and 204 tests and 19, 39 or 79 local people (`code/simulate.py`, table in `code/simulated/`). With 39 local people:

| Panel of 19 tests, all pairs correlated at | Acts like | Any ordinary flag in a healthy person | Pushed test caught: Bonferroni | BH | Conformal | Conformal's edge over Bonferroni |
|---|---|---|---|---|---|---|
| 0 | 19 tests | 62% | 45.0% | 45.9% | 42.7% | -2.3 points |
| 0.4 | 15 tests | 48% | 44.7% | 45.2% | 44.3% | -0.5 points |
| 0.6 | 11 tests | 36% | 44.8% | 45.0% | 47.5% | +2.7 points |
| 0.8 | 6 tests | 23% | 44.9% | 44.9% | 53.7% | +8.8 points |

- **The rule.** With 39 local people, conformal catches more when the share of separate tests is **below about three quarters**, and Bonferroni catches more above it. That held for panels of 6, 19 and 204 tests (0.73, 0.76 and 0.77). With 19 people the line is between 0.5 and 0.6, and with 79 about 0.9. At 39 the rule picked the winner in 42 of 45 cases, and the other three were ties.
- **Why.** Bonferroni pays for tests that repeat each other. Conformal doesn't, but it pays for learning its cutoff from few people.
- **Checking beforehand.** The share comes from the large reference sample, never from the 39 local people. Choosing a method on the same people who then set the cutoff would break the 5% promise (Liang, Zhu and Barber 2024). It also needs correlations that reference studies rarely share.

## 5. Hypotheses

Each result has a 95% interval. A prediction is **supported** if the whole interval is above its line, **contradicted** if it is all below, and otherwise **inconclusive**. All three are reported, with no correction across them.

**H1. Ordinary red flags are inflated.** After adjusting to the site, more than **50%** of healthy people get at least one ordinary flag on the 19 blood tests.

- *Measure:* the weighted share of people with any flag, averaged over the four rounds.
- *Interval:* 10,000 bootstrap samples of the survey's sampling units.
- *What to expect:* we expect this to hold, and the size is the finding. Unrelated tests would give 62%, and correlation pulls it down. The same number is reported for the brain panel, where it should be close to 100% and isn't worth testing.

**H2. Conformal catches more than Bonferroni.** On all 204 brain measures, with one measure pushed by 3 SD, conformal catches it more often. The line is a difference of **0**.

- *Measure:* the difference in the share caught, averaged over measures and both directions, then over the 18 sites with equal weight.
- *Fair comparison:* if Bonferroni's real false alarm rate is above 5%, it is made stricter until it is 5%. It is never made looser.
- *Interval:* 10,000 bootstrap samples of the 12 groups of sites.
- *What to expect:* this is the open one. In made-up panels like these, the edge was 0.4 points when 204 measures acted like 160, and 1.9 points when they acted like 127, with a standard error of about 1 point. So a clear answer needs strongly related measures, and "inconclusive" is quite possible.

**H3. Correlation is the reason.** Among panels of the same size, conformal's edge over Bonferroni is larger when the tests are more related. The line is a difference of **0**.

- *Panels:* 6 brain measures each. For each of the 204, one panel holds it and its 5 most related measures, and another holds measures as unrelated as possible. The 51 panels with the lowest share of separate tests are compared with the 51 with the highest. They are chosen from correlations in the reference sample alone.
- *Measure:* the mean edge in the related panels minus the mean edge in the unrelated ones. This uses all 3,882 people, each adjusted to their own site, as if they came from one large site. Real sites are too small to show it.
- *Interval:* 1,000 bootstrap samples of the groups of sites.
- *What to expect:* a difference of 2 to 3 points, with a standard error of about 1. The direction is likely from theory. What can go wrong is that real measures are too weakly related for it to show, or that the chart's tails get in the way.

## 6. Reported as estimates, without a test

1. **False alarms for every method,** on both panels, with 19, 39 and 79 local people where the site allows. A rate above 10%, double the target, is called a problem. The range over single sets of local people is shown too.
2. **BH with several tests off.** With 1, 3 and 10% of tests pushed: the share caught, the share of its flags that are false, and the chance of any false flag. This is where BH should pull ahead.
3. **Borrowing the correlations.** A fifth method keeps the chart's p-values but replaces the number of tests in Bonferroni by the effective number from the reference sample. It needs no extra local people. In made-up data it caught more than both others, with false alarms mostly of 5% to 6% and at most 7%. It relies on the chart's tails and on correlations being the same everywhere.
4. **Does the rule pick the winner?** For each panel in H2 and H3, for the blood panel and for blood tests in sixes, the rule's choice against the method that caught more.
5. **When the range is wrong.** False alarms before any adjustment, at new scanning sites and after the 2017-2018 laboratory change.
6. **The far tails.** Bonferroni on 204 measures needs p-values of 0.00025. The share of healthy people beyond 0.05, 0.01, 0.0026 and 0.00025 is compared with those numbers. If the chart's tails are too light, Bonferroni and BH give too many false alarms, and that is reported as a finding. Conformal's rate isn't affected. GG charts are run as a check.
7. **High side only and low side only,** pushes of 2 and 4 SD, and the quick formulas for the effective number of tests.
8. **The simulations again,** with new random numbers, after this plan is locked.

Anything else is exploratory and labelled so.

## 7. Code, checks and what is shared

The code is in `code/`, with tests on made-up data (`code/test_code.py`). They check each method against a slow, plain version, conformal's 5% with a deliberately wrong chart, and the decision rules on small examples. The site adjustment uses P-0008's released code. The scripts that read the real files are written after the lock.

Each site is drawn 100 times (39 local people, and up to 20 others to score), and each survey round 200 times. If a chart can't be fitted, that test is left out and listed. If fewer than 8 groups of sites can be used, H2 is reported as a description. After the results, the main numbers are computed again with separate code.

**Shared with the results:** summary tables, and the correlations between tests in healthy people, pooled over sites, for both panels. The brain table carries the OpenBHB and GSP terms. If a term or a check of this repository stands in the way, only the effective numbers are shared.

Any change goes in a dated `AMENDMENT-YYYY-MM-DD.md` beside this file before the affected analysis is run.

## 8. What had been seen before registration

- **NHANES** was analysed for P-0007, P-0011 and P-0016. The AI session that wrote this has read the P-0007 and P-0016 results. With a range borrowed from 2013-2014, single blood tests flagged 3% to 9% of healthy people in 2015-2016, and up to 27% after the laboratory change. The number of people by test, sex and round is known. As far as we know, none of the three computed how often a person gets any flag, or the correlations between these tests.
- **OpenBHB** was analysed for P-0007 and P-0008. After this adjustment, single measures flagged about 5% of healthy people. For a 99% range, with 40 local people, it was 1.2% with GG charts and 1.0% with BCT. That is why BCT is the main chart here. Nothing beyond the 99% range, nothing on whole panels and no correlation was looked at.
- **An earlier study with restricted brain data,** not named here, is disclosed in P-0008. It looked at single measures.
- **Simulations.** Those in section 4 set the rule and showed two things that changed the plan. With 19 brain measures the related and unrelated panels were too alike to tell apart, so H3 uses 6. And conformal with 19 local people usually lost to Bonferroni, so the main number is 39. The correlations in them are made up.
- **A view held beforehand.** A person who directed this plan believes that reference sites should share more, such as the correlations between tests. Item 3 of section 6 bears on that view. It has no hypothesis, and it is reported whichever way it comes out.

## 9. Who decided what

**A person:**

- asked for this study, chose the two datasets, and set the aim as controlling false alarms across a whole panel, with no verdict on whether a person is healthy, because doctors can interpret the flags;
- proposed BH, Fisher and Stouffer, and doubted counting flags and Mahalanobis distance;
- defined the p-value from the brain chart, required the site adjustment, and asked for conformal p-values;
- agreed that the same local people can serve the whole panel;
- made ordinary, uncorrected flags the first hypothesis, and limited the plan to three;
- made the third about correlation and which method works best when, asked whether that can be checked beforehand, and chose simulations for it.

**AI:**

- suggested pushing healthy panels by a known amount, the conformal score, and the effective number of tests as the check. A person approved each;
- chose 39 local people, two-sided p-values, the 3 SD push, the fair comparison in H2, panels of 6 in H3, every line and interval, and the estimates in section 6;
- searched the literature, ran the simulations, and wrote the code and this text.

## Sources

- Bates S, Candès E, Lei L, Romano Y, Sesia M (2023). Testing for outliers with conformal p-values. *Annals of Statistics* 51(1), doi 10.1214/22-AOS2244.
- Benjamini Y, Hochberg Y (1995). Controlling the false discovery rate. *Journal of the Royal Statistical Society B* 57:289-300.
- Doles N et al. (2025). Interpretating normal values and reference ranges for laboratory tests. *Journal of the American Board of Family Medicine* 38(1):174-179.
- Galwey NW (2009). A new measure of the effective number of tests. *Genetic Epidemiology* 33:559-568.
- Garcia IML, Lucagbo MDC (2024). Regression-based rectangular tolerance regions as reference regions in laboratory medicine. *Journal of Applied Statistics* 52(5):1040-1062.
- Haas SS et al. (2024). Normative modeling of brain morphometry in clinical high risk for psychosis. *JAMA Psychiatry* 81(1):77-88.
- Halle KK, Djurovic S, Andreassen OA, Langaas M (2016). Is the familywise error rate in genomics controlled by methods based on the effective number of independent tests? arXiv 1612.04535.
- Li J, Ji L (2005). Adjusting multiple testing in multilocus analyses using the eigenvalues of a correlation matrix. *Heredity* 95:221-227.
- Liang R, Zhu W, Barber RF (2024). Conformal prediction after data-dependent model selection. arXiv 2408.07066.
- Liu W, Bretz F, Cortina-Borja M (2024). Distribution-free hyperrectangular tolerance regions for setting multivariate reference regions in laboratory medicine. *Statistics in Medicine*, doi 10.1002/sim.10019.
- Nyholt DR (2004). A simple correction for multiple testing for single-nucleotide polymorphisms in linkage disequilibrium with each other. *American Journal of Human Genetics* 74:765-769.
- Rectangular multivariate normal prediction regions for setting reference regions in laboratory medicine (2023). *Journal of Biopharmaceutical Statistics* 33(2):191-209.
- Regional, circuit and network heterogeneity of brain abnormalities in psychiatric disorders (2023). *Nature Neuroscience*, s41593-023-01404-6.
- Schreck N, Slynko A, Saadati M, Benner A (2023). Statistical plasmode simulations: potentials, challenges and recommendations. arXiv 2305.06028.
- Timans A, Straehle CN, Sakmann K, Naesseth CA, Nalisnick E (2025). Max-Rank: efficient multiple testing for conformal prediction. *AISTATS*, PMLR 258.
- Westfall PH, Young SS (1993). *Resampling-Based Multiple Testing*. Wiley.
- Wolfers T et al. (2020). Individual differences v. the average patient: mapping the heterogeneity in ADHD using normative models. *Psychological Medicine*.
- Young DS, Mathew T (2020). Nonparametric hyperrectangular tolerance and prediction regions for setting multivariate reference regions in laboratory medicine. *Statistical Methods in Medical Research* 29(12):3569-3585, doi 10.1177/0962280220933910.
