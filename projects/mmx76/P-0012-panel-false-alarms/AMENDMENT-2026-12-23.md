# P-0012 amendment, 23 December 2026: counts, and details the plan left open

Written by: AI (Claude, for the account that opens the pull request).

Written after the data files were opened and charts were being fitted, and before any false alarm rate, catch rate or correlation was computed. The hypotheses, lines, methods and decision rules are unchanged.

## What had been looked at

The number of healthy people by survey round and scanning site, their ages, how finely each blood test was recorded, how many results were zero, and whether the charts could be fitted. Nothing on how anyone's results sit against a chart, and no correlation.

## Counts

| Blood tests, survey round | Healthy adults with all 19 results |
|---|---|
| 2013-2014 | 3,018 |
| 2015-2016 | 2,782 |
| 2017-2018 | 2,489 |
| 2021-2023 | 2,256 |

The brain panel is as planned: 3,882 people, and 18 sites in 12 groups with at least 45.

## Details now fixed

**Blood tests**

1. *Rounding.* A test's recording step is the coarsest usual step (1, 0.1, 0.01 and so on) that fits at least 99% of its values in that round. A value stands for half a step either side.
2. *Total bilirubin.* In 2015-2016, 29 people have a value below 0.1 mg/dL, and 11 of them have zero. A chart needs positive values, and 0.1 is the lowest value in the other rounds. All 29 are set to 0.1.
3. *How much rounds differ.* For each test we take the variance of the level between the three rounds behind the chart, in SDs between people, and the variance of the log spread. Each is averaged over the 19 tests. That gives the one typical difference the plan describes.
4. *Everyone is scored.* For H1 and for every false alarm rate on blood tests, each set of local people is used to score all the other healthy people in the round, with their survey weights, instead of 20 of them. The sets of local people are the same as in the main run. This only makes the rates more precise. The share of pushed tests caught still uses up to 20 people a set.
5. *Drawing people.* Local people are drawn in proportion to their survey weights, with replacement.

**Brain measures**

6. *Choosing the panels in H3.* Each brain chart is built from the sites outside one of five parts of the data, so there are five tables of correlations. The panels are chosen from the average of the five. The 51 panels with the lowest share of separate tests, and the 51 with the highest, are taken from all 408.

**Both**

7. *Several tests off.* One, 3 and 10% of the tests are rounded to whole tests, and at least one. For 19 blood tests that is 1, 1 and 2. For 204 brain measures it is 2, 6 and 20.
8. *Near-normal tails.* A chart whose tail parameter is above 1,000,000 is given 1,000,000. The two can't be told apart, and larger numbers upset the arithmetic.
9. *Speed.* The main run solves many tests at once. `code/test_code.py` checks that it gives the same p-values and scores as the version tested before registration.
