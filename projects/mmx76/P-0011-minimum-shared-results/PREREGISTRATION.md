# Pre-registration: What is the least a study can share so that the next one does as well as if it had the raw data?

**DRAFT for review. Not registered until it is merged, and this line is removed first.**

Question: [P-0011](../../../priorities/P-0011.md), "How should existing studies be incorporated into the design of future studies?"

Written by: AI (drafted by Claude for the account that opens the pull request). No person has run any part of this plan yet.

Status of the data: no NHANES data file has been opened for this plan, and no result it tests has been looked at. The numbers in section 4 come from probability theory alone (`code/theory.py`). The code was written first and tested on made-up numbers. Section 10 lists everything looked at before registration.

## 1. What the question means here

A new study can use earlier ones only through what they left behind. Usually that is a published estimate, and only if the study was published. Raw data would be better, but is often too private or too costly to share.

This study looks for the smallest set of results between those two. Call it a study's **kernel**. It is small enough that every analysis could leave one behind, whether or not it was published.

A kernel has two jobs:

1. **Avoid repeating work.** If the earlier studies already answer the new question, the next team should be able to tell.
2. **Build on it.** If they don't, the next team should be able to plan a study of the right size.

A kernel is **good enough** for a job if the error it leads to is at most twice the error intended:

- a next study planned to miss a real effect 10% of the time misses it at most 20% of the time;
- a question with no effect, which should look answered 5% of the time, looks answered at most 10% of the time.

What makes this hard is that the next team rarely asks exactly the same question. They adjust for something else, study a narrower group, or measure the outcome on another scale. So each kernel is judged on four next questions, from the same to one that nobody planned for.

The question is about design, so it sits under P-0011. The answer is also something a scientist can give, so it bears on [P-0010](../../../priorities/P-0010.md).

## 2. What is already known

**Sharing sums instead of people is exact for linear models.** This is not new and is not tested here.

- Chen AA et al. (2022). Privacy-preserving harmonization via distributed ComBat. *NeuroImage* 248:118822, doi 10.1016/j.neuroimage.2021.118822. Each site sends its covariate cross-products (WᵀW and Wᵀy), and in a second round its sum of squared residuals. The harmonized data equal those from pooled ComBat, up to rounding error.
- Limpoco MAA, Faes C, Hens N. Linear mixed modelling of federated data when only the mean, covariance, and sample size are available. arXiv 2407.20796. Shows the same for linear and linear mixed models, with one round of sharing.
- Lin DY, Zeng D (2010). On the relative efficiency of using summary statistics versus individual-level data in meta-analysis. *Biometrika* 97(2):321-332, doi 10.1093/biomet/asq006. If every study fits the same main effect, combining the estimates is as efficient as pooling the raw data in large samples.

**Different covariates break the published estimate.**

- Fibrinogen Studies Collaboration (2009). Systematically missing confounders in individual participant data meta-analysis of observational cohort studies. *Stat Med* 28(8):1218-1237, doi 10.1002/sim.3540. Only 14 of 31 cohorts had every confounder. Combines partly and fully adjusted estimates.
- Kundu P, Tang R, Chatterjee N (2019). Generalized meta-analysis for multiple regression models across studies with disparate covariate information. *Biometrika* 106(3):567-585, doi 10.1093/biomet/asz030. Repairs the problem with a reference sample that has every covariate.

**Planning from earlier estimates goes wrong even when the question is the same.**

- van Zwet EW, Goodman SN (2022). How large should the next study be? *Stat Med* 41(16):3090-3101, doi 10.1002/sim.9406. After one result with p = 0.05, an exact repeat needs about 16 times the sample size for 80% power.
- Roloff V, Higgins JPT, Sutton AJ (2013). Planning future studies based on the conditional power of a meta-analysis. *Stat Med* 32(1):11-24, doi 10.1002/sim.5524. Sizes new studies by what they add to the pooled result.
- Al Amer FM, Lin L (2025). Prediction performance of earlier studies for later studies in Cochrane reviews. *J Eval Clin Pract* 31(4):e70172, doi 10.1111/jep.70172 (a correction was published in 2026 and could not be read). Asks how often later trials agree with earlier ones, not how to size them.

**Published studies are a selected set.** Turner EH et al. (2008), *NEJM* 358(3):252-260, doi 10.1056/NEJMsa065779. Of 74 antidepressant studies registered with the FDA, 31% were never published, and the published effects were 32% larger.

**Small shareable results have been tried.** Nanopublications package one claim with its source. Kuhn T et al. (2018), arXiv 1809.06532, count more than 10 million, mostly from a few life science databases, with 41 distinct creator identifiers. A nanopublication need not hold the numbers a later study would need, and that paper reports no use in planning one.

To our knowledge, nobody has measured how much a study must share for the next study to be designed well when its question has changed. That rests on a targeted search, not a systematic review.

## 3. What is compared

### Four things an earlier study could leave behind

| Level | What is shared | How many numbers |
|---|---|---|
| **Verdict** | Direction, whether p < 0.05, and the sample size | 3 |
| **Estimate** | Coefficient, standard error and sample size, from the model that study ran | 3 |
| **Moments** | Sample size, means, and the covariance matrix of the outcome, the exposure and every covariate measured | 91 for 12 variables |
| **Raw data** | The people | all |

Each study shares its own. Nothing is averaged across studies first, so differences between studies stay visible.

### Four next questions

Every earlier study regressed a blood test on an exposure, adjusting for age and sex. The next study asks for one of:

1. **Same.** The same model.
2. **Adjusted.** The same, also adjusting for race and ethnicity, education, income, smoking and body mass index (leaving out whichever is the exposure).
3. **Older.** The same model, in people aged 60 and over.
4. **Log.** The same model, with the outcome on a log scale.

All are associations in a survey. None is a claim about cause.

### What the next team does with it

- **To see whether the question is answered,** it pools what was shared and checks whether p < 0.05. With estimates it uses inverse-variance weights. With moments it adds the covariance matrices and refits. With verdicts it uses the most likely effect given the counts of significant and non-significant studies (vote counting, after Hedges and Olkin 1980).
- **To plan a study,** it takes the pooled effect at face value and finds the size for 90% power at a two-sided 5%:

$$
n = \frac{(1.960 + 1.282)^2 v}{\hat\beta^2}
$$

where v is the variance that one person contributes to the coefficient (n times the squared standard error).

If the shared results can't be refitted to the new question, the team uses the closest answer it has. That is what teams do with a published estimate now.

## 4. What theory settles

This part is mathematics, not a hypothesis.

### Where each level equals the raw data

A linear model depends on the data only through the sample size, means and covariances of the variables in it. Adding the within-study covariance matrices of K studies therefore gives exactly the raw-data fit with one intercept per study:

$$
\hat\beta = \left(\sum_k n_k S_{k,xx}\right)^{-1} \sum_k n_k S_{k,xy}
$$

The standard error follows in the same way. So:

| Next question | Verdict | Estimate | Moments | Moments for each age group |
|---|---|---|---|---|
| Same | loses information | equal in large samples | **exact** | exact |
| Adjusted, covariates measured and shared | loses information | **not equal: H1 and H3** | **exact** | exact |
| Older, if 60 and over is one of the groups | loses information | **not equal: H2** | not equal, and gives the same answer as the estimate | **exact** |
| Log | loses information | **not equal: H2** | not equal, and gives the same answer as the estimate | not equal |
| A covariate nobody measured | nothing helps | nothing helps | nothing helps | nothing helps |

Each step up the table buys one more kind of question. What theory can't say is how much the cheaper level costs in practice, which depends on real data. That is what is tested.

Three limits follow from the same algebra. Moments give the usual standard error, but not one that allows for unequal spread. They say nothing new about curves or interactions unless those terms were included when the matrix was made. And in a small group with many variables they come close to revealing individuals, so splitting by group has a privacy cost: with 200 people, three age groups hold about 67 each.

**Differences between studies are not a reason to need raw data.** They harm pooled raw data in the same way. Moments kept by study show how any linear coefficient varies between studies as well as raw data do.

### How wrong a number can be

If the effect used for planning is R times the one the next study really has:

| R | Size, relative to what was needed | Real effect missed (10% intended) |
|---|---|---|
| 0.5 | 4.00 | 0.0% |
| 0.75 | 1.78 | 0.9% |
| 1 | 1.00 | 10.0% |
| 1.1 | 0.83 | 16.2% |
| **1.16** | **0.75** | **20.0%** |
| 1.25 | 0.64 | 26.3% |
| 1.5 | 0.44 | 42.0% |
| 2 | 0.25 | 63.3% |

Overstating the effect by 16% is enough to double the misses. Understating it wastes people instead.

### More studies make a biased kernel worse

Suppose the adjusted effect is zero, but the shared estimate still has a small partial correlation because of the covariates left out. The chance that the question wrongly looks answered grows with the total number of people:

| Leftover correlation | 500 people | 1,000 | 2,000 | 5,000 | 20,000 |
|---|---|---|---|---|---|
| 0.02 | 7% | 10% | 15% | 29% | 81% |
| 0.05 | 20% | 35% | 61% | 94% | 100% |
| 0.10 | 61% | 89% | 99% | 100% | 100% |

It doubles once the bias reaches 0.65 standard errors. So sharing estimates more widely doesn't fix this by itself.

### Sharing only significant results

If there is no effect, the question is the same, and only studies with p < 0.05 share anything, then even raw data mislead:

| Studies done | None is shared | Wrongly looks answered |
|---|---|---|
| 1 | 95% | 5% |
| 2 | 90% | 10% |
| 5 | 77% | 21% |
| 10 | 60% | 36% |
| 20 | 36% | 50% |

When the next question adjusts for more, the two problems compete: estimates from everyone are biased by the missing covariates, and raw data from a few are biased by selection. With five studies and a correlation of 0.95 between the two versions of the test, theory has them level when the leftover bias is roughly 0.4 standard errors per study. Which side real questions fall on is H4.

## 5. Data

| Source | In `datasets/`? | Access and terms | Use |
|---|---|---|---|
| NHANES, ten cycles from 1999-2000 to 2017-2018: demographics, standard biochemistry profile, body measures and smoking questionnaire | Not on the restricted list or the no-AI list | Public files, no account. The data user agreement says to "use the data in this dataset for statistical reporting and analysis only", and forbids identifying anyone or linking to identifiable data. It doesn't mention AI tools | All analyses |

NHANES suits this because it is a real sequence of studies. Each cycle is a new national sample with the same measures, so the five cycles from 1999 to 2008 serve as **earlier studies** and the five from 2009 to 2018 as the **next** ones. The raw data exist for all of them, so every level can be compared with the best possible one. And things really changed in between, including laboratories.

It has a limit too: one survey team measured everything the same way. Studies by separate teams differ more, so these results are a best case for every level.

**People.** Adults aged 20 to 79 who were examined and weren't pregnant (RIDEXPRG = 1 is left out). Ages above that range are left out because the oldest are recorded as 80 or 85, depending on the cycle. For each blood test and exposure, everyone has complete data on every variable, so the four questions use the same people. Values of zero or below are left out, because of the log.

**Outcomes (18).** ALT, albumin, alkaline phosphatase, AST, bicarbonate, blood urea nitrogen, total calcium, chloride, creatinine, GGT, iron, LDH, phosphorus, potassium, sodium, total bilirubin, total protein and uric acid. These are the blood tests of the companion plan [P-0007](../P-0007-verify-reference-interval/PREREGISTRATION.md), without creatine phosphokinase, which has no result before 2011. Creatinine is corrected in 1999-2000 and 2005-2006 with the equations in the NHANES documentation. Nothing else is converted.

**Exposures (3).** Body mass index, current smoking (now smokes every day or some days) and family income relative to the poverty line. That gives 54 **pairs** of a blood test and an exposure.

**Covariates.** Age, sex, race and ethnicity (five groups), education (less than high school, high school, more), and the two exposures not under study.

**Weights.** Examination weights, so that each cycle stands for the national population.

No data are committed, only code and summary tables.

## 6. Part A: enough earlier data, too little detail

Here the earlier studies are the five full cycles, roughly 4,000 people each by the published answer counts. With that many, chance matters little, and what goes wrong is due to what was left out.

For each pair and each question:

1. Plan the next study from the pooled **estimate**, and from the **raw data**.
2. Work out how often a study of that size would miss the effect in the later cycles. This uses the coefficient in 2009-2018 for that question, with a separate intercept for each cycle, and is computed, not simulated. The calculation allows for unequal spread, which makes the usual test miss more or less often than it claims.
3. If the plan points in the wrong direction, count the effect as missed.

A pair counts for a question if the later cycles show the effect clearly: at least 3.24 standard errors from zero. That is where the later cycles themselves would have 90% power, so it uses the same standard as the plan. Standard errors use the effective sample size after weighting, but don't allow for the clustered survey design.

**Primary outcome.** The share of real effects missed, averaged over pairs. Good enough means at most 20%.

**Secondary outcomes.** How far the missed share lands from exactly 10%, and the planned size relative to the size needed in the later cycles. Both count errors in either direction, with no cutoff.

Moments are not run separately. By section 4 they equal the raw data for "same" and "adjusted", and for "older" and "log" they can only give the whole-group, original-scale answer that the estimate already gives.

## 7. Part B: small studies, some never shared

Real studies are smaller, and many are never published. Here each earlier cycle is treated as a population, and one study of 200 people is drawn from each, with probability proportional to the survey weight. The five studies are drawn 2,000 times for each pair. Studies of 100 and 500 are also run, and all three sizes are reported.

**Who shares.** Either every study shares, or only those whose own result had p < 0.05.

**No effect.** For the "same" and "adjusted" questions, the exposure's effect is removed while everything else is kept. Each person's outcome is replaced by the value predicted from the question's covariates, plus the residual of another random person from the same cycle. So the exposure still goes along with income, smoking and the rest, as it really does, but adds nothing once they are adjusted for.

**Primary outcome.** How often the question wrongly looks answered, averaged over pairs. Good enough means at most 10%.

**Secondary outcomes.** How far that rate lands from exactly 5%, with no cutoff. With the real effects left in, how often the question looks answered, and how often the next study planned from what was shared would miss.

There is no version of this for "older" or "log". Removing an effect in one age group but not the rest would create an extreme difference that nobody claims is typical.

## 8. Hypotheses and decision rules

- **H1 (the published estimate isn't enough when the adjustment changes).** In part A, for "adjusted", plans made from estimates miss more than 20% of real effects, and plans made from raw data, and so from moments, miss at most 20%.
- **H2 (it is enough when only the group or the scale changes).** In part A, plans made from estimates miss at most 20% for "older" and for "log". The two are judged separately.
- **H3 (it can also hide an open question).** In part B with studies of 200, for "adjusted" and with every study sharing, estimates make a question with no effect look answered more than 10% of the time.
- **H4 (a little from everyone beats everything from a few).** In part B with studies of 200, for "adjusted" with no effect, the question wrongly looks answered less often with estimates from every study than with raw data from the significant ones only.

Each average comes with a 95% interval from 10,000 bootstrap samples of blood tests, keeping each test's exposures together.

- **H1** is supported if the interval for estimates is wholly above 20% and the one for raw data wholly at or below it. It is contradicted if the interval for estimates is wholly at or below 20%. Otherwise it is inconclusive. In particular, if raw data also miss too often, the earlier period didn't carry over, and more sharing wouldn't have helped.
- **H2** is supported if the interval is wholly at or below 20%, contradicted if wholly above, otherwise inconclusive.
- **H3** is supported if the interval is wholly above 10%, contradicted if wholly at or below, otherwise inconclusive.
- **H4** uses the difference for each pair, raw data from the few minus estimates from everyone. It is supported if the interval for the average is wholly above zero, contradicted if wholly below, otherwise inconclusive.

A hypothesis from part A needs clear effects in at least 5 blood tests, or it can't be tested. H1 is the main result. No correction is made for the four, and all are reported.

**These are not blind guesses.** Theory says that a biased estimate can only push H3's rate up, but not whether it passes 10%. For H1 it says that the estimate is wrong, but not by how much, or whether it overstates or understates the effect. H2 and H4 could go either way.

**The answer to the question** will be a table like the one in section 4, with a measured error in each cell that theory leaves open, and one sentence of advice for each next question: the smallest level that is good enough. If H1 holds, the advice is that every analysis should leave its means and covariance matrix behind, for every covariate it measured and not only those in its model. If H1 is contradicted, a coefficient, a standard error and a sample size are enough, and what matters is that every study shares them.

## 9. Secondary analyses, checks and deviations

1. **The other way round:** part A with 2009-2018 as the earlier studies and 1999-2008 as the next.
2. **The verdict level** in part B.
3. **Moments from significant studies only,** and estimates from significant studies only, in part B.
4. **By exposure,** since one could drive the averages.
5. **Study sizes** of 100 and 500 in part B.

Anything else is exploratory and labelled so.

**Code.** `code/shared.py` holds the levels and the planning rule, `nhanes.py` builds the table, `analysis.py` runs both parts and the decision rules, and `run.py` runs everything. `test_code.py` checks them on made-up numbers: moments against a raw-data fit, the planning formula against its own power, the missed share against simulated tests, the removed effect against a 5% error rate, the file reader against files it writes, and the decision rules against an example worked out by hand.

**Order after merging.** Raw data shared by everyone must wrongly look answered about 5% of the time in part B. That average is reported before anything else. If it is above 10%, the usual test fails on these data by the plan's own rule, and H3 and H4 are reported as descriptions only.

**Deviations.** Any change goes in a dated `AMENDMENT-YYYY-MM-DD.md` beside this file before the affected analysis is run.

**What will be shared.** In this folder, after this file is merged and locked: a README with sources and download dates, and summary tables by blood test, exposure, question and level. No table with one row per person is committed.

**What this can't show.** It covers linear models with a handful of covariates in one survey. It can't say how often real teams change the question, whether they would share a kernel if asked, or what happens when studies measure the same thing differently. Yes-or-no and survival outcomes, where no small set of sums is exact, are the natural next step.

## 10. Work done before registration

- **NHANES.** Read: documentation pages for the 40 files, to check that every variable exists in every cycle, how age, education and smoking are coded, and the creatinine corrections. These pages list how many people gave each answer. No data file was opened, and no coefficient was computed.
- **Earlier use of the same survey.** The plan for P-0007 uses the biochemistry files from 2013-2014 onwards, and a separate AI session ran it on 2026-12-22. It computed healthy reference intervals and the share of people outside them, by sex. As that session described its work, it didn't relate any blood test to body mass index, smoking or income. Its results were not seen by the AI session that wrote this plan.
- **General knowledge.** Some of these associations are well known, such as higher uric acid with higher body mass index. None was looked up, and none was used to choose the pairs.
- **P-0005.** Its finished manuscript was read. It found that only 30% of sampled trial pairs that shared registry terms asked the same question, which is one reason this plan tests changed questions. None of its data are used.
- **Theory.** All numbers in section 4 were computed before registration, with `code/theory.py`.
- **Tests on made-up numbers.** The code was run on made-up tables the size of NHANES or smaller. Their results say nothing about real blood tests.
- **Also considered.** Planning rules tested on sequences of real trials from Cochrane reviews, which would ask how to use estimates rather than what to share. The data host couldn't be reached and its terms weren't read. The 12 trial sequences used in P-0005 were judged too few, and their results have been seen.
- **Literature.** The Distributed ComBat, Lin and Zeng, Kundu, Fibrinogen, van Zwet, Al Amer, Limpoco and Kuhn papers were read through an automated summary of their full text, Roloff the same way, and Turner as an abstract. Hedges and Olkin (1980, *Psychol Bull* 88(2):359-369) was not read; the vote-counting rule is written out in the code.
