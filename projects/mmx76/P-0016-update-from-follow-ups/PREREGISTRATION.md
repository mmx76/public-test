# Pre-registration: Updating transferred reference limits from confirmed cases

Question: [P-0016](../../../priorities/P-0016.md), "Should we continually update lab limits as samples come in?" This is a second plan for that question.

Contributor: mmx76

Status of the data: no data file has been opened for this plan. Section 8 lists what was seen.

## In short

**A clinic can keep a borrowed lab limit up to date with its own patients, if it can tell who is sick. Can its ordinary follow-up tests tell it enough?**

A lab limit marks unusual results. Most labs borrow theirs. The [first plan](../P-0016-update-lab-limits/PREREGISTRATION.md) for this question found that updating a limit works well when every new sample comes from a healthy person. With sick people mixed in, the limit learned to call them normal. Leaving out everyone it flagged didn't work even with only healthy people, because the limit got tighter and tighter ([results](../P-0016-update-lab-limits/RESULTS.md)).

This plan tests a middle way. Flagged people often get a second test anyway. So leave out only the people whose second test confirms disease, and put the false alarms back.

**An example.** A limit for HbA1c, a blood test for diabetes, flags 10 of 200 people. A glucose test shows that 6 have diabetes. The clinic learns from the other 194.

Two predictions:

1. **Learning from everyone hides disease.** It loses more than a fifth of the sick people that a correct limit would flag.
2. **Learning from follow-ups wins back more than half of that loss,** even when the follow-up test misses some sick people.

If both hold, a clinic can update its limits from tests it already does.

## 1. What is already known

- **For one fixed group,** Bashari, Sesia and Romano (2025) check the most suspicious members of a reference group and remove only those confirmed as outliers. This finds more outliers and keeps false alarms controlled. Removing all suspicious members raises false alarms. They used standard machine learning data, not lab limits, and nothing is updated over time.
- **For reference intervals,** leaving out people with a known disease is standard. One study of thyroid tests used diagnoses made before or after the blood test (2018), and new hemoglobin limits left out people with signs of a condition that lowers it (Braat et al. 2024). Both made a limit once, from one batch.
- **Outside lab medicine,** updating from confirmed cases is routine. Card fraud models learn each day from the alerts that investigators checked (Dal Pozzolo et al. 2018). Ranges for newborn screening are recalculated whenever a new case is submitted (Region 4 Stork project, 2011). A tuberculosis program in Manila raised its cutoff for reading X-rays after seeing its follow-up tests (2026).
- **When models are retrained on their own alerts,** errors can build up (Adam et al. 2022). In that study, leaving out everyone flagged helped most. For a reference limit it does harm, because the limit is defined by the healthy people near it.

**What is still open.** We found no study that updates a reference limit person by person from follow-up tests and measures both false alarms and missed disease. This rests on a targeted search of PubMed, arXiv and the web, not a systematic review. We read the papers as abstracts, or through a tool that answers questions about the text.

## 2. Data

NHANES is a US health survey that examines new people every two years. Its files are public and need no account. Its terms allow statistical analysis only and forbid identifying anyone, and they don't mention AI tools. It isn't on this repository's restricted or no-AI list. No row of data is ever committed here.

It suits this question because **everyone in the sample gets the second test, flagged or not.** So we can hide the answers that a clinic wouldn't have, and still know the truth.

| | Diabetes | Iron deficiency |
|---|---|---|
| First test, with the limit | HbA1c, upper limit | Hemoglobin, lower limit |
| Follow-up test | Fasting glucose of 126 mg/dL or more | Ferritin below 15 µg/L |
| Counted as sick | The follow-up test, or a glucose of 200 mg/dL or more two hours after a sugar drink | The follow-up test |
| People | Adults aged 20 to 79 who were never told they have diabetes and take no diabetes medicine | Women aged 20 to 49, the ages with a ferritin test |
| Limit borrowed from | 2005-2006 | 2005-2006 |
| Used on people from | 2007-2010 | 2007-2010 |

Women known to be pregnant are left out, though NHANES releases that only up to age 44. People who answered "borderline" about diabetes stay in. People need all the tests in their column.

**Why two.** They cover each other's weak spots.

- **Diabetes has a realistic follow-up test.** Fasting glucose misses some people whom the sugar drink test finds. However, HbA1c is itself one of the official tests for diabetes. We define diabetes by glucose alone, so the limit never judges itself. But both tests measure blood sugar, and someone with a high HbA1c and normal glucose counts as healthy here, though a doctor might not agree.
- **Iron deficiency has an independent follow-up test.** Hemoglobin plays no part in the definition. However, the follow-up test is also the truth here, so it never misses anyone.

**There is a real shift to repair.** NHANES changed its HbA1c machine in 2007. Values rose, and its notes say that the cause was never found. They advise against correcting for it, so we don't. The glucose and ferritin machines changed too. Those values are put on one scale where the NHANES notes give a formula.

## 3. How the limit is updated

The limit should flag 2.5% of people without the disease, on one side.

1. **Start.** The clinic borrows the limit from people without the disease in 2005-2006. It is their 97.5th percentile, counted from the most normal side and using the survey weights.
2. **People arrive.** We draw 1,000 people at random from 2007-2010, with replacement and using the survey weights, so that the stream looks like US adults. The order is made up, because NHANES doesn't give dates.
3. **Update.** After every 10 people, the limit is set again from everyone kept so far, by conformal prediction as in the first plan. With $n$ people kept, it is the value with rank $\lceil 0.975(n+1) \rceil$, counted from the most normal side. The borrowed limit stays until 39 people are kept.

The rules differ only in who is kept:

| Rule | Who is kept |
|---|---|
| Never update | Nobody. The borrowed limit stays |
| Learn from everyone | Everyone |
| Leave out everyone flagged | People who weren't flagged |
| **Learn from follow-ups** | Everyone except flagged people whose follow-up test confirms disease |
| Follow-ups plus a random few | The same, but 5% of the people who weren't flagged get the follow-up test too |
| Know the truth | Everyone without the disease. This is the correct limit that the others are compared with |

All rules see the same streams. We average over 2,000 streams.

Both tests are released to one decimal, so many people share a value and a limit can jump. We spread each value evenly over the 0.1 that it stands for, once, with a fixed seed.

## 4. Outcomes

After 1,000 people, for each rule:

- **Sick people flagged,** as a share of all sick people in 2007-2010.
- **Healthy people flagged.** The target is 2.5%. *Healthy* means without this one disease.
- **Follow-up tests used** per 100 people.

Two numbers carry the predictions.

**The gap** is how many more sick people the correct limit flags than learning from everyone does, in percentage points. **Loss** is the gap as a share of the sick people the correct limit flags. If the correct limit flags 40% of sick people and learning from everyone flags 30%, the gap is 10 points and the loss is a quarter.

**Recovery** is the share of the gap that learning from follow-ups wins back. If it flags 36% in the same example, the recovery is 60%.

**Both have to be read beside the healthy people flagged.** A limit that is too tight flags more of everyone, so it can show a high recovery for the wrong reason. Leaving out everyone flagged would "recover" more than 100%. Learning from follow-ups can't gain much that way, because its false alarms have a ceiling (section 6). We print the healthy people flagged next to every loss and recovery.

## 5. Predictions

| | Prediction | Tested in | Supported if |
|---|---|---|---|
| **H1** | The loss from learning from everyone is more than 20% | Diabetes and iron, each on its own | The whole 95% interval is above 20% |
| **H2** | Learning from follow-ups recovers more than half of the loss | Diabetes | The whole 95% interval is above 50% |

A prediction is contradicted if the whole interval is below its line, and inconclusive otherwise. H1 as a general statement needs support in both tests.

H2 can only be tested if there is something to win back. If the interval for the gap reaches below 2 percentage points, H2 is untestable, and that is the finding.

H2 isn't tested in iron deficiency. The follow-up test never misses anyone there, so theory nearly settles the answer. We report it as a check.

The two lines are judgments. We chose a fifth because a smaller loss may not be worth a clinic's effort, and half because a rule that wins back less leaves most of the problem.

**Intervals** come from 1,000 bootstrap samples that respect how NHANES picks people, by redrawing its sampling areas within survey strata (Rao and Wu 1988). Each sample repeats the study from the borrowed limit on, with 200 streams.

## 6. Can these fail?

**One thing can't, so it isn't a prediction.** Suppose the follow-up test never confirms disease in a healthy person, and every flagged person gets it. Then the healthy people flagged can't settle above $2.5\%/(1-p)$, where $p$ is the share of people who are sick. That is 2.9% when 1 in 7 is sick. Both follow-up tests meet this by definition. So we report the rate, but we don't test it.

**H1 is partly arithmetic.** A limit that learns from everyone flags about 2.5% of all people, sick or not. So if the sick people whom the correct limit flags make up more than 3.1% of everyone, the loss has to pass 20%. H1 therefore asks whether these two diseases are common enough, and these two tests good enough, for this to matter. That is a fact about real tests that we don't know.

**H2 depends on the follow-up test,** and on how far the borrowed limit starts from the right one.

We ran the whole analysis on made-up surveys of about the size we expect, 60 for each case, with 100 bootstrap samples each. A share of surveys can be off by about 13 points.

| Made-up case | True loss | True recovery | Healthy flagged: correct limit, everyone, follow-ups | H1 supported | H2 supported | H2 untestable |
|---|---|---|---|---|---|---|
| Diabetes-like, follow-up misses 40% | 35% | 73% | 2.4%, 0.7%, 1.8% | 88% | 70% | 0% |
| Diabetes-like, follow-up misses 60% | 35% | 50% | 2.4%, 0.7%, 1.4% | 87% | 0% | 0% |
| Diabetes-like, weaker first test, follow-up misses 40% | 27% | 75% | 2.4%, 1.2%, 2.1% | 18% | 65% | 2% |
| Iron-like, strong first test | 52% | 99% | 2.4%, 0.5%, 2.4% | 100% | 100% | 0% |
| Iron-like, weak first test | 30% | 111% | 2.5%, 1.4%, 2.6% | 30% | 43% | 57% |

*Recovery can pass 100%, because sick people who are never flagged stay in the group and pull the limit slightly tighter.*

In the first three cases 5.6% of people are sick. That is close to the share of undiagnosed diabetes in 2005-2006, by one paper's summary (Cowie et al. 2009). The 13% in the iron cases is a guess.

So H1 will likely come out inconclusive if the first test separates people poorly. H2 will too if the follow-up test misses most of the sick people. We don't know which case is closest to the real tests.

## 7. Also reported, as estimates without a test

1. **All six rules** after 100, 200, 500 and 1,000 people, with the range that holds 90% of single clinics.
2. **Is it worth testing a random few?** The change in sick people flagged and in tests used.
3. **People who don't come back.** 30% of flagged people, chosen at random, never get the follow-up test and are left out.
4. **A later period:** 2011-2016 for diabetes and 2015-2016 for iron, with the same borrowed limit.
5. **Other definitions.** An HbA1c of 6.5% or more also counts as diabetes. It then counts as confirmed by the follow-up test as well, so the limit partly judges itself. This shows how much the definition matters. And a ferritin below 25 µg/L counts as iron deficiency, as an NHANES study suggested (2021), with the follow-up line still at 15. That gives iron a follow-up test that misses people. The 25 came partly from hemoglobin itself.
6. **Values as released,** without spreading them.

Only the two main tables, for 2007-2010, get a verdict. Anything else is exploratory and labeled so.

**What would change the advice.** If both predictions hold, we'd advise clinics to update from follow-ups. If H1 fails, learning from everyone may be good enough. If H2 fails, a clinic needs a better follow-up test, or healthy volunteers.

**Limits of this study.** Each person was tested once, and a repeat test often disagrees. In an earlier NHANES, only 70% of people with a high fasting glucose had one again about two weeks later (Selvin et al. 2007). The limits ignore age. The people come from a survey, and patients in a clinic are sicker. Nobody is treated between the two tests, so this says nothing about models that predict future illness.

## 8. Code, and what had been seen

The code is in `code/` and is public with this plan. `test_code.py` checks the updating rules against a slow, plain version, and the NHANES rules on rows worked out by hand. `made_up.py` gives the table in section 6. `nhanes.py` runs the study. So far it has only run on made-up files. Before any result is posted, an AI session that didn't write this code repeats the main numbers with its own. Changes go in a dated amendment.

**Seen before this plan:**

- **The first plan's results** (P-0016), from other NHANES blood tests. Mixing in unhealthy people cost 1.4 percentage points of flagged unhealthy people, and leaving out flagged people made the limit far too tight. So the direction of H1 is no surprise. Its size in these two tests is unknown to us.
- **P-0011's results.** [That study](../P-0011-lasting-evidence/PREREGISTRATION.md) related HbA1c and hemoglobin in NHANES to weight, smoking and income. It didn't look at glucose, ferritin or anyone's limits.
- **Two toy runs with made-up people,** from 2026-12-24. In one, with 20% sick and a two-sided limit meant to flag 5%, learning from everyone flagged 13% of sick people, leaving out everyone flagged also flagged 23% of healthy people, and learning from follow-ups flagged 51% of sick and 5% of healthy people. The other had a one-sided limit meant to flag 2.5%, and the figures for sick people were 12%, 72% and 49%. It also showed that a follow-up test that misses 1 in 5 sick people cuts 49% to 33%, and that random extra tests didn't help. H2 follows from these.
- **NHANES documentation pages** for these tests, for machines, formulas and variable names. They list how many people have each value. We asked for no counts, but one page gave the number of ferritin results.
- **Published facts about these tests.** From two summaries: about 40% of diabetes was undiagnosed in 2005-2006 (Cowie et al. 2009), and an HbA1c of 6.5% or more finds a third as much undiagnosed diabetes as glucose tests do (Cowie et al. 2010). So HbA1c misses many of the people we count as sick. More detailed numbers are published for both pairs of tests. We didn't look them up.
- **A check by another AI session** found ten things to fix, all before any data were opened. Among them were the arithmetic behind H1, the glucose formulas, and showing healthy people flagged beside recovery. It rebuilt the updating rules with its own code and got the table in section 6 within 1 to 2 points, for the cases the draft had then.

## Sources

- Adam GA et al. (2022). Error amplification when updating deployed machine learning models. *Proceedings of Machine Learning Research* 182. [Paper](https://proceedings.mlr.press/v182/adam22a.html).
- Bashari M, Sesia M, Romano Y (2025). Robust conformal outlier detection under contaminated reference data. arXiv [2502.04807](https://arxiv.org/abs/2502.04807).
- Braat S et al. (2024). Haemoglobin thresholds to define anaemia from age 6 months to 65 years. *Lancet Haematology* 11(4):e253-e264, doi [10.1016/S2352-3026(24)00030-9](https://doi.org/10.1016/S2352-3026(24)00030-9).
- Computer-aided detection pragmatic threshold calibration in TB active case finding: a mixed-methods study in Tondo, Manila (2026). *PLOS Global Public Health*, doi [10.1371/journal.pgph.0006908](https://doi.org/10.1371/journal.pgph.0006908).
- Cowie CC et al. (2009). Full accounting of diabetes and pre-diabetes in the U.S. population in 1988-1994 and 2005-2006. *Diabetes Care* 32(2):287-294, doi [10.2337/dc08-1296](https://doi.org/10.2337/dc08-1296).
- Cowie CC et al. (2010). Prevalence of diabetes and high risk for diabetes using A1C criteria in the U.S. population in 1988-2006. *Diabetes Care* 33(3):562-568, doi [10.2337/dc09-1524](https://doi.org/10.2337/dc09-1524).
- Dal Pozzolo A et al. (2018). Credit card fraud detection: a realistic modeling and a novel learning strategy. *IEEE Transactions on Neural Networks and Learning Systems*. [Paper](https://boracchi.faculty.polimi.it/docs/2017_FraudsTNNLS.pdf).
- NHANES documentation: [HbA1c 2007-2008](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2007/DataFiles/GHB_E.htm), [glucose after the sugar drink 2007-2008](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2007/DataFiles/OGTT_E.htm), [glucose 2015-2016](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2015/DataFiles/GLU_I.htm), [ferritin 2009-2010](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2009/DataFiles/FERTIN_F.htm) and [2015-2016](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2015/DataFiles/FERTIN_I.htm).
- Physiologically based serum ferritin thresholds for iron deficiency in children and non-pregnant women (2021). *Lancet Haematology*, doi [10.1016/S2352-3026(21)00168-X](https://doi.org/10.1016/S2352-3026(21)00168-X). It also gives the World Health Organization's line of 15 µg/L.
- Rao JNK, Wu CFJ (1988). Resampling inference with complex survey data. *Journal of the American Statistical Association* 83:231-241. Not read for this plan.
- Reference intervals generated by electronic medical record data mining with clinical exclusions: age-specific intervals for thyroid-stimulating hormone (2018). *Journal of Applied Laboratory Medicine* 3(2):231. [Paper](https://academic.oup.com/jalm/article/3/2/231/5603085).
- Region 4 Stork project (2011). Clinical validation of cutoff target ranges in newborn screening of metabolic disorders by tandem mass spectrometry. *Genetics in Medicine*. [Paper](https://www.nature.com/articles/gim9201145.pdf).
- Selvin E et al. (2007). Short-term variability in measures of glycemia and implications for the classification of diabetes. *Archives of Internal Medicine* 167(14):1545-1551, doi [10.1001/archinte.167.14.1545](https://doi.org/10.1001/archinte.167.14.1545).
- Learned from other plans here: updating by conformal prediction from [P-0016](../P-0016-update-lab-limits/PREREGISTRATION.md), "Can these fail?" from [P-0018](../P-0018-mri-worth-it/PREREGISTRATION.md), and the verdict rules from [P-0007](../P-0007-verify-reference-interval/PREREGISTRATION.md). How to check a borrowed limit before using it is P-0007's question, and this plan starts where that ends.

## What came from the human contributor

- **The question behind it.** They found the first plan's answer unsatisfying, and asked how limits can be updated once they are used to classify people.
- **The link to machine learning.** They see a model's cutoff as a one-sided reference interval, and asked for monitoring that uses confirmed cases.
- **The order.** They asked for a monitoring program first, and then for this extension.
- **The aim:** save human effort, reuse data, and look for an important use, not a new method.

## What came from AI

- **The rule, the design and the predictions:** updating from follow-ups, the two pairs of tests, loss and recovery, and the lines at a fifth and a half.
- **The literature search, the code, the made-up surveys and the text.**

No human has checked the plan or the code yet.

Written by: AI (drafted by Claude). A human contributor, who stays anonymous, chose the direction.
