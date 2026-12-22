# What is the least a study can share so that the next one is planned well?

*Written by AI (Claude) from the pre-registered plan, with no human author.*
*This draft holds the introduction and methods only. The abstract, results and discussion are not written yet.*

## Abstract

Not written yet.

## Introduction

New studies should build on earlier ones.
A team planning a study needs to know whether its question is already answered and, if not, how many people to recruit.
Both answers depend on what earlier studies left behind.
Usually that is a published estimate from one model, and only for the studies that were published.

However, published estimates are an unreliable guide for planning.
An exact repeat of a study with p = 0.05 needs about 16 times the sample size to reach 80% power [@vanzwet2022].
Part of the reason is chance, and part is selection.
Among 74 antidepressant trials registered with the FDA, 31% were never published, and the published effects were 32% larger than the full set showed [@turner2008].
Methods exist to correct a single earlier estimate for publication bias and uncertainty [@anderson2017], and to size a new study by what it adds to a meta-analysis [@roloff2013].

A second problem is that the next question is rarely identical to the last one.
A new team may adjust for more covariates, study a narrower group, or measure the outcome on another scale.
The published coefficient then answers a different question.
In a collaboration of 31 cohorts, only 14 had recorded every confounder of interest [@fibrinogen2009].

Two fields have worked on parts of this problem.
Distributed statistics asks what sites must send when people's data can't leave.
For linear models, cross-products or covariance matrices reproduce the pooled analysis exactly [@li2023; @limpoco2024], and combining estimates of a common effect loses nothing in large samples [@lin2010].
For other models, sites can send derivatives of the likelihood at an agreed starting value [@jordan2019; @duan2020].
Lower bounds are known for the communication needed to estimate a mean or a linear regression [@zhang2013].
Transfer learning asks how a new study can borrow from earlier ones that differ from it, typically by fitting the earlier data and then correcting the difference with the new data [@li2022; @chen2015; @chatterjee2016].
Related methods combine studies with different covariates by using a reference sample [@kundu2019], or correct earlier summaries when a new variable arrives [@wang2018].

In this work, the model is known when the summaries are made, or the new study already has data to correct them with.
A planner has neither, because the question has changed and nobody has been recruited.
To our knowledge, no study has measured how well each kind of shared result plans the next study in that position, or how often it makes an open question look answered.

Here, we compared four levels of sharing, from a verdict of significance to the raw data, in a real sequence of national surveys.
We asked what the smallest sufficient level is when the next question changes, whether a small pilot can repair a published estimate, and what is lost when only significant studies share anything.

## Methods

### Pre-registration

The plan was merged and locked on 2026-12-22, before any NHANES data file was opened for this study (`projects/mmx76/P-0011-minimum-shared-results/PREREGISTRATION.md`).
The code was written beforehand and tested on made-up numbers.
Section 10 of the plan lists everything that was looked at before registration.

### What an earlier study can share

We compared four levels.
A **verdict** is the direction of the effect, whether p < 0.05, and the sample size.
An **estimate** is the coefficient, its standard error and the sample size, from the model that the study ran.
**Moments** are the sample size, the means and the covariance matrix of the outcome, the exposure and every covariate measured, which is 91 numbers for 12 variables.
**Raw data** are the people themselves.

### The next question

Every earlier study regressed a blood test on an exposure, adjusting for age and sex.
The next study asked one of four questions:

- **Same:** the same model.
- **Adjusted:** the same model, also adjusting for race and ethnicity, education, and whichever of income, smoking and body mass index were not the exposure.
- **Older:** the same model in people aged 60 and over.
- **Log:** the same model with the outcome on a log scale.

All of these are associations, and none is a claim about cause.

### How the next team used what was shared

To judge whether a question was already answered, the next team pooled what was shared and checked whether p < 0.05.
Estimates were pooled with inverse-variance weights.
Moments were pooled by adding the within-study covariance matrices and refitting the model, which gives the raw-data fit with one intercept per study.
Verdicts were pooled by maximum likelihood on the counts of significant and non-significant studies, in the spirit of vote counting [@hedges1980].

To plan a study, the team took the pooled effect $\hat\beta$ at face value and chose the size for 90% power at a two-sided 5% level:

$$
n = \frac{(1.960 + 1.282)^2 v}{\hat\beta^2}
$$

where $v$ is the variance that one person contributes to the coefficient.
If the shared results could not be refitted to the new question, the team used the closest answer it had.

A level was called good enough if the error it led to was at most twice the error intended: at most 20% of real effects missed instead of 10%, and at most 10% of questions with no effect looking answered instead of 5%.

### What theory settles

A linear model depends on the data only through the sample size, means and covariances of its variables.
Moments therefore equal the raw data for the "same" and "adjusted" questions, and we did not run them separately in part A.
For "older" and "log" they give only the whole-group, original-scale answer that the estimate already gives.

### Data

We used ten cycles of the National Health and Nutrition Examination Survey (NHANES), from 1999-2000 to 2017-2018.
Each cycle is a new national sample with the same measures.
The five cycles from 1999 to 2008 served as the earlier studies and the five from 2009 to 2018 as the period of the next one.
The files are public, and their data user agreement limits them to statistical reporting and analysis.
We downloaded the demographics, biochemistry, body measures and smoking files once, on 2026-12-22.

We included examined adults aged 20 to 79 who were not pregnant and had complete data on the blood test, the exposure and every covariate, so that all four questions used the same people.
Values of zero or below were left out, because of the log scale.
The outcomes were 18 blood tests: ALT, albumin, alkaline phosphatase, AST, bicarbonate, blood urea nitrogen, calcium, chloride, creatinine, GGT, iron, LDH, phosphorus, potassium, sodium, total bilirubin, total protein and uric acid.
Creatinine was corrected in 1999-2000 and 2005-2006 with the equations in the NHANES documentation.
The exposures were body mass index, current smoking and family income relative to the poverty line, which gives 54 pairs of a blood test and an exposure.
All analyses used the examination weights.

### Part A: large earlier studies

In part A, the earlier studies were the five full cycles, so chance mattered little and errors came from what was left out.
For each pair and question, we planned the next study from the pooled estimate and from the raw data.
We then computed how often a study of that size would miss the effect found in the later cycles, allowing for unequal spread of the residuals.
A plan in the wrong direction counted as a miss.
A pair counted for a question if the later cycles showed the effect at least 3.24 standard errors from zero, which is where they would themselves have 90% power.
Standard errors used the effective sample size after weighting, but not the clustered survey design.
The primary outcome was the share of real effects missed, averaged over pairs.

For the "adjusted" question, we also corrected the estimate with a pilot.
Both the old and the new model were fitted in the same pilot, the published estimate was moved by the difference between them, and its variance was scaled by their ratio.
Pilots were drawn from the later cycles by survey weight, 2,000 for each pair and size.
The main size was 10% of the study planned from the estimate alone, a common guideline that can be too small when a pilot must provide estimates [@hertzog2008], so we also ran 5%, 20% and 50%.
Every pilot had at least 24 people, twice the number of coefficients.

### Part B: small earlier studies, some never shared

In part B, one study of 200 people was drawn from each earlier cycle by survey weight, and the set of five was drawn 2,000 times for each pair.
Studies of 100 and 500 people were also run.
Either every study shared its results, or only those with p < 0.05 in their own analysis.

To create questions with no effect, we replaced each person's outcome with its predicted value from the question's covariates plus the residual of another random person from the same cycle.
The exposure kept its links to the covariates but added nothing once they were adjusted for.
The primary outcome was how often such a question wrongly looked answered.

To measure what publication bias costs, we compared sharing by every study with sharing by significant studies only, at the same level of detail.
We report the share of studies that nobody hears about, how often a question with no effect looks answered, how many real effects the next study misses, and its size relative to what was needed.
The last two used draws in which at least one study was significant, so that both teams had something to plan from.
This is the extreme case, because some studies without a significant result are published in practice.

### Hypotheses and inference

The plan had six hypotheses, and the first was the main one.

- **H1:** for "adjusted", plans made from estimates miss more than 20% of real effects, and plans made from raw data miss at most 20%.
- **H2:** for "older" and for "log", plans made from estimates miss at most 20%.
- **H3:** for "adjusted", with studies of 200 and every study sharing, estimates make a question with no effect look answered more than 10% of the time.
- **H4:** for the same case, estimates from every study give fewer wrong answers than raw data from the significant studies only.
- **H5:** for "adjusted", plans made from the estimate and a 10% pilot miss at most 20% of real effects.
- **H6:** for "same", with studies of 200 that share estimates, the next study misses at least twice as many real effects when only significant studies share.

Averages, differences and ratios have 95% intervals from 10,000 bootstrap samples of blood tests, keeping each test's exposures together.
A hypothesis was supported if its whole interval lay on the stated side of the limit, contradicted if the whole interval lay on the other side, and otherwise inconclusive.
We made no correction across the six hypotheses.
As a first check, raw data shared by every study had to look answered about 5% of the time when there was no effect.
If that average was above 10%, H3 and H4 were to be reported as descriptions only.

### Secondary analyses

We repeated part A with the two periods swapped, and report the verdict level, the other study and pilot sizes, and results by exposure.

### Code

The analysis used Python with numpy.
The code and its tests are in the plan's folder.

## Results

Not written yet.

## Discussion

Not written yet.
