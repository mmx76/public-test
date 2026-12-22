# Results of the P-0011 minimum shared results plan

Written by: AI (Claude). No person has checked these numbers yet.

The analysis was run on 2026-12-22 with the locked plan's code, unchanged, after the plan merged. There was no amendment and no deviation. The results stayed unread until the plan in `../../P-0011-lasting-evidence/` was locked too.

**In short:** one part of one hypothesis was supported and the rest were inconclusive. None was contradicted.

## Verdicts

Shares are averages over pairs of a blood test and an exposure, with 95% intervals from resampling blood tests.

| Hypothesis | Result | Limit | Verdict |
|---|---|---|---|
| **H1** (main). "Adjusted": plans from estimates miss too many effects, plans from raw data don't | Estimates 23.9% (16.0 to 30.9), raw data 14.8% (7.4 to 22.6), 34 pairs | 20% | Inconclusive |
| **H2, older.** Estimates are good enough | 20.4% (13.8 to 28.0), 23 pairs | 20% | Inconclusive |
| **H2, log.** Estimates are good enough | 9.7% (4.1 to 16.3), 34 pairs | 20% | **Supported** |
| **H3.** "Adjusted", no effect: estimates from everyone look answered too often | 12.8% (9.3 to 16.7), 54 pairs | 10% | Inconclusive |
| **H4.** Estimates from everyone give fewer false answers than raw data from the significant few | Difference 1.5 points (-2.3 to 4.9), 54 pairs | 0 | Inconclusive |
| **H5.** Estimate plus a 10% pilot is good enough | 25.6% (19.4 to 31.0), 34 pairs | 20% | Inconclusive |
| **H6.** Sharing only significant results at least doubles the effects missed next | Ratio 2.26 (1.96 to 2.62), 33 pairs | 2 | Inconclusive |

First check: with no effect, raw data shared by everyone looked answered 5.0% of the time (4.9 to 5.2), as they should.

For the same question, estimates (10.3% missed, 6.1 to 15.2) did as well as raw data (9.9%, 5.9 to 14.7).

## What publication bias costs

Five earlier studies of 200 people each. The two columns share the same thing, either from every study or only from the significant ones.

| Next question | Shared | Outcome | Everyone shares | Only significant studies share | Ratio |
|---|---|---|---|---|---|
| same | estimate | false answers | 5% (5 to 5) | 22% (21 to 22) | 4.07 (3.99 to 4.14) |
| same | estimate | effects missed next | 26% (20 to 33) | 58% (52 to 67) | 2.26 (1.96 to 2.62) |
| same | raw | false answers | 5% (5 to 5) | 22% (21 to 22) | 4.36 (4.27 to 4.46) |
| same | raw | effects missed next | 24% (19 to 31) | 58% (51 to 67) | 2.39 (2.09 to 2.76) |
| adjusted | estimate | false answers | 13% (9 to 17) | 28% (25 to 31) | 2.18 (1.85 to 2.73) |
| adjusted | estimate | effects missed next | 38% (32 to 44) | 67% (60 to 74) | 1.75 (1.60 to 1.96) |
| adjusted | raw | false answers | 5% (5 to 5) | 14% (14 to 15) | 2.85 (2.78 to 2.92) |
| adjusted | raw | effects missed next | 31% (25 to 37) | 62% (55 to 70) | 2.01 (1.82 to 2.27) |

"False answers" are questions with no effect that look answered (5% intended). "Effects missed next" are real effects that the next study misses (10% intended). In 33 pairs with a clear effect, 65% of the studies were not significant and would never be heard of, and in 26% of draws none of the five was. Studies of 100 and 500 people are in `publication_bias.tsv`.

## Exploratory

These were not planned as tests.

- For "adjusted", estimates missed 9.1 points more than raw data in the same pairs (4.2 to 13.6). With the periods swapped the gap was 12.9 points (5.5 to 21.0).
- Most of that gap came from income: 57% missed from estimates against 13% from raw data, in only 7 pairs. For smoking it was 24% against 22%, and for body mass index 9% against 10%.
- The 10% pilot didn't improve on the estimate alone: 1.7 points more missed (-0.9 to 4.3). Pilots of 5%, 20% and 50% gave 33%, 22% and 19%.

## Checks

- `code/check.R` repeats part A in R from the original files, with its own reader and regressions on the people themselves. All 216 rows agree, with sizes within 0.005% and shares within 0.00001.
- It also repeats part B for studies of 200 with new random draws (200 per pair). It gives 13.1% for H3, 1.6 points for H4 and a ratio of 2.25 (1.95 to 2.63) for H6, so every verdict is the same.

## Data

NHANES, ten cycles from 1999-2000 to 2017-2018, 40 public files (demographics, biochemistry, body measures, smoking), downloaded once on 2026-12-22 from the addresses in `code/nhanes.py`. The data user agreement allows statistical reporting and analysis only, and forbids identifying anyone. Counts of missing values matched the documentation. No table here has a row for a person.

## Files

- `decisions.md`: the verdicts as the code wrote them. `part_a.tsv`, `part_a_swapped.tsv`, `part_a_pilot.tsv`: one row per pair, question or pilot size. `part_b_<size>_<question>_<none or real>.tsv`: the small studies. `publication_bias.tsv`: the comparison above for all sizes. `check/`: the independent check.
