# Results: What should a study share so that the next one can be planned well?

Question: [P-0011](../../../priorities/P-0011.md). Plan: [PREREGISTRATION.md](PREREGISTRATION.md), locked on 2026-12-22 before any NHANES file was opened for it.

Written by: AI (Claude). No person has checked these numbers yet.

## The question

When you finish a study, what is the least you should share so that the next team can plan theirs well? Is the published estimate enough, or do they need the raw data? And what is lost if only significant studies share anything?

## How we tested it

NHANES is a US health survey that recruits new people every two years. We treated 1999-2008 as the earlier studies and 2009-2018 as the time of the next one.

We looked at how 18 blood tests relate to body mass index, smoking and income. For each combination we chose a sample size for the next study, using only what the earlier studies shared. Then we worked out how often a study of that size would miss the effect that is really there in 2009-2018. We aimed for 10%, as many studies do, and called more than 20% too many.

**An example.** Alkaline phosphatase, a blood test, is lower in people with higher incomes. The earlier studies shared an estimate that allowed for age and sex. The next team also wants to allow for race and ethnicity, education, smoking and body mass index, which makes the effect smaller. The shared estimate tells them to recruit 480 people, when they need about 1,860. With 480 they would miss the effect 63% of the time. The raw data would have told them 1,990, and they would miss it 7% of the time. We picked this example because it shows the problem clearly. Most combinations are less extreme.

## What we found

- **If the next team asks the same question, the estimate is enough.** The next study misses about 10% of real effects, whether it is planned from estimates or from raw data.
- **If they adjust for more variables, raw data looks better, but we can't be sure.** The next study misses 24% when planned from estimates and 15% from raw data. Both ranges of uncertainty include 20%.
- **If only significant studies share, the next study misses far more.** With earlier studies of 200 people, it misses 58% of real effects instead of 26%. Small studies that reach significance tend to overstate the effect, so the next study is made too small.

Most of our formal predictions could not be settled either way. One was supported and none was contradicted.

## Our predictions, one by one

The brackets are 95% intervals. We only call a prediction supported or contradicted if the whole interval is on one side of the line. "Inconclusive" means that the data can't tell.

| | What we predicted | What we found | The line | Verdict |
|---|---|---|---|---|
| **H1 (main)** | When the next team adjusts for more variables, planning from estimates misses too many effects, and planning from raw data doesn't | Estimates: 23.9% missed (16.0 to 30.9). Raw data: 14.8% (7.4 to 22.6) | 20% | Inconclusive |
| **H2, part 1** | When the next team studies only people aged 60 and over, estimates are enough | 20.4% missed (13.8 to 28.0) | 20% | Inconclusive |
| **H2, part 2** | When the next team analyzes the logarithm of the blood test, estimates are enough | 9.7% missed (4.1 to 16.3) | 20% | **Supported** |
| **H3** | When the next team adjusts for more variables, estimates too often suggest an effect that isn't there | 12.8% of the time (9.3 to 16.7) | 10% | Inconclusive |
| **H4** | Estimates from every study raise fewer such false alarms than raw data from the significant studies only | 1.5 percentage points fewer (-2.3 to 4.9) | 0 | Inconclusive |
| **H5** | When the next team adjusts for more variables, a small pilot study, a tenth of the planned size, corrects the estimate well enough | 25.6% missed (19.4 to 31.0) | 20% | Inconclusive |
| **H6** | If only significant studies share, the next study misses at least twice as many effects | 2.26 times as many (1.96 to 2.62) | 2 times | Inconclusive |

## What publication bias costs

Here five earlier studies of 200 people each ask the same question as the next one, and share their estimates.

| | Every study shares | Only significant studies share |
|---|---|---|
| Real effects that the next study misses (aim: 10%) | 26% (20 to 33) | 58% (52 to 67) |
| False alarms: the earlier studies together suggest an effect that isn't there (aim: 5%) | 5% (5 to 5) | 22% (21 to 22) |

Even where there was a clear effect, 65% of these small studies were not significant, so nobody would hear of them.

## What differed from the plan

Nothing in the planned analysis changed. Afterwards we repeated the main numbers with separate code, which gave the same verdicts, and made some unplanned comparisons, which are labelled exploratory in the full results.

## More

- [Full results](results/README.md): other study sizes, exploratory comparisons, checks and data.
- [Tables](results/) and [code](code/README.md).
