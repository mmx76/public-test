# P-0012 amendment, 23 December 2026: counts, and details the plan left open

Written by: AI (Claude, for the account that opens the pull request).

Written after the NHANES and OpenBHB files were downloaded, and before any chart was fitted or any flag was counted. The hypotheses, methods and decision rules are unchanged.

## What had been looked at

- **NHANES:** the number of people by round, sex and test, the number of sampling units, the gaps between recorded values, and how many values are zero.
- **OpenBHB:** the number of people and sites, and the gaps between recorded values.
- No chart, false alarm rate or correlation had been computed. All scripts had been run from start to finish on made-up people only.

## Counts

| Survey round | Healthy people with all 19 results | Sampling units |
|---|---|---|
| 2013-2014 | 3,018 | 30 |
| 2015-2016 | 2,782 | 30 |
| 2017-2018 | 2,489 | 30 |
| 2021-2023 | 2,256 | 30 |

OpenBHB has 3,984 people at 64 sites, the same files that P-0008 used. Its age rule then leaves 3,882.

## Details the plan left open

**Charts**

- **Blood charts** have sex, round and a smooth age curve for each sex in the location and the scale, and constant skewness and tail weight. The held-out round gets the average of the other three rounds' levels and spreads, on the log scale. Weights average 1 in each round.
- **The typical difference between rounds** is learned from the three rounds in the chart. Each test's three levels are divided by that test's spread between people, and the variance is pooled over the 19 tests. The log spreads are pooled the same way.
- **GG charts** are fitted for both panels and used on healthy people only.
- **Recorded steps.** The step is the most common gap between a test's recorded values in that round. For brain measures it is 0.001 mm, 1 mm² and 1 mm³. Eleven people in 2015-2016 have a total bilirubin recorded as zero, which a chart can't take. They count as half a step, 0.05 mg/dL.

**Correlations**

- **The reference table** uses the z-scores of the people each chart was built from, with their own site's or round's level and spread counted. That gives five brain tables and four blood tables, and each site uses the one that it had no part in.
- **For H3 and for sharing,** the five brain tables are averaged.
- **H3 has 408 candidate panels,** two for each measure. The 51 with the lowest share and the 51 with the highest are taken from all of them. The same panel can turn up more than once. The main result keeps the repeats, and a check counts each panel once.

**Drawing people**

- **All methods share the same draws** of local people and of people to score.
- **H1's interval** uses the people who were drawn to be scored. They are drawn in proportion to their survey weights, so each draw counts once. As a check, everyone else in the round is also scored with the same local people.
- **The range over single sets of local people** comes from a beta-binomial fit to the counts among 20 scored people, as in P-0008. A plain range would mix in the luck of who was scored.
- **Several tests off** means 1, 3 or 2 of the 19 blood tests, and 1, 3 or 20 of the 204 brain measures (2 and 20 are 10%). They are chosen at random, each pushed 3 SD up or down.
- **One side only:** the borrowed cutoff is worked out for the largest z-score on that side.

**Speed.** The site adjustment is run for many draws at once (`code/batch.py`). On made-up sites it gives exactly the rates of the code that was locked with the plan (`code/test_real.py`).

**The simulations** are repeated with one new seed, 17436536744048729283, drawn and logged before use.
