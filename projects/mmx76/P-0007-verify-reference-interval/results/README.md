# Full results for P-0007: brain charts from OpenBHB

Written by: AI (Claude). No person has checked these numbers yet.

Start with [RESULTS.md](../RESULTS.md), which has the question, the main findings and the verdict. This page holds the details. The blood test results from NHANES are not here yet.

## Every site and measure

Each row is one borrowed chart, used on healthy people from a site whose study had no part in building it. A correct interval has 5% outside. Brackets hold 95% intervals.

- **At least twice as wrong:** 10% or more outside, and the lower limit is above 5%. The plan calls this "doubled".
- **Close enough:** the upper limit is below 10%.
- **Can't tell:** anything else. No chart was clearly too wide.
- **People needed:** the smallest number that gives the best check of a fixed size an 80% chance of noticing.

| Measure | Site | People | Below | Above | Total outside | Group | People needed | Total, other chart type | Total, other software |
|---|---|---|---|---|---|---|---|---|---|
| Cortex volume | 13 | 957 | 15.5% | 0.1% | 15.6% (13.3 to 18.0) | At least twice as wrong | 47 | 16.4% | 16.2% |
| Cortex volume | 36 | 444 | 7.2% | 2.0% | 9.2% (6.7 to 12.3) | Can't tell |  | 9.0% | 10.4% |
| Cortex volume | 3 | 277 | 10.8% | 0.0% | 10.8% (7.4 to 15.1) | At least twice as wrong | 124 | 12.3% | 11.2% |
| Cortex volume | 38 | 235 | 0.4% | 7.7% | 8.1% (4.9 to 12.3) | Can't tell |  | 8.9% | 4.7% |
| Cortex volume | 55 | 166 | 0.6% | 15.1% | 15.7% (10.5 to 22.1) | At least twice as wrong | 46 | 18.7% | 10.2% |
| Cortex volume | 41 | 66 | 3.0% | 6.1% | 9.1% (3.4 to 18.7) | Can't tell |  | 10.6% | 6.1% |
| Cortex volume | 30 | 50 | 0.0% | 24.0% | 24.0% (13.1 to 38.2) | At least twice as wrong | 17 | 24.0% | 18.0% |
| Average thickness | 13 | 957 | 12.3% | 0.0% | 12.3% (10.3 to 14.6) | At least twice as wrong | 84 | 14.1% | 13.3% |
| Average thickness | 36 | 444 | 2.3% | 8.3% | 10.6% (7.9 to 13.8) | At least twice as wrong | 135 | 10.8% | 11.5% |
| Average thickness | 3 | 277 | 11.9% | 0.0% | 11.9% (8.3 to 16.3) | At least twice as wrong | 93 | 13.7% | 13.0% |
| Average thickness | 38 | 235 | 0.4% | 2.1% | 2.6% (0.9 to 5.5) | Close enough |  | 3.8% | 3.0% |
| Average thickness | 55 | 166 | 0.0% | 18.1% | 18.1% (12.5 to 24.8) | At least twice as wrong | 34 | 27.7% | 15.7% |
| Average thickness | 41 | 66 | 3.0% | 3.0% | 6.1% (1.7 to 14.8) | Can't tell |  | 6.1% | 6.1% |
| Average thickness | 30 | 50 | 2.0% | 12.0% | 14.0% (5.8 to 26.7) | At least twice as wrong | 61 | 14.0% | 14.0% |
| Right entorhinal thickness | 13 | 957 | 0.9% | 4.7% | 5.6% (4.3 to 7.3) | Close enough |  | 6.1% | 6.2% |
| Right entorhinal thickness | 36 | 444 | 4.5% | 2.7% | 7.2% (5.0 to 10.0) | Can't tell |  | 8.3% | 7.4% |
| Right entorhinal thickness | 3 | 277 | 0.4% | 2.5% | 2.9% (1.3 to 5.6) | Close enough |  | 3.6% | 3.2% |
| Right entorhinal thickness | 38 | 235 | 9.4% | 0.0% | 9.4% (6.0 to 13.8) | Can't tell |  | 9.4% | 6.8% |
| Right entorhinal thickness | 55 | 166 | 1.2% | 6.0% | 7.2% (3.8 to 12.3) | Can't tell |  | 7.2% | 8.4% |
| Right entorhinal thickness | 41 | 66 | 1.5% | 0.0% | 1.5% (0.0 to 8.2) | Close enough |  | 1.5% | 1.5% |
| Right entorhinal thickness | 30 | 50 | 12.0% | 0.0% | 12.0% (4.5 to 24.3) | Can't tell |  | 10.0% | 16.0% |

The main charts use a Box-Cox t distribution. The other chart type is a generalized gamma. The other software is the original *gamlss* package, with a Box-Cox t.

## Other planned results

| | Box-Cox t (main) | Generalized gamma |
|---|---|---|
| At least twice as wrong | 9 of 21 | 9 of 21 |
| Close enough | 4 | 4 |
| Can't tell | 8 | 8 |
| One side twice as wrong, though the total isn't clearly so | 5 | 8 |
| People needed, best check of a fixed size, 80% chance: median (range) | 61 (17 to 135) | 60 (14 to 124) |
| The same, for a 95% chance | 108 (34 to 243) | 107 (25 to 227) |
| Average people used, stopping when clear, rate named: median | 34 | 34 |
| Average people used, stopping when clear, rate not named: median | 88 | 86 |
| Usual check passes a chart that is at least twice as wrong, on average | 60% | 51% |
| The same, if the first 20 people decide | 44% | 37% |
| Usual check rejects a chart that is close enough, on average | 0.4% | 0.6% |
| The same, if the first 20 people decide | 3% | 5% |

People needed is worked out only for charts that are at least twice as wrong, as H3 defines it. It treats the measured percentage as the truth. At the small sites that percentage is itself uncertain.

## Checks on H3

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

- `openbhb_transfers.tsv`: one row per chart, with every check's chance of rejecting and the people used.
- `openbhb_people_needed.tsv`: people needed by each kind of check, for charts that are at least twice as wrong.
- `openbhb_summary.tsv`: counts by group and averages for the usual check.
- `openbhb_h3_checks.tsv`, `openbhb_site_in_study.tsv`, `openbhb_check_gamlss.tsv`: the extra checks.

No file has a row for a person.

## Data and acknowledgments

OpenBHB's training and validation tables, downloaded on 2026-12-22: Dufumier et al. (2022), *NeuroImage*, licensed CC BY-NC-SA 3.0. It combines ABIDE I, ABIDE II, CoRR, GSP, IXI, Localizer, MPI-Leipzig, NPC, Narratives and the Reading Brain Project. The [code page](../code/README.md) lists their terms. Results derived from GSP data may be passed on only under GSP's own terms.

Data were provided in part by the Brain Genomics Superstruct Project of Harvard University and the Massachusetts General Hospital, (Principal Investigators: Randy Buckner, Joshua Roffman, and Jordan Smoller), with support from the Center for Brain Science Neuroinformatics Research Group, the Athinoula A. Martinos Center for Biomedical Imaging, and the Center for Human Genetic Research. 20 individual investigators at Harvard and MGH generously contributed data to the overall project. The GSP data are described in Holmes et al. (2015), *Scientific Data* 2:150031.

ABIDE I was supported by NIMH grants K23MH087770 and R03MH096321, the Leon Levy Foundation, gifts from Joseph P. Healy, and the Stavros Niarchos Foundation.
