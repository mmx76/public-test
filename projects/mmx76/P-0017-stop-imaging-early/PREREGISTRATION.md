# Pre-registration: How early can you determine if a study/trial is doomed to fail?

Question: [P-0017](../../../priorities/P-0017.md), "How early can you determine if a study/trial is doomed to fail?"

Written by: AI (drafted by Claude for the account that opens the pull request). A person chose the direction, and section 9 says who decided what. No person has run any part of this plan yet.

Status of the data: no brain measure has been opened or computed for this plan. Section 8 lists what was looked at. The numbers in section 4 come from made-up people.

## In short

**Brain scans are expensive. Could a study look at its evidence after every scan, and stop as soon as it has an answer?**

E-values make that possible. An e-value is a running score of the evidence against a claim. It can be checked after every scan, and stopping whenever it is high enough keeps the error rate where it was set.

We replay finished MRI studies one person at a time and keep two scores:

- **Evidence that there is a difference** between the two groups.
- **Evidence that there is no difference big enough to matter,** meaning half a standard deviation or more.

The study stops as soon as either is strong. A study is **doomed** if there is no difference big enough to matter to be found.

Two predictions:

1. **Doomed studies get caught.** More than half are stopped for nothing before all their planned scans are done.
2. **It still works when people arrive in a real order.** Real order, or one site after another, adds fewer than 5 wrong calls per 100 studies, compared with the same people shuffled.

Two other ways to stop early are run beside it: Wald's sequential test, and a single simple check halfway. How many scans and dollars each one saves is reported as an estimate.

## 1. What is already known

- **PET.** One study has been replayed in its real order, with 40 patients with depression and 40 healthy people. It could have stopped at 54 people instead of 80, saving about 130,000 dollars or euros (Svensson et al. 2021).
- **Clinical trials.** Of seven surgical trials replayed in order, two would very likely have stopped early for futility (Parsons et al. 2022). In ten cancer trials, a halfway check would have caught some that ended with no benefit, but also stopped two that ended up looking helpful (Jitlal et al. 2012). So wrong stops are a real risk.
- **EEG and fMRI.** Planned early looks saved up to about 30% in simulations built from EEG data, with one worked fMRI example in healthy people (Veillette, Ho and Nusbaum 2023).
- **The tools exist.** E-values for a group difference with unknown variance and covariates are published (Pérez-Ortiz et al. 2024, Lindon et al. 2022), and so is Wald's test in t-test form (Schnuerch and Erdfelder 2020). This study applies them. It proposes no new theory.

**What is still open.** We found no one who has replayed finished MRI group comparisons to see whether stopping early gives the right answer, with e-values or anything else. This rests on a targeted search, not a systematic review. The papers were read with a tool that answers questions about the full text, not line by line.

## 2. Data

| | People | Real order? | Used for |
|---|---|---|---|
| **Precision Aging Network** (OpenNeuro ds007522) | 1,143 adults aged 49 to 79, four US sites | Yes, date and time of each scan | Both predictions |
| **Seven small group studies** (OpenNeuro) | 51 to 139 each | Yes | Prediction 2 |
| **ABIDE I and II** | 1,276 people, 563 with autism, 24 sites | No dates | Both, with shuffled orders and site by site |

The seven small studies, with the groups compared:

- ds003653: depression (39) and healthy (47)
- ds007694: low (72) and high (67) schizotypy
- ds004466: synaesthesia (102) and controls (25)
- ds005234: autism (35) and typically developing children (39)
- ds003568: depression (29) and healthy teenagers (22)
- ds002862: reading or spelling difficulty (45) and typical readers (26)
- ds004837: first-episode psychosis and healthy, 60 in all

They were found by going through the file lists of 2,636 OpenNeuro datasets for kept scan times. Some 2026 datasets were not listed by the search, so there may be more.

**Terms.** The OpenNeuro datasets are CC0. OpenNeuro asks people who download to accept a statement, and a person does that. ABIDE is CC BY-NC-SA, and results made from it carry those terms. None is on this repository's restricted or no-AI list. No data are committed.

**Shifted dates.** Some datasets move all dates by a fixed amount for privacy. That keeps the order. A dataset is left out if its dates turn out to be shifted person by person.

## 3. Methods

**Brain measures.** Ten volumes, left and right added: hippocampus, amygdala, thalamus, caudate, putamen, pallidum, accumbens, lateral ventricle (on a log scale), cerebral cortex and cerebral white matter. For the OpenNeuro scans they come from SynthSeg 2.0 in its robust mode, on the first T1-weighted scan. ABIDE already has FreeSurfer results, prepared as in [P-0001](../P-0001-protected-covariate-false-positives/AMENDMENT-2026-12-21-abide.md). The two programs are never mixed in one comparison.

**Who is left out,** decided without looking at groups: failed scans, any SynthSeg quality score below 0.65, and values more than 5 scaled median absolute deviations from the site median. A small study with fewer than 15 people left in a group is dropped.

**One comparison** is one group difference in one measure, from a linear model with age, sex, head size and scanning site. (Age or sex is left out when it is the group.) Each of the ten measures counts as its own study with one measure chosen beforehand. Differences are in standard deviations (SD) of what the model leaves over.

### The main check: e-values after every scan

After each person the model is refitted, which gives a t statistic for the group difference. Both scores are ratios: how well one explanation predicts the t values seen so far, divided by how well another does.

| Score | Claim it counts against | Explanation it favors | Stop when | Promise |
|---|---|---|---|---|
| **There is a difference** | The groups don't differ | Some difference, typically around 0.5 SD, either way | it reaches **20** | At most 5% of studies with no difference ever get here |
| **Nothing that matters** | The difference is 0.5 SD or more | No difference | it reaches **5** in both directions, up and down | At most 20% of studies with a difference of 0.5 SD or more ever get here |

If neither gets there, the study ends with **no answer**.

- **Why 0.5 SD.** It is the usual "medium" difference. A standard study planned to find it, with 80% power, scans 128 people. That makes 128 the planned size here.
- **Why 20 and 5.** They match the usual 5% false positive rate and 80% power.
- **Why the promise holds at any time.** The t statistic doesn't change if a measure is shifted, rescaled, or moved by age, sex, head size or site. So the unknown variance and covariate effects drop out, and the score is a fair game when the claim is true: on average it doesn't grow, whenever you stop. The chance that it ever reaches 1/a is then at most a (Ville's inequality). Pérez-Ortiz et al. (2024) prove this for t-tests and linear regression, and Lindon et al. (2022) give the formula used for the first score. The decision to stop looks at these scores and nothing else.
- **Differences larger than 0.5 SD** only make a false "nothing" less likely. With the same noise, a larger difference moves every t value further away from "nothing".
- **What it needs.** Roughly normal noise, the same spread in both groups, no drift over time that the model leaves out, people who don't influence each other, and the same true difference at every site and all through the study. The promise is also about the claim in the table. A real difference of 0.3 SD may end either way, and neither answer is wrong.

### Two others, on the same scans

- **Wald's sequential test,** in t-test form. It also checks after every scan and stops both ways, but uses one score: a difference of exactly 0.5 SD against none. It stops at 16 for a difference and at 0.21 for nothing. It is closely related to the e-values and a little quicker, because it names one size of difference and its limits are slightly looser. Its limits are Wald's approximations.
- **The halfway check,** the simple alternative. Look once, after 64 of 128 people, and stop if p is above 0.33. If the trend so far went on, the full study would have less than a 20% chance of p below 0.05.

### What counts as doomed, and as a wrong call

The full study's p-value can no longer be the only judge, because a study that stops never gets one.

- **Doomed:** the difference in the *whole* dataset, over a thousand people, is below 0.5 SD. This is for studies drawn from the large datasets.
- **A wrong call:** the check stops with an answer that the full study contradicts. It says "difference" and the full study has p of 0.05 or more. Or it says "nothing that matters" and the full study estimates 0.5 SD or more. "No answer" is counted apart and is not wrong.

### Three ways to get "another study"

| | People | Ending | What it shows |
|---|---|---|---|
| **Shuffle the order** | The same | The same | How the check would go if order didn't matter |
| **Draw smaller studies** from a large dataset | Different | Different | Closer to new studies of the same kind |
| **The seven small studies** | Different | Different | Other questions, scanners and patients |

Shuffling is a cheap way to make many versions of a study, and it works like a permutation test: the real order is one of all the orders that could have happened. If order doesn't matter, the real one should look like the rest.

But shuffles vary less than new studies would, because they share the same people and always reach the same ending. By theory, the result halfway varies half as much (in variance) between shuffles as between new studies. So prediction 1 uses drawn studies, and prediction 2, which is about order, uses shuffles.

## 4. What theory settles, and what made-up people showed

**Scans saved are close to arithmetic.** With 128 planned scans and 4,000 made-up studies for each size of difference:

| True difference (SD) | 0 | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.65 | 0.8 | 1.2 |
|---|---|---|---|---|---|---|---|---|---|
| **E-values:** scans used | 78 | 81 | 86 | 92 | 94 | 92 | 77 | 63 | 38 |
| says "nothing that matters" | 81% | 75% | 61% | 43% | 27% | 15% | 6% | 3% | 0% |
| says "difference" | 2% | 3% | 7% | 16% | 30% | 49% | 78% | 93% | 100% |
| **Wald:** scans used | 75 | 77 | 82 | 86 | 86 | 83 | 69 | 57 | 37 |
| says "nothing that matters" | 86% | 82% | 67% | 48% | 31% | 17% | 5% | 2% | 0% |
| says "difference" | 4% | 6% | 14% | 28% | 46% | 65% | 88% | 97% | 100% |
| **Halfway:** scans used | 85 | 87 | 94 | 103 | 111 | 118 | 125 | 127 | 128 |
| stops for nothing | 67% | 63% | 52% | 39% | 26% | 16% | 5% | 2% | 0% |
| finds a difference | 4% | 7% | 18% | 34% | 55% | 73% | 92% | 98% | 100% |

- **E-values use at least a quarter fewer scans** on average, whatever is true. So saving scans is an estimate here, not a prediction.
- **The price is missed answers.** With a true difference of 0.5 SD, e-values find it in 49% of studies by 128 scans, Wald's test in 65% and the halfway check in 73%. A study with e-values can simply go on scanning. At 200 scans they found 71%.
- **Wald's test is a little faster than e-values** at every size.
- **How many doomed studies are caught isn't settled.** It runs from 81% down to about 27%, depending on how large the real leftover differences are. That is prediction 1.

**Errors at any time.** Made-up studies ran to 400 scans, checked after each one (3,000 each):

| | False "difference" at any point (limit 5%) | False "nothing" at any point, 0.5 SD (limit 20%) |
|---|---|---|
| Everything as assumed | 3% | 18% |
| Skewed measures | 2% | 17% |
| Scanner drifts, groups arrive evenly | 4% | 17% |
| One group in five, with twice the spread | **22%** | **38%** |
| Scanner drifts, and patients mostly come first | **72%** | **88%** |

So the promise can break when groups differ in spread and size, or when a drift lines up with who comes first. That is a reason to test real orders.

**Can the predictions fail?** We simulated both large datasets and the seven small studies, 40 times for each world (`code/simulated/can_it_fail.tsv`):

| Made-up world | Doomed studies caught | Prediction 1 supported / contradicted | Extra wrong calls, real order | Extra, site by site | Prediction 2 supported / contradicted |
|---|---|---|---|---|---|
| Tiny differences | 72% | 100% / 0% | 0 | 0 | 100% / 0% |
| Medium differences | 63% | 93% / 0% | 0 | 0 | 100% / 0% |
| Larger differences | 60% | 53% / 0% | 0 | 0 | 100% / 0% |
| Differences just too small to matter (0.35 SD) | 35% | 0% / 85% | 0 | 0 | 100% / 0% |
| Sites differ a little | 61% | 80% / 0% | 0 | +1 | 100% / 0% |
| Sites differ a lot | 55% | 20% / 0% | 0 | +13 | 0% / 82% |
| Patients first, scanner drifts a lot | 64% | 90% / 0% | +2 | 0 | 95% / 0% |
| The effect fades over the study | 68% | 100% / 0% | +1 | 0 | 100% / 0% |

The rest were inconclusive. Extra wrong calls are per 100 studies.

- **Prediction 1** fails if real differences are often a bit below 0.5 SD, because those studies drag on without an answer.
- **Prediction 2** fails if sites disagree. The real-order half never came near failing.

## 5. Hypotheses

Both are about the e-value check. Each result has a 95% interval. Both are reported, with no correction across them.

**H1. Doomed studies get caught.** The e-value check stops more than **50%** of doomed studies for "nothing that matters" before the 128 planned scans are done.

- *Studies:* 128 people each, 64 against 64, in a shuffled order. There are three group comparisons with 1,000 drawn studies each: autism (ABIDE, from as few randomly chosen sites as give 64 people a group), and older against younger (65 and over) and men against women (both Precision Aging Network). With ten measures that makes 30 comparisons.
- *Measure:* the share of studies caught in each doomed comparison, averaged with equal weight.
- *Interval:* 500 bootstrap samples of people, and of sites for ABIDE, each with new drawn studies.
- *Verdict:* **supported** if the whole interval is above 50%, **contradicted** if it is all below, and otherwise **inconclusive**.
- *What to expect:* we expect it to hold. It would fail if most real differences sit around 0.3 SD or above but short of 0.5. The three comparisons affect the answer, so they are fixed here and also reported alone.

**H2. Order does little harm.** Compared with shuffled orders of the same people, the e-value check's wrong calls go up by fewer than **5 per 100 studies**, both in real order and site by site.

- *Real order:* the Precision Aging Network is dealt like cards into 9 studies of 127. Each keeps its real order and lasts as long as the whole study did. Each is used twice, for age and for sex. With the seven small studies that makes 25 comparisons, counted equally. The interval comes from 1,000 shuffles of each study.
- *Site by site:* in drawn studies, each site finishes before the next starts, in a random order of sites. Precision Aging Network: 100 people from each of the four sites, for age and for sex. ABIDE: everyone at 6 randomly chosen sites, for autism. The three count equally, with 300 drawn studies each and 20 shuffles of each. The interval comes from 500 bootstrap samples, as in H1.
- *Verdict:* **supported** if both intervals are below 5, **contradicted** if either is all above, and otherwise **inconclusive**.
- *Also reported:* the permutation p-value for "the real order gives more wrong calls than shuffled ones". It can show that order matters even when the harm is small.

**What H2 can't show.**

- *Few real orders.* There are 16, from one aging study and seven small ones. Wrong calls are rare in them, about 1 per 100, partly because small studies often end with no answer. In every made-up world the real-order half passed, so passing is weak evidence.
- *Harm that shuffling keeps.* If patients were scanned early on a drifting scanner, the drift is in their scans and stays there however people are shuffled. Section 6 looks at that by adding the scan date to the model.
- *Sites.* ABIDE has no dates, so its site order is made up. Four Precision Aging Network sites are too few to speak for sites in general.

## 6. Reported as estimates, without a test

1. **Scans and money saved by all three methods,** next to the differences each one misses. An hour of 3T scanning is taken as 500 to 650 dollars, the range on the public pages of three US universities (Utah, Kentucky and Wayne State). Recruitment and staff cost extra and aren't counted.
2. **How early?** The number of scans at which doomed studies are caught, and the share caught by 32, 64 and 96 scans. This is the closest answer to the question itself.
3. **Real error rates.** How often each method says "nothing that matters" when the whole dataset shows 0.5 SD or more, and "difference" when group labels are shuffled. The promises are 20% and 5%.
4. **Both predictions for Wald's test,** and H1 for the halfway check.
5. **Scan date in the model,** and the spread of each group, to see whether drift or unequal spread bends the e-values.
6. **Going on to 200 scans** when there is no answer at 128.
7. **Overstated differences** in studies that stop early for a difference.
8. **Whole-brain maps.** The volumes of 68 cortical regions in the Precision Aging Network: how many scans are saved if a study waits until every region has an answer, and how many regions are missed if it stops at the first one.
9. **Other settings:** smallest differences of 0.3 and 0.8 SD, a limit of 10 in place of 5 for "nothing that matters", left- against right-handed people, and each dataset and measure alone.

Anything else is exploratory and labelled so.

## 7. Code, checks and what is shared

The code is in `code/`, with tests on made-up people (`code/test_code.py`). The scripts that read real files are written after this plan locks. After the results, the main numbers are computed again with separate code. Only summary tables are shared.

Any change goes in a dated `AMENDMENT-YYYY-MM-DD.md` beside this file before the affected analysis is run.

## 8. What had been seen before registration

- **OpenNeuro.** File lists, scan times, dataset descriptions, and participant tables (age, sex, site and group). No image and no brain measure. For ds004837, the group table wasn't opened.
- **What the scan times showed.** Groups often don't arrive evenly. In ds007694, the first quarter of scans had 26 people with low schizotypy and 8 with high. In ds003568, the first quarter had 11 patients and 1 healthy person. The Precision Aging Network began at one site in 2022, and almost all scans at the other three date from 2023 on.
- **ABIDE is not a blind test.** P-0001 already compared autism with typical development on similar measures in the same people, as an exploratory result. The session that wrote this plan read P-0001's amendment, not those results.
- **Simulations.** Those in section 4 set the lines. They are made up, and showed beforehand that the e-value check is slower than Wald's test and misses more than the halfway check by 128 scans.
- **An earlier version,** public on this branch for a short time, had the halfway check as the main method. It was replaced before any real data were used.
- **An aim held beforehand.** This plan comes from a wish to save scans and human effort. The lines and verdict rules are fixed here, and the result is reported whichever way it comes out.

## 9. Who decided what

**A person:**

- asked whether sequential testing could end imaging studies early and save money, where scans are expensive, and chose this question for it;
- **chose e-values as the method, with a check after every scan as the main analysis**, the halfway check as the alternative, and Wald's test where it is relevant;
- questioned a first version with three predictions, pointed out that replaying against shuffled orders is like a permutation test, and agreed to merge order and sites into one;
- saw shuffling the order as a way to emulate many new studies.

**AI:**

- suggested the replay, a second score for "nothing that matters", and the merge into two predictions;
- noted that shuffles vary less than new studies, and added the drawn studies;
- chose the e-value formulas, 0.5 SD, the limits of 20 and 5, 128 scans, what counts as doomed and as a wrong call, the datasets, the measures, both lines, the intervals and the estimates in section 6;
- searched the literature, ran the simulations, and wrote the code and this text.

## Sources

- Billot B et al. (2023). SynthSeg: segmentation of brain MRI scans of any contrast and resolution without retraining. *Medical Image Analysis*. arXiv 2107.09559. Code: github.com/BBillot/SynthSeg.
- Jitlal M et al. (2012). Stopping clinical trials early for futility: retrospective analysis of several randomised clinical studies. *British Journal of Cancer*, doi 10.1038/bjc.2012.344.
- Lindon M, Ham DW, Tingley M, Bojinov I (2022). Anytime-valid linear models and regression adjusted causal inference in randomized experiments. arXiv 2210.08589.
- Parsons N et al. (2022). Group sequential designs in pragmatic trials: feasibility and assessment of utility using data from a number of recent surgical RCTs. *BMC Medical Research Methodology*, doi 10.1186/s12874-022-01734-2.
- Pérez-Ortiz MF, Lardy T, de Heide R, Grünwald P (2024). E-statistics, group invariance and anytime-valid testing. *Annals of Statistics* 52(4), doi 10.1214/24-AOS2394.
- Schnuerch M, Erdfelder E (2020). Controlling decision errors with minimal costs: the sequential probability ratio t test. *Psychological Methods*.
- Svensson JE, Schain M, Knudsen GM, Ogden RT, Plavén-Sigray P (2021). Early stopping in clinical PET studies: how to reduce expense and exposure. *Journal of Cerebral Blood Flow and Metabolism*, doi 10.1177/0271678X211017796.
- Veillette JP, Ho L, Nusbaum HC (2023). Permutation-based group sequential analyses for cognitive neuroscience. *NeuroImage*, doi 10.1016/j.neuroimage.2023.120232.
- Scan prices, read on 23 December 2026: mrc.wayne.edu/pricing, medicine.utah.edu/radiology/research/ucair/mri-recharge, research.uky.edu/mrisc/rates-policies.
