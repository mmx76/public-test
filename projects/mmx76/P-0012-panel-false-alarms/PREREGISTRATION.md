# Pre-registration: After a panel of tests, how do we synthesize multiple red flags?

Question: [P-0012](../../../priorities/P-0012.md), "After a panel of tests, how do we synthesize multiple red flags?"

Written by: AI (drafted by Claude for the account that opens the pull request). A person chose the direction, and section 9 says who decided what. No person has run any part of this plan yet.

Status of the data: nothing in this plan has been computed on real data. Both datasets were analysed before for other questions, and section 8 lists what is known from that. The numbers in section 4 come from made-up data.

## In short

**What do we do with many tests, and how can we best leverage reference and calibration sets to do that?**

A blood panel has about 20 tests, and a brain scan gives hundreds of measures. Each has its own normal range, which 5% of healthy people fall outside by design. So a healthy person tested many times will probably get a red flag somewhere.

This study asks how to keep false alarms down across the whole panel and still catch a test that is really off. The recipe is: **adjust the chart to your site, then correct for the number of tests.**

Two groups of healthy people can help with the second step:

- The **reference set** is the large sample that the chart was built from.
- The **calibration set** is a few healthy people from your own site. Here it is 39, with 19, 59 and 79 as secondary results.

We compare methods that use neither, one or both.

It doesn't say whether a person is healthy. It gives a doctor a shorter list of flags, and the doctor interprets them.

Three predictions:

1. **Red flags as used now cry wolf.** More than half of healthy people get at least one on a 19-test blood panel.
2. **Borrow the correlations.** When tests move together, a cutoff can be less strict. A cutoff built from correlations shared by the reference site catches more than one learned from 39 local people.
3. **It matters when tests move together.** Allowing for correlation gains more over Bonferroni, the usual fix, when the tests are more related.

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

**Seven ways to flag, by what they learn from.** Every method uses the 39 local people to adjust the chart. The grouping is about the next step only, correcting for the number of tests.

| The panel step uses | Method | A test is flagged when |
|---|---|---|
| **Neither set** | Ordinary flags | its p-value is below 0.05. The number of tests is ignored |
| | Bonferroni | its p-value is at most 0.05 divided by the number of tests |
| | Benjamini-Hochberg (BH) | it passes the usual step-up rule at 5% |
| **The reference set** | Borrowed correlations | its p-value is at most 0.05 divided by the *effective* number of tests |
| **The calibration set** | Conformal | it is more extreme than a cutoff learned from the 39 local people |
| **Both** | Nudged correlations | as with borrowed correlations, after moving them halfway to the local people's own |
| | Nudged scores | it is beyond a cutoff set by both groups' most extreme results, counted equally |

**Borrowed correlations.** Two tests that rise and fall together are almost one. The effective number of tests is how many unrelated tests would need the same cutoff as the panel. A reference site would share one table: the correlations between tests in its healthy people, after adjusting for age, sex and site. Anyone can then draw made-up panels with those correlations and read off the number (`effective_tests` in `code/panel.py`). It costs no extra local people. It relies on the correlations and the chart's tails being the same at the new site.

Here the table comes from the healthy people the chart was built from, never from the site being tested.

**The conformal cutoff.** Each local person gets one score: their most extreme result across the whole panel, in chart SDs. The cutoff is the second highest of the 39 scores. A new healthy person passes it in 2 of 40 cases, exactly 5%, whatever the correlations and even if the chart's shape is wrong. It still names the tests that crossed the line.

The same 39 people adjust the chart and set the cutoff. That is valid because the new person joins them before the chart is adjusted, so all 40 are treated alike (full conformal prediction). The 5% is an average over possible sets of local people. One hospital's own rate would be between 0.9% and 11.6% in 9 of 10 cases.

**Two middle options.** Both start from the reference set and let the 39 local people move the result. Both give the two sets equal weight, fixed here.

- *Nudged correlations.* The correlation table is the average of the reference site's and the local people's. The effective number of tests is then read off as before. With 204 measures the local table alone would be mostly noise, since it has over 20,000 pairs from 39 people.
- *Nudged scores.* This skips the table. Each person has one score, their most extreme result. The reference set gives the scores expected from its correlations, and the local people add their own 39. The cutoff is where 5% of the two together lie beyond, with each set counting as 39 people. (With another number of local people, the reference set counts as that many too.) Counting only the local people would give conformal's cutoff, and only the reference set the borrowed one. A local person's own score comes from a chart adjusted with the other 38.

Neither has conformal's guarantee. We considered learning the weights from how much reference sites differ, but three survey rounds are too few for that.

**Why 39 people, and not 19.** Nineteen is the fewest that can give 5%, but then the cutoff is simply the highest score, which varies a lot. In made-up data it caught 4 to 5 points fewer of the off tests than Bonferroni did on unrelated tests, against 2 points with 39.

**Smaller and larger local sets.** Every method, both middle options included, is also run with 19, 59 and 79 local people. The same people adjust the chart and set the cutoff, as with 39. These results are secondary: the three verdicts use 39 only.

| Local people | Conformal's cutoff, from the top | One hospital's own false alarm rate with it, 9 times in 10 | Blood tests | Brain measures |
|---|---|---|---|---|
| 19 | the highest score | 0.3% to 14.6% | all 4 rounds | 18 sites in 12 groups |
| **39** | the 2nd highest | 0.9% to 11.6% | all 4 rounds | 18 sites in 12 groups |
| 59 | the 3rd highest | 1.4% to 10.3% | all 4 rounds | 10 sites in 7 groups |
| 79 | the 4th highest | 1.8% to 9.5% | all 4 rounds | 9 sites in 7 groups |

- *Same promise at every size.* Conformal gives exactly 5% on average with each of the four. What changes is how much one hospital can differ from that.
- *Equal weight at every size.* Nudged correlations always go halfway. For nudged scores, the reference set counts as many people as there are local ones: 19 and 19, or 79 and 79.
- *Brain sites.* A site needs 6 people left to score, as with 39. So 59 needs a site of 65, and 79 one of 85. Sites that can support 79 aren't a random pick, so sizes are compared on the 9 sites that fit all four. Seven groups are fewer than the 8 we ask for in H2, so results for 59 and 79 are shown site by site, without an interval.

**Left out.**

- *Fisher, Stouffer and Mahalanobis distance.* Each gives one answer per person and doesn't say which test is off.
- *Counting flags.* It ignores how far off each test is.
- *Conformal p-values test by test.* With n local people a two-sided one can't go below 2/(n + 1), so Bonferroni on 19 tests would need at least 759 local people before it could flag anything. One score per person avoids that.

**What the correction controls.** In a person whose tests are all normal, every flag is false. There, BH and Bonferroni make the same promise: at most a 5% chance of any flag. (For BH this is proven for unrelated and some positively related tests.) They part ways once some tests are truly off. Bonferroni and conformal still hold the chance of any false flag at 5%, and so do borrowed correlations when they are right. BH holds the expected share of flags that are false at 5%, so it catches more and lets more false ones through. The main target here is the chance of any false flag, and BH's results show both.

## 4. Which method should win when: made-up data

**Pushed panels.** To see what a method misses, we take a real healthy person's panel and push one test up or down by a known amount, 3 SD. This is called a plasmode: real data with one part of the truth known (Schreck et al. 2023). The other tests keep their real values and correlations, and no one needs a health label.

**The share of separate tests** is the effective number of tests divided by the real number. Unrelated tests give 1. Identical tests give almost 0.

We simulated 180 cases before registration, with panels of 6, 19 and 204 tests and 19, 39, 59 or 79 local people (`code/simulate.py`, table in `code/simulated/`). With 39 local people:

| Panel of 19 tests, all pairs correlated at | Acts like | Any ordinary flag in a healthy person | Pushed test caught: Bonferroni | BH | Conformal | Borrowed correlations |
|---|---|---|---|---|---|---|
| 0 | 19 tests | 62% | 45.0% | 45.9% | 42.7% | 45.2% |
| 0.4 | 15 tests | 48% | 44.7% | 45.2% | 44.3% | 47.8% |
| 0.6 | 11 tests | 36% | 44.8% | 45.0% | 47.5% | 52.3% |
| 0.8 | 6 tests | 23% | 44.9% | 44.9% | 53.7% | 60.2% |

Borrowing had false alarms mostly of 5% to 6% here, and at most 7%, because the site adjustment is itself uncertain. Hypothesis 2 corrects for that.

- **The rule for conformal against Bonferroni.** With 39 local people, conformal catches more when the share of separate tests is **below about three quarters**, and Bonferroni catches more above it. That held for panels of 6, 19 and 204 tests (0.73, 0.76 and 0.77). With 19 people the line is between 0.5 and 0.6, with 59 about 0.85, and with 79 about 0.9. At 39 the rule picked the winner in 42 of 45 cases, and the other three were ties.
- **Why.** Bonferroni pays for tests that repeat each other. Conformal doesn't, but it pays for learning its cutoff from few people. Borrowing pays for neither, as long as the reference site is like the new one.
- **Checking beforehand.** The share comes from the large reference sample, never from the 39 local people. Choosing a method on the same people who then set the cutoff would break the 5% promise (Liang, Zhu and Barber 2024). It also needs correlations that reference studies rarely share.

**The middle options.** In made-up sites with the full site adjustment (`code/simulate_middle.py`), with 39 local people and one test pushed by 3 SD:

| Panel | At the new site | Borrowed | Conformal | Nudged correlations | Nudged scores |
|---|---|---|---|---|---|
| 19 blood tests | Everything carries over | 5% / 45% | 5% / 43% | 5% / 45% | 5% / 45% |
| 19 blood tests | The chart's tails are too light everywhere | 12% / 45% | 5% / 24% | 12% / 45% | 8% / 35% |
| 19 blood tests | Correlations differ from site to site | 4% / 45% | 5% / 44% | 5% / 46% | 5% / 46% |
| 19 blood tests | Tests move together more at the new sites | 4% / 45% | 5% / 45% | 4% / 46% | 5% / 47% |
| 204 brain measures | Everything carries over | 5% / 24% | 5% / 22% | 5% / 24% | 5% / 24% |
| 204 brain measures | The chart's tails are too light everywhere | 21% / 23% | 5% / 4% | 21% / 23% | 10% / 9% |
| 204 brain measures | Correlations differ from site to site | 3% / 24% | 5% / 26% | 4% / 27% | 4% / 26% |
| 204 brain measures | Tests move together more at the new sites | 3% / 24% | 5% / 28% | 4% / 28% | 4% / 27% |

Each cell gives the false alarms in healthy people, then the share of pushed tests caught. The full tables, with two more cases, are in `code/simulated/`.

- **Nudging the correlations** changes little when the reference is right. It helps when tests move together more at the new site, by about 4 points on the brain panel and 1 on blood tests. It can't fix a chart whose tails are wrong.
- **Nudging the scores** did about as well as borrowing when everything carried over. When the tails were wrong it cut the extra false alarms by more than half, but didn't remove them.

**More or fewer local people.** The same made-up sites, with the share of pushed tests caught at each size:

| Panel | Local people | Borrowed | Conformal | Nudged correlations | Nudged scores | Borrowed, when tests move together more at the new sites | Conformal, same sites |
|---|---|---|---|---|---|---|---|
| 19 blood tests | 19 | 43.0% | 38.9% | 43.2% | 43.6% | 42.9% | 40.0% |
| 19 blood tests | **39** | 45.2% | 43.1% | 45.3% | 45.4% | 45.2% | 45.1% |
| 19 blood tests | 59 | 46.3% | 44.6% | 46.4% | 46.3% | 46.2% | 47.5% |
| 19 blood tests | 79 | 47.0% | 45.7% | 47.1% | 47.0% | 46.9% | 48.8% |
| 204 brain measures | 19 | 21.8% | 17.7% | 22.3% | 21.6% | 22.0% | 23.6% |
| 204 brain measures | **39** | 23.8% | 21.5% | 24.0% | 23.5% | 24.0% | 28.2% |
| 204 brain measures | 59 | 24.8% | 23.5% | 25.1% | 24.8% | 24.7% | 30.0% |
| 204 brain measures | 79 | 25.5% | 24.7% | 25.6% | 25.5% | 25.6% | 31.6% |

- *More local people help every method,* because the chart is adjusted better. They help conformal most, since it also learns its cutoff from them. When everything carries over, its gap to borrowing shrinks from about 4 points with 19 people to about 1 with 79.
- *More local people don't fix wrong tails.* When the chart's tails are too light, borrowing flags about 12% of healthy people on blood tests and 20% to 22% on brain measures at every size. Nudged scores stay at 8% to 10%, and conformal at about 5%.

## 5. Hypotheses

Each result has a 95% interval. A prediction is **supported** if the whole interval is above its line, **contradicted** if it is all below, and otherwise **inconclusive**. All three are reported, with no correction across them.

**H1. Ordinary red flags are inflated.** After adjusting to the site, more than **50%** of healthy people get at least one ordinary flag on the 19 blood tests.

- *Measure:* the weighted share of people with any flag, averaged over the four rounds.
- *Interval:* 10,000 bootstrap samples of the survey's sampling units.
- *What to expect:* we expect this to hold, and the size is the finding. Unrelated tests would give 62%, and correlation pulls it down. The same number is reported for the brain panel, where it should be close to 100% and isn't worth testing.

**H2. Borrowed correlations beat learned ones.** With one test pushed by 3 SD, the borrowed-correlations cutoff catches it more often than conformal does with 39 local people. The line is a difference of **0**.

- *Measure:* the share caught with borrowed correlations minus the share caught by conformal, averaged over tests and both directions, then over sites with equal weight.
- *Which panel decides:* the blood panel, where each round has thousands of people. The brain panel can only take a "supported" away: if its whole interval is below 0, the verdict is "inconclusive".
- *Fair comparison:* neither method may have a real false alarm rate above 5%, averaged over the panel's sites. One that does gets a higher cutoff, in steps of 0.5%, until it is at 5%. Neither is ever loosened.
- *Interval, blood:* 1,000 bootstrap samples of the survey's sampling units, redrawing within strata. Repeating the site adjustment each time would take far too long, so the interval's width comes from people already adjusted to their round, and it is placed around the full result.
- *Interval, brain:* 10,000 bootstrap samples of the 12 groups of sites.
- *What to expect:* it holds if correlations and tails carry over, and can fail if they don't. In made-up studies of the real sizes (`code/simulate_h2.py`, with everyone already adjusted to their site):

| At the new site | Blood: difference | Interval above 0 | Interval below 0 | Brain: difference | Interval above 0 | Interval below 0 |
|---|---|---|---|---|---|---|
| Everything carries over | +2.2 points | 100% | 0% | +1.1 points | 23% | 3% |
| The chart's tails are too light everywhere | +2.3 | 97% | 0% | -0.1 | 0% | 0% |
| The spread is off by 8% at some sites | +0.3 | 5% | 3% | -1.3 | 0% | 0% |
| Correlations differ from site to site | +0.6 | 12% | 3% | -3.7 | 0% | 68% |
| Tests move together more at new sites | -0.8 | 0% | 23% | -7.0 | 0% | 100% |
| Tails are heavier at every second site | -1.3 | 0% | 30% | -11.9 | 0% | 100% |

**What the fair comparison can hide.** A hospital can't see its real false alarm rate, so it couldn't make that correction. In the second row, borrowing flagged 13% of healthy people on blood tests and 23% on brain measures before it. So the uncorrected rate is reported beside the verdict. If it is above 10%, double the target, borrowing isn't recommended as it stands, whatever the verdict.

So "supported", with a rate of at most 10%, would mean that sharing correlations works in practice for blood tests, and the brain panel is the harder test of whether they carry over. Each row is 40 made-up studies, so the percentages are rough. We don't know which row is closest to the truth.

**H3. Correlation matters more when tests move together.** Among panels of the same size, conformal's edge over Bonferroni is larger when the tests are more related. The line is a difference of **0**.

- *Why conformal:* the gain from borrowing grows with correlation by arithmetic, so testing it would prove nothing. Conformal has to find the gain in 39 people, and can miss it.
- *Panels:* 6 brain measures each. For each of the 204, one panel holds it and its 5 most related measures, and another holds measures as unrelated as possible. The 51 panels with the lowest share of separate tests are compared with the 51 with the highest. They are chosen from correlations in the reference sample alone.
- *Measure:* the mean edge in the related panels minus the mean edge in the unrelated ones. This uses all 3,882 people, each adjusted to their own site, as if they came from one large site. Real sites are too small to show it.
- *Interval:* 1,000 bootstrap samples of the groups of sites.
- *What to expect:* a difference of 2 to 3 points, with a standard error of about 1. The direction is likely from theory. What can go wrong is that real measures are too weakly related for it to show, or that the chart's tails get in the way.

## 6. Reported as estimates, without a test

1. **False alarms for every method,** on both panels, with 39 local people. A rate above 10%, double the target, is called a problem. The range over single sets of local people is shown too.
2. **Smaller and larger local sets.** The same numbers for every method with 19, 59 and 79 local people, and the measures of H1, H2 and H3 at each size. They change no verdict. H3's measure uses all 3,882 people at every size.
3. **BH with several tests off.** With 1, 3 and 10% of tests pushed: the share caught, the share of its flags that are false, and the chance of any false flag. This is where BH should pull ahead.
4. **The two middle options,** on both panels: false alarms, how often a site goes above 10%, and the share of pushed tests caught, next to borrowed correlations and conformal. They have no hypothesis, so nothing here changes the verdict on H2.
5. **Conformal against Bonferroni** on all 19 blood tests and all 204 brain measures, and what borrowing gains over Bonferroni. In made-up brain panels conformal's edge was only 0.4 to 1.9 points, with a standard error of about 1, too close to a tie to be worth a hypothesis.
6. **Does the rule pick the winner?** For the two full panels, the panels in H3 and blood tests in sixes, the rule's choice against the method that caught more.
7. **When the range is wrong.** False alarms before any adjustment, at new scanning sites and after the 2017-2018 laboratory change. H2's difference is also shown round by round and site by site.
8. **The far tails.** Bonferroni on 204 measures needs p-values of 0.00025. The share of healthy people beyond 0.05, 0.01, 0.0026 and 0.00025 is compared with those numbers. If the chart's tails are too light, Bonferroni, BH and borrowed correlations give too many false alarms, and that is reported as a finding. Conformal's rate isn't affected. GG charts are run as a check.
9. **High side only and low side only,** pushes of 2 and 4 SD, and the quick formulas for the effective number of tests.
10. **The simulations again,** with new random numbers, after this plan is locked.

Anything else is exploratory and labelled so.

## 7. Code, checks and what is shared

The code is in `code/`, with tests on made-up data (`code/test_code.py`). They check each method against a slow, plain version, conformal's 5% with a deliberately wrong chart, that H2 comes out the other way when correlations or spread don't carry over, and the decision rules on small examples. The site adjustment uses P-0008's released code. The scripts that read the real files are written after the lock.

For each number of local people, each site is drawn 100 times (the local people, and up to 20 others to score), and each survey round 200 times. If a chart can't be fitted, that test is left out and listed. If fewer than 8 groups of sites can be used, the brain panel has no say in H2. After the results, the main numbers are computed again with separate code.

**Shared with the results:** summary tables, and the correlations between tests in healthy people, pooled over sites, for both panels. The brain table carries the OpenBHB and GSP terms. If a term or a check of this repository stands in the way, only the effective numbers are shared.

Any change goes in a dated `AMENDMENT-YYYY-MM-DD.md` beside this file before the affected analysis is run.

## 8. What had been seen before registration

- **NHANES** was analysed for P-0007, P-0011 and P-0016. The AI session that wrote this has read the P-0007 and P-0016 results. With a range borrowed from 2013-2014, single blood tests flagged 3% to 9% of healthy people in 2015-2016, and up to 27% after the laboratory change. The number of people by test, sex and round is known. As far as we know, none of the three computed how often a person gets any flag, or the correlations between these tests.
- **OpenBHB** was analysed for P-0007 and P-0008. After this adjustment, single measures flagged about 5% of healthy people. For a 99% range, with 40 local people, it was 1.2% with GG charts and 1.0% with BCT. That is why BCT is the main chart here. Nothing beyond the 99% range, nothing on whole panels and no correlation was looked at.
- **An earlier study with restricted brain data,** not named here, is disclosed in P-0008. It looked at single measures.
- **Simulations.** Those in section 4 set the rule and showed two things that changed the plan. With 19 brain measures the related and unrelated panels were too alike to tell apart, so H3 uses 6. And conformal with 19 local people usually lost to Bonferroni, so the main number is 39. The correlations in them are made up.
- **A view held beforehand.** A person who directed this plan believes that reference sites should share more, such as the correlations between tests. H2 now bears directly on that view, and a "supported" would favor it. The line, the fair comparison and the verdict rule are fixed here, before any correlation is computed, and the result is reported whichever way it comes out.
- **Hypothesis 2 was changed before registration.** An earlier version, public on this branch for a short time, predicted that conformal catches more than Bonferroni on the brain panel. Made-up data suggested a near tie, so it became an estimate. No real data were involved.

## 9. Who decided what

**A person:**

- framed it as what to do with many tests, and how best to leverage reference and calibration sets;
- asked for this study, chose the two datasets, and set the aim as controlling false alarms across a whole panel, with no verdict on whether a person is healthy, because doctors can interpret the flags;
- proposed BH, Fisher and Stouffer, and doubted counting flags and Mahalanobis distance;
- defined the p-value from the brain chart, required the site adjustment, and asked for conformal p-values;
- agreed that the same local people can serve the whole panel;
- made ordinary, uncorrected flags the first hypothesis, and limited the plan to three;
- made the third about correlation and which method works best when, asked whether that can be checked beforehand, and chose simulations for it;
- raised that reference sites should share correlations, saw that a hypothesis on using them would overlap with the third, and chose the split: the second asks where the correlations should come from, and the third when they matter;
- reviewed the plan, and asked for 19, 59 and 79 local people as secondary results.

**AI:**

- suggested pushing healthy panels by a known amount, the conformal score, the effective number of tests, the wording of the split, and a middle option that uses both sets. A person approved each;
- chose 39 local people, two-sided p-values, the 3 SD push, the fair comparison in H2 and letting the blood panel decide it, panels of 6 in H3, the design and equal weights of the two middle options, which sites are used at each number of local people, every line and interval, and the estimates in section 6;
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
