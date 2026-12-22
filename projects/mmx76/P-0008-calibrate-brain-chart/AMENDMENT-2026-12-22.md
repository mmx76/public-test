# P-0008 amendment, 22 December 2026: the actual site counts

Written by: AI (Claude, for the account that opens the pull request).

Written after the OpenBHB files were downloaded and before any chart was fitted or any rate was computed. The hypotheses, methods and decision rules are unchanged.

## What had been looked at

The column names, the number of people per study and site, ages, sex, field strength and scanner setting, the lowest Euler number, and whether every measure is present and above zero. No brain measure had been compared with a chart, an interval or another measure.

## Counts

The public files hold 3,984 people at 64 sites. All pass the plan's sample rules on completeness and quality. The age rule leaves out 102, so 3,882 people are scored.

| Use | Controls a site needs | Expected | Actual |
|---|---|---|---|
| Part 1, uncalibrated rate | 20 | 40 to 50 | 44 sites in 29 groups |
| Part 2, main analysis (5 to 50 local controls) | 70 | 12 to 17 | 10 sites in 7 groups |
| 80 local controls | 100 | 10 to 12 | 7 |
| 120 local controls | 140 | 5 to 7 | 7 |
| 199 local controls | 219 | 3 to 6 | 4 |

At least 5 sites qualify for part 2, so H2 to H4 are tested as planned. There are fewer sites than expected.

The sites for part 2, after the age rule:

| Site label | Study | People | Fold |
|---|---|---|---|
| 3 | GSP | 957 | 0 |
| 1 | GSP | 277 | 0 |
| 25 | GSP | 73 | 0 |
| 10 | IXI | 244 | 1 |
| 24 | IXI | 150 | 1 |
| 17 | MPI-Leipzig | 235 | 3 |
| 15 | Narratives | 166 | 2 |
| 16 | ABIDE I and II (Kennedy Krieger) | 153 | 4 |
| 4 | CoRR (Pittsburgh) | 91 | 2 |
| 13 | ABIDE I and II (NYU) | 90 | 3 |

The band and the distance from 5% need at least 60 people left to test. That leaves 10 sites up to 12 controls, 9 from 15 to 30, and 7 at 40 and 50.

**What this means for the confidence intervals.** The bootstrap resamples groups, and part 2 has only 7. Percentile intervals from so few groups tend to be too narrow. The decision rules stay as registered, and the results will say this beside every verdict from part 2. As a check, the estimate will also be shown with each group left out in turn.

## How sites were named

OpenBHB gives studies and sites as numbers, with no key. The plan groups ABIDE I, ABIDE II and CoRR by institution, so names were needed.

- **Studies** were identified by their number of sites, scanner settings and people, which are unique in OpenBHB's published table.
- **Sites** in ABIDE I, ABIDE II and CoRR were identified by order, since the codes run alphabetically by name, and by comparing site totals (people, age range, share of men) with the studies' public site tables. No person was matched to another dataset.
- All 20 ABIDE I sites agree with their public table. In ABIDE II, two small sites (codes 59 and 62, 13 and 9 people) are most likely both UCLA, and are treated so. Some CoRR sites have no public ages and rest on order and size alone. None of these uncertain sites is large enough for part 2, except that a wrong name could let one stay in the charts for a site of its own institution.

The result is in `code/institutions.csv`. Different scanners at one institution are in one group. A site that appears in both ABIDE I and II is one site, as in OpenBHB's label.

## Details the plan left open

- **99% interval.** Sizes the real sites can't support are run on simulated sites: one site of 500 people for each measure and family, with ages and sexes drawn from the people in the target fold, values drawn from the fitted chart, and site offsets drawn from the chart's own spread between sites.
- **A second check of the numbers.** The main averages will be recomputed with separate code that shares none of the calibration functions.
- **Speed.** The calibration code may be made faster. The faster version must give the same rates as the tested one on made-up data before it is used.
