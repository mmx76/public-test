# Pre-registration: Choosing health measures on a fixed budget to predict ten-year mortality

Question: [P-0018](../../../priorities/P-0018.md), "For a given budget and fixed outcome, what data should be collected to maximally explain the outcome?"

Contributor: mmx76

Status of the data: people have been counted and the measures checked for gaps. The death records have not been downloaded, and nothing has been related to death. Section 9 lists everything looked at.

## In short

**A health study can ask people questions, examine them, or draw blood. We test which of these tells the most about who dies within ten years, when every study gets the same money.**

*An example.* A study has $1,000,000. Asking each person about their health brings the cost to $475 a person, so it can include 2,105 people. Adding blood tests brings it to $575, so it can include 1,739. Are the blood results worth losing 366 people?

We imitate such studies with NHANES, the US national health survey. Each study is drawn from people surveyed from 1999 to 2004. It is then tested on different people, surveyed from 2005 to 2008.

Every study knows the basics: age, sex, education, income and whether a person lives with a partner. Three predictions:

1. **Ask health questions first.** With $1,000,000, they explain more than an exam, and more than blood tests.
2. **Questions pay off in a small study too.** With $100,000, asking them beats spending the same money on more people.
3. **Add blood tests next.** With $1,000,000, questions and blood tests explain more than questions alone, and more than questions and an exam.

The result is a shopping list: what to buy first, what to add next, and from what budget. The real contest is between questions and blood tests. Earlier studies found them nearly equal, so the first prediction could go the other way.

This is the second plan on this question. [The first](../P-0018-mri-worth-it/PREREGISTRATION.md) asked whether an MRI is worth its price for explaining intelligence, and [found](../P-0018-mri-worth-it/RESULTS.md) that questionnaires came first. Here the outcome is one that matters to everyone, and nothing involves a brain scan.

## 1. What is already known

**One at a time, questions beat most blood tests.**

- In the UK Biobank, answers to simple questions predicted death within five years better than any physical or blood measure (Ganna and Ingelsson 2015).
- In NHANES from 1999 to 2006, a person's own rating of their health was the strongest single predictor below age 80. Trouble with walking and daily tasks was also near the top (Goldman et al. 2017). A study of four countries agreed (Glei et al. 2016).
- In a US study of 27,482 people, one question about health added more to age, sex and race than blood pressure, blood sugar or cholesterol did (Kaplan et al. 2017).

**As whole sets, the two are close.**

| Study | Questions | Blood tests | Both |
|---|---|---|---|
| 639 older adults in Taiwan (Glei et al. 2014) | 0.817 | 0.814 | 0.856 |
| Women in NHANES from 1999 to 2014 (Qiu et al. 2022) | 0.884, with an exam | 0.888 | 0.903 |

The numbers are C statistics for death within about five years. That is the chance that a person who died was rated at higher risk than one who lived, so 0.5 is guessing and 1 is perfect. Each set includes age, sex and other basics.

**Nobody counted the people that the money could have bought.**

- Those studies compared measures in the same people. Blood tests cost more, so a study that skips them can include more people.
- Erion et al. (2022) did put prices on measures, for predicting death in an older NHANES survey. Their price is what a clinic pays to *use* a finished model. The cost of the study that builds the model isn't part of it.
- Economists have solved the trade-off between survey questions and people for randomized trials (Carneiro et al. 2020). We found no version of it for predicting health.

So part of the answer is known: questions are strong, and blood tests add something. What is new is the comparison at equal cost, in studies of the size that a budget pays for, and the budget at which each kind of data starts to pay. This rests on a targeted search, not a systematic review.

## 2. What the money buys

Each study picks the kinds of data it wants, and spends the whole budget on people.

| | Main price | Range | Where it comes from |
|---|---|---|---|
| **A person,** with the basics and a later search of death records | $450 | $100 to $1,000 | The price in the first plan. Recruiting one patient costs a median of $409 in a review of trials (Speich et al. 2018), and we add staff time. Searching the National Death Index costs $0.15 per person per year. |
| **Health questions** | $25 | $10 to $50 | About 25 questions, or 15 minutes with an interviewer. One university charges $50 for giving a questionnaire (Einstein). |
| **Exam** | $50 | $25 to $100 | Height, weight, waist, arm, pulse and blood pressure. Two universities charge $25 (Nebraska) and $50 (Einstein) for the basic version. |
| **Blood tests** | $100 | $50 to $200 | The tests cost about $55: $41 for the four main panels at Medicare's 2026 rates, and our allowance for three more. Universities charge $7.50 to $50 for the blood draw (Nebraska, Colorado, Iowa, San Francisco, Einstein), and $15 to $50 for processing. |

The budget pays for collecting data, not for a whole grant. We use the same two budgets as the first plan.

| What is collected | Cost of a person | People for $100,000 | People for $1,000,000 |
|---|---|---|---|
| Basics alone | $450 | 222 | 2,222 |
| Basics + questions | $475 | 210 | 2,105 |
| Basics + exam | $500 | 200 | 2,000 |
| Basics + blood tests | $550 | 181 | 1,818 |
| Basics + questions + exam | $525 | 190 | 1,904 |
| Basics + questions + blood tests | $575 | 173 | 1,739 |
| Basics + exam + blood tests | $600 | 166 | 1,666 |
| Everything | $625 | 160 | 1,600 |

**The person is the biggest cost.** So adding blood tests loses about a sixth of the people, not half. The trade-off is sharper when people are cheap to recruit, and section 8 covers that.

## 3. Data

**NHANES** visits a new sample of the US population every two years. People answer questions at home, then have an exam and a blood draw in a mobile center. The National Center for Health Statistics (NCHS) later matches them to death records, and shares the result in the public-use linked mortality files.

| Survey years | Role | Examined, aged 40 to 79 | Followed to the end of 2019 |
|---|---|---|---|
| **1999 to 2004** | Studies are drawn from these people | 7,972 | At least 15 years |
| **2005 to 2008** | Every study is tested on these people | 6,050 | At least 11 years |
| 2009 to 2014 | A later check, for death within five years | 10,121 | At least 5 years |

**Everyone has the same follow-up.** Matching to death records doesn't depend on staying in touch, and everyone tested had their exam more than ten years before the records end. So the outcome is simply whether a person died within ten years of the exam. The records stop before the COVID-19 pandemic.

**The death records have two limits.** NCHS replaced the time and the cause of death with made-up values for a small number of people, to protect their privacy. It didn't change who died. And a few people couldn't be matched to death records. They are left out, and we report how many.

**Terms.** The files are public and need no account. The rules allow only statistical reporting and analysis, and forbid trying to identify anyone or linking the files to data that could. They don't mention AI tools. NHANES is not on this repository's restricted or no-AI list. The analyses and conclusions here are ours, not those of NCHS. No data are committed.

## 4. Sample and measures

**Who is included.** Everyone aged 40 to 79 who was examined and could be matched to death records. Few people under 40 die within ten years, and NHANES hides exact ages from 80 or 85 up, depending on the year.

**The measures** were chosen before anything was related to death. They had to be collected in much the same way in every survey from 1999 to 2008.

| Kind | Measures |
|---|---|
| **Basics** (5) | Age, sex, education, income, living with a partner |
| **Health questions** (18) | Own rating of health; current and former smoking; ever told of diabetes, heart failure, heart disease, stroke, emphysema or chronic bronchitis, cancer, high blood pressure, or weak kidneys; a night in the hospital in the past year; health problems that prevent work; trouble walking a quarter of a mile; trouble with memory; body mass index from the height and weight that people report, and its square; weight change over the past year |
| **Exam** (8) | Measured body mass index and its square, height, waist, arm circumference, upper and lower blood pressure, pulse |
| **Blood tests** (20) | Albumin, alkaline phosphatase, AST, ALT, GGT, bilirubin, urea nitrogen, creatinine, HbA1c, uric acid, sodium, total cholesterol, HDL cholesterol, C-reactive protein, white cells, share of lymphocytes, hemoglobin, red cell volume, red cell width, platelets |

- **Each measure is one straight line** on the log-odds scale. Body mass index also gets a square, because both low and high values are risky. Ten skewed blood tests are logged.
- **Creatinine** is corrected in two surveys, as the NHANES documentation recommends.
- **Blood tests are measured from the average of their own survey.** Labs and machines changed between surveys, so the same blood could give a different number. In 1999 and 2000, for example, albumin ran about 0.7 standard deviations higher than later. A real study uses one lab, so these jumps would count unfairly against blood tests.
- **The walking question** was skipped for people under 60 who reported no limits, so they count as having no trouble. People who need equipment to walk weren't asked either, and count as unable. From 2003, more people were asked about equipment, and "I don't do this" became an answer, which we treat as missing. So this question is less steady than the others.
- **A missing answer or test** is filled with the average of the study that the person was drawn into. The study paid for it and didn't get it, so gaps count against a measure. In the surveys up to 2008, blood tests are missing for 4% to 7% of people. Most health questions are missing for under 1%, and reported height and weight for 2% to 4%. Income is missing for 5% to 15%, depending on the survey, and partner for 10% in the first one.

**Left out on purpose.** Exercise, because the questions changed in 2007. Alcohol, because it was asked at the exam center and not at home. Race and ethnicity, because they stand in for how people are treated and are not something a study buys. Grip strength, walking speed and lung function, because they weren't measured throughout.

## 5. How a study is imitated

1. **Recruit.** Draw as many people as the budget pays for from the earlier surveys. The survey weights set each person's chance of being drawn, so the study looks like US adults of that age.
2. **Build.** Fit a logistic regression for death within ten years. Age and sex enter in full. All other measures are shrunk toward zero (ridge regression), so that a small study doesn't chase noise. Each study chooses its own amount of shrinkage with the AIC, corrected for small samples.
3. **Test.** Give every person from the later surveys a chance of dying, and compare it with what happened, using the survey weights.
4. **Repeat** 1,000 times and average. The C statistics use 200 studies, and the price table uses 250.

**The score is the share explained,**

$$
\text{share explained} = 1 - \frac{\text{average of } (y - p)^2}{\text{average of } (y - \bar{y})^2}
$$

where

- $y$ is 1 for a person who died within ten years and 0 for one who didn't,
- $p$ is the chance that the study gave that person, and
- $\bar{y}$ is the share of all the tested people who died.

*How to read it.* 0% means that the study does no better than giving everyone the same chance of dying. 100% would mean knowing exactly who dies. Nobody gets close to that, because much of who dies in ten years can't be foreseen. This is the same idea as the $R^2$ in the first plan.

**Intervals.** Another NHANES would have visited other places and found other people. To allow for that, we draw the survey's sampling units again 300 times, in the earlier and the later surveys (Rao and Wu 1988), and imitate 50 studies each time. The 95% interval comes from how much the average difference moves, after removing the part that comes from imitating only 50 studies (at most nine tenths of the movement). The multiplier comes from the $t$ distribution, with as many degrees of freedom as the later surveys have sampling units beyond their strata.

## 6. Hypotheses

Each compares two studies that cost the same. The difference is the share explained by the first minus the share explained by the second.

| | Budget | First study | Second study |
|---|---|---|---|
| **H1. Ask health questions first** | $1,000,000 | Basics + questions (2,105 people) | Basics + exam (2,000 people), and basics + blood tests (1,818 people) |
| **H2. Questions pay off in a small study** | $100,000 | Basics + questions (210 people) | Basics alone (222 people) |
| **H3. Add blood tests next** | $1,000,000 | Basics + questions + blood tests (1,739 people) | Basics + questions (2,105 people), and basics + questions + exam (1,904 people) |

| Verdict | When |
|---|---|
| **Supported** | the whole interval is above zero |
| **Contradicted** | the whole interval is below zero |
| **Unclear** | the interval includes zero |

H1 and H3 have two comparisons each. They are supported only if both are, and contradicted if either is. All three predictions are reported, with no correction across them. Prices are already in the numbers of people, so any gain above zero is worth its price, and we say how large it is.

**What each answer would mean.**

- **All supported:** ask first, and add blood tests when the budget is large.
- **H1 contradicted by blood tests:** a large study should draw blood even if it can afford nothing else.
- **H2 contradicted:** a small study should stop at the basics, and recruit more people.
- **H3 contradicted:** after the questions, the money is better spent on an exam or on more people, even at $1,000,000.

## 7. Can these fail?

**Yes, all three.** We kept the real measures of the NHANES people and made up who dies, with known answers. In each made-up world we invented 60 to 100 pairs of surveys and ran the analysis on each (`code/simulated/can_it_fail.py`). Overall, 13% of people die within ten years, which is our guess.

The table shows how often each prediction comes out as supported / unclear / contradicted, in percent.

| What is really going on | H1 | H2 | H3 |
|---|---|---|---|
| **Questions are strongest, and blood tests add to them** | 66 / 34 / 0 | 100 / 0 / 0 | 66 / 34 / 0 |
| **Questions and blood tests are equally strong** | 12 / 88 / 0 | 100 / 0 / 0 | 92 / 8 / 0 |
| **Blood tests are strongest** | 0 / 8 / 92 | 92 / 8 / 0 | 100 / 0 / 0 |
| **Questions are strongest, and blood tests add little** | 100 / 0 / 0 | 95 / 5 / 0 | 0 / 77 / 23 |
| **The exam is as strong as the questions** | 8 / 92 / 0 | 77 / 23 / 0 | 0 / 88 / 12 |
| **Nothing adds to the basics** | 0 / 88 / 12 | 0 / 47 / 53 | 0 / 80 / 20 |

- **H1 is the riskiest.** If the two are equally strong, "unclear" is the likely answer. If blood tests are stronger, H1 is nearly always contradicted. The exam is a weaker rival, because it has only eight measures.
- **H2 fails when questions add nothing,** and otherwise should hold. It is the safest prediction.
- **H3 can miss, but usually without being contradicted.** With $1,000,000, both studies are large, so 366 fewer people hardly matter. When blood tests added little, H3 was unclear in about three quarters of the surveys and contradicted in the rest. We will report how small any gain could be.
- **How small a difference can we see?** In the first world, questions explained 2.8 percentage points more than blood tests, and H1 was supported in 66% of the surveys. Adding blood tests gained about 1.6 points, and H3 was also supported in 66%. Smaller differences will often be unclear. For scale, the best studies in these worlds explained 24% to 28%, apart from the last one.

## 8. Reported as estimates, without a test

1. **The whole shopping list.** All eight combinations at both budgets, with the share explained, how much it varies from study to study, and the C statistic. This includes blood tests in a small study, and the exam as an extra.
2. **Budgets and prices.** Whether each kind of data pays at six budgets from $50,000 to $1,000,000. The best combination over every mix of the prices in section 2. The three predictions at the prices that are worst for questions ($50, with the exam at $25 and blood tests at $50). And how expensive blood tests could get before they stop paying, from free to $1,600.
3. **Death from heart disease or stroke** within ten years, as a second outcome. Blood pressure and cholesterol matter most there, so the exam and the blood tests get their best chance.
4. **Later survey years.** The same comparisons for death within five years, tested on people surveyed from 2009 to 2014. C-reactive protein is left out, because it wasn't measured after 2010.
5. **Other choices.** Only people with every measure. Blood tests as the labs reported them. No walking question. And every exam and blood measure with a square as well.

Anything else is exploratory and labelled so.

**What this can't show.**

- *Other kinds of data.* Genes, wearables, scans and medical records are not here. Neither are newer blood tests, such as large protein panels, which may predict death better and cost more.
- *What to change to live longer.* A measure can predict death without causing it.
- *Other outcomes.* Questions may do well here because people know when they are ill. For an illness that people can't feel, blood tests may come first.
- *Studies that are harder to run.* Everyone here agreed to an exam. In a real study, asking for blood can put some people off, which would count against it.
- *Which questions.* People report their own height, weight and illnesses, so the questions already hold part of what an exam would find. That is a fair advantage in real life, and one reason that an exam may add little.
- *Very large studies.* A person can be drawn into the same study twice, so an imitated study of 2,222 people holds about 1,800 different ones. This makes large studies look slightly worse than they are, by about half a percentage point. Where cheap people would make a study larger than 4,000, we use the result for 4,000.

## 9. Code, checks, and what had been seen

**Code.** `code/download.py` gets the files and `code/survey.py` turns them into measures. `code/model.py` holds the prices, the regression and the scores, `code/compare.py` imitates the studies, and `code/analyze.py` runs the plan. All of it ran from start to finish on made-up files with the real names and codes (`code/simulated/made_up_files.py`). `code/test_code.py` checks the regression against two established packages, the intervals against a textbook formula, and the verdicts against known answers. The loader also ran on the real survey files, without deaths. The death records will be downloaded for the first time after this plan locks. After the results, the main numbers are computed again with separate code. Only summary tables are shared. Any change goes in a dated `AMENDMENT-YYYY-MM-DD.md` before the affected analysis is run.

**What had been seen before registration.**

- **The survey files from 1999 to 2014.** We counted people, the share missing and the average of each measure in each survey, and how many people gave each answer to a few questions, such as the one on walking.
- **The death records.** Their documentation only. No file was opened, and we have not counted deaths.
- **Published results** on the same people, listed in section 1. Many other papers relate NHANES measures to death. So we expect questions to do well and blood tests to add something, and none of the three predictions is a blind guess. H1 is the least certain.
- **Earlier use of NHANES by this account.** [P-0007](../P-0007-verify-reference-interval/), [P-0011](../P-0011-lasting-evidence/), [P-0012](../P-0012-panel-false-alarms/) and [P-0016](../P-0016-update-lab-limits/) used its blood tests, body measures, blood pressure and smoking, for other questions. None used the death records.
- **Invented deaths.** Section 7 used the real measures with made-up deaths. This showed that the usual AIC overfits small studies badly. It would have made blood tests look harmful in a small study, when they made almost no difference. So we switched to the version corrected for small samples before fixing the plan.
- **Two more AI agents** checked the work, without seeing any deaths. The first read the first draft and its code. It found that some choices favored the questions. So education, income and partner became part of the basics that every study gets, and blood tests are now measured from the average of their own survey. It also showed that H3 left out the exam, so a second comparison was added. The checks without the walking question and with the worst prices for questions came from its report too. The second read the final version, and found a check that would have stopped the real run, and some numbers that were off. These are fixed.
- **Interval check.** In the made-up worlds, the intervals for H1 and H3 held the true difference in 88% to 98% of surveys. Those for H2 did so in only 83% to 98%, because these runs took shortcuts. With more studies per survey, as in the real analysis, H2's held it in 93% of 100 surveys (`code/simulated/small_study_interval.py`).

## Sources

- Carneiro P, Lee S, Wilhelm D (2020). Optimal data collection for randomized control trials. *The Econometrics Journal* 23(1):1-31. arXiv 1603.03675.
- Erion G et al. (2022). A cost-aware framework for the development of AI models for healthcare applications. *Nature Biomedical Engineering*, doi [10.1038/s41551-022-00872-8](https://doi.org/10.1038/s41551-022-00872-8).
- Ganna A, Ingelsson E (2015). *The Lancet* 386:533-540, doi [10.1016/S0140-6736(15)60175-1](https://doi.org/10.1016/S0140-6736(15)60175-1).
- Glei DA et al. (2014). Beyond self-reports: changes in biomarkers as predictors of mortality. *Population and Development Review* 40(2):331-360, doi [10.1111/j.1728-4457.2014.00676.x](https://doi.org/10.1111/j.1728-4457.2014.00676.x).
- Glei DA, Goldman N, Weinstein M (2016). What matters most for predicting survival? A multinational population-based cohort study. *PLoS One* 11(7):e0159273, doi [10.1371/journal.pone.0159273](https://doi.org/10.1371/journal.pone.0159273).
- Goldman N, Glei DA, Weinstein M (2017). The best predictors of survival: do they vary by age, sex, and race? *Population and Development Review*, doi [10.1111/padr.12079](https://doi.org/10.1111/padr.12079).
- Hurvich CM, Tsai CL (1989). Regression and time series model selection in small samples. *Biometrika* 76:297-307.
- Kaplan RM et al. (2017). Comparison of simple efficient clinical and self-reported predictors of mortality in a national United States cohort. *Journal of Epidemiological Research* 3(2), doi [10.5430/jer.v3n2p23](https://doi.org/10.5430/jer.v3n2p23).
- le Cessie S, van Houwelingen JC (1992). Ridge estimators in logistic regression. *Applied Statistics* 41(1):191-201.
- Qiu W et al. (2022). Interpretable machine learning prediction of all-cause mortality. *Communications Medicine* 2, doi [10.1038/s43856-022-00180-x](https://doi.org/10.1038/s43856-022-00180-x).
- Rao JNK, Wu CFJ (1988). Resampling inference with complex survey data. *Journal of the American Statistical Association* 83:231-241.
- Speich B et al. (2018). Systematic review on costs and resource use of randomized clinical trials shows a lack of transparent and comprehensive data. *Journal of Clinical Epidemiology* 96:1-11, doi [10.1016/j.jclinepi.2017.12.018](https://doi.org/10.1016/j.jclinepi.2017.12.018).
- Data: National Center for Health Statistics, National Health and Nutrition Examination Survey, 1999 to 2014, wwwn.cdc.gov/nchs/nhanes, and the 2019 public-use linked mortality files, documented at stacks.cdc.gov/view/cdc/117145.
- Prices, read on 24 December 2026: University of Nebraska Medical Center (July 2026), University of Iowa (July 2025), University of Colorado (2025), University of California San Francisco (August 2023) and Albert Einstein College of Medicine (January 2022) clinical research units; a 2026 list of Medicare laboratory rates by Aegis; and the National Death Index fees as listed by J-PAL.
- Methods learned from other plans here: the budgets, the price of a person and the "Can these fail?" table come from [the MRI plan](../P-0018-mri-worth-it/PREREGISTRATION.md), and the order of the sections from [P-0023](../P-0023-treatment-response/PREREGISTRATION.md).

## What came from the human contributor

- **The choice of question,** and a yes to a second plan for it that goes beyond brain scans.
- **No peeking.** They want plans that come before the data are seen, with any earlier look disclosed.
- **How it should read:** a professional title, a positive framing, few formulas and simple examples.

## What came from AI

- **This version of the question:** questions, exam or blood tests, for predicting death in NHANES. The contributor picked it from a short list.
- **The design:** the prices, the measures, imitating studies from earlier surveys and testing them on later ones (sections 2 to 5).
- **The predictions** and what counts as supported (section 6).
- **The literature search, the code, the simulations and the text.**

No human check of the numbers or the code is on record yet.

Written by: AI (drafted by Claude). A human contributor, who stays anonymous, chose the question. The two sections above say what came from each.
