# Results: What is the least a study can share so that the next one does as well as if it had the raw data?

Question: [P-0011](../../../priorities/P-0011.md). Plan: [PREREGISTRATION.md](PREREGISTRATION.md), locked on 2026-12-22 before any NHANES file was opened for it.

Written by: AI (Claude). No person has checked these numbers yet.

## Answer

With large earlier studies, a published estimate plans the next study as well as raw data if the question stays the same: about 10% of real effects are missed with either. If it adjusts for more, estimates miss 24% and raw data 15%, but the intervals are too wide to say that one is good enough and the other isn't.

Publication bias is costly. With small earlier studies, when only significant studies share, the next study misses 58% of real effects instead of 26%. The registered test asked whether the misses at least double, and the evidence fell just short of settling that.

One part of one hypothesis was supported, the rest were inconclusive, and none was contradicted.

## Hypotheses

Shares are averages over pairs of a blood test and an exposure in NHANES, with 95% intervals. A verdict needs the whole interval on one side of the limit.

| Hypothesis | Result | Limit | Verdict |
|---|---|---|---|
| **H1 (main).** After a changed adjustment, plans from estimates miss too many effects and plans from raw data don't | Estimates 23.9% (16.0 to 30.9), raw data 14.8% (7.4 to 22.6) | 20% | Inconclusive |
| **H2.** Estimates are good enough for people aged 60 and over | 20.4% missed (13.8 to 28.0) | 20% | Inconclusive |
| **H2.** Estimates are good enough for a log scale | 9.7% missed (4.1 to 16.3) | 20% | **Supported** |
| **H3.** After a changed adjustment, estimates make a question with no effect look answered too often | 12.8% (9.3 to 16.7) | 10% | Inconclusive |
| **H4.** Estimates from every study give fewer false answers than raw data from the significant ones | 1.5 points fewer (-2.3 to 4.9) | 0 | Inconclusive |
| **H5.** An estimate corrected with a 10% pilot is good enough after a changed adjustment | 25.6% missed (19.4 to 31.0) | 20% | Inconclusive |
| **H6.** Sharing only significant results at least doubles the effects missed next | 2.26 times (1.96 to 2.62) | 2 | Inconclusive |

## What publication bias costs

Five earlier studies of 200 people each, the same question, estimates shared:

| | Every study shares | Only significant studies share |
|---|---|---|
| Real effects missed by the next study (10% intended) | 26% (20 to 33) | 58% (52 to 67) |
| Questions with no effect that look answered (5% intended) | 5% (5 to 5) | 22% (21 to 22) |

Of the studies of clear effects, 65% were not significant, so nobody would hear of them.

## What differed from the plan

Nothing in the registered analysis: the locked code was run unchanged, with no amendment. The plan's first check passed (5.0% false answers from raw data shared by everyone). Two things were added afterwards. Key results were repeated with separate code in R, which gave the same verdicts. Some exploratory comparisons were made, and they are labelled as such in the full results.

## More

- [Full results](results/README.md): other study sizes, exploratory comparisons, checks and data.
- [Tables](results/) and [code](code/README.md).
