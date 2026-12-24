# Results: After a panel of tests, how do we synthesize multiple red flags?

Question: [P-0012](../../../priorities/P-0012.md). Plan: [PREREGISTRATION.md](PREREGISTRATION.md), locked on 23 December 2026 before anything in it was computed on real data. [Counts and open details](AMENDMENT-2026-12-23.md) were written down before any chart was fitted, and [two extra checks](AMENDMENT-2026-12-23-checks.md) before the main rates were read.

Written by: AI (Claude). A person directed the plan, as its section 9 says. No person has checked these numbers yet.

Contributor: mmx76

## In short

**The question.** A blood panel has about 20 tests, and a brain scan gives hundreds of measures. Each has its own normal range, which 5% of healthy people fall outside by design. How do we keep a healthy person from getting red flags everywhere, and still catch a test that is really off?

**What works.** Adjust the chart to your site with about 40 healthy local people, then correct for the number of tests. Together, these two steps cut the share of healthy people with any red flag from 59% to 4% on a blood panel, and from 99% to 5% on a brain scan.

- **Without a correction, about half of healthy people get a flag** on a 19-test blood panel, even after the chart is adjusted: 47%. We had predicted more than half.
- **Sharing correlations helps, but only a little on blood tests.** It caught 46.3% of tests that were off, against 44.9% for a cutoff learned from 39 local people and 45.5% for Bonferroni, the usual fix.
- **It helps more on brain scans,** where measures move together: 23.9% caught, against 21.1% for Bonferroni.
- **The price is real.** Ordinary flags caught 82% of the tests that were off. Any correction misses many of these unless the test is far off.

## How we tested it

**Healthy people.** We used blood tests from 10,545 healthy adults in four rounds of NHANES, a US health survey, and brain scans of 3,882 healthy people in OpenBHB. Each survey round or scanning site took a turn as the new hospital. Its chart came from the others.

**Local people.** We drew 39 healthy people from the new hospital, adjusted the chart to them, and counted flags among others there. We did this 200 times for each survey round and 100 times for each of 18 scanning sites.

**Tests that are off.** We took a healthy person's results and moved one test up or down by 3 standard deviations. Then we checked whether it was flagged.

**An example.** Sodium and chloride rise and fall together in blood. If both are high, that is closer to one surprise than two. A method that knows this can use a slightly looser cutoff. Across the whole blood panel, the 19 tests act like about 18 separate ones, so there is little to gain. The 204 brain measures act like about 143.

## Our predictions, one by one

The brackets are 95% intervals. A prediction is supported if the whole interval is above the line, and contradicted if it is all below.

| | What we predicted | What we found | The line | Verdict |
|---|---|---|---|---|
| **H1** | More than half of healthy people get at least one ordinary flag on 19 blood tests | 47.1% (46.0 to 48.2) | 50% | **Contradicted**, but it depends on how rounding is treated |
| **H2** | A cutoff built from shared correlations catches more than one learned from 39 local people | 2.0 points more (1.1 to 2.6) | 0 | **Supported**, by a small margin |
| **H3** | Allowing for correlation gains more over Bonferroni when tests are more related | 6.0 points more (5.0 to 7.2) | 0 | **Supported** |

- **H1 depends on rounding.** Laboratories round their results. Our plan gave each result the benefit of the doubt: a value counts as anything it could have been rounded from. Taken exactly as recorded, which is how a laboratory reads it, **55%** of healthy people got a flag. So "about half" is the safe summary.
- **H2 is small.** With 2,000 draws a round instead of 200, the difference was 1.4 points. Nearly all of it came from the 2013-2014 and 2021-2023 rounds, and the other two showed almost none. On brain scans the difference was also 2.0 points, but the interval runs from 1.6 below zero to 5.9 above.
- **H2's fair comparison** needed one small step. Conformal's false alarm rate came out at 5.06%, just over the 5% limit, so its cutoff was raised by 0.5% as planned. The borrowed cutoff needed no change on either panel. Its false alarm rate was 4.4% on blood tests, well under the 10% at which we would advise against it.
- **H3 came out larger than expected.** The plan guessed 2 to 3 points. In panels of 6 related brain measures, a cutoff learned from local people beat Bonferroni by 3.5 points. In unrelated panels it lost by 2.5.

## Every method side by side

With 39 local people. "Any flag" is the share of healthy people with at least one flag. "Caught" is the share of tests moved by 3 standard deviations that were flagged.

| What it learns from | Method | Blood: any flag | Blood: caught | Brain: any flag | Brain: caught |
|---|---|---|---|---|---|
| Neither set | Ordinary flags | 47.1% | 82.3% | 97.1% | 83.3% |
| | Bonferroni | 4.2% | 45.5% | 3.5% | 21.1% |
| | Benjamini-Hochberg | 4.3% | 46.1% | 3.9% | 21.6% |
| Reference set | Borrowed correlations | 4.4% | 46.3% | 4.6% | 23.9% |
| Local people | Conformal | 5.1% | 44.9% | 4.9% | 21.9% |
| Both | Nudged correlations | 4.4% | 46.5% | 4.6% | 24.2% |
| | Nudged scores | 4.9% | 47.5% | 4.9% | 24.4% |

**Using both sets did as well as or better than either alone.** Nudged scores caught the most of the six corrected methods on both panels, and stayed at 5%. We had no prediction about it, so it needs a test of its own.

**No corrected method averaged more than 10% false alarms.** The worst single site was at 11%, a scanning site with 52 people whose chart fitted badly before it was adjusted (17% with 19 local people).

**A test that is further off is easier to catch.** At 4 standard deviations, borrowed correlations caught 81% on blood tests and 60% on brain scans. At 2, they caught 14% and 5%.

## Other questions the plan asked

**Which step matters more?** Both are needed. Correcting for the number of tests without adjusting the chart left 14% of healthy people with a brain flag under Bonferroni, and 77% at the worst site. After adjusting, those fell to 3.5% and 9%.

**What do more local people buy?** They help the cutoff learned from local people the most.

| Local people | Blood: borrowed | Blood: conformal | Brain: borrowed | Brain: conformal |
|---|---|---|---|---|
| 19 | 45.8% | 41.0% | 22.9% | 19.5% |
| 39 | 46.3% | 44.9% | 24.4% | 22.0% |
| 59 | 46.5% | 45.9% | 25.2% | 23.6% |
| 79 | 46.6% | 47.0% | 25.6% | 23.8% |

The brain columns use the 9 sites that fit every size. On blood tests, the advantage of borrowing was gone by 79 people. H3's difference was about 6 points at every size.

**How lucky does one hospital have to be?** With conformal, a single set of 39 blood test controls gave a false alarm rate between 1% and 12%, nine times in ten. With borrowed correlations it was between 2% and 7%.

**What if several tests are off?** Then Benjamini-Hochberg pulls ahead. With 20 of 204 brain measures off, it caught 43%, against 24% for borrowed correlations. About 4% of its flags were false, but 21% of people had at least one false flag.

**What if the chart has the wrong shape?** The generalized gamma (GG) chart fits the extremes less well than the Box-Cox t (BCT) chart we used. With it, Bonferroni's false alarms rose to 8% on blood tests and 7% on brain scans. Conformal stayed at 5%, since its cutoff doesn't rely on the chart's shape.

**Do the extremes hold up?** With BCT charts, close to it. About 0.05% of single results fell beyond a cutoff meant for 0.025%, and shares beyond 5%, 1% and 0.26% were below target or at most a tenth above it.

**Can you tell beforehand which method will win?** The plan's rule compares how separate the tests are with a line set by simulation. It picked the winner between conformal and Bonferroni on both full panels and on all 102 brain panels in H3. For blood tests in sixes it was right in 71 of 152, no better than a coin. Those tests are nearly unrelated, and the two methods differed by less than 3 points on average.

**Do the quick formulas work?** Partly. For 204 brain measures, two of them (Li and Ji, Galwey) gave 111 and 102 separate tests instead of 143, and let through 5.6% and 5.9% false alarms. Nyholt's gave 192 and was stricter than it needed to be.

**High side or low side only?** The picture is the same, with more caught: 57% and 54% on blood tests with borrowed correlations.

**The simulations** gave the same picture with new random numbers.

## What differed from the plan

- **Charts that stopped early.** A chart that reaches the software's limit on fitting steps should be fitted again with more. The check we reused from P-0008 looked for the wrong limit, so 25 of the 1,096 main charts were not. We refitted them afterwards, and no healthy person's score moved by more than 0.03 standard deviations. We then ran the first 20 of the 100 draws at every brain site with the refitted charts. No method's average changed by more than 0.03 points, so we kept the results. Of the GG charts, used only as a check, 82 of 1,096 had stopped early, and scores moved by at most 0.16.
- **The range for single sets of local people** is estimated only at places with at least 60 people left to score. At smaller sites, the same few people are scored each time and the range comes out too narrow.

## What could change these answers

- **Rounding** decides which side of one half H1 falls on.
- **The people are healthy volunteers.** We moved one test by a known amount. Real disease often moves several tests together.
- **A survey round isn't a hospital.** The rounds come from one survey with careful laboratory work, so ordinary laboratories may differ more.
- **Brain sites are few.** The 18 sites form 12 independent groups, and the difference in H2 ran from 10 points below zero at one site to 18.5 above at another.

## What to do with this

- **Adjust the chart first,** with about 40 healthy local people.
- **For a routine blood panel, use Bonferroni.** Nearly unrelated tests leave little to gain from anything more complex.
- **For a brain scan, use shared correlations.** Studies that publish a chart can help by sharing the correlations between measures. Ours are in `results/`.
- **If you don't trust the chart's shape,** learn the cutoff from local people, and use more than 39 if you can.

## Checks

A second AI agent recomputed the main numbers from the plan, with its own code and random draws and without seeing ours. It read the brain charts from the same files and fitted its own blood charts.

| | Main analysis | Second calculation |
|---|---|---|
| H1 | 47.1% (46.0 to 48.2) | 46.9% (46.1 to 47.8) |
| H2, blood | 2.0 (1.1 to 2.6), and 1.4 with 2,000 draws a round | 1.3 (0.1 to 2.4), with 6,000 draws a round |
| H2, brain | 2.0 (-1.6 to 5.9) | 2.2 (-1.4 to 6.0) |
| H3 | 6.0 (5.0 to 7.2) | 6.2 (5.1 to 8.0) |

False alarm rates agree within 0.2 points, and all three verdicts agree. In single survey rounds, H2 differs by up to 2 points between the two, most likely because the second calculation also rounds a result after moving it.

The blood charts were compared with the original *gamlss* package for all 19 tests. The typical gap between the two was at most 0.04 standard deviations, and largest for GGT, where *gamlss* first stopped at a worse fit.

## Code and tables

Code and run order: [`code/README.md`](code/README.md). Tables in `results/`:

| File | What it holds |
|---|---|
| `hypotheses.tsv` | H1 to H3 at every number of local people |
| `methods.tsv`, `by_site.tsv`, `h2_by_site.tsv` | Every method, overall and by round and site |
| `h3_panels.tsv`, `rule.tsv` | The panels of 6, and whether the rule picked the winner |
| `several_tests_off.tsv`, `one_side.tsv`, `far_tails.tsv` | Several tests off, one side only, the far tails and GG charts |
| `before_adjustment.tsv`, `blood_everyone.tsv` | Before adjusting to the site, and everyone in a round scored |
| `effective_tests.tsv`, `correlations_blood.tsv`, `correlations_brain.tsv` | The number of separate tests, and the correlations to share |
| `exploratory_checks.tsv`, `second_calculation.tsv`, `charts_that_stopped_early.tsv`, `check_blood_charts.tsv` | Checks |
| `simulated-again/` | The plan's simulations with a new seed |

## Data and terms

NHANES 2013-2014, 2015-2016, 2017-2018 and 2021-2023 are public files of the US National Center for Health Statistics, for statistical reporting only. OpenBHB is CC BY-NC-SA 3.0, and `correlations_brain.tsv` and the other brain tables carry those terms and the GSP Open Access Data Use Terms (22 April 2014): no one may try to identify or contact participants, and derived data may be passed on only under the same terms. Both were downloaded on 23 December 2026. No data on single people are shared.

Data were provided [in part] by the Brain Genomics Superstruct Project of Harvard University and the Massachusetts General Hospital, (Principal Investigators: Randy Buckner, Joshua Roffman, and Jordan Smoller), with support from the Center for Brain Science Neuroinformatics Research Group, the Athinoula A. Martinos Center for Biomedical Imaging, and the Center for Human Genetic Research. 20 individual investigators at Harvard and MGH generously contributed data to the overall project.
