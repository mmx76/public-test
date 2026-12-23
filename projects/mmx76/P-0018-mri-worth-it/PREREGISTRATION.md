# Pre-registration: For a given budget and fixed outcome, what data should be collected to maximally explain the outcome?

Question: [P-0018](../../../priorities/P-0018.md), "For a given budget and fixed outcome, what data should be collected to maximally explain the outcome?"

Written by: AI (drafted by Claude). A human contributor, who stays anonymous, chose the question and approved the direction. The two sections after "In short" say what came from each.

Contributor: mmx76

Status of the data: people and variables have been counted. No measure has been related to any outcome. Section 8 lists everything looked at.

## In short

**Is an MRI worth it, or would the same money on cheap tests and more people explain more of the outcome?**

A scan adds information about each person, but it raises the cost of a person by about 70%. So a study that scans everyone has fewer people, and fewer people means a noisier model.

Both effects can be put on one scale. For any budget and price list there is a **break-even share**: the smallest part of the still unexplained variation that a scan must explain to be worth buying. Below it, skip the scan and recruit more people.

We measure what a scan really adds in two open studies, and compare it with the break-even share.

- **Intelligence test scores** in healthy young adults. This is the test.
- **Disability after a stroke.** Here a scan is already known to help. This checks that the method can say yes.

Two predictions, both about intelligence:

1. **Small studies ($100,000) should skip the scan.** The same money explains more when it buys more people.
2. **Large studies ($1,000,000) should scan.** They already have enough people, so the scan is the better buy.

If both hold, small studies like these would do better to put the scan money into more people. Either prediction can fail. "Skip the scan" and "the scan is worth it" are both possible answers, though not equally easy to reach at both budgets (section 6).

## What came from the human contributor

- **The choice of question.** They asked what to pre-register next, turned down two other ideas (noticing a scanner change, and AI agents that find things that aren't there), and picked this one.
- **A yes to this version of it:** whether an MRI is worth it, or whether the same money on cheaper tests would explain more.
- **Data nobody here had analyzed.** They wanted fewer papers built on data already looked at. That ruled out several datasets with earlier results.
- **These two sections,** first asked for in another plan.

## What came from AI

- **The MRI version of the question,** which the contributor then approved.
- **The design.** The break-even share, the outcomes, the measures, the prices, both budgets and the stroke check (sections 2 to 5).
- **The predictions,** the lines, and what counts as supported or contradicted (section 5).
- **The data.** The search and the choice of both datasets (section 3).
- **The checks.** The simulations, and a review by a second AI agent that made the first prediction harder to support (sections 6 and 8).
- **The literature search, the code and the text.**

No human check of the numbers or the code is on record yet.

## 1. What is already known

**Accuracy has been compared. Money has not.**

- **Simple facts often beat fMRI.** In UK Biobank, age, sex and head size predicted behavior better than resting-state fMRI (Omidvarnia et al. 2024). Head size itself came from the scan, and adding fMRI sometimes helped. In the same resource, education was the best predictor of fluid intelligence, and brain images added a small but real gain (Dadi et al. 2021). Neither study asked what the gain costs.
- **Scan time against people.** For fMRI, scans of about 30 minutes give the most accuracy per dollar (Ooi et al. 2025). That study compares longer scans with more scans. It never compares scanning with not scanning, and it has no cheap measures.
- **Measures against people.** Economists have solved this trade-off for randomized trials, by choosing survey questions and sample size together under one budget (Carneiro et al. 2020). Their examples have no imaging.
- **More people against more predictors.** Formulas exist for how well a model will do in new people (Tipton 2026 is the latest). They don't include prices. Work on two-phase sampling asks who should get a costly measure, but we found none that applies it to this choice.

We found no study that asks whether a dollar spent on MRI explains more than a dollar spent on people or on cheaper tests. This rests on a targeted search, not a systematic review.

## 2. The break-even share

**What "explain" means.** We use $R^2$ in new people: the share of the variation in the outcome that a model built on the study would explain in people it has not seen.

**What fewer people cost.** Take a regression fitted on a study. Its average squared error in new people is larger than that of a perfect model by the factor

$$
k(n, p) = \frac{(n + 1)(n - 2)}{n (n - p - 2)}
$$

where

- $n$ is the number of people in the study, and
- $p$ is the number of predictors.

This is a standard result, exact for normally distributed predictors.

**What the scan adds.** Its share of the variation that the cheap measures leave unexplained is the partial $R^2$,

$$
s = \frac{R^2_{\mathrm{both}} - R^2_{\mathrm{cheap}}}{1 - R^2_{\mathrm{cheap}}}
$$

where

- $R^2_{\mathrm{cheap}}$ is the share of the outcome explained by the cheap measures alone, and
- $R^2_{\mathrm{both}}$ is the share explained by the cheap measures and the scan together, each for a perfect model.

**When the scan is worth it.** One budget can pay for either of two studies. Study A gives everyone the cheap measures. Study B adds a scan, so it has fewer people. Study B explains more when

$$
s > 1 - \frac{k(n_A, p)}{k(n_B, p + q)}
$$

where

- $n_A$ and $n_B$ are the numbers of people that the budget pays for in study A and study B,
- $p$ is the number of cheap measures, and
- $q$ is the number of measures from the scan.

The left side doesn't depend on the budget. The right side is the break-even share. It depends on the prices, the budget, the number of measures and how the model is fitted.

**Prices.** Each has a source, and each is varied.

| | Main value | Range | Where it comes from |
|---|---|---|---|
| **A person** | $450 | $100 to $1,000 | $409 is the median cost of recruiting one patient in a review of trials, where it ran from $41 to $6,990 (Speich et al. 2018). We add 1.5 hours of a research assistant at the US median wage of $27.11. Ooi et al. (2025) use $500 and $1,000. |
| **A scan** | $325 | $250 to $800 | Half an hour of 3T time at $650 an hour. The public prices of six US universities run from $500 to $800 an hour (Utah, Florida Atlantic, Kentucky, Wayne State, Iowa, Penn). The top of the range is a full hour at the highest price. |

The budget is the money for collecting data, not a whole grant. $100,000 and $1,000,000 are two of the budgets used by Ooi et al.

**The break-even share at the main prices,** for ordinary regression:

| Budget | People, no scan | People, with scan | Intelligence (12 cheap, 4 scan measures) | Stroke (3 cheap, 1 scan measure) |
|---|---|---|---|---|
| **$100,000** | 222 | 129 | **7.9%** | 2.1% |
| $250,000 | 555 | 322 | 3.0% | 0.8% |
| $500,000 | 1,111 | 645 | 1.5% | 0.4% |
| **$1,000,000** | 2,222 | 1,290 | **0.7%** | 0.2% |

So the line falls about as fast as the budget grows. Turned around, a scan that explains 2% of what is left starts to pay at about $370,000, and one that explains 4% at about $190,000.

Other prices move the line. Over the whole range it runs from 4.7% to 21.1% at $100,000, and from 0.5% to 1.8% at $1,000,000 (`code/simulated/break_even.tsv`).

**A better method lowers the line for small studies.** Ordinary regression struggles with 16 measures in 129 people. Ridge regression, which shrinks the coefficients, needs fewer people. In made-up studies it moved the $100,000 line from 7.9% to 5.8%, if the cheap measures explain a quarter of the outcome (4.2% to 6.6% if they explain 10% to 40%). At $1,000,000 it made no real difference. So in a small study, "skip" has to clear the lower line and "worth it" the higher one.

## 3. Data

| | People | Outcome | Cheap measures | From the scan |
|---|---|---|---|---|
| **AOMIC ID1000** (OpenNeuro ds003097) | 917 of 928 healthy adults aged 19 to 26, Amsterdam | Total score on the Intelligence Structure Test | Age, sex, education (3 levels), parents' income and education, body mass index, five personality scores (NEO-FFI), trait anxiety (STAI) | Total cortical surface area, mean cortical thickness, subcortical gray matter volume, white matter volume |
| **SOOP** (OpenNeuro ds004889) | 620 people with acute ischemic stroke, South Carolina | Modified Rankin score at discharge, 0 (no symptoms) to 6 (death) | Age, sex, stroke severity from a bedside exam (NIHSS) | Volume of the new stroke, on a log scale |

**Why intelligence.** It gives the scan a fair chance. Of the many traits that Ooi et al. predicted from fMRI, a cognitive score was predicted best. The link with brain volume is well established, at a correlation of about 0.24 (Pietschnig et al. 2015). That is 6% of the variation, before sex and education take their share. If a scan doesn't pay here, it is less likely to pay for a questionnaire score.

**Three choices favor the scan:**

- It is charged at the shortest slot, with no cost for staff, processing or failed scans.
- The study took three T1-weighted images of each person, which is more than most studies get in that slot.
- A short thinking test would be the obvious cheap rival. It is left out, because it would be too close to the outcome.

**One goes against it.** Twelve cheap measures raise the line. With six it would be 5.6% at $100,000. That is another reason for the lower line above.

**Terms.** Both are CC0, with no agreement and no required co-authors. OpenNeuro's documentation doesn't mention AI tools, and neither dataset's own files do. Neither is on this repository's restricted or no-AI list. OpenNeuro asks people who download from its website to accept a statement, and a person does that. No data are committed.

**Neither has been analyzed for this question,** here or in earlier work by this account, but section 8 has two caveats.

## 4. Sample and variables

**Who is included.** Everyone with the outcome, all cheap measures and all scan measures. Nobody is left out for an unusual value, unless the value is impossible.

- **AOMIC:** the authors had already removed people with unusable scans. Four of the 928 lack a score or a questionnaire. Seven more have a body mass index of 0, which can only mean that it is missing, so they are left out too.
- **SOOP:** 1,106 people have clinical data, 738 of them have a Rankin score, and 620 of those also have an outline of the new stroke.

**How measures enter.** Each is one straight line, with no interactions and no adjustment for head size. Sex is 0 or 1, and education is three groups.

- **AOMIC scan measures** come from the study's own FreeSurfer 6.0.1 tables: `WhiteSurfArea` summed over both hemispheres, `MeanThickness` averaged over them with those areas as weights, `SubCortGrayVol` and `CerebralWhiteMatterVol`.
- **The new stroke** is counted from the `desc-lesionAcute` outlines released with the data, which people drew by hand. It enters as $\log(1 + v)$, where $v$ is its volume in cubic centimeters and the logarithm is natural. An empty outline counts as 0.
- **SOOP ages** given as "89+" (16 of the 620) enter as 89, and the Rankin score is treated as a number.

**Left out on purpose.** AOMIC's questions on religion, sexual attraction and gender identity, race in SOOP, and the cause of stroke, which can come from the scan. AOMIC's motivation scales (BIS/BAS) are left out to keep the list short.

## 5. Hypotheses

The estimate is the adjusted version of $s$, the partial $R^2$ of the scan measures given all the cheap ones. Its 95% interval inverts the distribution of $R^2$ for normally distributed predictors, and section 6 checks it with skewed ones.

- **H1. A small study should skip the scan.** With $100,000, the scan's share of the leftover variation in intelligence is below the break-even share.
- **H2. A large study should scan.** With $1,000,000, that share is above the break-even share.

| | Supported if | Contradicted if | Otherwise |
|---|---|---|---|
| **H1** | the whole interval is below **5.8%** | the whole interval is above **7.9%** | unclear |
| **H2** | the whole interval is above **0.7%** | the whole interval is below **0.7%** | unclear |

The exact lines are 5.80%, 7.85% and 0.74%, as set in `code/`. Both predictions are reported, with no correction across them. If H1 is contradicted, H2 is supported too, because it is the same interval. When something is unclear, we say which budget is unsettled and give the range of budgets that the data allow.

**Check: stroke at $100,000.** The scan has to come out as worth it, with the whole interval above 2.1%. This is not a prediction. Another group has already shown in these patients that stroke volume improves prediction beyond age, sex and severity (Jin et al. 2026). If the check fails, the intelligence result is called provisional until we know why.

## 6. Can these fail?

We made up 1,000 studies of each dataset's size for each true share (924 and 620 people, the first counted before seven were dropped), with skewed, yes-or-no and rounded measures like the real ones (`code/simulated/`). The table shows how often each verdict comes out.

| Share the scan really explains | $100,000: skip / unclear / worth it | $1,000,000: skip / unclear / worth it |
|---|---|---|
| 0% | 100 / 0 / 0 | 28 / 72 / 0 |
| 1% | 99 / 2 / 0 | 1 / 93 / 7 |
| 2% | 87 / 13 / 0 | 0 / 65 / 36 |
| 3% | 54 / 46 / 0 | 0 / 25 / 75 |
| 4% | 24 / 77 / 0 | 0 / 9 / 91 |
| 6% | 2 / 98 / 0 | 0 / 0 / 100 |
| 8% | 0 / 97 / 3 | 0 / 0 / 100 |
| 12% | 0 / 43 / 57 | 0 / 0 / 100 |
| 15% | 0 / 4 / 96 | 0 / 0 / 100 |

- **H1 is a real test.** Earlier work points to a share under 6%, and 2% to 4% is a fair guess. There, "skip" comes out in 87% down to 24% of studies, and "unclear" in the rest. "Worth it" needs a share about twice what earlier work suggests.
- **H2 is lopsided.** 917 people are too few to show that a share is below 0.7%. If a scan adds nothing at all, H2 is contradicted in only 28% of studies. So "unclear" at $1,000,000 will mean that nobody can yet say the scan pays, and we will word it that way.
- **The stroke check** passes 85% of the time if stroke volume explains 7%, and 99% if it explains 10%.
- **The interval** held the true value in 93% to 98% of studies in every setting.

## 7. Reported as estimates, without a test

1. **The budget where a scan starts to pay,** with its interval, over the range of prices and for both outcomes. The interval has no upper end if the scan may add nothing.
2. **Forms or scan?** Start with what a person can state in a minute: age, sex, education, parents' background and body mass index. That person costs $425. Then add the questionnaires for $25 or the scan for $325. Which one explains more at the same budget?
3. **A richer scan.** Area and thickness of all 68 cortical regions and seven subcortical volumes, with ridge regression for both designs (measures standardized, one penalty for all, chosen by generalized cross-validation). We draw 129 scanned and 222 unscanned people 1,000 times, and test each model on the people not drawn. The same draws check the lines in section 2.
4. **Other people.** The nearest possible comparison in AOMIC's two smaller studies, with 208 and 224 people and Raven's matrices. They lack parents' background and trait anxiety and have two education groups, so the ordinary line at $100,000 is 6.7%.
5. **The stroke check again,** weighting for who has a Rankin score, given age, sex, severity and stroke volume. A third of patients have none, and the earlier paper found that they had smaller strokes.

Anything else is exploratory and labelled so.

**What this can't show.**

- *One kind of scan.* These are simple measures from a T1-weighted image. Functional or diffusion MRI may explain more, but it needs a longer slot and many more measures, and both raise the line.
- *One kind of person.* The adults are young, healthy and Dutch, and were scanned on one machine. Age hardly varies, so nothing here covers aging or dementia, where a scan may do better.
- *Scanning only some people.* We don't test it. It could be cheaper, though a first check on made-up people found no gain at $100,000.
- *Other reasons to scan.* This is only about explaining an outcome. A scan can be worth its price for finding where something happens, or how.

## 8. Code, checks, and what had been seen

**Code.** `code/breakeven.py` holds the formulas and `code/test_code.py` checks them. The error formula matched brute-force simulation in four settings, and the distribution of $R^2$ matched a separate calculation from Fisher's 1928 formula. The script that reads the real files is written and tested on made-up people, and first run on the real ones after this plan locks. After the results, the main numbers are computed again with separate code. Only summary tables are shared. Any change goes in a dated `AMENDMENT-YYYY-MM-DD.md` before the affected analysis is run.

**What had been seen before registration.**

- **AOMIC:** the documentation, the participant table and the FreeSurfer tables, taken from OpenNeuro's public storage and used only to list columns and count complete people. The age range and the number of men, women and people at each education level were printed. So were the lowest and highest values of the cheap measures, which is how the seven zeros were found. The scores were checked for missing values and zeros, no brain measure was summarized, and nothing was related to anything.
- **SOOP:** the documentation, the participant table and the list of outline files, used the same way. The number of men and women, the range of the severity score and the list of Rankin grades in use were printed. No outline was opened.
- **Published results on the same people.** A preprint relates brain volumes to the intelligence score in AOMIC (Dumoulin 2026). We read which data and measures it uses, and not its results, though its title says that white matter is related to cognition. The stroke result of Jin et al. was read, which is why stroke is a check and not a prediction.
- **Earlier use of the brain measures.** AOMIC's volumes were part of a larger pool of scans that this account used to study brain charts. Its test scores and questionnaires were not.
- **Simulations.** Section 6 came before the lines were fixed. It showed that H2 is hard to contradict. A second AI session checked the first draft and showed that H1 was too easy to support, so its line for "skip" was lowered from 7.9% to 5.8%.

## Sources

- Absher J et al. (2024). The stroke outcome optimization project: acute ischemic strokes from a comprehensive stroke center. *Scientific Data* 11:839, doi 10.1038/s41597-024-03667-5.
- Carneiro P, Lee S, Wilhelm D (2020). Optimal data collection for randomized control trials. *The Econometrics Journal* 23(1):1-31. arXiv 1603.03675.
- Dadi K et al. (2021). Population modeling with machine learning can enhance measures of mental health. *GigaScience* 10, doi 10.1093/gigascience/giab071.
- Dumoulin B (2026). Cerebellum-white-matter proportionality is associated with cognition but not explained by lobular anatomy. Research Square preprint rs-11566084.
- Jin S et al. (2026). Infarct-volume prognostic value depends on outcome ascertainment and validation design in public stroke MRI datasets. *European Journal of Radiology* 205:113200, doi 10.1016/j.ejrad.2026.113200.
- Omidvarnia A et al. (2024). Individual characteristics outperform resting-state fMRI for the prediction of behavioral phenotypes. *Communications Biology*, doi 10.1038/s42003-024-06438-5.
- Ooi LQR et al. (2025). Longer scans boost prediction and cut costs in brain-wide association studies. *Nature* 644:731-740, doi 10.1038/s41586-025-09250-1.
- Pietschnig J et al. (2015). Meta-analysis of associations between human brain volume and intelligence differences. *Neuroscience and Biobehavioral Reviews* 57:411-432, doi 10.1016/j.neubiorev.2015.09.017.
- Snoek L et al. (2021). The Amsterdam Open MRI Collection, a set of multimodal MRI datasets for individual difference analyses. *Scientific Data* 8:85, doi 10.1038/s41597-021-00870-6.
- Speich B et al. (2018). Systematic review on costs and resource use of randomized clinical trials shows a lack of transparent and comprehensive data. *Journal of Clinical Epidemiology* 96:1-11, doi 10.1016/j.jclinepi.2017.12.018.
- Tipton E (2026). Designing for prediction: planning formulas for expected out-of-sample $R^2$ and $r$. arXiv 2610.18781.
- Scan prices, read on 23 December 2026: medicine.utah.edu/radiology/research/ucair/mri-recharge, fau.edu/research/ihealth/neuroinnovate, research.uky.edu/mrisc/rates-policies, mrc.wayne.edu/pricing, mri.medicine.uiowa.edu/node/46, med.upenn.edu/camris/rates.html.
- Wage: US Bureau of Labor Statistics, social science research assistants, May 2023, bls.gov/oes/2023/May/oes194061.htm.
