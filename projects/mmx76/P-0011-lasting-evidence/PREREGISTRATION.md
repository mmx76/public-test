# Pre-registration: How far do effects move between studies, and how much old evidence does that leave?

**DRAFT for review. Not registered until it is merged, and this line is removed first.**

Question: [P-0011](../../../priorities/P-0011.md), "How should existing studies be incorporated into the design of future studies?"

Written by: AI (drafted by Claude for the account that opens the pull request). No person has run any part of this plan yet.

Status of the data: no NHANES data file has been opened for this plan, and no result it tests has been looked at. The code was written first and tested on made-up numbers. Section 9 lists everything looked at before registration.

## 1. What the question means here

Studies build on each other, but rarely ask exactly the same thing. The group changes, or the adjustment, or simply the year. **When that happens, how much does the earlier evidence still count?** This plan measures it on real associations, for one kind of change at a time.

### The measure

This is an applied study. Evidence is counted with **e-values**, an existing tool, and nothing here is offered as new theory. An e-value measures the evidence against a claim, such as "there is no effect". The plan relies on three published rules:

1. **Evidence from successive studies can be multiplied,** even when later studies depend on earlier results (Vovk and Wang 2021; ter Schure and Grünwald 2022). The product only says that *some* study's claim is false, not that the current one's is.
2. **When a claim allows several possible effects, the evidence against it is the least over all of them** (Ramdas et al. 2023). So a team can say something about the current study if it sets an **allowance**, a limit on how far the effect may have moved. The earlier evidence that survives the worst case within that limit still counts.
3. **The most evidence that can be expected against a claim is set by how close the claim comes to the truth** (Grünwald, de Heide and Koolen 2023, Theorem 1). Closeness is measured by the Kullback-Leibler divergence.

From these follows the share of the earlier evidence that is still there when the effect has moved by a share g of its size, and the allowance is exactly that large:

$$
\text{kept}(g) = \max(0,\ 1 - |g|)^2 .
$$

The argument is short. Take an earlier study with a normal estimate, effect a and standard error s. Against "no effect" it can be expected to give at most a²/(2s²) of evidence, on a log scale. With the allowance, the claim includes every effect up to |g|a, so the distance left is a(1 − |g|), and the most it can give is a²(1 − |g|)²/(2s²). The ratio is the formula.

We did not find this formula in print. It is a derivation the plan needs, not a contribution, and no person has checked it. A longer working note with the details is on the branch `e-values-methods-note` of the same fork, in `projects/mmx76/e-values-changing-studies/`.

| The effect moves by | Evidence kept |
|---|---|
| 0% | 100% |
| 10% | 81% |
| 29% | 50% |
| 50% | 25% |
| 100% or more | 0% |

So how much old evidence counts depends on how large g is in practice. That can only come from data.

**Worth carrying** means at least half is kept, on average. That is where the earlier studies would need twice as many people to give the same evidence as if nothing had changed.

## 2. What is already known

**The rules used here.**

- Vovk V, Wang R (2021). E-values: calibration, combination and applications. *Ann Stat* 49(3):1736-1754, doi 10.1214/20-AOS2020.
- Ter Schure J, Grünwald P (2022). ALL-IN meta-analysis. *F1000Research* 11:549, arXiv 2109.12141.
- Ramdas A, Grünwald P, Vovk V, Shafer G (2023). Game-theoretic statistics and safe anytime-valid inference. *Stat Sci* 38(4), doi 10.1214/23-STS894, arXiv 2210.01948.
- Grünwald P, de Heide R, Koolen WM (2023). Safe testing. arXiv 1906.07801 (version 5).

**The same idea with ordinary tests.** Borrowing from earlier data with a preset limit on the difference (Tamano and Kimura 2026, arXiv 2602.20503), and asking how much bias a pooled result can stand (Zou and Ding 2026, arXiv 2610.32183).

**About how much effects vary.**

- Holzmeister F et al. (2024). Heterogeneity in effect size estimates. *PNAS* 121(32):e2403490121 (read as its 2023 working paper). In 70 replication projects, the median spread between samples was 0.06 in Cohen's d and added little to the standard error (median factor 1.08). Changing the design or the analysis added far more (median factors 3.4 and 4.1).
- Krefeld-Schwalb A, Hua X, Johnson EJ (2025). *PNAS* 122(8):e2425536122, doi 10.1073/pnas.2425536122. Replies that samples in those projects were too alike. In more varied ones the median factor was 3.2.
- Ioannidis JPA, Lau J (2001). *PNAS* 98(3):831-836, doi 10.1073/pnas.021529998. Pooled treatment effects moved by factors of 0.6 to 1.7 at 500 patients and settled later. Chance and real change are not separated.
- **On the same survey:** The architecture of exposome-phenome associations (medRxiv 2025.06.05.25329055). An atlas of over 100,000 NHANES associations, estimated in each cycle and pooled. The median share of the variation between cycles that chance doesn't explain (I²) was 0% to 26%, depending on how many cycles had the measure. It covers blood counts, lipids, HbA1c and blood pressure, and has smoking among its exposures, so it probably includes some of the pairs below. Body mass index and income are not exposures there. This is the closest earlier work, and it suggests that time changes little.

**What they leave open.** These measures compare real change with *sampling noise*, so they depend on how large the studies were. The share kept compares it with *the effect itself*, which none of them reports. None says what the change costs in evidence, sets the kinds of change side by side in the same people, or asks whether change builds up over time. That rests on a targeted search. We did not search systematically, did not look through the atlas's released tables, and searched only in English.

## 3. How this fits with the companion plan

The plan in [`P-0011-minimum-shared-results`](../P-0011-minimum-shared-results/PREREGISTRATION.md), for the same question, asks which shared results let the next study be *planned* well. This one asks how much earlier *evidence* still counts.

The two overlap. Both depend on the ratio of a new coefficient to an old one, in the same survey and the same people, with the same three exposures. If they used the same outcomes, the first to run would nearly give away the second. So **this plan uses different outcomes**: blood counts, lipids, HbA1c and blood pressure, none of which the companion uses.

The changes also differ. The companion's next study always comes later, and may change something else too. Here each comparison changes one thing only.

## 4. Data

| Source | In `datasets/`? | Access and terms | Use |
|---|---|---|---|
| NHANES, ten cycles from 1999-2000 to 2017-2018: demographics, complete blood count, total cholesterol, HDL, glycohemoglobin, blood pressure, body measures and smoking questionnaire | Not on the restricted list or the no-AI list | Public files, no account. For statistical reporting and analysis only. No one may be identified | All analyses |

**People.** As in the companion plan: adults aged 20 to 79 who were examined and weren't pregnant. For each outcome and exposure, everyone has complete data on every variable.

**Outcomes (16).** Lymphocyte, monocyte, neutrophil and eosinophil counts, red cell count, hemoglobin, mean cell volume, red cell distribution width, platelet count, mean platelet volume, total cholesterol, HDL cholesterol, HbA1c, systolic and diastolic blood pressure, and pulse. Left out because they are calculated from others: white cell count, percentages, hematocrit, and hemoglobin per cell or per volume of cells. Basophils are left out because their usual counts are close to the smallest step recorded. Blood pressure is the mean of the readings, without the first when there are more. A diastolic reading of zero counts as missing.

**Exposures (3).** Body mass index, current smoking and family income relative to the poverty line. That gives 48 **pairs** of an outcome and an exposure.

**Models.** Linear regression with examination weights, an intercept for every cycle, and the same total weight for every cycle. The basic model adjusts for age and sex. The full model adds race and ethnicity, education, and the other two exposures.

**Standard errors** allow for the survey's strata and clusters. They are worked out for the old and new coefficient together, so people who are in both are allowed for.

No data are committed, only code and summary tables.

## 5. What is measured

### Four changes, one at a time

| Change | Old study | New study | Kept the same |
|---|---|---|---|
| **Time** | 1999 to 2008 | 2009 to 2018 | everyone, basic model |
| **Age group** | ages 20 to 59 | ages 60 to 79 | all ten cycles, basic model |
| **Sex** | men | women | all ten cycles, adjusted for age |
| **Adjustment** | basic model | full model | all ten cycles, the same people |

A pair counts for a change if the old study shows the effect clearly: at least 3.24 standard errors from zero, where a study has 90% power. Without that there is no evidence to carry.

### Taking the sampling noise out

Two noisy estimates differ even when nothing changed, so their plain difference overstates the shift. In simulations with no shift at all, it made it look as if only 73% of the evidence was kept.

Instead, for each possible shift g, the code asks how well it fits the pair. If the new effect is (1 + g) times the old one, then new − (1 + g) × old has mean zero, whatever the old effect is. Its variance is known from the covariance matrix. This allows for noise in both estimates. The distribution of true shifts across pairs is then the one that makes all the estimates most likely, on a grid from −300% to +300% in steps of 2.5%, with no assumed shape.

**Primary outcome.** The average share of evidence kept under that distribution, for each change.

**Secondary outcome.** The allowance, as a share of the old effect, that would have been large enough for 9 in 10 pairs. This is the number a later team could use.

Each comes with a 95% interval from 2,000 bootstrap samples of whole outcomes, keeping an outcome's exposures together.

### Does change build up?

If effects drift steadily, evidence expires after a fixed number of studies. If studies merely differ, it doesn't. The two can be told apart: with drift, cycles far apart differ more than cycles close together.

For each pair, the squared differences between cycles are averaged for cycles 1 to 4 steps apart (**near**) and 5 to 9 steps apart (**far**). Subtracting the two sampling variances from each square removes the noise on average. Both are divided by the squared overall effect. Pairs measured more precisely count for more, up to a limit. A steady random drift would make far 2.71 times near, because its cycles are that much further apart.

A pair counts here if its effect over all ten cycles is at least 3.24 standard errors from zero.

## 6. Hypotheses and decision rules

- **H1 (time).** When only the years change, at least half of the evidence is kept.
- **H2 (age group).** When the group changes from younger to older adults, less than half is kept.
- **H3 (adjustment).** When only the adjustment changes, less than half is kept.
- **H4 (build-up).** Cycles far apart differ more than cycles close together.

**H1 to H3** go by the 95% interval for the average share kept. If it is wholly at or above 50%, old evidence is worth carrying: H1 is supported, H2 or H3 contradicted. If it is wholly below 50%, the reverse. Otherwise the result is inconclusive.

**H4** is supported if the interval for far minus near is wholly above zero. It is contradicted if it isn't, and the interval for far minus 2.71 times near is wholly below zero. Otherwise it is inconclusive. If nothing changes between cycles, there is nothing to build up, and H4 will be inconclusive with near and far both close to zero.

Each needs clear effects in at least 5 outcomes, or it can't be tested. The change from men to women has no hypothesis, because we have no reason to expect either answer. No correction is made for the four, and all are reported.

**These are not blind guesses.** H1 follows the atlas in section 2. H2 and H3 follow the finding that a changed design or analysis matters more than a changed sample, which comes from psychology experiments and may not hold here.

### What the answers would mean

- **If the interval is wholly below 25% for every change that can be tested,** at least three quarters of the evidence is gone each time. The conclusion is then that earlier evidence shouldn't be carried over to a changed study in this way.
- **If H4 is contradicted,** these data give no reason to discount a study more for being older. What counts is what changed, not how long ago.
- **If time keeps most evidence but group and adjustment don't,** earlier evidence can be carried only to a repeat of the same study. An ordinary combined analysis already does that well, and the report has to say so.

## 7. Secondary analyses and checks

1. **By exposure,** since one could drive the averages.
2. **The other way round:** each change with old and new swapped.
3. **Every pair,** without the 3.24 rule.
4. **Noise ignored:** the average kept if the plain differences are taken as real, to show what the correction does.
5. **A worked example.** A team in 2009-2010 asks whether each effect is zero now, using its own cycle and the evidence curves of the five before. Reported: the share of pairs whose evidence reaches 20 with its own cycle alone and with allowances of 0%, 25%, 50% and 100% of the average earlier estimate, and the largest allowance at which each still does. This shows the method at work and tests nothing.

Anything else is exploratory and labelled so.

**Deviations.** Any change goes in a dated `AMENDMENT-YYYY-MM-DD.md` beside this file before the affected analysis is run.

**What will be shared.** A README with sources and download dates, the coefficients with their variances, and the summary. No table with one row per person is committed.

**What this can't show.** One survey team measured everything the same way, so change over time is a best case. These are associations, not causal effects. Laboratory equipment changed between some cycles, and that counts here as change over time, as it would for real studies. The share kept is the most any e-value could keep, with an allowance exactly as large as the shift. A real team has to guess the allowance, and will keep less.

## 8. Tests on made-up numbers

`simulate.py` and `test_code.py`, run before any data were opened.

**The usual evidence curve is not valid here.** It assumes a known standard error. A single NHANES cycle estimates its standard errors from about 15 degrees of freedom. In 10,000 made-up surveys with clusters, weights, skewed outcomes and no effect, the usual curve averaged 58 where it must average at most 1. A curve built on the t distribution averaged 0.97, and five surveys multiplied together ever reached 20 in 1.3% of cases (limit 5%). The plan uses that one. It is still approximate, because the estimates themselves are only roughly normal.

**The share kept comes out right, except near 100%.** From 80 made-up sets of 48 pairs for each row:

| True shifts | Truly kept | Average estimate | If noise is ignored | Called at least half | Called under half |
|---|---|---|---|---|---|
| None | 100% | 94% | 73% | 100% | 0% |
| All shrink by 15% | 72% | 72% | 65% | 100% | 0% |
| All shrink by 29% | 50% | 50% | 49% | 5% | 5% |
| All shrink by 50% | 25% | 25% | 27% | 0% | 100% |
| Vary around zero, SD 30% | 61% | 61% | 54% | 49% | 0% |
| Vary around zero, SD 60% | 39% | 38% | 37% | 0% | 44% |
| Half don't move, half move 60% | 58% | 54% | 46% | 5% | 2% |

The interval covered the truth in 91% to 98% of sets, not always 95%, and in only 24% when nothing moved, because the estimate can't go above 100%. So a small shift may be reported where there is none, by about 6 points. If the truth is between about 40% and 60%, the result will often be inconclusive.

**H4 needs precise effects.** With a typical effect 12 standard errors from zero, a drift of 15% of the effect per cycle was found in 100% of sets and a drift of 8% in 79%. With typical effects of 6 standard errors, 78% and 32%. If cycles differed with no build-up, it was wrongly called in 4% to 5%, and correctly ruled out in 87% to 95%.

These depend on how clear real effects are, which hasn't been looked at.

## 9. Work done before registration

- **NHANES.** Read: documentation pages for the blood count, cholesterol, HDL, glycohemoglobin, blood pressure and demographics files of all ten cycles, to check that every variable exists in every cycle, what it is called, and what changed in the laboratory. The pages list the range of values and how many people had one. No data file was opened, and no coefficient was computed.
- **The atlas in section 2** was read as an automated summary. The I² figures quoted there were seen before the hypotheses were written, and are why H1 points the way it does. Its released tables, which probably include the smoking pairs, were not opened, and will not be before this plan is merged.
- **The companion plan** was read in full, with its code, from its branch on 2026-12-22, at about the time it merged (15:11 UTC). Its analysis was run later the same day by another AI session. Its results are being held back until this plan merges, and the session that wrote this plan has not seen them. The file reader and the recoding of covariates are copied from it.
- **Another plan on NHANES, P-0007,** was run on 2026-12-22 by a separate AI session, on reference intervals for blood chemistry. Its results were not seen by the session that wrote this plan. It uses none of these outcomes.
- **General knowledge.** Some of these associations are well known, such as lower HDL with higher body mass index. None was looked up, and none was used to choose the pairs.
- **Changed while testing.** The rule for H4 first gave every pair the same weight. It missed most real drifts in simulations, so precise pairs now count for more. The evidence curve was changed for the reason in section 8.
- **Reworded as an applied study.** The first draft described this as part of a methods paper. The account owner asked for an applied study that adds no theory. Sections 1 and 2 and the last part of section 6 were rewritten. The data, measurements, hypotheses, decision rules and code didn't change.
- **Literature.** Every paper was read as an automated summary, some of only part of the text. No person has checked them.
