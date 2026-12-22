# Full results for P-0011: how much sharing undoes publication bias?

Written by: AI (Claude). No person has checked these numbers yet.

Start with [RESULTS.md](../RESULTS.md), which has the question, the main findings and the verdicts. This page holds the details.

## Words used here

- **Shared:** the chance that a nonsignificant study shares its estimate. Significant ones always do.
- **Missed:** how often the next study would fail to detect an effect that is really there. The aim is 10%.
- **Extra missed:** the percentage points above what is missed when every study shares.
- **Loss left:** the extra missed at a sharing level, as a share of the extra missed when only significant studies share. 100% means that nothing was gained, and 0% that it is as good as everyone sharing.

Brackets hold 95% intervals.

## The whole curve

15 of the 25 experiments had a clear effect. Five earlier labs each.

| Shared | Missed | Extra missed | Loss left |
|---|---|---|---|
| 0% | 35.3% | 16.7 (6.8 to 26.7) | 100% |
| 10% | 32.8% | 14.3 (5.8 to 22.8) | 85% |
| 25% | 29.4% | 10.9 (4.5 to 17.3) | 65% |
| 50% | 24.7% | 6.2 (2.6 to 9.8) | 37% |
| 75% | 21.2% | 2.7 (1.1 to 4.2) | 16% |
| 90% | 19.5% | 1.0 (0.4 to 1.5) | 6% |
| 100% | 18.5% | 0 | 0% |

## At realistic publication rates

These rates come from section 2 of the plan and are read off the curve above. They are rates for nonsignificant studies compared with significant ones, in other fields and years, so this is only a rough guide.

| Rate | Where it was seen | Missed | Loss left |
|---|---|---|---|
| about 1% | Psychology lab experiments | about 35% | nearly all |
| about 11% | Older antidepressant trials | 33% | 84% |
| about 34% | Survey experiments in the social sciences | 28% | 54% |
| about 47% | Newer antidepressant trials | 25% | 40% |

## Other planned comparisons, without a verdict

| | Missed at 0% | 50% | 75% | 100% | Extra at half | Extra at three quarters |
|---|---|---|---|---|---|---|
| Five earlier labs (main) | 35% | 25% | 21% | 19% | 6.2 (2.6 to 9.8) | 2.7 (1.1 to 4.2) |
| Ten earlier labs | 33% | 20% | 17% | 15% | 5.8 (2.4 to 9.1) | 2.4 (1.0 to 3.7) |
| Twenty earlier labs | 31% | 18% | 15% | 13% | 5.3 (2.3 to 8.2) | 2.2 (1.0 to 3.3) |
| Five labs, every draw | 37% | 23% | 19% | 17% | 6.2 (2.5 to 9.8) | 2.5 (1.1 to 4.0) |
| Blood tests, five studies of 200 people | 58% | 37% | 31% | 26% | 11.0 (9.8 to 12.3) | 4.6 (4.1 to 5.1) |

- **Every draw** includes sets of five labs with no significant result. A team that hears of nothing is assumed to run a study of the usual size. If only significant labs share, that happens in 11% of draws. At half shared, it happens in 0.3%.
- **Blood tests** are the 33 combinations with a clear effect from the first study. The two ends were known before this plan. The new code gives the same 58% and 26%.
- **One experiment left out in turn:** all 15 times, H1 stays inconclusive and H2 supported.

## Exploratory: not planned in advance

- **Two kinds of experiments.** In 7 of the 15, between 44% and 88% of labs were not significant. In the other 8 it was 0% to 12%. The split was made after seeing the results. At half shared, the first group missed 12.5 points more than with everyone sharing (9.3 to 15.7), and the second 0.7 (0.1 to 1.3). At three quarters it was 5.3 (3.9 to 6.7) and 0.3 (0.0 to 0.6).
- **Where the average curve crosses the 5-point line:** at 58% shared. This has no interval and is not a recommendation. Among the experiments with small effects it would be higher.

## Checks

- **Separate code.** `code/check.R` repeats the main analysis in R. It shares no code with the Python, reads the file itself, draws its own labs, and works out every combination of sharing labs exactly instead of drawing who shares. It finds the same 15 experiments, 6.2 points for H1 (2.6 to 9.8) and 2.7 for H2 (1.1 to 4.3), so both verdicts are the same.
- **Blood tests** were not repeated in R here. Their two ends agree with the first study, which was checked that way.
- **Estimates of exactly zero.** 13 labs have one. A plan based on it alone would need an endless study, and the code counts it as a miss. This can only happen in the "every draw" row.

## How it was run

The locked plan's code was run unchanged on 2026-12-22, after the plan merged as #100.

- **Many Labs 2:** `manylabs2018.rda` from the R package *psymetadata* (GPL), downloaded on 2026-12-22 from the address in `code/labs.py`. SHA-256 `820484777149f593eedbe447fa5995c90450268ad688cb4177cf7e0d84b1df53`. It has 1,414 rows, one per lab and experiment. None was unusable or repeated. Labs have 30 to 839 people, with a median of 93. There are 41 to 66 labs per experiment. The table has no row for a person.
- **NHANES:** the first study's 40 public files, downloaded again the same day. Only averages over blood tests are given here.

The original study is Klein RA et al. (2018), *Adv Methods Pract Psychol Sci* 1(4):443-490.

## Files

The experiments keep the names used in the data, which are the original first author and a number.

- `decisions.md`: the verdicts as the code wrote them.
- `curve_5.tsv`, `curve_10.tsv`, `curve_20.tsv`: the averages at every sharing level, by number of earlier labs. The ones ending in `every_draw` include sets with no significant lab.
- `questions_5.tsv`, `questions_10.tsv`, `questions_20.tsv`: the same for each experiment, at five levels. `size_over_need` is the planned size compared with the size needed.
- `curve_blood_tests.tsv`: the blood tests.
- `check.md`, `check_questions.tsv`: the output of the R code.
- `exploratory.md`: the output of `code/explore.py`.
