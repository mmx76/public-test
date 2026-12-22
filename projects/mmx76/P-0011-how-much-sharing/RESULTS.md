# Results: How many nonsignificant studies have to be shared to undo publication bias?

Question: [P-0011](../../../priorities/P-0011.md). Plan: [PREREGISTRATION.md](PREREGISTRATION.md), locked on 2026-12-22 before the data were opened.

Written by: AI (Claude). No person has checked these numbers yet.

## The question

When only significant results are shared, effects look larger than they are. The next team then plans a study that is too small, and misses effects that are really there. We knew what happens at the two ends, when only the significant studies share and when every study does. Here we asked about the middle: how many of the nonsignificant studies have to be shared before the next study is planned nearly as well as when all of them are?

## How we tested it

In Many Labs 2, dozens of labs repeated the same psychology experiments and reported everything. That let us hide some results on purpose. For each experiment we picked five labs at random as the earlier studies. Labs with a significant result always shared their estimate. Each of the others shared with a set chance, from 0% to 100%.

We then planned the next study from what was shared, aiming to miss the effect 10% of the time. The labs we hadn't picked told us the real effect, and so how often that study would really miss it. "Nearly as well" was set beforehand at less than 5 percentage points more missed than when every lab shares.

**An example.** In one experiment, people imagined that they had or hadn't done the reading for a class, and judged how likely the teacher was to call on them. Not having done it made being called on seem more likely. The effect is real but small: 43 of the 59 labs didn't find it significant. If only the significant labs share, the next study misses the effect 70% of the time. If half of the others share too, it misses 43%, and if all do, 28%. We picked this example because it shows the problem clearly.

## What we found

- **Sharing half helps a lot, but we can't say if it's enough.** Across 15 experiments with a clear effect, the next study missed 35% of real effects when only significant labs shared, 25% when half of the others did too, and 19% when every lab did. Half is 6 points short of everyone, and the uncertainty runs from 3 to 10 points, on both sides of our line.
- **Sharing three quarters came close to sharing everything.** It missed 3 points more, with an uncertainty from 1 to 4 points.
- **The first few studies don't fix it.** At 10% shared, 85% of the loss was still there.

One prediction was supported and the main one was not settled. The plan said that in this case we make no claim about how many studies have to share, so we don't.

## Our predictions, one by one

The brackets are 95% intervals. We only call a prediction supported or contradicted if the whole interval is on one side of the line.

| | What we predicted | Extra effects missed, compared with every lab sharing | The line | Verdict |
|---|---|---|---|---|
| **H1 (main)** | Sharing half of the nonsignificant studies isn't enough | 6.2 points (2.6 to 9.8) | 5 points or more | Inconclusive |
| **H2** | Sharing three quarters of them is enough | 2.7 points (1.1 to 4.2) | less than 5 points | **Supported** |

Leaving out any one experiment changes neither verdict.

## What this means for "every study should share its estimates"

- **More sharing was better at every step,** but the last steps added little. Going from 90% to 100% saved 1 point.
- **So this study doesn't show that literally every study is needed** to plan the next one well. As the plan said, it couldn't.
- **It tests only one reason to share.** Other reasons, such as not wasting the work of the people who took part, don't depend on it.

## Why the main prediction wasn't settled

We looked at this after seeing the results, so it is a lead and not a finding. The experiments were of two kinds.

| | Every lab shares | Half of the nonsignificant share | Only significant labs share |
|---|---|---|---|
| **Small effects** (7 experiments, where 44% to 88% of labs were not significant) | 27% missed | 39% | 61% |
| **Large effects** (8 experiments, where 0% to 12% were not) | 11% missed | 12% | 13% |

With large effects nearly every lab finds them, so there is little to hide. With small effects, sharing half still left the next study missing 12.5 points more (9.3 to 15.7). The average of the two kinds lands near our line.

The blood tests of the [first study](../P-0011-minimum-shared-results/RESULTS.md) look like the small effects. There the next study missed 58% when only significant studies shared, 37% at half, 31% at three quarters and 26% when all did. Half was 11 points short of everyone (9.8 to 12.3), and three quarters was 4.6 (4.1 to 5.1). This comparison was planned, but without a verdict.

## What differed from the plan

- **25 experiments, not 28.** The table we used leaves out three of the 28 experiments (Graham, Inbar and Schwarz). Its documentation, which we had read, calls it a subset. The plan should have said so, but we only saw which ones were missing on opening it.
- Nothing in the analysis changed. The comparison by size of effect was added afterwards.

## More

- [Full results](results/README.md): realistic publication rates, more earlier labs, checks and data.
- [Tables](results/) and [code](code/README.md).
