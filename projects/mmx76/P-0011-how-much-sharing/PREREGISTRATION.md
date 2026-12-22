# Pre-registration: How many nonsignificant studies have to be shared to undo publication bias?

Question: [P-0011](../../../priorities/P-0011.md), "How should existing studies be incorporated into the design of future studies?"

Written by: AI (drafted by Claude for the account that opens the pull request). No person has run any part of this plan yet.

Status of the data: the table this plan tests has not been opened. The code was written first and tested on made-up numbers. Section 8 lists everything looked at.

## 1. What the question means here

Teams often choose the size of a new study from the results of earlier ones. If only the significant results were shared, the effect looks larger than it is. The new study is then too small, and it misses effects that are really there. This is one cost of publication bias.

**An example.** Five labs run the same experiment. The effect is real but modest, so each lab has a 30% chance of a significant result. The next team wants a study that misses the effect only 10% of the time.

| Who shares an estimate | How often the next study misses the effect |
|---|---|
| Only the labs with significant results | 55% |
| Those, and half of the others | 29% |
| All five | 17% |

(It is 17% and not 10% because five small studies are still a noisy guide. The numbers come from probability theory, for sets where at least one lab was significant.)

The [first study](../P-0011-minimum-shared-results/RESULTS.md) for this question compared the two ends of that table in real data. With blood tests and earlier studies of 200 people, the next study missed 58% of real effects when only significant studies shared, and 26% when all did. Real life is in between, because some nonsignificant studies do get published. So this study asks what happens **between** the ends: how many nonsignificant studies have to be shared before the next study is planned nearly as well as when every study shares?

**Nearly as well** means at most 5 percentage points more missed effects than when every study shares. The next team already accepts missing 10%. Five points is half of that, or one more real effect lost in every 20. It is a judgment, not a law, so the whole curve will be shown and not only the verdicts.

The message being tested is: **every study should share its estimates.** Section 5 says what would show it wrong.

## 2. What is already known

**That some null results must be published has been shown, for other goals.**

- Nissen SB, Magidson T, Gross K, Bergstrom CT (2016). Publication bias and the canonization of false facts. *eLife* 5:e21451. In a mathematical model, false claims come to be accepted as facts unless enough negative results are published. In one setting they had to be at least 20% as likely to be published as positive ones. The model is about true and false claims, not the size of effects or the next study.
- Nuijten MB, van Assen MALM, Veldkamp CLS, Wicherts JM (2015). The replication paradox. *Rev Gen Psychol* 19(2):172-182. When publication is selective, adding published replications may not reduce the bias in an effect.
- Van Aert RCM, Wicherts JM, van Assen MALM (2019). *PLoS ONE* 14(4):e0215052. Simulates the whole range of publication rates. The bias in a combined effect was small when half of the nonsignificant results were published.
- Carter EC, Schönbrodt FD, Gervais WM, Hilgard J (2019). *Adv Methods Pract Psychol Sci* 2(2):115-144. Compares statistical corrections at several levels of publication bias.

**Not everyone agrees that everything should be published.**

- De Winter J, Happee R (2013). *PLoS ONE* 8(6):e66463. Publishing selectively can give an accurate combined effect from fewer papers. Van Assen MALM et al. (2014), *PLoS ONE* 9(1):e84896, reply that publishing everything is more effective.
- McElreath R, Smaldino PE (2015). *PLoS ONE* 10(8):e0136088. In their model, little is lost by ignoring new negative findings, but negative replications matter.
- Frankel A, Kasy M (2022). Which findings should be published? *Am Econ J Microecon* 14(1):1-38. If the goal is to inform a decision, it is best to publish the findings that change it.

**Planning from selected results goes wrong.** Anderson SF, Kelley K, Maxwell SE (2017), *Psychol Sci* 28(11):1547-1562, show it for one earlier study when only significant results are published, and offer a correction. Albers C, Lakens D (2018), *J Exp Soc Psychol* 74:187-195, show it for pilot studies.

**What rates are realistic?** These are chances of publication for nonsignificant results, compared with significant ones.

| Where | Rate | Source |
|---|---|---|
| Psychology lab experiments, p above 0.10 | about 1% | Andrews I, Kasy M (2019), *Am Econ Rev* 109(8):2766-2794, a statistical estimate |
| Older antidepressant trials | about 11% (4 of 37, against nearly all positive ones) | Turner EH et al. (2022), *PLoS Med* 19(1):e1003886 |
| Survey experiments in the social sciences | about 34% (21% against 62%) | Franco A, Malhotra N, Simonovits G (2014), *Science* 345(6203):1502-1505 |
| Newer antidepressant trials | about 47% (7 of 15, against all 15 positive ones) | Turner et al. (2022) |

A 2025 update of the survey experiments (*PNAS* 122(12), e2426937122) reports that the problem is now smaller but still there. We couldn't read its numbers.

**What is still open.** Each piece exists: the bias at every publication rate, and the damage to the next study at the worst one. We found nobody who put them together and measured, in real studies, how well the next one is planned at the rates in between. That is a small gap. It rests on a targeted search in English, not a systematic review.

## 3. What theory expects

These are worked out from probability (`code/theory.py`), for five earlier studies of equal size that share estimates. "Chance of a significant result" is for each earlier study.

**Real effects missed by the next study:**

| Chance of a significant result | None of the nonsignificant studies shared | 10% | 25% | 50% | 75% | 90% | All shared |
|---|---|---|---|---|---|---|---|
| 10% | 84% | 77% | 67% | 54% | 44% | 39% | 37% |
| 30% | 55% | 48% | 39% | 29% | 22% | 19% | 17% |
| 50% | 35% | 32% | 27% | 21% | 16% | 14% | 13% |
| 80% | 18% | 17% | 16% | 14% | 13% | 12% | 11% |

**When there is no effect,** the earlier studies together suggest one 21%, 17%, 12%, 8%, 6%, 5% and 5% of the time.

Three things follow:

1. **The first few don't help much.** Sharing 10% leaves more than 80% of the loss.
2. **Half gets most of it back, but not all.** Between 31% and 43% of the loss is left. Whether that is still more than 5 points depends on how strong real effects are, which theory can't say.
3. **The last few matter little.** Going from 90% to 100% saves 2 points or less.

So this study can't show that literally every study is needed, and a result won't be described that way. It can show whether half is enough, or three quarters.

## 4. Data and method

### Data

**Many Labs 2** (Klein RA et al. 2018, *Adv Methods Pract Psychol Sci* 1(4):443-490). 125 groups of participants, from 36 countries and territories, repeated 28 psychology experiments. Each experiment was run in about half of the groups, with a median of 99 people per group. We call each group a lab.

This suits the question better than a simulation, for three reasons. They are real studies of the same question by different teams. All of them were reported, whatever they found, so we can hide some and see what is lost. And publication bias is a known problem in this field.

| Source | In `datasets/`? | Terms | Use |
|---|---|---|---|
| `manylabs2018` in the R package *psymetadata* 1.0.2, from its GitHub repository: 1,414 rows, one per lab and experiment, with an effect (Cohen's d), its variance and the sample size | Not on the restricted list or the no-AI list | The package is under the GPL (version 2 or later). It doesn't mention AI tools. The project's own code and data package, *manylabRs*, is under the GPL (version 3). The project's OSF page couldn't be read with the tools used here | Main analysis |
| NHANES 1999 to 2018, the files of the first study | Not on either list | Public files, for statistical reporting and analysis only. No one may be identified | Secondary analysis 1 |

There is no row for a person in the main table. A row without a usable effect, variance or sample size is left out. If a lab has more than one row for an experiment, the one with the lowest ID is kept. Both counts are reported. No data are committed.

### Method

For each experiment:

1. **Draw five labs at random.** They are the earlier studies. This is done 4,000 times.
2. **Decide who shares.** Labs with p < 0.05 always share their estimate. Each other lab shares with a set chance, from 0% to 100% in steps of 5%. This chance is the **sharing level**.
3. **Plan the next study** as the first study did: combine the shared estimates, weighted by precision, take the result at face value, and choose the size that would miss it 10% of the time.
4. **Work out how often a study of that size misses the real effect.** The real effect is the combined estimate of all the labs that weren't drawn. If the plan points in the wrong direction, it counts as a miss.

Only draws in which at least one of the five labs was significant are used. Otherwise there is nothing to plan from at the 0% level. This is the first study's rule, and it means the same draws are compared at every level.

An experiment counts if its average effect over all labs is clear: at least 3.24 standard errors from zero, as in the first study. The standard error allows for real differences between labs. At least 15 labs are needed.

**Main outcome.** The extra share of real effects missed at each sharing level, compared with 100%, averaged over the experiments that count.

## 5. Hypotheses and decision rules

- **H1 (main). Half is not enough.** When half of the nonsignificant studies are shared, the next study misses at least 5 percentage points more real effects than when every study shares.
- **H2. Three quarters is enough.** When three quarters of them are shared, it misses less than 5 points more.

Each average comes with a 95% interval (t distribution, one number per experiment).

- **H1** is supported if the whole interval is at or above 5 points, and contradicted if it is wholly below.
- **H2** is supported if the whole interval is below 5 points, and contradicted if it is wholly at or above.
- Otherwise the result is inconclusive. If fewer than 5 experiments count, neither can be tested.

No correction is made for the two, and both are reported.

**What the answers would mean:**

| Result | What we would say |
|---|---|
| H1 contradicted | The message is wrong as it stands. Sharing half of the nonsignificant studies already does nearly as well. |
| H1 and H2 supported | Most studies have to share, somewhere between half and three quarters of the nonsignificant ones. "Every study" is a simple rule to follow, but more than the minimum. |
| H1 supported, H2 contradicted | Even three quarters falls short. This is the strongest support the message can get here. |
| Anything else | The data can't settle it. We would show the curve and make no claim about a level. |

**These are not blind guesses.** By the table in section 3, H1 should hold if labs typically had less than about a 65% chance of a significant result, and fail if effects are stronger. H2 should hold unless that chance was typically below about 30%.

## 6. Tests on made-up numbers

`code/simulate.py` makes up 15 experiments with 55 labs of about 100 people each, 100 times for each row. There are two rows for each strength of effect. In the first, the real effect is exactly the same in every lab, so results differ only by chance. In the second, the real effect itself is somewhat larger in some labs and smaller in others (a standard deviation of 30% of the effect), as it would be if places or participants matter.

| Chance that a lab finds the effect | Extra missed at half | H1 supported / inconclusive / contradicted | Extra missed at three quarters | H2 supported / inconclusive / contradicted |
|---|---|---|---|---|
| 10% to 30% | 13 points | 100 / 0 / 0 | 5 points | 0 / 81 / 19 |
| the same, but the real effect differs between labs | 14 points | 100 / 0 / 0 | 6 points | 0 / 49 / 51 |
| 10% to 95% | 7 points | 19 / 81 / 0 | 3 points | 98 / 2 / 0 |
| the same, but the real effect differs between labs | 8 points | 67 / 33 / 0 | 3 points | 91 / 9 / 0 |
| 30% to 70% | 6 points | 48 / 52 / 0 | 3 points | 100 / 0 / 0 |
| the same, but the real effect differs between labs | 7 points | 98 / 2 / 0 | 3 points | 100 / 0 / 0 |
| 70% to 95% | 2 points | 0 / 0 / 100 | 1 point | 100 / 0 / 0 |
| the same, but the real effect differs between labs | 4 points | 0 / 5 / 95 | 2 points | 100 / 0 / 0 |

The intervals covered the average in 92% to 99% of cases. Both hypotheses can come out either way, and H1 may well be inconclusive if effects are a mix of weak and strong.

`code/test_code.py` checks the main calculation against the same rules written out separately as a plain loop, the reading of the file, the decision rules, and, on a made-up survey, that the two ends match the first study's own code.

## 7. Secondary analyses, limits and deviations

Reported without a verdict:

1. **The first study's blood tests,** with the levels in between added: same question, estimates, 200 people. Both ends are already known (58% and 26%), so only the middle is new.
2. **Ten and twenty earlier labs** instead of five.
3. **Every draw,** including those with no significant lab. A team that hears of nothing is assumed to run a study of the usual size, the median lab. How often nothing is heard is also reported.
4. **How much of the loss is left** at each level, with the realistic rates from section 2 marked on the curve.
5. **Each experiment left out in turn,** to see whether one decides a verdict.

Anything else is exploratory and labelled so.

**Limits.**

- Significant studies are always shared here, and the others at random. In real life a result just short of significance, or in the expected direction, is more likely to be published.
- These labs followed one protocol, planned in advance. Studies by separate teams differ more, and results can be polished until they are significant. That isn't covered.
- The same people took part in several experiments, so experiments are not fully independent.
- It says nothing about statistical corrections for publication bias. Whether they can replace sharing is a separate study.

**Deviations.** Any change goes in a dated `AMENDMENT-YYYY-MM-DD.md` beside this file before the affected analysis is run.

**What will be shared.** One `RESULTS.md` in this folder, and summary tables by experiment and sharing level.

## 8. Work done before registration

- **A view held beforehand.** The account owner, who asked for this study, already believes that every study's results should be shared, whatever they show, so that the effort of the people who took part and did the work isn't wasted. This study can't test that reason. It tests only what sharing does for planning the next study, and it may find that less than full sharing is nearly as good. The hypotheses, the 5-point line and the verdict rules are fixed before the data are opened, so that this view can't change how the results are judged.
- **Many Labs 2.** The table has not been opened. We checked that the file exists and read its documentation. We also read automated summaries of the paper and its abstract, which report that 15 of the 28 experiments gave a significant result in the original direction, with a median effect of 0.15. The paper also gives each experiment's average effect, and these are widely known. Together with the theory in section 3 they would allow a rough guess at the answer. We didn't make one.
- **The first study.** Its results were read before this plan was written. They are why the two ends count as known for the blood tests, and why those tests are secondary here.
- **The companion plan on lasting evidence** and its verdicts were read. They don't bear on this question.
- **Theory and simulations.** Everything in sections 3 and 6 was computed before registration. The 5-point line was set after seeing the theory table, and before any real data.
- **Literature.** No paper was read in full by the AI session that wrote this. *Automated summary of the full text or most of it:* Nissen; van Aert; Carter; de Winter; van Assen; McElreath; Frankel (working paper); Anderson; Albers; Andrews (working paper); Franco (its table of rates); Turner 2022; Klein. *Abstract only:* Nuijten, and the 2025 update of Franco. Volume and page numbers were compared with publisher, university or index pages, not with one single database. No person has checked the references.
