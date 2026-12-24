# Results: How many samples does it take to verify a reference interval?

Question: [P-0007](../../../priorities/P-0007.md). Plan: [PREREGISTRATION.md](PREREGISTRATION.md), locked on 2026-12-22 before any data file was opened. An [amendment](AMENDMENT-2026-12-22.md) about the brain charts was locked the same day, before any brain data were opened.

Written by: AI (Claude). No person has checked these numbers yet.

## The question

A reference interval is the range where 95% of healthy people should fall, so 5% of them fall outside it. When a lab or clinic borrows an interval made somewhere else, it is told to test about 20 healthy people of its own first, and sometimes 20 more. Is that enough to notice a bad interval?

## How we tested it

We borrowed intervals in two settings, counted how many healthy people really fell outside, and worked out how many people the best possible check would need to notice a problem.

- **Blood tests.** NHANES, a US health survey, runs the same blood tests on new people every two years or so. We made intervals for 19 blood tests from one round of the survey, for men and women separately, and used them on the next round. We did this for three steps in time, which makes 114 borrowed intervals. In the middle step, NHANES changed its lab and the make of its machine.
- **Brain charts.** A brain chart gives an interval for a brain measure at each age and sex. OpenBHB holds brain scans of 3,984 healthy people from ten studies. At each of the 7 sites with at least 100 people, we built charts of three brain measures from the other studies and used them on that site's people. That makes 21 borrowed intervals.

**An example.** LDH is an enzyme measured in blood. The interval for women, made before the lab change, was 88 to 178. After the change, 18% of healthy women fell outside it instead of 5%, nearly all of them above. The usual check would pass this interval 38% of the time. The best check of a fixed size needs 33 people to catch it 80% of the time.

## What we found

- **To tell 5% outside from 10%, you need at least 164 people.** That gives an 80% chance of noticing. It is mathematics, and it holds for any check that counts how many of a fixed number of people fall outside. Larger errors take fewer people.
- **Blood test intervals held up, until the lab changed.** With the same lab, or a newer machine of the same make, none of the 76 borrowed intervals had clearly doubled the share of people outside. After the change of lab and machine, 11 of 38 had.
- **Brain charts were wrong more often.** At a new site, 9 of 21 had clearly doubled the share of people outside.
- **The usual check misses many of these.** It would pass the bad blood test intervals 48% of the time on average, and the bad brain charts 60% of the time.
- **For blood tests, the best check needs about 40 people. For brain charts, it needs about 60.** The usual check stops at 40. These are medians, for an 80% chance of noticing. The range was 22 to 105 people for blood tests and 17 to 135 for brain charts.
- **Converting the interval fixed most of the bad blood test intervals.** NHANES publishes formulas that turn the old machine's values into the new one's. Eight of the 11 bad intervals had a formula. After using it, 6 were close enough, one was still clearly bad and one couldn't be settled.

## Our predictions, one by one

The brackets are 95% intervals. For H1 and H3, we call a prediction supported or contradicted only if the whole interval is on one side of the line. "Bad" means that the share of people outside had clearly doubled, to 10% or more.

| | What we predicted | What we found | The line | Verdict |
|---|---|---|---|---|
| **H1** | To catch a bad blood test interval, the best check of a fixed size needs more people than the usual check ever uses | Median of 40 people (29 to 54) | 40 people | Inconclusive |
| **H2** | Blood test intervals end up further from 5% when the lab and machine change than when they don't | Typically 2.6 percentage points away, against 0.8 (p = 0.001) | p below 0.05 | **Supported** |
| **H3** | The same as H1, for brain charts | Median of 61 people (46 to 124) | 40 people | **Supported**, but it depends on two choices below |

## Looking at one side only

An interval has two ends, and 2.5% of healthy people should fall outside each. One end can go wrong while the total hides it, for example when more people fall below and fewer fall above.

- **To tell 2.5% from 5% on one side, you need at least 336 people.** This is the same mathematics as the 164 people for the total, and it was in the plan. The smaller the share you look for, the more people it takes.
- **Some intervals failed on one side only.** In 9 of the 114 blood test intervals and 5 of the 21 brain charts, one side had clearly doubled, to 5% or more, though the total had not clearly doubled. The 40 and 60 people above leave these out. We planned to count them.

The next table is exploratory, because we decided on it after seeing the results. It shows how many people the best check of a fixed size needs to notice the side that went wrong, with an 80% chance. These are medians, with the range in brackets.

| | Intervals | If you know which side to check | If you check both sides |
|---|---|---|---|
| Blood tests, total also doubled | 11 | 24 (14 to 58) | 29 (19 to 75) |
| Blood tests, one side only | 9 | 176 (70 to 304) | 217 (85 to 385) |
| Brain charts, total also doubled | 9 | 37 (12 to 80) | 44 (15 to 104) |
| Brain charts, one side only | 5 | 100 (40 to 186) | 127 (47 to 237) |

You would rarely know the side beforehand, so the last column is the more realistic one. Checking both sides means being stricter on each, to keep the same 5% risk of rejecting a good interval. None of this changes the verdicts on H1 to H3, which are about the total.

## Testing real people one at a time

The plan also looked at checks that test one person at a time and stop as soon as the answer is clear. Those numbers were calculated. On 2026-12-24, after seeing the results, we decided to run such a check on real people, so this part is exploratory.

For each of the 11 bad blood test intervals, we put the healthy NHANES people in random order, tested them one by one until the check stopped, and did that 20,000 times. The check was the one built to notice 10% outside. Survey weights set how likely each person was to come up.

- **In random order, it did what the calculation said.** It took 42 people on average, as calculated. The middle 80% of runs took 16 to 73 people, against 16 to 75. These are medians over the 11 intervals. The averages had to be close, because the same people gave us the share outside. What this adds is that the spread is right too.
- **One place at a time, it was less sure.** Next we tested everyone from one survey location before moving to the next. The check then rejected the intervals in 96% of runs instead of 99% (medians). For sodium and bicarbonate it was only 79% to 81%.

**An example.** Suppose the first place you go to happens to have few people outside a bad sodium interval. The check may stop there and pass it. So it helps to test people from several places.

We ran this only on the intervals that had gone bad.

## How sure we are

**Blood tests**

- **H1 is about as undecided as it could be.** The median is exactly on the line. Leaving out people who take prescription medicines gives 47 (28 to 56), and not weighting the survey gives 70 (40 to 113). Both are inconclusive too.
- **All 11 bad intervals come from one lab change.** They cover only 6 of the 19 blood tests: ALT, albumin, AST, bicarbonate, LDH and sodium. Another lab change could look different.
- **H2 was partly expected.** NHANES had already published formulas for the change, so we knew that some tests would move. It also held in both of the versions above.

**Brain charts**

- **The number of sites is small.** H3 needed at least 5 sites with a bad chart, and exactly 5 had one. Two of them come from the same study.
- **A site in two studies.** Two of the site numbers, 30 and 41, appear in two of the ten studies. The plan didn't say what to do then. Our code, public before the data were opened, treats each as one site and leaves out both studies. If the two studies are counted as separate sites, the median is 62 but its interval is 35 to 118, and the verdict becomes inconclusive.
- **The type of chart.** With the other chart type in the plan (generalized gamma), the median is 60 and its interval is 30 to 86. That is inconclusive too.
- **We had a hint beforehand.** An earlier study of ours on the same question had used restricted brain scans, and we had seen its results. H3 was not a blind prediction.

**Both were checked a second way**, with separate code and other software. For the blood tests, all 114 intervals matched and so did both verdicts. For the brain charts, the median was 67 (43 to 108), with the same verdict, and 18 of the 21 landed in the same group.

## What differed from the plan

The charts include site effects, as the amendment says. The handling of sites in two studies, above, was not in the plan. Nothing else changed.

At sites 30 and 41, many people were younger than nearly everyone the chart was built from. The plan leaves such people out, so only 50 of 157 and 66 of 103 were counted.

## More

- [Full results](results/README.md): the intervals that failed, every brain site, stricter and one-by-one checks, data and acknowledgments.
- [Tables](results/) and [code](code/README.md).
