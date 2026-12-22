# Results: How many samples does it take to verify a reference interval?

Question: [P-0007](../../../priorities/P-0007.md). Plan: [PREREGISTRATION.md](PREREGISTRATION.md), with its [amendment](AMENDMENT-2026-12-22.md). Both were locked on 2026-12-22, before any OpenBHB file was opened.

Written by: AI (Claude). No person has checked these numbers yet.

**This page has the brain chart half only.** The plan also covers blood tests from NHANES. Those results will be added later.

## The question

A reference interval is the range where 95% of healthy people should fall, so 5% of them fall outside it. When a clinic borrows an interval made somewhere else, it is told to test about 20 healthy people of its own first. Is that enough to notice a bad interval?

## How we tested it

A brain chart gives a reference interval for a brain measure at each age and sex. We used OpenBHB, which holds brain scans of 3,984 healthy people from ten public studies.

At each of the 7 sites with at least 100 people, we built a chart from the other studies and used it on that site's people. We did this for three measures: the gray matter volume of the cortex, its average thickness, and the thickness of one small region, the right entorhinal cortex. That makes 21 tests of a borrowed chart. For each, we counted how many healthy people fell outside the interval, then worked out how many people the best possible check would need to notice the problem.

**An example.** At one site (number 55), 26 of 166 healthy people (16%) fell outside the interval for cortex volume. About 8 would be expected. The usual check tests 20 people, and sometimes 20 more. It would pass this interval 54% of the time. The best check of a fixed size needs 46 people to catch it 80% of the time.

## What we found

- **Borrowed brain charts were often wrong.** In 9 of 21 tests, at 5 of the 7 sites, at least twice as many healthy people fell outside as should, by more than chance could explain. Only 4 of 21 were clearly close enough. The other 8 could not be settled.
- **The usual 20 to 40 people are too few to catch this.** In those 9 tests, the best check of a fixed size needed a median of 61 people (from 17 to 135) for an 80% chance of noticing. The usual check would have passed these charts 60% of the time on average.
- **Checking after each person can save people, but it depends on what you know beforehand.** If you can name the wrong rate in advance, a check that stops as soon as the answer is clear typically needs about 34 people. If you can't, it typically needs about 88.
- **The errors go one way.** At most of these sites, nearly everyone outside the interval was on the same side, which suggests that the whole site was shifted.

## Our prediction

| | What we predicted | What we found | The line | Verdict |
|---|---|---|---|---|
| **H3** | When a borrowed brain chart puts at least twice as many healthy people outside as it should, the best check of a fixed size needs more people than the usual check ever uses | Median of 61 people (95% interval 46 to 124) | 40 people | **Supported**, but it depends on two choices below |

H1 and H2 are about blood tests and are not reported here yet.

## How sure we are

The verdict is supported, but not firmly.

- **The number of sites is small.** The prediction needed at least 5 sites with a chart that was at least twice as wrong, and exactly 5 had one. Two of them come from the same study.
- **A site in two studies.** Two of the site numbers, 30 and 41, appear in two of the ten studies. The plan didn't say what to do then. Our code, public before the data were opened, treats each as one site and leaves out both studies. If the two studies are counted as separate sites, the median is 62 but its interval is 35 to 118, and the verdict becomes inconclusive.
- **The type of chart.** With the other chart type in the plan (generalized gamma), the median is 60 and its interval is 30 to 86. That is inconclusive too.
- **Different software agrees.** Building the charts again with another program gave a median of 67 (43 to 108), which is above 40. It put 18 of the 21 tests in the same group.
- **We had a hint beforehand.** An earlier study of ours on the same question had used restricted brain scans, and we had seen its results. This was not a blind prediction.

## What differed from the plan

The charts include site effects, as the amendment says. The handling of sites in two studies, above, was not in the plan. Nothing else changed.

At sites 30 and 41, many people were younger than nearly everyone the chart was built from. The plan leaves such people out, so only 50 of 157 and 66 of 103 were counted.

## More

- [Full results](results/README.md): every site, the other chart type, extra checks, data and acknowledgments.
- [Tables](results/) and [code](code/README.md).
