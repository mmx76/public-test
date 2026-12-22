# Full results for P-0011: what should a study share?

Written by: AI (Claude). No person has checked these numbers yet.

Start with [RESULTS.md](../RESULTS.md), which has the question, the main findings and the verdicts. This page holds the details.

## Words used here

- **Estimate:** the published kind of result, which is an effect, its standard error and the sample size. The earlier studies allowed for age and sex only.
- **Raw data:** the people themselves.
- **Combination:** one blood test and one of body mass index, smoking or income. There are 54.
- **Missed effects:** how often the next study would fail to detect an effect that is really there. The aim is 10%.
- **False alarms:** how often the earlier studies, taken together, suggest an effect that isn't there. The aim is 5%.
- **Adjusts for more variables:** the next study allows for race and ethnicity, education, income, smoking and body mass index too, leaving out whichever is being studied.

Brackets hold 95% intervals, from resampling the blood tests.

## If the next study asks the same question

The next study misses 10.3% of real effects when planned from estimates (6.1 to 15.2) and 9.9% when planned from raw data (5.9 to 14.7). This uses the full earlier surveys and the 33 combinations with a clear effect in 2009-2018.

## What publication bias costs

Five earlier studies of 200 people each, one from each earlier survey. In one column every study shares, and in the other only those with p < 0.05.

| The next study | What is shared | What goes wrong | Every study shares | Only significant studies share | How many times more |
|---|---|---|---|---|---|
| The same question | Estimates | False alarms | 5% (5 to 5) | 22% (21 to 22) | 4.07 (3.99 to 4.14) |
| The same question | Estimates | Missed effects | 26% (20 to 33) | 58% (52 to 67) | 2.26 (1.96 to 2.62) |
| The same question | Raw data | False alarms | 5% (5 to 5) | 22% (21 to 22) | 4.36 (4.27 to 4.46) |
| The same question | Raw data | Missed effects | 24% (19 to 31) | 58% (51 to 67) | 2.39 (2.09 to 2.76) |
| Adjusts for more variables | Estimates | False alarms | 13% (9 to 17) | 28% (25 to 31) | 2.18 (1.85 to 2.73) |
| Adjusts for more variables | Estimates | Missed effects | 38% (32 to 44) | 67% (60 to 74) | 1.75 (1.60 to 1.96) |
| Adjusts for more variables | Raw data | False alarms | 5% (5 to 5) | 14% (14 to 15) | 2.85 (2.78 to 2.92) |
| Adjusts for more variables | Raw data | Missed effects | 31% (25 to 37) | 62% (55 to 70) | 2.01 (1.82 to 2.27) |

In the 33 combinations with a clear effect, 65% of the small studies were not significant. In 26% of the simulated sets, none of the five was. The missed effects are compared only where at least one study was significant, because otherwise the second column has nothing to plan from. Earlier studies of 100 and 500 people are in `publication_bias.tsv`.

## Exploratory: not planned in advance

- **Estimates against raw data when the next study adjusts for more.** Comparing the two within each combination, planning from estimates missed 9.1 percentage points more effects (4.2 to 13.6). With the two periods swapped, the gap was 12.9 points (5.5 to 21.0).
- **Where that gap comes from.** Mostly income: 57% missed from estimates against 13% from raw data, but in only 7 combinations. For smoking it was 24% against 22%, and for body mass index 9% against 10%.
- **The pilot study.** Correcting the estimate with a pilot of a tenth of the planned size did not help: 1.7 points more effects were missed than with the estimate alone (-0.9 to 4.3). The registered pilots of 5%, 20% and 50% missed 33%, 22% and 19%.

## Checks

- **The method itself.** When there is no effect and every study shares its raw data, false alarms should happen 5% of the time. They happened 5.0% of the time (4.9 to 5.2).
- **Separate code.** `code/check.R` repeats the analysis of the full surveys in R, from the original files. All 216 rows agree, with sample sizes within 0.005% and shares within 0.00001.
- **New random draws.** The same script repeats the small studies of 200 people with fresh draws, 200 per combination. It gives 13.1% for H3, 1.6 points for H4 and 2.25 times (1.95 to 2.63) for H6, so every verdict is the same.

## How it was run

The locked plan's code was run unchanged on 2026-12-22, after the plan merged. The results stayed unread until the plan in `../../P-0011-lasting-evidence/` was locked too.

The data are ten NHANES surveys, from 1999-2000 to 2017-2018: 40 public files (demographics, blood chemistry, body measures and smoking), downloaded once on 2026-12-22 from the addresses in `code/nhanes.py`. The data user agreement allows statistical reporting and analysis only, and forbids identifying anyone. Counts of missing values matched the documentation, except for body mass index in 2011-2012, where the documentation page gives no count to compare with. No table here has a row for a person.

## Files

The tables keep the short names used in the plan and the code. `same` is the same question, `adjusted` adjusts for more variables, `older` is people aged 60 and over, and `log` uses the logarithm of the blood test. `answered` is the share of false alarms when there is no effect, and of detected effects when there is one.

- `decisions.md`: the verdicts as the code wrote them.
- `part_a.tsv`: the full surveys, one row per combination and next question. `part_a_swapped.tsv` swaps the two periods, and `part_a_pilot.tsv` has the pilot studies.
- `part_b_<size>_<question>_<none or real>.tsv`: the small studies, without an effect (`none`) or with the real one (`real`).
- `publication_bias.tsv`: every study against only the significant ones, for all three sizes.
- `check/`: the output of the separate R code.
