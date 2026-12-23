# Full results for P-0016: should lab limits keep updating?

Written by: AI (Claude). No person has checked these numbers yet.

Start with [RESULTS.md](../RESULTS.md), which has the question, the main findings and the verdicts. This page holds the details.

## Words used here

- **Rate:** the share of healthy people outside the range. The target is 5%, and over 10% is a problem.
- **Never updated:** the range borrowed from 2013-2014 is kept.
- **Moving the borrowed range:** the borrowed range keeps its shape over age, and each end is moved to fit the local samples (conformal prediction in the plan). "Updating" means this unless stated.
- **Refitting:** the range is estimated again from the local samples alone.
- **Which samples count:** all of them, the last 79, or those since the monitor last saw a change ("restart").

## Blood test by blood test

All numbers are percentages, averaged over women and men. "Over 10% after the change" is the share of the 1,000 samples after the 2017-2018 change at which the average rate was over 10%.

| Blood test | Never updated: rate in 2015-2016 | in 2017-2018 | in 2021-2023 | Over 10% after the change, never updated | updated | Single stream over 10% with no change, never updated | updated | Unhealthy people flagged, never updated | updated |
|---|---|---|---|---|---|---|---|---|---|
| ALT | 4.9 | 16.2 | 17.8 | 100.0 | 2.0 | 0.0 | 1.6 | 8.3 | 6.9 |
| AST | 3.9 | 14.8 | 14.4 | 100.0 | 1.7 | 0.0 | 1.4 | 8.7 | 8.1 |
| Albumin | 6.0 | 7.8 | 8.6 | 50.0 | 0.9 | 0.0 | 1.2 | 7.1 | 5.9 |
| Alkaline phosphatase | 4.8 | 9.2 | 12.9 | 75.0 | 0.0 | 0.0 | 1.7 | 8.9 | 6.2 |
| Bicarbonate | 5.7 | 10.2 | 8.1 | 50.0 | 1.6 | 0.0 | 1.2 | 11.0 | 6.5 |
| Blood urea nitrogen | 6.0 | 5.3 | 4.6 | 0.0 | 0.0 | 0.0 | 1.6 | 8.0 | 7.0 |
| Calcium | 6.3 | 9.9 | 6.1 | 25.0 | 0.0 | 0.0 | 1.7 | 6.9 | 6.0 |
| Chloride | 8.8 | 26.9 | 19.3 | 100.0 | 0.6 | 50.0 | 3.6 | 9.8 | 7.0 |
| Creatine phosphokinase | 4.7 | 5.6 | 6.1 | 0.0 | 0.0 | 0.0 | 1.7 | 6.0 | 5.5 |
| Creatinine | 6.1 | 4.5 | 4.2 | 0.0 | 0.0 | 0.0 | 1.7 | 11.6 | 8.2 |
| GGT | 3.4 | 6.1 | 5.3 | 0.0 | 0.0 | 0.0 | 1.6 | 6.9 | 7.5 |
| Iron | 5.0 | 4.9 | 5.9 | 0.0 | 0.0 | 0.0 | 1.8 | 5.8 | 5.4 |
| LDH | 4.5 | 19.1 | 24.7 | 100.0 | 1.0 | 0.0 | 1.7 | 7.6 | 6.8 |
| Phosphorus | 5.4 | 5.5 | 5.9 | 0.0 | 0.0 | 0.0 | 1.7 | 5.6 | 5.3 |
| Potassium | 5.2 | 6.0 | 3.8 | 0.0 | 0.0 | 0.0 | 1.7 | 7.0 | 6.5 |
| Sodium | 4.8 | 10.2 | 4.1 | 25.0 | 1.8 | 0.0 | 1.3 | 7.4 | 6.1 |
| Total bilirubin | 6.5 | 7.6 | 6.3 | 25.0 | 0.0 | 0.0 | 1.0 | 7.6 | 4.3 |
| Total protein | 5.8 | 4.1 | 6.2 | 0.0 | 0.0 | 0.0 | 1.7 | 6.9 | 5.7 |
| Uric acid | 4.3 | 5.4 | 6.1 | 0.0 | 0.0 | 0.0 | 1.7 | 7.5 | 7.3 |
| **Average** | 5.4 | 9.4 | 9.0 | 34.2 | 0.5 | 2.6 | 1.7 | 7.8 | 6.4 |

`nhanes_by_blood_test.tsv` also has the versions that keep all samples and the last 79. The average rate over the 1,000 samples after the change was 9.2% without updating and 4.5% with it.

**Distance from exactly 5%.** After the change, updating kept a single stream's rate 3.1 percentage points closer to 5% on average (0.9 to 5.6), and 0.6 points closer in the typical test (2.3 closer to 0.3 further). While nothing changed, it was 0.3 points further (0.1 closer to 0.6 further).

## With unhealthy people mixed in

| Share of samples from unhealthy people | Unhealthy people flagged, never updated | Unhealthy people flagged, updated |
|---|---|---|
| None | 7.8% | 7.3% |
| 5% | 7.8% | 7.1% |
| 10% | 7.8% | 6.8% |
| 20% (H3) | 7.8% | 6.4% |
| 50% | 7.8% | 5.4% |

A range taken from all healthy people in the same survey flags 7.9% of unhealthy people and 4.5% of healthy ones. The healthy rate is under 5% because many blood tests are reported in coarse steps.

**Leaving out flagged people** makes it far worse. After 500 samples from healthy people only, the range flagged this share of healthy people: 21% keeping all other samples, 24% with restarts and 39% with the last 79.

## How to update

The plan fixed these comparisons and the rules for the advice in advance, but they are estimates and not tests. Differences are in percentage points, averaged over the 19 blood tests, with 95% intervals.

| Comparison | What was measured | Difference |
|---|---|---|
| Refitting instead of moving the borrowed range | Samples needed until the average rate stays at 10% or less | About 40 more (40 to 41): 60 instead of 20 |
| Restart instead of keeping all samples | Share of the samples after the change with an average rate over 10% | 0.6 lower (0.2 to 1.0) |
| Restart instead of the last 79 | Average distance from 5%, at samples 401 to 500 with no change | 0.7 lower (0.7 to 0.8) |
| Learning with 20% unhealthy people instead of none | Unhealthy people flagged | 0.9 lower (0.7 to 1.1) |
| Ranges that depend on age instead of on sex only | Distance from 5% in each age group | 0.4 lower (0.2 to 0.7) |

- **The plan's rule for the default.** Moving the borrowed range with restarts is recommended if it beats keeping all samples after the change (it does, by a little), beats the last 79 while nothing changes (it does), and recovers in made-up data within twice the 20 samples needed when the day of the change is known (it takes 12).
- **When to refit.** Refitted ranges were closer to 5% in each age group than moved ones from 210 samples on. At 500 samples they were off by 0.5 points and moved ones by 1.2.
- **In made-up data** with age and sex, refitting took about 90 samples to get under 10%, against 20 for moving a borrowed range of the right shape. Refitting on only the last 79 samples never stayed under 10%.
- **When the borrowed range has the wrong shape over age,** moving it still gave 5% overall. With skewed values, though, 8.2% of the youngest third and 3.0% of the middle third were outside.

**Refitting in the real blood tests,** with ranges that depend on age. All numbers are averages over the 19 tests, and sample counts are every 10th.

| | Moved, restart | Refitted, all samples | Refitted, restart | Refitted, last 79 |
|---|---|---|---|---|
| Sample counts after the change with an average rate over 10% | 0.7% | 2.8% | 2.9% | 3.6% |
| Healthy people outside after 500 samples, no change | 4.5% | 5.1% | 5.5% | 8.5% |
| Unhealthy people flagged after 500 samples, 20% unhealthy | 6.4% | 7.1% | 7.7% | 11.8% |

So refitting was slower after a change, and on the last 79 samples it flagged too many people of every kind. For ranges that don't depend on age, moving and refitting were almost the same, as the plan's theory says.

## Age

With healthy people only, after 500 samples, keeping all of them:

| Share outside | Ages 20-39 | Ages 40-59 | Ages 60-79 |
|---|---|---|---|
| Healthy people, range depends on age | 4.6% | 4.2% | 5.1% |
| Healthy people, range for women and men only | 4.0% | 3.4% | 4.5% |
| Unhealthy people, range depends on age | 6.9% | 7.3% | 7.7% |
| Unhealthy people, range for women and men only | 5.8% | 6.4% | 7.4% |

The plan recommends ranges that depend on age if they come closer to 5% in each age group, and they did for 14 of the 19 blood tests. The gain was largest for phosphorus, sodium, bicarbonate and calcium. They did worse for uric acid, GGT, bilirubin, AST and creatine phosphokinase. They flagged more unhealthy people mostly because they flag more people of every kind. Beyond healthy people of the same age, the difference was the same: 2.8 points with age and 2.7 without.

## Made-up data

Here the truth is known. The borrowed range is exactly right at the start, and a change then puts 20% of healthy people outside it. This is the number of samples after the change until the average rate is back at 10% or less for good:

| The change | Keeping all samples | Last 79 | Restart when the monitor sees a change | Restart on the known day |
|---|---|---|---|---|
| Everyone's value rises, after 200 samples (20% outside) | 43 | 14 | 12 | 20 |
| The same, after 500 samples | 110 | 14 | 12 | 20 |
| A smaller rise (15% outside) | 22 | 10 | 11 | 20 |
| A larger rise (40% outside) | 57 | 18 | 10 | 20 |
| Values spread out more (20% outside) | 134 | 32 | 30 | 20 |

The first number of each row matches the theory in the plan where the plan gives one (43 and 110, and 14 for the last 79). Restarting on the known day takes exactly 20 because the old range is kept until 20 new samples have arrived. When the rise was spread evenly over 200 samples, the restart and the last 79 never went over 10%, and keeping all samples did only briefly at the end.

- **False alarms.** While nothing changed, the monitor raised 0.34 false alarms per 500 samples and 0.73 per 1,000. After the main change, it sounded after 14 samples in the typical stream and dated the change to within 3 samples.
- **Bad luck.** Over 500 samples with nothing changing, a single stream was over 10% for 1.2% of the samples when all were kept, 1.7% with restarts and 4.1% with the last 79.
- **Unhealthy people.** With one in five samples from people whose values are 2 SD higher, updating cut the share of them flagged from 52% to 12%. With 5% unhealthy it was 33%, and with half unhealthy it was 5%, no more than among healthy people.
- **Two simpler choices.** A window of 39 samples recovered in 7 samples but was over 10% for 8.8% of the samples while nothing changed. Tracking the limits step by step (online conformal prediction) recovered in 13 and was over 10% for 2.3%.

Results with age and sex, with normal and with skewed values, are almost the same and are in the `simulated_streams` tables.

## Brain scans

IXI has healthy people scanned at three London hospitals, with real scan dates. The starting range came from the first 156 people at Guy's Hospital. The next 157 there, and then 180 at Hammersmith Hospital on another scanner, were judged one at a time, on 204 measures of the cortex each. The numbers are the share of measurements outside.

| | The rest of Guy's | Hammersmith |
|---|---|---|
| Never updated | 10.2% | 12.8% |
| Updated, restart | 5.4% | 5.7% |
| Updated, last 79 | 5.6% | 5.6% |
| Updated, keeping all | 5.5% | 6.5% |
| Restart on the day the scanner changed | 5.5% | 5.5% |
| Refitted, keeping all | 12.4% | 9.2% |

- **A rough start.** The never-updated range was already at 10% at Guy's, because 156 people are few for a range that depends on age and sex.
- **Real dates matter.** From the 40th person on, the share outside at Guy's was 5.0% in the real order. That was higher than in 99.6% of 1,000 random orders (typically 4.0%), a sign that something drifted at that hospital.

This is a description of one set of people, not a test.

## Checks

- **Before any result,** 10,000 made-up streams matched the exact distribution of the rate at 11 sample sizes from 20 to 1,000. The average wait for a false alarm was 1,621 samples, above the promised 1,000, and the chance of one within 100, 200, 500 and 1,000 samples (5%, 11%, 27% and 46%) stayed under its limits.
- **Separate code.** `code/check_nhanes.py` and `code/check_streams.c` read the NHANES files again, apply the health rules from the text of the plan, and rebuild every step in another way, with other random numbers. They pick the same people. For every blood test, all three main outcomes are within 0.2 percentage points, and the verdicts and p-values are the same.
- **What that check caught.** In the first run, some values equal to a limit counted as outside it, through rounding error. See the [amendment](../AMENDMENT-2026-12-22.md). The first run gave 36 points for H1 on average (now 34), 3.5 points fewer for H2 (now 1.0) and 1.7 points for H3 (now 1.4). The medians and p-values barely moved.

## How it was run

The locked plan's code was run on 2026-12-22 and 23, after the plan merged. Things the plan didn't settle, or that were done differently:

- **Rounding.** The fix described above.
- **A faster solver for made-up data.** Refitting with age and sex used `code/fast_qr.c`. It is exact, like the registered one. In about 1 problem in 200 several answers fit equally well, and then the two can pick different ones. NHANES used the registered solver.
- **Who is in the brain scan sample.** The package that holds the tables also has a shorter list of people, which leaves out those with no height or weight. We used everyone with a scan date, an age and a sex, before looking at any value. Two people whose ID has two different records were left out. The dates were missing for 2.4% of people.
- **The FreeSurfer version** behind the brain measures isn't stated anywhere we looked.
- **P-0007's NHANES results** were not known to the AI session that ran this until after the three verdicts were fixed.

**Data.** NHANES: 28 public files for 2013-2014, 2015-2016, 2017-2018 and 2021-2023, downloaded on 2026-12-22 from the addresses in P-0007's `nhanes_data.py`. The data user agreement allows statistical reporting and analysis only, and forbids identifying anyone. Every blood test had at least 1,005 healthy people of each sex in each survey, and at least 212 in each age group. IXI: tables from the *brainnet* R package (github.com/dfsp-spirit/brainnet, commit e60cef5), under CC BY-SA 3.0, from the IXI project (brain-development.org). No table here has a row for a person.

## Files

- `nhanes_hypotheses.tsv`: the three hypotheses and the distance from 5%.
- `nhanes_by_blood_test.tsv`: every blood test, for each rule.
- `nhanes_planned_comparisons.tsv`: the comparisons in section 9.1 of the plan.
- `nhanes_refitted.tsv`: refitted ranges against moved ones, with age and without.
- `nhanes_counts.tsv`: how many people there were, by blood test, sex and survey.
- `simulated_streams_*.tsv` and `simulated_refits.tsv`: the made-up data, without age and sex and with normal or skewed values.
- `ixi_summary.tsv` and `ixi_blocks.tsv`: the brain scans, in total and in blocks of 20 people.
- `validation.tsv`: the check on the exact distribution.
- `second_check.tsv`: the secondary numbers quoted in the article, computed again with separate code (added 2026-12-23).
- `figure_curves.tsv`: points along the average curves in the article's figures (added 2026-12-23).

In the tables, `restart`, `all` and `last79` (or `window`) are the rules for which samples count, `fixed` or `never` is the borrowed range, and shares run from 0 to 1.
