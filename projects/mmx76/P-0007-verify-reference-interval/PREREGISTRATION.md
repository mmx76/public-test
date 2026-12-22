# Pre-registration: How many samples does it take to verify a reference interval?

Question: [P-0007](../../../priorities/P-0007.md), "How many samples does it take to verify a reference interval?"

Written by: AI (drafted by Claude for the account that opens the pull request). No person has run any part of this plan yet.

Status of the data: no laboratory value and no brain measure has been downloaded or analysed for this plan. The sample-size bounds in section 4 come from probability theory alone and were computed while writing it. Section 9 lists everything looked at before registration.

## 1. What the question means here

A reference interval is the range expected to hold the central 95% of healthy people. Most laboratories, scanners and clinics take theirs from somewhere else, and are advised to check it first on a small number of their own healthy people.
The usual check uses 20 people. This study asks how many are needed.

Let p be the total proportion of local healthy people who fall outside the interval, below or above it. An interval that transfers correctly has p = 5%. The main case is telling 5% from 10%, twice as many healthy people flagged as intended. The study then extends the answer to 5% against any other rate, in two senses:

1. **A rate named in advance** (7.5%, 15%, 2.5% and so on). There is a best fixed-size test and a floor on the average size of any sequential test.
2. **No rate named.** The check should notice any total that isn't 5%, whatever it turns out to be.

It then asks what those numbers mean in practice: when real intervals are moved between real settings, how far from 5% do they land, and how many people would each check have needed?

## 2. What is already known

- Ozarda Y, Higgins V, Adeli K (2019). Verification of reference intervals in routine clinical laboratories: practical challenges and recommendations. *Clin Chem Lab Med* 57(1):30-37, doi 10.1515/cclm-2018-0059. Describes the CLSI EP28-A3c procedure used here. The guideline itself is sold by its publisher and was not read, so this study describes the rule as Ozarda et al. do.
- Beck M et al. (2026). VeRUS: verification of reference intervals based on the uncertainty of sampling. *Clin Chem Lab Med* 64(3):688-697, doi 10.1515/cclm-2025-0728. Shows by simulation that the 20-person check often accepts intervals that are too narrow and can't reject ones that are too wide, and proposes a check based on routine patient data instead. It gives no sample size for a check on local healthy people.
- Wald A (1945). Sequential tests of statistical hypotheses. *Ann Math Stat* 16(2):117-186. Wald A, Wolfowitz J (1948). Optimum character of the sequential probability ratio test. *Ann Math Stat* 19(3):326-339. The floor on average sample size when the alternative is named, and the test that comes closest to it.
- Agrawal S, Ramdas A (2025). On stopping times of power-one sequential tests: tight lower and upper bounds. arXiv 2504.19952. The floor when the test must eventually reject, and the extra cost near the null when the alternative is not named.
- Chen AA et al. (2026). Calibration of MRI-based reference intervals to new samples. *Imaging Neuroscience* (preprint doi 10.1101/2025.11.25.690453). Adjusts an interval to a new site instead of testing it, and is the source of the brain chart model in section 5.

To our knowledge, no study has given the smallest sample that any check of local healthy people needs, or compared it with the rates that real transfers produce.

## 3. The checks compared

- **The 20-person rule, two steps** (as Ozarda et al. describe it). Test 20 healthy people. Accept with 0 to 2 outside. With 3 or 4 outside, test 20 new people and accept with 0 to 2 of those outside. Otherwise reject.
- **The 20-person rule, one step.** The same, but rejecting at once with 3 or more outside. Ozarda et al. describe one large program (CALIPER) that did not collect a second set.
- **Best fixed-size test, rate named.** Count the people outside among n and reject when the count is too high (or too low, for a rate under 5%).
- **Best fixed-size test, no rate named.** The two-sided version that is most powerful among unbiased tests.
- **Sequential test, rate named.** Wald's sequential probability ratio test, with limits set so that its exact error rates are at most the stated ones.
- **Sequential test, no rate named.** The any-rate test defined in section 4.

The 20-person rule has fixed cut-offs, so it can't be adapted to other rates. Its chance of rejecting is still reported at every true rate.

Unless stated otherwise, a correct interval is rejected at most 5% of the time (alpha = 0.05), and a wrong one is accepted at most 20% of the time (beta = 0.20). A stricter version with beta = 0.05 is reported too, because accepting a bad interval is the costlier mistake for the people tested.

## 4. How many people any check needs

This part is mathematics, not a hypothesis. It is written out so that anyone can check it, and `code/verify_bounds.py` reproduces every number.

### 4.1 Only the count matters

For each local healthy person let X = 1 if they fall outside the interval and 0 if not, so that P(X = 1) = p, and write p₀ = 0.05.

Take the source population and change nothing except the share of people outside the interval, from p₀ to p₁. For this change, the likelihood ratio of n people with S outside depends on the data only through S:

$$
L_n = \left(\frac{p_1}{p_0}\right)^{S} \left(\frac{1-p_1}{1-p_0}\right)^{n-S}
$$

So no test that keeps its false rejection rate at alpha can beat the best test of the count against this change, even if it uses every person's exact value. A test that uses the values can do better against other changes with the same p₁, such as a shift of the whole distribution. The numbers below are therefore what is needed to be sure of catching a rate of p₁ however it arises.

### 4.2 Fixed size, rate named

By the Neyman-Pearson lemma the best test rejects for large S (for p₁ > p₀) or small S (for p₁ < p₀), with a randomized cut-off so that its level is exactly alpha. Its power is the ceiling for every test with n people. For a one-sided check it is also uniformly most powerful, so the n that gives 80% power at p₁ gives at least 80% at any rate further out.

A laboratory would not randomize. Without it the power goes up and down as n grows, so the results also give the first n that reaches 80% and the n from which it stays there.

### 4.3 Fixed size, no rate named

For any fixed n, power falls to alpha as p approaches 5%, so no fixed sample size works for every other rate. What can be given is the power curve, and the n needed once a band around 5% is agreed to be close enough. No two-sided test is best at every rate. The one used is the uniformly most powerful unbiased test (randomized, like the test above), and the one-sided best test at the same rate remains a ceiling for it.

### 4.4 Sequential, rate named

Let N be the number of people used by a sequential test that rejects a correct interval with probability at most alpha and accepts at p₁ with probability at most beta. Write kl(a, b) for the Kullback-Leibler divergence between two yes/no variables with probabilities a and b:

$$
\mathrm{kl}(a,b) = a \log\frac{a}{b} + (1-a) \log\frac{1-a}{1-b}
$$

Then, by Wald's inequality, for alpha + beta < 1:

$$
E_{p_1}[N] \ge \frac{\mathrm{kl}(1-\beta,\alpha)}{\mathrm{kl}(p_1,p_0)}
\qquad
E_{p_0}[N] \ge \frac{\mathrm{kl}(\alpha,1-\beta)}{\mathrm{kl}(p_0,p_1)}
$$

The first is the average size when the interval is wrong, the second when it is right. The sequential probability ratio test has the smallest average size at both p₀ and p₁ among tests with the same two error rates (Wald and Wolfowitz 1948). It misses the floors only because the count moves in whole steps.

### 4.5 Sequential, no rate named

A test that is certain to reject eventually when the rate is p, and rejects a correct interval with probability at most alpha, has beta = 0, and the same argument gives:

$$
E_{p}[N] \ge \frac{\log(1/\alpha)}{\mathrm{kl}(p,p_0)}
$$

This floor holds separately at each p. It can't be reached everywhere by one test: for most rates close to 5%, any such test costs more than the floor, by a factor that grows like log log of 1/kl(p, p₀) (Agrawal and Ramdas 2025). So "the best possible any-rate test" is not a claim this study makes. It reports how far one stated test is from the floor.

The **any-rate test** averages the likelihood ratio over a Beta(1, 19) distribution for the unknown rate, which has a mean of 5% and carries the weight of one earlier set of 20 people with 1 outside:

$$
E_n(p_0) = \frac{B(1+S, 19+n-S)}{B(1,19) p_0^{S} (1-p_0)^{n-S}}
$$

where B is the beta function. For a correct interval this has average 1 at every n, so by Ville's inequality the chance that it ever reaches 1/alpha = 20 is at most 5%, however often one looks. The test rejects 5% the first time it does.

On a correct interval that test would almost never stop. So it gets a second way to finish. The same quantity computed at 10% instead of 5% tests whether the rate is 10%. When it reaches 20 with fewer than 10% outside, a total of 10% or more is ruled out, with at most a 5% chance of error. The **any-rate check** therefore ends in one of two ways: "not 5%, too many outside", or "verified: below 10%".

The Beta(1, 19) weights were chosen from six candidates by comparing exact average sizes with the floor at rates from 0% to 30%. No data were involved.

### 4.6 The numbers

People needed to tell 5% from each other rate, with alpha = 0.05 and, where it applies, 80% power.

| True total outside | Best fixed test, rate named | Fixed test, no rate named | Sequential floor, rate named (average) | Sequential test, rate named (average) | Sequential floor, no rate named (average) | Any-rate test (average) | Two-step 20-person rule rejects |
|---|---|---|---|---|---|---|---|
| 1% | 113 | 135 | 77 | 79 | 121 | 160 | 0.0% |
| 2.5% | 359 | 454 | 238 | 248 | 375 | 498 | 0.0% |
| 7.5% | 565 | 725 | 332 | 343 | 522 | 837 | 4.6% |
| **10%** | **164** | **211** | **92** | **96** | **145** | **233** | **13.4%** |
| 12.5% | 80 | 106 | 45 | 47 | 70 | 117 | 26.7% |
| 15% | 50 | 66 | 27 | 29 | 43 | 75 | 42.3% |
| 20% | 26 | 37 | 14 | 15 | 21 | 42 | 70.7% |

- **5% against 10%, main case.** At least 164 people with a fixed size (294 for 95% power). Without randomizing, 80% is first reached at 169 and holds from 191. A sequential test that names 10% needs 96 on average when the rate is 10% and 83 when it is 5%.
- **No rate named.** The any-rate check needs 220 people on average when the rate is 10%, and 215 when the interval is correct. It calls a correct interval "verified" 99% of the time.
- **Rates below 5%.** Even if nobody at all falls outside the interval, no fixed-size test at this level reaches 80% power with fewer than 55 people. The 20-person rule can't notice an interval that is too wide.
- **A correct interval.** The two-step rule rejects it 0.8% of the time and the one-step rule 7.5%.

## 5. Data

| Source | In `datasets/`? | Access and terms | Use |
|---|---|---|---|
| NHANES, four cycles: 2013-2014, 2015-2016, 2017-2018 and August 2021-August 2023. Standard biochemistry profile, demographics and questionnaire files | Not on the restricted list or the no-AI list | Public files, no account. The National Center for Health Statistics data user agreement allows statistical reporting and analysis only, and forbids trying to identify anyone or linking the files with identifiable data. It says nothing about AI tools | Main analysis: laboratory intervals moved between cycles |
| OpenBHB, the public training and validation parts: FreeSurfer measures by region, participant table, quality-control table | Not on the restricted list or the no-AI list | Its Hugging Face page gives CC BY-NC-SA 3.0, and says that downloading means agreeing to the strictest data use agreement among its ten source studies. No page read mentions AI tools (section 9). The account owner accepts those terms and downloads the files; no agent does | Second analysis: brain chart intervals moved to new sites |

No data are committed, only code and summary tables. Work derived from OpenBHB carries its CC BY-NC-SA terms, and the folder's README will say so.

### 5.1 NHANES: moving an interval from one cycle to the next

NHANES measures the same blood chemistry in a new national sample every cycle, and its laboratory changed between cycles in documented ways. That gives three transfers with a known difference (the 2019-2020 cycle was cut short by the pandemic and is not used):

| Transfer | From | To | What changed, from the NHANES documentation |
|---|---|---|---|
| T1 | 2013-2014 | 2015-2016 | Same laboratory and method. A second analyzer of the same make was added |
| T2 | 2015-2016 | 2017-2018 | New laboratory and new make of analyzer, from Beckman Coulter to Roche. NHANES recommends conversion equations for 11 of the 19 analytes used here |
| T3 | 2017-2018 | 2021-2023 | Same laboratory and make, newer analyzer model. Conversion equations for 12 of the 19 |

**Analytes (19).** ALT, albumin, alkaline phosphatase, AST, bicarbonate, blood urea nitrogen, total calcium, chloride, creatine phosphokinase, creatinine, GGT, iron, LDH, phosphorus, potassium, sodium, total bilirubin, total protein and uric acid. These are all the measured analytes in the profile except glucose, cholesterol and triglycerides, which NHANES says not to use from this file. Globulin and osmolality are calculated from others, and are left out. Magnesium was measured in the last cycle only.

**Healthy reference people.** Adults aged 20 to 79 with a blood sample, leaving out anyone who, by exam or questionnaire:

- is pregnant (RIDEXPRG = 1);
- has been told they have diabetes (DIQ010 = 1), heart failure, coronary heart disease, angina, a heart attack or a stroke (MCQ160B to MCQ160F), emphysema or COPD (MCQ160G or MCQ160O; MCQ160P in 2021-2023), weak or failing kidneys (KIQ022), or cancer (MCQ220);
- still has a liver condition (MCQ170L);
- rates their health as fair or poor (HUQ010 = 4 or 5).

"Don't know", refused and missing answers count as not having the condition, except that a missing pregnancy result in a woman aged 20 to 44 is kept and counted. No laboratory value is used to define health, so the sample is not chosen by the values being studied. The same rules apply in every cycle. A sensitivity analysis also leaves out anyone who took a prescription medicine in the past 30 days (the prescription medicines questionnaire).

**Intervals.** One per analyte and sex, the usual way to divide adult intervals: the survey-weighted 2.5th and 97.5th percentiles in the source cycle, with no distribution assumed. A percentile is the smallest measured value at which the cumulative weight share reaches it. A person is outside if their value is strictly below the lower limit or strictly above the upper one.

**Weights.** Examination weights in 2013-2018 and the phlebotomy weights NHANES supplies in 2021-2023. They matter because the last cycle stopped oversampling by race, ethnicity and income, so unweighted cycles would differ in who was sampled. A sensitivity analysis is unweighted.

**Rounding.** Some analytes are reported coarsely (sodium in whole units, for example), so that many people share the value at a limit and even the source cycle has less than 5% outside. Each interval's total in its own source cycle is reported beside the transferred total.

**Sample size.** About 5,800 to 6,600 people aged 12 and over have each analyte in each cycle (4,740 for LDH in the last one). From the published answer counts, about half of those aged 20 to 79 should pass the rules, or roughly 900 to 1,300 per sex and cycle. That is an estimate, since the counts don't show how the conditions overlap. An interval is used if both cycles have at least 400 healthy people of that sex with the analyte.

This gives up to 114 transfers (3 x 19 x 2).

### 5.2 OpenBHB: moving a brain chart to a new site

OpenBHB brings together healthy controls from ten public studies. It lists 5,330 people from 71 sites with a mean age of 25, of which the training and validation parts (3,984 people) are public.

**Measures (3).** Total cortical gray matter volume (sum over the 68 Desikan regions), mean cortical thickness (average over regions, weighted by surface area) and right entorhinal thickness, the measure used in Chen et al. (2026).

**Charts.** The model of Chen et al. (2026): a smooth term for age with default settings and a fixed effect of sex, in both the location and the scale, with the remaining shape parameters constant and no site term. It is fitted with a Box-Cox t distribution (BCT, the main version) and a generalized gamma distribution (GG), and the interval runs from the fitted 2.5th to 97.5th percentile for each age and sex.

**Transfer.** For each target site, the chart is fitted to every public OpenBHB participant from the other nine studies, so that nobody from the target's study helps build it. The interval is then used at the site as it is. Target participants outside the 1st to 99th percentile of the training ages are left out.

**Which sites.** Only sites with at least 100 participants are used. With 100 people, a total of 11% or more is distinguishable from 5%; with fewer, a site can seldom be judged at all. Showing that a total is below 10% takes about 230, so many sites will stay undecided, and the results will say so. The number of sites that qualify is not known yet, because OpenBHB's pages give no count per site. From the source studies, about 10 to 15 seem likely. If fewer than 5 qualify, this analysis is reported as a description only.

A separate plan by the same account will use OpenBHB to ask how many local controls it takes to correct a brain chart. It will estimate the uncorrected rate at some of the same sites, so the two sets of results will overlap and are not independent.

OpenBHB's release keeps scans with an Euler number above -217. No further quality rule is added.

## 6. Analysis

For each transfer:

1. **Estimate p,** the total proportion of target healthy people outside the interval, with a 95% confidence interval: Korn-Graubard with the survey design for NHANES, Clopper-Pearson for OpenBHB. The interval is treated as fixed, as a laboratory would, so error in the source limits is part of the transfer.
2. **Classify it.**
   - *Doubled:* estimate at least 10% and lower confidence limit above 5%.
   - *Halved:* estimate at most 2.5% and upper confidence limit below 5%.
   - *Close enough:* upper confidence limit below 10%, and not halved.
   - *Undecided:* anything else.
3. **Say what each check would do there.** At the estimated p, compute exactly: the chance that the one-step and two-step 20-person rules reject; the best fixed size for 80% power; and, for the sequential tests, the average and 80th percentile of the number of people used and how each run ends.

**Why these are computed and not resampled.** Drawing local people at random from the target sample gives exactly the binomial results of section 4 at the estimated p. Resampling would add noise and look like independent confirmation, which it wouldn't be. What the data add is how far real transfers land from 5%.

**Sequential order.** People are taken to arrive in random order. NHANES gives only a six-month period for each exam and OpenBHB gives no dates, so real arrival order can't be studied here. If the rate drifts over time, the average sizes will differ.

## 7. Hypotheses and decision rules

- **H1 (laboratory intervals).** Among NHANES transfers classified as doubled, the median number of people that the best fixed test needs for 80% power is above 40, the most the 20-person rule ever uses. The 95% interval for the median comes from 10,000 bootstrap samples of analytes, keeping each analyte's transfers together. H1 is supported if the whole interval is above 40, contradicted if it is at or below 40, and otherwise inconclusive. If fewer than 5 analytes have a doubled transfer, H1 can't be tested, and that is the finding.
- **H2 (a new analyzer matters).** Intervals land further from 5% when the laboratory and analyzer change (T2) than when they don't (T1). For each analyte, average the absolute difference between p and 5% over the two sexes in T2 and in T1. H2 is supported if a one-sided Wilcoxon signed-rank test over the 19 analytes gives p < 0.05.
- **H3 (brain charts).** As H1, for OpenBHB transfers with the BCT chart, with bootstrap samples of sites. It needs at least 5 sites with a doubled transfer. This hypothesis isn't blind (section 9).

No correction is made across the three. Each answers a separate question, and all are reported.

**The answer to the question** will be given as the table in section 4.6, together with the median and range of people needed across the real transfers in each class. H1 and H3 say whether the usual 20 to 40 people are enough for the failures that happen in practice.

### Secondary analyses

- The number and share of transfers in each class, by T1, T2 and T3 and by site.
- The average chance that each 20-person rule accepts a doubled transfer, and that it rejects a close-enough one.
- **Per tail.** Each tail against its own 2.5%, with 5% as doubled. The best fixed test for one tail needs 336 people. The total can hide a problem: if one tail doubles while the other empties, the total barely moves. The results count transfers where a tail has doubled (estimate at least 5%, lower limit above 2.5%) and the total has not.
- T2 and T3 after converting the interval's limits with the NHANES equations, for the analytes that have one.
- The GG chart in place of BCT.
- The two NHANES sensitivity analyses (no prescription medicines; unweighted).
- Every sample size at beta = 0.05.

Anything else is exploratory and labelled so.

### Deviations

Any change goes in a dated `AMENDMENT-YYYY-MM-DD.md` beside this file before the affected analysis is run. If the software for the BCT or GG charts can't be installed, the replacement is named in an amendment before any chart is fitted. The analysis code is written and tested on simulated data before any real value is read.

## 8. What will be shared

In this folder, after this file is merged and locked: the code (bounds, sample building, intervals, charts and tests), the tests on simulated data, a README with data sources, download dates and terms, and summary tables with one row per transfer. No participant-level table is committed.

## 9. Work done before registration

- **An earlier version of this study exists and its results were seen.** The account owner ran an earlier analysis of the same question, with a simulation study and with brain charts from a restricted collection, not named here, whose terms don't allow its results to be shared. Its main case was one 2.5% tail doubling, not the total. H3 was written knowing those results and is not a blind prediction. H1 asks the same thing of laboratory data that was not part of that work, but the expectation behind it comes from there. No number, table or figure from the earlier analysis is used here.
- **Some people may be in both.** The restricted collection includes at least three of OpenBHB's source studies (ABIDE I and II, IXI and Narratives) and may include others. So the OpenBHB analysis is not independent of the earlier one.
- **ABIDE has been used by this account.** The analysis for [P-0001](../../../priorities/P-0001.md) read FreeSurfer measures of ABIDE I and II, including cortical thickness and gray matter volume. It computed no proportion outside a reference interval.
- **Bounds.** All the numbers in section 4 were computed before registration, first in a quick script and then in `code/verify_bounds.py`. They use no data.
- **Code.** The analysis code for the NHANES part was drafted and tested on made-up data. The chart code was drafted but not run.
- **NHANES.** Read: the data user agreement; the documentation of the biochemistry files for the four cycles (number of people per analyte, analyzers, laboratories, conversion equations); and the demographics, medical conditions, diabetes, kidney and health status documentation, with answer counts, for some cycles. One line of the 2017-2018 file still names the old laboratory, which conflicts with the rest of that page; the method files will be checked before T2 is described as a change of laboratory. The conversion equations hint at which analytes will move in T2, so H2 is a check with an expected answer. No data file was opened, and no proportion outside any interval was computed.
- **OpenBHB.** Read: its project page, its IEEE DataPort and Hugging Face pages, and the public challenge code on GitHub, which lists the FreeSurfer measures. Read for the source studies: the ABIDE I and IXI pages, the paper and release notes for the Brain Genomics Superstruct Project (GSP), and a third-party summary of its terms. OpenBHB lists IXI as CC0, while IXI's own page says CC BY-SA 3.0. One OpenBHB page lists GSP as CC0, while GSP has its own data use terms, which must be accepted on Harvard Dataverse and which could not be opened directly. The remaining studies' own terms were not read. No OpenBHB file was downloaded.
