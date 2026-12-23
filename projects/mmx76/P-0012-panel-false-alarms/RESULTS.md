# Results: After a panel of tests, how do we synthesize multiple red flags?

Question: [P-0012](../../../priorities/P-0012.md). Plan: [PREREGISTRATION.md](PREREGISTRATION.md), locked on 2026-12-23 before any data were opened for it. [One amendment](AMENDMENT-2026-12-23.md), posted before any result was computed, gives the number of people and settles details the plan left open.

Written by: AI (Claude). No person has checked these numbers yet.

## The question

A blood panel has about 20 tests, and a brain scan gives hundreds of measures. Each has its own normal range, and 5% of healthy people fall outside each one by design. So many healthy people get a red flag somewhere.

What do we do with many tests? And how can we best use two groups of healthy people to help: the large **reference set** that the ranges were built from, and a small **calibration set** from your own site?

**The answer from this study: adjust the ranges to your site, then make the cutoff stricter for the number of tests. That cuts the share of healthy people with a red flag from about half to about 5% on blood tests, and from 97% to about 5% on brain scans. If a reference site shares how its tests move together, using that is a little better than learning a cutoff from 39 local people.**

The price is real. A stricter cutoff misses more tests that are truly off.

## How we tested it

- **Blood:** 19 blood tests from 10,545 healthy adults in four rounds of NHANES, a US health survey. Each round was treated as a new site, with ranges built from the other three.
- **Brain:** 204 measures of the brain's surface from 3,882 healthy people in OpenBHB, a public collection of brain scans. The main results are for 18 scanning sites, with ranges built without the site being tested.

We drew 39 healthy people from each site, used them to adjust the ranges to it, and then looked at other healthy people there. Any flag they get is a false alarm. To see what each method misses, we took their real results and pushed one test far up or down, by 3 standard deviations. We know that one should be flagged.

The methods differ in where the cutoff comes from:

| Uses | Method | How it works |
|---|---|---|
| Neither group | Ordinary flags | Every test keeps its own 95% range |
| | Bonferroni | Divides the 5% by the number of tests |
| | BH | Like Bonferroni, but looser once several tests are off |
| Reference set | Borrowed correlations | Like Bonferroni, but counts tests that move together as fewer tests |
| Calibration set | Conformal | Ranks each person's most extreme result against the 39 local people |
| Both | Two "nudged" versions | Halfway between the two above |

## What we found

**Healthy people often get a flag, but on blood tests not quite as often as we predicted.** With ordinary ranges adjusted to the site, 47% of healthy adults had at least one flag on 19 blood tests. On 204 brain measures it was 97%.

**Every correction kept false alarms near 5%.** The cost shows in what they catch:

| With 39 local people | Blood: healthy people with any flag | Blood: pushed tests caught | Brain: healthy people with any flag | Brain: pushed tests caught |
|---|---|---|---|---|
| Ordinary flags | 47% | 82% | 97% | 83% |
| Bonferroni | 4.0% | 45.8% | 3.5% | 21.1% |
| BH | 4.1% | 46.3% | 4.0% | 21.7% |
| Borrowed correlations | 4.2% | 46.6% | 4.6% | 23.9% |
| Conformal | 5.3% | 46.3% | 4.8% | 21.8% |
| Nudged correlations | 4.3% | 47.0% | 4.9% | 24.4% |
| Nudged scores | 4.9% | 48.0% | 4.9% | 24.5% |

**An example.** Take a healthy person and push one of their blood tests far up. With ordinary flags, a doctor sees that flag about 8 times in 10. But nearly half of healthy people would have some flag too, so it's hard to know what to make of one. With any of the corrections, only about 1 healthy person in 20 is flagged, but the pushed test is caught a little less than half the time. If it's pushed further, by 4 standard deviations, it's caught about 8 times in 10.

**The correction matters more than which one you pick.** On blood tests the methods are within about 2 points of each other. These 19 tests are nearly unrelated: together they act like about 18 separate tests. The 204 brain measures act like about 143, so there borrowed and nudged correlations catch about 3 points more than Bonferroni.

**Using both groups did best, by a little.** The nudged versions caught as much as any other correction on both panels. The plan made no prediction about them.

**When several tests are off, BH catches more.** With 20 of the 204 brain measures pushed, it caught 43% of them, and the others 21% to 24%. The price is at least one false flag in 21% of people, though only 4% of its flags were false.

**Only conformal copes with ranges of the wrong shape.** As a check, we also built the ranges in a simpler way (GG) that expects too few extreme results. Then Bonferroni and borrowed correlations flagged 7% to 9% of healthy people. Conformal stayed at 5%, but it caught much less: 29% of the pushed blood tests. All three verdicts below were the same.

## How many local people do you need?

The plan's verdicts use 39. We ran 19, 59 and 79 too. This is the share of pushed blood tests caught:

| Local people | Borrowed correlations | Conformal | Nudged scores |
|---|---|---|---|
| 19 | 46.1% | 40.8% | 46.9% |
| 39 | 46.6% | 46.3% | 48.0% |
| 59 | 46.9% | 46.6% | 48.0% |
| 79 | 47.0% | 47.6% | 48.0% |

- **With 19 local people, borrow.** In the fair comparison, borrowed correlations caught 5.3 points more than conformal (4.4 to 6.2).
- **With 59 or more, it makes no difference on blood tests.** The gap was 0.3 points with 59 people (0.2 fewer to 1.2 more), and gone with 79.
- **More people make conformal steadier.** On blood tests, 14% of sets of 19 local people gave more than 10% false alarms. With 39 it was 10%, and with 79 it was 5%. Borrowed correlations never did.
- **On brain measures borrowing stayed ahead,** by about 3 points with 19 people and 1 with 59 or 79, but there were too few sites to be sure of any of these. Only 10 sites had enough people for 59, and 9 for 79.
- **The other two verdicts don't change.** H1 gave 47% and H3 gave 5.8 to 6.0 points at every size.

## Our predictions, one by one

The brackets are 95% intervals.

| | What we predicted | What we found | Verdict |
|---|---|---|---|
| **H1** | More than 50% of healthy people get at least one ordinary flag on 19 blood tests | 47.1% (46.2 to 48.0) | **Contradicted** |
| **H2** | A cutoff from borrowed correlations catches more pushed tests than one learned from 39 local people | Blood: 1.4 points more (0.9 to 2.4). Brain: 2.1 points more (1.5 fewer to 6.0 more) | **Supported** |
| **H3** | Conformal's edge over Bonferroni is larger when tests are more related | 5.9 points larger (4.9 to 7.2) | **Supported** |

**H1 depends on how rounding is handled.** Blood tests are reported in round numbers. The plan gives each result the benefit of the doubt, so one that sits on a limit isn't flagged. Each test then flags 4.0% of healthy people instead of 5%. If results are taken at face value, 55% of healthy people get a flag, which is above the line. We added that check after seeing the result, so the verdict stays. The fair summary is about half.

**H2 is a small difference.** For a fair comparison, the plan makes a method stricter if it flags more than 5% of healthy people. Conformal's rate came out at 5.3%, so its cutoff was raised by 1%. Without that step, borrowing led by only 0.3 points. The 5.3% was partly chance in which local people were drawn. We repeated the comparison with 1,000 sets of local people a round instead of 200. Borrowing then led by 1.4 points with the step and 0.8 without. It led in three of the four survey rounds and trailed in 2015-2016. With the plan's other way of building ranges it led by 3.6 points (2.6 to 4.2).

**H3 is the clearest.** Among panels of 6 brain measures, conformal caught 3.4 points more than Bonferroni when the measures were closely related, and 2.5 points fewer when they were not.

## What to do with this

- **Adjust first.** Before the ranges were adjusted to the site, false alarms went as high as 77% at one scanning site, even with Bonferroni.
- **If your tests are mostly unrelated, Bonferroni is fine.** It needs nothing but the number of tests.
- **If they move together, use the correlations.** That needs a reference site to share one table. We share ours for both panels.
- **If you don't trust the ranges, use conformal.** Its 5% holds even when the ranges have the wrong shape. But with 39 local people it varies: one set in ten gave more than 10% false alarms on blood tests.

## What to keep in mind

- **It says which results stand out, not who is ill.** Everyone in it counted as healthy. The tests that were "off" were healthy results that we pushed.
- **The 5% is an average over sites.** At one of the 18 scanning sites, borrowed correlations flagged 11% of healthy people.
- **A survey round isn't a hospital,** and people who volunteer for brain scans are healthier than patients.
- **The rule for choosing a method didn't work on blood tests.** Before the study, made-up data suggested when conformal should beat Bonferroni. It picked the winner for all 102 small brain panels, but for only 65 of 152 small blood panels, where rounding makes Bonferroni stricter than it needs to be. The same simulations with new random numbers gave the same rule, so the trouble is with the real blood tests.
- **Rare results are a little more common than the ranges say.** On brain measures, results that should turn up in 1 healthy person in 4,000 turned up in about 1 in 1,700. That didn't push any method's average above 5%.

## How the numbers were checked

A second program, written separately in R, scored the same people again. On brain measures, starting from the same ranges, it gave the same flags. On blood tests, where it also built its own ranges, H1 came out at 46.7% (45.4 to 48.0), and what each method caught moved by about 0.3 points. That is small, but so is the gap in H2. For H3 it found 6.2 points (5.0 to 7.4).

## What differed from the plan

- **The amendment** fixes details before any result was seen. Among them, 29 bilirubin values below 0.1 were set to 0.1.
- **Two checks were added after seeing results:** the one on rounding, and the one with 1,000 sets of local people.

## Who decided what

- **A person** asked the question, and framed it as how best to use reference and calibration sets when there are many tests. They chose the two datasets, set the aim as fewer false alarms and no verdict on whether a person is healthy, proposed BH and conformal p-values, required the site adjustment, made ordinary flags the first prediction and limited the plan to three. They saw that correlation should be a question of its own, raised that reference sites should share correlations, and asked for 19, 59 and 79 local people.
- **AI** worked out the rest: the conformal score, borrowed and nudged correlations, the pushes, the lines and the checks. It wrote and ran the code, and wrote these pages.

As the plan discloses, a person who directed it believed beforehand that reference sites should share more. H2 bears on that view.

## More

Tables, the shared correlations and the data acknowledgments are in [results/](results/README.md). The code is in [code/](code/README.md).
