# Full results for P-0007: checking a borrowed reference interval

Written by: AI (Claude). No person has checked these numbers yet.

Start with [RESULTS.md](../RESULTS.md), which has the question, the main findings and the verdicts. This page holds the details.

## Words used here

- **Clearly doubled:** 10% or more of healthy people outside, and the lower end of the 95% interval is above 5%. A correct interval has 5% outside.
- **Clearly halved:** 2.5% or less outside, and the upper end is below 5%. The interval is too wide.
- **Close enough:** the upper end is below 10%, and it isn't clearly halved.
- **Can't tell:** anything else.
- **People needed:** the smallest number that gives the best check of a fixed size an 80% chance of noticing.

Brackets hold 95% intervals.

## Blood tests: how the intervals held up

Each step uses intervals from one round of NHANES on the next, for 19 blood tests in men and women.

| Step | What changed | Intervals | Clearly doubled | Clearly halved | Close enough | Can't tell | Typical share outside | Range |
|---|---|---|---|---|---|---|---|---|
| 2013-14 to 2015-16 | Same lab and method | 38 | 0 | 2 | 36 | 0 | 4.2% | 1.9% to 6.6% |
| 2015-16 to 2017-18 | New lab, new make of machine | 38 | 11 | 2 | 20 | 5 | 6.7% | 1.1% to 22.4% |
| 2017-18 to 2021-23 | Same lab, newer machine of the same make | 38 | 0 | 5 | 33 | 0 | 4.4% | 1.6% to 7.3% |

These are the intervals from the lab change that weren't close enough. All 114 are in `nhanes_transfers.tsv`.

| Blood test | Group | Interval | Below | Above | Total outside | Verdict | People needed | Total after NHANES's formula |
|---|---|---|---|---|---|---|---|---|
| AST | Women | 15 to 42 | 20.2% | 2.2% | 22.4% (18.7 to 26.4) | Clearly doubled | 22 | 5.6% |
| Sodium | Men | 135 to 142 | 0.7% | 20.3% | 21.0% (12.9 to 31.3) | Clearly doubled | 24 | no formula |
| Sodium | Women | 135 to 142 | 1.2% | 17.6% | 18.7% (11.2 to 28.6) | Clearly doubled | 29 | no formula |
| LDH | Women | 88 to 178 | 0.1% | 18.2% | 18.3% (14.9 to 22.1) | Clearly doubled | 33 | 6.6% |
| Albumin | Men | 4 to 5.1 | 17.0% | 0.0% | 17.0% (11.7 to 23.5) | Clearly doubled | 38 | 9.6% |
| Bicarbonate | Men | 20 to 28 | 0.4% | 15.8% | 16.2% (10.2 to 23.9) | Clearly doubled | 40 | no formula |
| AST | Men | 17 to 54 | 13.5% | 2.5% | 16.0% (12.3 to 20.1) | Clearly doubled | 44 | 5.5% |
| Albumin | Women | 3.8 to 4.9 | 15.9% | 0.0% | 15.9% (12.0 to 20.4) | Clearly doubled | 44 | 12.0% |
| ALT | Men | 14 to 73 | 11.4% | 3.0% | 14.4% (11.4 to 17.8) | Clearly doubled | 54 | 7.9% |
| LDH | Men | 89 to 181 | 0.2% | 13.6% | 13.8% (9.9 to 18.4) | Clearly doubled | 63 | 5.2% |
| ALT | Women | 10 to 50 | 9.7% | 1.7% | 11.4% (9.1 to 14.1) | Clearly doubled | 105 | 5.1% |
| Potassium | Women | 3.33 to 4.44 | 1.4% | 8.6% | 9.9% (7.3 to 13.1) | Can't tell |  | no formula |
| Bicarbonate | Women | 20 to 28 | 0.5% | 9.1% | 9.5% (6.5 to 13.4) | Can't tell |  | no formula |
| Alkaline phosphatase | Men | 39 to 100 | 1.2% | 7.8% | 9.0% (6.9 to 11.5) | Can't tell |  | 6.4% |
| GGT | Women | 8 to 61 | 4.5% | 3.8% | 8.2% (5.6 to 11.5) | Can't tell |  | 7.2% |
| Potassium | Men | 3.43 to 4.69 | 1.8% | 6.1% | 7.9% (5.4 to 11.1) | Can't tell |  | no formula |
| Total bilirubin | Men | 0.2 to 1.4 | 0.6% | 1.4% | 2.0% (1.3 to 3.0) | Clearly halved |  | no formula |
| Total bilirubin | Women | 0.1 to 1.1 | 0.0% | 1.1% | 1.1% (0.6 to 1.9) | Clearly halved |  | no formula |

**Converting first.** NHANES gives formulas for 11 of the 19 blood tests in the lab change and for 12 in the last step. After converting, 1 of 22 intervals in the lab change was clearly doubled (albumin in women, 12%), and 2 could not be settled. In the last step, 1 of 24 was clearly doubled: ALT in women, which was fine without converting. ALT is reported in whole numbers. The formula moved its lower limit from 8 to 9.2, and about 9% of these women have a value of exactly 8 or 9.

**Rounding.** Because many values are rounded, the intervals had 1.1% to 4.9% of people outside in the round they were made from, with a median of 4.0%.

## Brain charts: every site and measure

Each row is one borrowed chart, used on healthy people from a site whose study had no part in building it. A correct interval has 5% outside. Brackets hold 95% intervals.

| Measure | Site | People | Below | Above | Total outside | Group | People needed | Total, other chart type | Total, other software |
|---|---|---|---|---|---|---|---|---|---|
| Cortex volume | 13 | 957 | 15.5% | 0.1% | 15.6% (13.3 to 18.0) | Clearly doubled | 47 | 16.4% | 16.2% |
| Cortex volume | 36 | 444 | 7.2% | 2.0% | 9.2% (6.7 to 12.3) | Can't tell |  | 9.0% | 10.4% |
| Cortex volume | 3 | 277 | 10.8% | 0.0% | 10.8% (7.4 to 15.1) | Clearly doubled | 124 | 12.3% | 11.2% |
| Cortex volume | 38 | 235 | 0.4% | 7.7% | 8.1% (4.9 to 12.3) | Can't tell |  | 8.9% | 4.7% |
| Cortex volume | 55 | 166 | 0.6% | 15.1% | 15.7% (10.5 to 22.1) | Clearly doubled | 46 | 18.7% | 10.2% |
| Cortex volume | 41 | 66 | 3.0% | 6.1% | 9.1% (3.4 to 18.7) | Can't tell |  | 10.6% | 6.1% |
| Cortex volume | 30 | 50 | 0.0% | 24.0% | 24.0% (13.1 to 38.2) | Clearly doubled | 17 | 24.0% | 18.0% |
| Average thickness | 13 | 957 | 12.3% | 0.0% | 12.3% (10.3 to 14.6) | Clearly doubled | 84 | 14.1% | 13.3% |
| Average thickness | 36 | 444 | 2.3% | 8.3% | 10.6% (7.9 to 13.8) | Clearly doubled | 135 | 10.8% | 11.5% |
| Average thickness | 3 | 277 | 11.9% | 0.0% | 11.9% (8.3 to 16.3) | Clearly doubled | 93 | 13.7% | 13.0% |
| Average thickness | 38 | 235 | 0.4% | 2.1% | 2.6% (0.9 to 5.5) | Close enough |  | 3.8% | 3.0% |
| Average thickness | 55 | 166 | 0.0% | 18.1% | 18.1% (12.5 to 24.8) | Clearly doubled | 34 | 27.7% | 15.7% |
| Average thickness | 41 | 66 | 3.0% | 3.0% | 6.1% (1.7 to 14.8) | Can't tell |  | 6.1% | 6.1% |
| Average thickness | 30 | 50 | 2.0% | 12.0% | 14.0% (5.8 to 26.7) | Clearly doubled | 61 | 14.0% | 14.0% |
| Right entorhinal thickness | 13 | 957 | 0.9% | 4.7% | 5.6% (4.3 to 7.3) | Close enough |  | 6.1% | 6.2% |
| Right entorhinal thickness | 36 | 444 | 4.5% | 2.7% | 7.2% (5.0 to 10.0) | Can't tell |  | 8.3% | 7.4% |
| Right entorhinal thickness | 3 | 277 | 0.4% | 2.5% | 2.9% (1.3 to 5.6) | Close enough |  | 3.6% | 3.2% |
| Right entorhinal thickness | 38 | 235 | 9.4% | 0.0% | 9.4% (6.0 to 13.8) | Can't tell |  | 9.4% | 6.8% |
| Right entorhinal thickness | 55 | 166 | 1.2% | 6.0% | 7.2% (3.8 to 12.3) | Can't tell |  | 7.2% | 8.4% |
| Right entorhinal thickness | 41 | 66 | 1.5% | 0.0% | 1.5% (0.0 to 8.2) | Close enough |  | 1.5% | 1.5% |
| Right entorhinal thickness | 30 | 50 | 12.0% | 0.0% | 12.0% (4.5 to 24.3) | Can't tell |  | 10.0% | 16.0% |

The main charts use a Box-Cox t distribution. The other chart type is a generalized gamma. The other software is the original *gamlss* package, with a Box-Cox t.

## Other planned results

These cover the intervals that had clearly doubled the share outside.

| | Blood tests | Brain charts, Box-Cox t (main) | Brain charts, generalized gamma |
|---|---|---|---|
| Clearly doubled | 11 of 114 | 9 of 21 | 9 of 21 |
| People needed, best check of a fixed size, 80% chance: median (range) | 40 (22 to 105) | 61 (17 to 135) | 60 (14 to 124) |
| The same, for a 95% chance | 77 (38 to 188) | 108 (34 to 243) | 107 (25 to 227) |
| Average people used, stopping when clear, rate named: median | 24 | 34 | 34 |
| Average people used, stopping when clear, rate not named: median | 63 | 88 | 86 |
| Usual check passes them, on average | 48% | 60% | 51% |
| The same, if the first 20 people decide | 34% | 44% | 37% |

For the intervals that were close enough:

| | Blood tests | Brain charts, Box-Cox t (main) | Brain charts, generalized gamma |
|---|---|---|---|
| Close enough | 89 of 114 | 4 of 21 | 4 of 21 |
| Usual check rejects them, on average | 0.9% | 0.4% | 0.6% |
| The same, if the first 20 people decide | 7% | 3% | 5% |

People needed in each group, with the best check of a fixed size (Box-Cox t for the brain charts):

| | Blood tests: median (range) | Brain charts: median (range) |
|---|---|---|
| Clearly doubled | 40 (22 to 105) | 61 (17 to 135) |
| Clearly halved | 231 (119 to 330) | none |
| Can't tell | 240 (167 to 433) | 307 (92 to 2,839) |
| Close enough | 2,471 (363 to no limit) | 455 (160 to 7,493) |

An interval with almost exactly 5% outside has nothing to catch, so no number of people is enough.

**One person at a time or a fixed number.** For the intervals that had clearly doubled, medians:

| | Blood tests | Brain charts, Box-Cox t (main) | Brain charts, generalized gamma |
|---|---|---|---|
| Rate named: fixed number | 40 | 61 | 60 |
| Rate named: one at a time, average | 24 | 34 | 34 |
| Rate named: runs that take longer than the fixed number | 13% | 14% | 14% |
| Rate not named: fixed number | 55 | 79 | 78 |
| Rate not named: one at a time, average | 63 | 88 | 86 |
| Rate not named: one at a time, 80% of runs are done by | 92 | 129 | 127 |

The fixed checks and the one-at-a-time check with the rate named catch 80% of bad intervals. The one-at-a-time check with no rate named caught 98% to nearly 100%, depending on the interval. To tell 5% from 10%, 15% of runs with the rate named take longer than 164 people. The comparison and the share of longer runs were put together after the results were in. The checks themselves were planned.

**One side only.** In 9 of the 114 blood test intervals and 5 of the 21 brain charts (8 with the generalized gamma), one side had clearly doubled from 2.5% to 5% or more, though the total had not clearly doubled. The plan's mathematics says that telling 2.5% from 5% on one side takes at least 336 people, or 423 if both sides are checked.

People needed treats the measured percentage as the truth. In small samples that percentage is itself uncertain.

## Exploratory: people needed for one side

Not planned in advance. For every interval with a clearly doubled side, this takes the side with more people outside and finds the smallest number that gives the best one-sided check of a fixed size an 80% chance of telling it from 2.5%. Knowing the side beforehand uses a 5% risk of rejecting a good interval. Checking both sides uses 2.5% on each. Medians, with ranges in brackets.

| | Intervals | Side known beforehand | Both sides checked |
|---|---|---|---|
| Blood tests, total also doubled | 11 | 24 (14 to 58) | 29 (19 to 75) |
| Blood tests, one side only | 9 | 176 (70 to 304) | 217 (85 to 385) |
| Brain charts (Box-Cox t), total also doubled | 9 | 37 (12 to 80) | 44 (15 to 104) |
| Brain charts (Box-Cox t), one side only | 5 | 100 (40 to 186) | 127 (47 to 237) |
| Brain charts (generalized gamma), total also doubled | 9 | 29 (10 to 64) | 37 (10 to 79) |
| Brain charts (generalized gamma), one side only | 8 | 124 (54 to 308) | 156 (66 to 391) |

Every interval is in `one_tail.tsv`. A separate calculation in R gave the same number for each one.

## Checks on H1 and H2 (blood tests)

| Version | H1: median people needed (95% interval) | H1 | H2: typical distance from 5%, lab change against no change | H2 |
|---|---|---|---|---|
| As registered | 40 (29 to 54) | Inconclusive | 2.6 points against 0.8 (p = 0.001) | Supported |
| Separate code, *survey* package in R | 40 (29 to 54) | Inconclusive | 2.6 points against 0.8 (p = 0.001) | Supported |
| Without people on prescription medicines, planned | 47 (28 to 56) | Inconclusive | 3.7 points against 1.0 (p < 0.001) | Supported |
| Survey not weighted, planned | 70 (40 to 113) | Inconclusive | 2.5 points against 1.1 (p < 0.001) | Supported |

After converting with NHANES's formulas, only 2 blood tests had an interval that had clearly doubled. H1 needs 5, so it can't be tested there.

The separate code reads the files again and uses another method for the survey's errors. All 114 intervals and groups matched, and the shares outside agreed to within 0.001 percentage points.

## Checks on H3 (brain charts)

The prediction is supported if the whole interval for the median is above 40.

| Check | Median (95% interval) | Verdict |
|---|---|---|
| As registered | 61 (46 to 124) | Supported |
| Every possible resample of the 7 sites counted, instead of 10,000 random ones | 61 (46 to 124) | Supported |
| Other software, separate code | 67 (43 to 108) | Supported |
| Generalized gamma, planned | 60 (30 to 86) | Inconclusive |
| A site in two studies counted as two, not planned | 62 (35 to 118) | Inconclusive |

Leaving out one site at a time, and asking for 4 sites instead of 5, the lower limit was 40 when site 3, 13 or 36 was left out, which is inconclusive. It was 46 or more when any other site was left out. These runs weren't planned. All of them are in `openbhb_h3_checks.tsv`.

## Files

Blood tests:

- `nhanes_transfers.tsv`: one row per borrowed interval, with every check's chance of rejecting and the people used. T1, T2 and T3 are the three steps.
- `nhanes_converted.tsv`, `nhanes_no_medicines.tsv`, `nhanes_unweighted.tsv`: the same for the other planned versions.
- `nhanes_people_needed.tsv`, `nhanes_summary.tsv`, `nhanes_h1_h2.tsv`: people needed by each kind of check, counts by group, and the verdicts.
- `nhanes_check_r.tsv`: the second route.

Both:

- `one_tail.tsv`: the exploratory numbers for one side.
- `sequential.tsv`: testing one person at a time against testing a fixed number, for each interval that had clearly doubled.

Brain charts:

- `openbhb_transfers.tsv`: one row per chart, with every check's chance of rejecting and the people used.
- `openbhb_people_needed.tsv`: people needed by each kind of check, for charts that had clearly doubled.
- `openbhb_summary.tsv`: counts by group and averages for the usual check.
- `openbhb_h3_checks.tsv`, `openbhb_site_in_study.tsv`, `openbhb_check_gamlss.tsv`: the extra checks.

No file has a row for a person.

## Data and acknowledgments

NHANES: public files of the National Center for Health Statistics for 2013-2014, 2015-2016, 2017-2018 and August 2021-August 2023, downloaded on 2026-12-22. They are used for statistical analysis only, as its data user agreement asks. Healthy people were adults aged 20 to 79 who met the plan's rules, 1,005 to 1,671 per blood test, sex and round. In each round, 13 to 21 women aged 20 to 44 had no pregnancy result and were kept, as planned.

OpenBHB's training and validation tables, downloaded on 2026-12-22: Dufumier et al. (2022), *NeuroImage*, licensed CC BY-NC-SA 3.0. It combines ABIDE I, ABIDE II, CoRR, GSP, IXI, Localizer, MPI-Leipzig, NPC, Narratives and the Reading Brain Project. The [code page](../code/README.md) lists their terms. Results derived from GSP data may be passed on only under GSP's own terms.

Data were provided in part by the Brain Genomics Superstruct Project of Harvard University and the Massachusetts General Hospital, (Principal Investigators: Randy Buckner, Joshua Roffman, and Jordan Smoller), with support from the Center for Brain Science Neuroinformatics Research Group, the Athinoula A. Martinos Center for Biomedical Imaging, and the Center for Human Genetic Research. 20 individual investigators at Harvard and MGH generously contributed data to the overall project. The GSP data are described in Holmes et al. (2015), *Scientific Data* 2:150031.

ABIDE I was supported by NIMH grants K23MH087770 and R03MH096321, the Leon Levy Foundation, gifts from Joseph P. Healy, and the Stavros Niarchos Foundation.
