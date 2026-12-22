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

The study asks two things about kernels:

- **What has to be in one?** Compare what happens when every study shares a little or a lot.
- **What is lost when only some studies leave one?** Many findings never appear because they weren't significant. This publication bias distorts what the next team sees, whatever each study shares. The study measures its cost to the next team in two ways: questions that wrongly look answered, and real effects that the next study then misses.

The two meet in one comparison (H4): is a little from every study better than everything from the significant ones?

What makes the first question hard is that the next team rarely asks exactly the same question. They adjust for something else, study a narrower group, or measure the outcome on another scale. So each kernel is judged on four next questions, from the same to one that nobody planned for.

The question is about design, so it sits under P-0011. The answer is also something a scientist can give, so it bears on [P-0010](../../../priorities/P-0010.md).

## 2. What is already known

The question has been studied as two problems. Transfer learning asks how a study can borrow from earlier ones that differ from it. Distributed statistics asks what sites must send when the people can't be moved.

**Transfer learning: borrow, then correct.**

- Li S, Cai TT, Li H (2022). Transfer learning for high-dimensional linear regression: prediction, estimation and minimax optimality. *J R Stat Soc B* 84(1):149-173, doi 10.1111/rssb.12479. Fits the earlier data first, then uses the new study's own data to correct the difference. Borrowing helps only if the difference is small or simple enough.
- Chen A, Owen AB, Shi M (2015). Data enriched linear regression. *Electron J Stat* 9(1):1078-1112, doi 10.1214/15-EJS1027. Combines a small study with a large, possibly biased one. With at least 5 coefficients and enough people, the right mix beats using the small study alone, however large the bias. From the large study, the method uses only quantities that can be worked out from its cross-products.
- Chatterjee N, Chen YH, Maas P, Carroll RJ (2016). Constrained maximum likelihood estimation for model calibration using summary-level information from external big data sources. *J Am Stat Assoc* 111(513):107-117, doi 10.1080/01621459.2015.1123157. The large study shares only the coefficients of a smaller model, and the new study has its own people with more covariates. It can be badly biased if the two populations differ, unless a reference sample corrects for that.
- Kundu P, Tang R, Chatterjee N (2019). Generalized meta-analysis for multiple regression models across studies with disparate covariate information. *Biometrika* 106(3):567-585, doi 10.1093/biomet/asz030. Combines studies with different covariates, using a reference sample that has them all.

**Distributed statistics: what to send.**

- For linear models, sending sums instead of people is exact. This is not new and is not tested here. Li S, Cai T, Duan R (2023), Targeting underrepresented populations in precision medicine: a federated transfer learning approach, *Ann Appl Stat* 17(4):2970-2992, doi 10.1214/23-AOAS1747, share the cross-products XᵀX and Xᵀy in the linear case. Limpoco MAA, Faes C, Hens N, arXiv 2407.20796, show that means, covariances and sample sizes are enough for linear mixed models too.
- For other models, sites send slopes (and sometimes curvatures) of the likelihood at a starting value that everyone agrees on first. Jordan MI, Lee JD, Yang Y (2019), Communication-efficient distributed statistical inference, *J Am Stat Assoc* 114(526):668-681, arXiv 1605.07689. Duan R et al. (2020), *J Am Med Inform Assoc* 27(3):376-385, doi 10.1093/jamia/ocz199, do it in one exchange for logistic regression, close to the pooled answer but not identical.
- If every study fits the same main effect, combining the estimates is as efficient as pooling the raw data in large samples. Lin DY, Zeng D (2010), *Biometrika* 97(2):321-332, doi 10.1093/biomet/asq006.
- Studies that arrive one after another can be handled by keeping running summaries. Luo L, Song PXK (2020), *J R Stat Soc B* 82(1):69-97, doi 10.1111/rssb.12352. Wang C et al. (2018), Online updating method with new variables for big data streams, *Can J Stat* 46(1):123-146, doi 10.1002/cjs.11330, covers a variable that only later studies measured, by correcting the earlier summaries for bias.
- The least that must be sent has a theory. Zhang Y, Duchi J, Jordan MI, Wainwright MJ (2013), *NeurIPS* 26, give lower bounds on the communication needed to estimate a mean or a linear regression at the best possible rate. The target is fixed before anything is sent.
- A review: Gao Y et al. (2022). A review of distributed statistical inference. *Stat Theory Relat Fields* 6(2):89-99, arXiv 2304.06245. Names differences between sites as an open problem.

**Which summaries help most has been compared, for a different purpose.** Huang MY, Qin J, Huang CY, arXiv 2603.01378, compare three kinds of published means for sharpening the estimates of a study that already has its data. Covariate means within groups of the outcome helped most for continuous outcomes.

**A different adjustment is a known problem in meta-analysis.** Fibrinogen Studies Collaboration (2009). *Stat Med* 28(8):1218-1237, doi 10.1002/sim.3540. Only 14 of 31 cohorts had every confounder. Combines partly and fully adjusted estimates.

**Planning from earlier estimates goes wrong even when the question is the same.**

- van Zwet EW, Goodman SN (2022). How large should the next study be? *Stat Med* 41(16):3090-3101, doi 10.1002/sim.9406. After one result with p = 0.05, an exact repeat needs about 16 times the sample size for 80% power.
- Roloff V, Higgins JPT, Sutton AJ (2013). Planning future studies based on the conditional power of a meta-analysis. *Stat Med* 32(1):11-24, doi 10.1002/sim.5524. Sizes new studies by what they add to the pooled result.
- Anderson SF, Kelley K, Maxwell SE (2017). Sample-size planning for more accurate statistical power. *Psychol Sci* 28(11):1547-1562, doi 10.1177/0956797617723724. Earlier estimates taken at face value lead to studies that are too small, because of publication bias and chance. Gives a way to adjust a single earlier estimate.
- Murayama K, Usami S, Sakaki M (2022). Summary-statistics-based power analysis. *Psychol Methods*, doi 10.1037/met0000330. A way to size a new mixed-model study from summary statistics.
- Al Amer FM, Lin L (2025). Prediction performance of earlier studies for later studies in Cochrane reviews. *J Eval Clin Pract* 31(4):e70172, doi 10.1111/jep.70172 (a correction was published in 2026 and could not be read). Asks how often later trials agree with earlier ones, not how to size them.

**Published studies are a selected set.** Turner EH et al. (2008), *NEJM* 358(3):252-260, doi 10.1056/NEJMsa065779. Of 74 antidepressant studies registered with the FDA, 31% were never published, and the published effects were 32% larger.

**Small shareable results have been tried.** Nanopublications package one claim with its source. Kuhn T et al. (2018), arXiv 1809.06532, count more than 10 million, mostly from a few life science databases, with 41 distinct creator identifiers. A nanopublication need not hold the numbers a later study would need, and that paper reports no use in planning one.

**What is still open.** In the work above, the summaries serve a model that is known when they are made, or a new study that already has data to correct them with. A planner has neither: the question has changed since the summaries were made, and no one has been recruited. To our knowledge, nobody has measured how well each kind of shared result plans the next study in that position, or how often it makes an open question look answered. That rests on a targeted search, not a systematic review.

## 3. What is compared

### What the next team can work from

| Level | What is shared | How many numbers |
|---|---|---|
| **Verdict** | Direction, whether p < 0.05, and the sample size | 3 |
| **Estimate** | Coefficient, standard error and sample size, from the model that study ran | 3 |
| **Moments** | Sample size, means, and the covariance matrix of the outcome, the exposure and every covariate measured | 91 for 12 variables |
| **Raw data** | The people | all |

These four are what an earlier study could leave behind. A fifth option is for the new team to add something of its own:

- **Estimate plus pilot.** The new team recruits a small pilot with every covariate and fits both the old model and the new one in it. It then moves the published estimate by the difference between the two, and scales the variance v by their ratio. The two fits use the same people, so much of the noise cancels. This is the borrow-then-correct idea of transfer learning, and it is run for the "adjusted" question only. For "log" the two coefficients are in different units, and for "older" there is nothing to cancel against unless the pilot also recruits younger people.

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

### What publication bias costs when the question is the same

**Questions wrongly look answered.** If there is no effect, the question is the same, and only studies with p < 0.05 share anything, then even raw data mislead:

| Studies done | None is shared | Wrongly looks answered |
|---|---|---|
| 1 | 95% | 5% |
| 2 | 90% | 10% |
| 5 | 77% | 21% |
| 10 | 60% | 36% |
| 20 | 36% | 50% |

**Real effects are missed by the next study.** Significant results from small studies overstate the effect, so the next study is planned too small. With five earlier studies that share their estimates, and 10% misses intended:

| Power of each earlier study | Studies never shared | Missed next, everyone shares | Missed next, only significant studies share | Typical planned size, relative to need (everyone, significant only) |
|---|---|---|---|---|
| 10% | 90% | 37% | 84% | 0.51, 0.09 |
| 30% | 70% | 17% | 55% | 0.89, 0.32 |
| 50% | 50% | 13% | 35% | 0.98, 0.52 |
| 80% | 20% | 11% | 18% | 1.00, 0.80 |
| 95% | 5% | 11% | 12% | 1.00, 0.95 |

Both columns of misses cover the cases where at least one study was significant, so that both teams have something to plan from. The typical size is a median.

So the direction is known. The size depends on how strong real effects are for studies of realistic size, which theory can't say. That is what part B measures.

### A little from everyone, or everything from a few

When the next question adjusts for more, the two problems compete: estimates from everyone are biased by the missing covariates, and raw data from a few are biased by selection. With five studies and a correlation of 0.95 between the two versions of the test, theory has them level when the leftover bias is roughly 0.4 standard errors per study. Which side real questions fall on is H4.

### What a pilot can add

In the best case, the published estimate is exactly right for the old question. The share of real effects missed (10% intended) is then:

| Correlation between the two fits | Pilot of 5% of the study needed | 10% | 20% | 50% |
|---|---|---|---|---|
| 0.80 | 36% | 25% | 18% | 14% |
| 0.90 | 25% | 18% | 14% | 12% |
| 0.95 | 18% | 14% | 12% | 11% |
| 0.99 | 12% | 11% | 11% | 10% |
| No earlier estimate, pilot alone | 52% | 40% | 28% | 18% |

A small pilot can't plan a study by itself, but it might repair an estimate. It can't repair an estimate that was wrong for the old question too.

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

**The pilot.** For "adjusted", the estimate is also corrected with a pilot, as in section 3. Pilots are drawn from the later cycles, each from one cycle, by survey weight: 2,000 for each pair and size. The pilot's size is 10% of the study planned from the estimate alone, which is the only size the team knows at that point. The 10% follows a common guideline (Lackey and Wingate 1998, as cited by Hertzog 2008, *Res Nurs Health* 31:180-191, doi 10.1002/nur.20247). Hertzog warns that it can be too small for a pilot that has to provide estimates, so 5%, 20% and 50% are run too and all are shown. A pilot has at least 24 people, twice the number of coefficients. If a pilot can't fit both models, the estimate is used as it is. The pilot alone, without the earlier estimate, is shown for comparison. The pilot's people are not counted in the main study, and the total number of people used is reported.

**Primary outcome.** The share of real effects missed, averaged over pairs. Good enough means at most 20%.

**Secondary outcomes.** How far the missed share lands from exactly 10%, and the planned size relative to the size needed in the later cycles. Both count errors in either direction, with no cutoff.

Moments are not run separately. By section 4 they equal the raw data for "same" and "adjusted", and for "older" and "log" they can only give the whole-group, original-scale answer that the estimate already gives.

## 7. Part B: small studies, some never shared

Real studies are smaller, and many are never published. Here each earlier cycle is treated as a population, and one study of 200 people is drawn from each, with probability proportional to the survey weight. The five studies are drawn 2,000 times for each pair. Studies of 100 and 500 are also run, and all three sizes are reported.

**Who shares.** Either every study shares, or only those whose own result had p < 0.05.

**No effect.** For the "same" and "adjusted" questions, the exposure's effect is removed while everything else is kept. Each person's outcome is replaced by the value predicted from the question's covariates, plus the residual of another random person from the same cycle. So the exposure still goes along with income, smoking and the rest, as it really does, but adds nothing once they are adjusted for.

**Primary outcome.** How often the question wrongly looks answered, averaged over pairs. Good enough means at most 10%.

**What publication bias costs.** This is a main result, reported with 95% intervals. H6 tests one part of it. The same thing is shared, either by every study or only by the significant ones, and four numbers are compared:

1. the share of studies that nobody hears about, and how often none of the five is heard of;
2. how often a question with no effect wrongly looks answered;
3. with the real effects left in, how often the next study planned from what was shared misses the effect;
4. how large that next study is, relative to what was needed.

It is given for estimates and for raw data, and for "same" and "adjusted". Numbers 3 and 4 use the pairs that count in part A, and only the draws in which at least one study was significant, so that both ways have something to plan from. A plan in the wrong direction counts as a miss. Number 4 is the median over draws for each pair, then averaged over pairs. For numbers 2 to 4, the difference and the ratio between the two ways are both reported.

This is the extreme case. In practice some studies without a significant result are published, so the real cost lies somewhere between the two columns.

**Secondary outcomes.** How far the primary rate lands from exactly 5%, with no cutoff. With the real effects left in, how often the question looks answered.

There is no version of this for "older" or "log". Removing an effect in one age group but not the rest would create an extreme difference that nobody claims is typical.

## 8. Hypotheses and decision rules

- **H1 (the published estimate isn't enough when the adjustment changes).** In part A, for "adjusted", plans made from estimates miss more than 20% of real effects, and plans made from raw data, and so from moments, miss at most 20%.
- **H2 (it is enough when only the group or the scale changes).** In part A, plans made from estimates miss at most 20% for "older" and for "log". The two are judged separately.
- **H3 (it can also hide an open question).** In part B with studies of 200, for "adjusted" and with every study sharing, estimates make a question with no effect look answered more than 10% of the time.
- **H4 (a little from everyone beats everything from a few).** In part B with studies of 200, for "adjusted" with no effect, the question wrongly looks answered less often with estimates from every study than with raw data from the significant ones only.
- **H5 (a small pilot repairs the estimate).** In part A, for "adjusted", plans made from the estimate plus a 10% pilot miss at most 20% of real effects.
- **H6 (publication bias at least doubles the effects missed).** In part B with studies of 200, for "same" and with estimates shared, the next study misses at least twice as many real effects when only the significant studies share as when every study does.

Each average comes with a 95% interval from 10,000 bootstrap samples of blood tests, keeping each test's exposures together.

- **H1** is supported if the interval for estimates is wholly above 20% and the one for raw data wholly at or below it. It is contradicted if the interval for estimates is wholly at or below 20%. Otherwise it is inconclusive. In particular, if raw data also miss too often, the earlier period didn't carry over, and more sharing wouldn't have helped.
- **H2** is supported if the interval is wholly at or below 20%, contradicted if wholly above, otherwise inconclusive.
- **H3** is supported if the interval is wholly above 10%, contradicted if wholly at or below, otherwise inconclusive.
- **H4** uses the difference for each pair, raw data from the few minus estimates from everyone. It is supported if the interval for the average is wholly above zero, contradicted if wholly below, otherwise inconclusive.
- **H5** is supported if the interval is wholly at or below 20%, contradicted if wholly above, otherwise inconclusive. If H1 is contradicted, the estimate needed no repair, and H5 is reported with that said.
- **H6** uses the ratio of two averages over pairs: the share missed when only significant studies share, divided by the share missed when every study does. The pairs and draws are those of number 3 in section 7. Both averages are taken again in each bootstrap sample, and the ratio with them. H6 is supported if the interval for the ratio is wholly at or above 2, contradicted if wholly below, otherwise inconclusive. It needs at least 5 blood tests with such pairs, or it can't be tested.

A hypothesis from part A needs clear effects in at least 5 blood tests, or it can't be tested. H1 is the main result. No correction is made for the six, and all are reported.

**These are not blind guesses.** Theory says that a biased estimate can only push H3's rate up, but not whether it passes 10%. For H1 it says that the estimate is wrong, but not by how much, or whether it overstates or understates the effect. H2, H4 and H5 could go either way. For H6, theory already says that publication bias makes the next study miss more. Whether it doubles the misses depends on how strong real effects are: in the table in section 4 it does when earlier studies have 50% power or less, and doesn't at 80% or more.

**The answer to the question** will be a table like the one in section 4, with a measured error in each cell that theory leaves open, and one sentence of advice for each next question: the smallest level that is good enough. Beside it will stand what publication bias costs, since a good kernel helps only if it is left behind. If H1 holds, the advice is that every analysis should leave its means and covariance matrix behind, for every covariate it measured and not only those in its model. If H1 is contradicted, a coefficient, a standard error and a sample size are enough, and what matters is that every study shares them. If H1 and H5 both hold, there are two ways to handle a new adjustment: earlier teams share more, or the new team runs a pilot. The people each costs are reported side by side.

## 9. Secondary analyses, checks and deviations

1. **The other way round:** part A with 2009-2018 as the earlier studies and 1999-2008 as the next.
2. **The verdict level** in part B.
3. **By exposure,** since one could drive the averages.
4. **Study sizes** of 100 and 500 in part B, including for the cost of publication bias.
5. **Pilots** of 5%, 20% and 50%, the pilot alone, and how often the smallest size applied.

Anything else is exploratory and labelled so.

**Code.** `code/shared.py` holds the levels and the planning rule, `nhanes.py` builds the table, `analysis.py` runs both parts and the decision rules, and `run.py` runs everything. `test_code.py` checks them on made-up numbers: moments against a raw-data fit, the planning formula against its own power, the missed share against simulated tests, the pilots against direct draws, the removed effect against a 5% error rate, the file reader against files it writes, and the decision rules against an example worked out by hand.

**Order after merging.** Raw data shared by everyone must wrongly look answered about 5% of the time in part B. That average is reported before anything else. If it is above 10%, the usual test fails on these data by the plan's own rule, and H3 and H4 are reported as descriptions only.

**Deviations.** Any change goes in a dated `AMENDMENT-YYYY-MM-DD.md` beside this file before the affected analysis is run.

**What will be shared.** In this folder, after this file is merged and locked: a README with sources and download dates, and summary tables by blood test, exposure, question and level. No table with one row per person is committed.

**What this can't show.** It covers linear models with a handful of covariates in one survey. It can't say how often real teams change the question, whether they would share a kernel if asked, or what happens when studies measure the same thing differently. Yes-or-no and survival outcomes are the natural next step. No small set of sums is exact there, and the usual substitute, slopes and curvatures at an agreed starting value (section 2), has to be made for a model chosen in advance.

## 10. Work done before registration

- **NHANES.** Read: documentation pages for the 40 files, to check that every variable exists in every cycle, how age, education and smoking are coded, and the creatinine corrections. These pages list how many people gave each answer. No data file was opened, and no coefficient was computed.
- **Earlier use of the same survey.** The plan for P-0007 uses the biochemistry files from 2013-2014 onwards, and a separate AI session ran it on 2026-12-22. It computed healthy reference intervals and the share of people outside them, by sex. As that session described its work, it didn't relate any blood test to body mass index, smoking or income. Its results were not seen by the AI session that wrote this plan.
- **General knowledge.** Some of these associations are well known, such as higher uric acid with higher body mass index. None was looked up, and none was used to choose the pairs.
- **P-0005.** Its finished manuscript was read. It found that only 30% of sampled trial pairs that shared registry terms asked the same question, which is one reason this plan tests changed questions. None of its data are used.
- **Theory.** All numbers in section 4 were computed before registration, with `code/theory.py`.
- **Tests on made-up numbers.** The code was run on made-up tables the size of NHANES or smaller. Their results say nothing about real blood tests.
- **Also considered.** Planning rules tested on sequences of real trials from Cochrane reviews, which would ask how to use estimates rather than what to share. The data host couldn't be reached and its terms weren't read. The 12 trial sequences used in P-0005 were judged too few, and their results have been seen.
- **Background rewritten.** On 2026-12-22, after reading the first draft, the account owner asked for the background to come from transfer learning and distributed statistics. Section 2 was rewritten. The data, the hypotheses and the decision rules didn't change.
- **Pilot and publication bias.** Later the same day, the account owner agreed to add the pilot (H5) and asked for more weight on what is lost with publication bias, which became a main reported result. After seeing that version and the theory in section 4, the account owner agreed to test part of it as H6. H1 to H4 didn't change. While doing this, the code for part B was corrected so that a plan in the wrong direction counts as a miss, as in part A. No data had been opened.
- **Literature.** No paper was read in full by a person or directly by the AI session. How each was read:
  - *Automated summary of the full text, or of most of it for the longest papers:* Li, Cai and Li; Li, Cai and Duan; Chen, Owen and Shi (arXiv version); Chatterjee; Kundu; Jordan (arXiv version); Duan; Lin and Zeng; Limpoco; Gao; Huang; Fibrinogen; van Zwet; Roloff; Al Amer; Kuhn; Hertzog.
  - *Automated summary of the abstract only:* Zhang; Luo and Song; Wang; Anderson; Turner.
  - *Not read:* Lackey and Wingate (1998), cited through Hertzog; Murayama, known only from its title and library records; and Hedges and Olkin (1980, *Psychol Bull* 88(2):359-369), whose vote-counting rule is written out in the code.
  - *Found but couldn't be opened:* a paper on Bayesian transfer learning (arXiv 2412.02986), which may also use summary statistics.
