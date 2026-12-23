# Measuring whether new randomized trials build on earlier trials of the same treatment

*Written by AI (Claude); see Use of AI.*
*Items in square brackets are left for the people who submit it.*

*Pre-registration: [P-0005](https://github.com/sci-commons/public-test/blob/main/projects/mmx76/P-0005-trials-building-on-trials/PREREGISTRATION.md). (Temporary note, to move into its own section before submission.)*

## Abstract

Every new randomized trial asks people to accept a treatment whose effect is uncertain, so it should build on what earlier trials found.
Studies of selected meta-analyses found that trial reports cite about a fifth of the earlier trials they could have cited, and that some trials continue long after the pooled evidence looks settled.
Here, we asked whether these patterns can be measured at the scale of a trial registry, with a sample defined by rule instead of by hand.
We linked 31,471 randomized trials on ClinicalTrials.gov to their reports and reference lists, and grouped trials that share an intervention term and a condition term.
We also counted the trials that followed a settled result in 12 published meta-analyses.
Most grouped trials did not study the same question: a rater who did not see the citations confirmed only 30% of 200 pairs, so all citation results are exploratory.
Within the confirmed pairs, the later report rarely cited the earlier trial.
In the meta-analyses, 55 trials with 66,393 participants were published after the evidence crossed a monitoring boundary, but only 18 of them, with 16,395 participants, made the original comparison and appeared at least three years later.
We recommend that studies of whether research accumulates define questions from the included studies of systematic reviews, and not from registry terms.

**Keywords:** randomized trials; citation analysis; cumulative meta-analysis; research waste; ClinicalTrials.gov; meta-research

## 1 Introduction

Randomized trials are the main way medicine learns whether a treatment works.
A trial that repeats an answered question exposes participants to an inferior treatment for no gain [@chalmers2009].
Investigators therefore need to know what earlier trials found, and the report of a new trial should show that they did.

However, there is evidence that trials often do not build on earlier ones.
Robinson and Goodman examined 1,523 trials in 227 meta-analyses published up to 2004, and found that a report cited a median of 21% of the earlier trials it could have cited, and a median of 2 trials however many were available [@robinson2011].
In 64 trials of aprotinin in cardiac surgery, the pooled effect on transfusion was clear by the 12th trial, yet trials continued for a decade [@fergusson2005].
Cumulative meta-analyses of treatments for myocardial infarction showed several to be effective years before textbooks reflected it [@lau1992].
More recently, 43% of 4,003 trials added in updates of Cochrane reviews cited no earlier systematic review, although this share fell over time [@jia2023].
A review of such studies found that they define their outcomes in very different ways [@norgaard2022].

These studies start from trials that reviewers had already grouped by question.
That makes the grouping credible, but limits the sample to questions that have been reviewed.
ClinicalTrials.gov now links many registered trials to their published reports, because the sponsor added a link or because the registry found the trial's NCT number in a PubMed abstract [@huser2013].
Open indexes such as OpenAlex give the reference lists of those reports [@priem2022].
Together they could show whether trials build on each other across all of medicine, if registry terms can identify trials of the same question.

Here, we tested that approach with two measures.
**Forgetting** is the share of earlier trials of the same question that a new report cites.
**Rediscovery** is the number of trials and participants that followed the point at which a cumulative meta-analysis crossed a monitoring boundary.
We found that registry terms mostly grouped trials of different questions, and that a raw count of later trials overstates how many repeated a settled one.

## 2 Methods

### 2.1 Data

We downloaded ClinicalTrials.gov records through its public API on 21 December 2026.
We selected interventional trials with randomized allocation, a primary purpose of treatment or prevention, and at least one linked result publication, added by the sponsor or found by the registry.
We looked up every linked PubMed ID in OpenAlex on the same day, and kept each work's publication date and reference list [@priem2022].
For rediscovery, we used 12 meta-analyses of controlled trials with binary outcomes from the *metadat* collection, version 1.7-4 [@metadat], which a rule in the plan selected.
All records describe trials and publications, and none describes an individual person.

### 2.2 Trials, reports and questions

A trial was eligible if the registry mapped it to at least one intervention term and one condition term from the Medical Subject Headings.
We first removed 22 intervention terms that name a comparator, a vehicle or a general kind of treatment, such as Sodium Chloride and Standard of Care.
A trial's report was its earliest linked publication dated on or after the primary completion date.
A **question** was one intervention term paired with one condition term, and terms that mapped to more than 1,000 eligible trials were dropped as too broad.

For each report, its **citable trials** were the other trials of its questions whose reports were published at least 365 days earlier.
An **index report** had at least 3 citable trials.
We excluded index reports with fewer than 10 references in OpenAlex, so that a missing reference list would not count as no citations.

### 2.3 Validation of questions

We drew 200 pairs of an index report and a citable trial at random, before any citation outcome was computed.
A rater saw both registry records and the title of each report, and did not see whether one cited the other.
A pair counted as the same question if a systematic review of the shared treatment for the shared condition would include both trials.
The rater also judged whether each report was the trial's main results report.
As the plan allowed, this rater was an AI model working from a written rubric.
The plan also asked a person to rate 50 of the pairs independently, which has not been done.

The plan fixed in advance what the validation would mean.
With at least 70% of pairs on the same question, the citation analysis would be confirmatory.
With 50% to 70%, it would use a corrected estimate, and with fewer than 50%, all citation results would be exploratory.

### 2.4 Citation outcomes

The prior research citation index (PRCI) of an index report was the share of its citable trials that it cited, matched by OpenAlex identifier.
The first hypothesis was that the median PRCI is below 0.50.
Because the validation fell below 70%, the plan made the share cited within the confirmed pairs the main estimate.
We used mixed-effects logistic regression to test whether a trial was less likely to be cited when more trials were citable, and whether citation changed with publication year [@bates2015].
The model adjusted for trial phase, an industry sponsor and the number of references, with random intercepts for report and question, and was fitted with a faster approximation (nAGQ = 0) because the standard fit did not finish.
We tested whether the largest earlier trial was cited more often than the others with a paired Wilcoxon signed-rank test.
These three tests were adjusted together with the Holm method.
Confidence intervals (CI) for medians resample questions 2,000 times.
Six planned sensitivity analyses repeated the first two (Supplementary Table S1).

### 2.5 Rediscovery

For each meta-analysis, we ordered trials by year and ran a cumulative DerSimonian-Laird random-effects meta-analysis of the log risk ratio [@dersimonian1986].
We called the evidence settled at the first trial where the test statistic crossed a two-sided Lan-DeMets O'Brien-Fleming boundary at $\alpha = 0.05$ [@lan1983].
This boundary is strict when few participants have accrued, and relaxes as their number approaches the required information size, here for a 20% relative risk reduction with 80% power, adjusted for heterogeneity [@wetterslev2008].
We then counted the trials and participants published in later years, counting each trial and each arm once.

A review of the first draft asked whether the later trials repeated the same question, so we added four exploratory checks.
We reran the analysis on trials of the original comparison, where the data identify it, and for antibiotics in intensive care on trials with adequate allocation concealment.
We computed the fixed-effect risk ratio at each crossing, to see whether the crossing depended on the random-effects weights.
We also separated trials published one or two years after a crossing, which were probably already enrolling, from those published three or more years after it.

We also described how often trials say that they plan to share individual participant data.
The plan was registered before any reference list was read, and Appendix A lists every change to it.

## 3 Results

### 3.1 Most grouped trials did not study the same question

Of 76,443 downloaded records, 31,471 trials were eligible, and 11,788 were index reports with a median of 12 citable trials (Supplementary Table S2).
The rater judged 60 of the 200 random pairs (30%) to study the same question (Supplementary Table S3).
In about two thirds of the other pairs, the shared treatment was given in the same way in every arm of at least one trial, so that trial randomized something else.
Most of the rest paired populations or conditions that a review would not combine.
Of the 400 reports, 283 (70.8%) read as the trial's main results report.
By the plan's rules, all citation results are therefore exploratory.

### 3.2 Reports rarely cited earlier trials

Within the 60 confirmed pairs, the later report cited the earlier trial in 4 (6.7%; 95% CI 1.7-13.3%).
Across all 11,788 index reports, the median PRCI was 0.023 (CI 0.010-0.031), and 46.4% of reports cited none of their citable trials (Figure 1a).
These are below 0.50, in line with our first hypothesis.

Each doubling of the number of citable trials was associated with lower odds that a given trial was cited (odds ratio 0.72, CI 0.70-0.74; adjusted p<0.001; Figure 1b).
Citation was also slightly less likely in later years (odds ratio 0.95 per year, CI 0.94-0.96; adjusted p<0.001), where we expected a rise.
The largest earlier trial was not cited detectably more often than the others (adjusted p = 0.41).
The sensitivity analyses gave similar results (Figure 1, Supplementary Table S1), except that the change over time was absent among reports with a single shared question.

![**Figure 1. Citation of earlier trials in the main sample and six sensitivity analyses.** (a) Median share of citable trials that a report cited, with the 21% found by Robinson and Goodman for comparison. (b) Odds ratio for citing a given earlier trial per doubling of the number of citable trials. Bars are 95% confidence intervals. All results are exploratory, because most grouped trials did not study the same question.](figures/fig1-citation.png)

### 3.3 Trials continued after the evidence looked settled, but fewer than a raw count suggests

The cumulative evidence crossed the boundary in 7 of the 12 meta-analyses (Supplementary Table S4).
In 5 of them, trials were published in later years: 55 trials with 66,393 participants.
In the other two, the boundary was crossed only at the last trial.

These later trials differed in kind (Figure 2, Supplementary Table S5).
For intravenous magnesium, the boundary was crossed when ISIS-4, with 58,050 participants, was added, but the fixed-effect risk ratio at that point was 1.02 (CI 0.96-1.08).
The crossing came from random-effects weights that let 13 mostly small trials outweigh ISIS-4, so the 7 later trials did not follow a settled result.
At every other crossing, the fixed-effect estimate agreed with the random-effects one.
For streptokinase, all 7 later trials were published within two years of the crossing, and were probably already enrolling.
For oral anticoagulants, 13 of the 34 rows of data compared an anticoagulant with aspirin or added one to aspirin.
With only the original comparison, the boundary was crossed in 1974 instead of 1980, and 6 later trials followed.
For tiotropium, 3 of the 17 later trials used a different inhaler.
For antibiotics in intensive care, the boundary was crossed after 4 small trials, and one year later when only trials with adequate allocation concealment were included.

Counting only trials of the original comparison published three or more years after a crossing, and leaving out magnesium, 18 trials with 16,395 participants remained.
They came from 3 meta-analyses: 6 trials (6,372 participants) of oral anticoagulants, 7 (8,530) of tiotropium and 5 (1,493) of antibiotics in intensive care.
One tiotropium trial, UPLIFT, accounts for 5,993 of these participants.

![**Figure 2. Participants in trials published after the evidence crossed the boundary.** For the 5 meta-analyses with later trials, all later trials (gray) and trials of the original comparison published three or more years after the crossing (blue). For oral anticoagulants and tiotropium, the blue bar comes from a rerun on trials of the original comparison. For magnesium, the crossing was not supported by a fixed-effect analysis.](figures/fig2-later-trials.png)

### 3.4 Plans to share data became more common

Of the 31,471 eligible trials, 11.9% said that they planned to share individual participant data, 19.6% said that they did not, 4.7% were undecided and 63.7% gave no answer.
The share that planned to do so was 16.5% among trials that started in 2016, 28.8% in 2020, and 23% to 25% from 2021 to 2023.

## 4 Discussion

We asked whether a trial registry can show if new randomized trials build on earlier trials of the same treatment.
The registry gave dated reports and reference lists for tens of thousands of trials, but its terms did not identify trials of the same question.
Fewer than a third of the pairs that shared an intervention and a condition would be combined by a reviewer.

The low citation rates point in the same direction as earlier work, and they should be read with care.
The median of 2.3% is far below the 21% found by Robinson and Goodman [@robinson2011], but much of the gap may come from trials that a report had no reason to cite.
The estimate within confirmed pairs removes that dilution, and rests on only 60 pairs.
We also saw citation fall slightly over time, while earlier studies saw citation of trials and of reviews rise [@robinson2011; @jia2023].
This may reflect changes in how completely OpenAlex records reference lists, which we did not test.

The meta-analyses show that trials of a settled comparison can continue for years, in agreement with earlier work [@lau1992; @fergusson2005].
They also show that a count of later trials means little until each trial's question is read.
Setting aside other comparisons, trials that were probably already enrolling and one spurious crossing reduced the count of participants by three quarters.
Even the remaining trials may have had good reasons.
UPLIFT was designed around the decline in lung function, which the pooled outcome of exacerbations does not settle.

A better sample would start from systematic reviews.
Trials added when a review is updated share its question by construction, and one study has already used this design to ask whether trials cite earlier reviews [@jia2023].
Linking the included studies of published reviews to registry records would add start dates and sponsors, and would show whether a trial began before or after the evidence was settled.

There are several limitations.
First, a single AI rater validated the questions, and the plan's human rating is still missing, so the 30% could change.
Second, only 70.8% of the reports read as main results reports, and a reference that OpenAlex did not resolve counts as not cited, which can lower the measured citation share.
Third, the intermediate tables behind the citation results were not saved with the code, so those results cannot be checked without a new download, which would give a slightly different sample.
Fourth, the 12 meta-analyses are well-known examples, two of them share most of their trials, and one pools several complementary therapies, so they show that rediscovery occurs and not how often.
Fifth, publication years do not show when a trial started, and the three-year gap is arbitrary.

Altogether, we recommend that studies of whether research accumulates take their questions from systematic reviews, and that they read what each later trial asked before calling it redundant.

## Data and Code Availability

ClinicalTrials.gov records and OpenAlex works are public, and *metadat* is an open R package.
The registered plan, all code and the tables of the cumulative meta-analyses are in the folder projects/mmx76/P-0005-trials-building-on-trials at https://github.com/sci-commons/public-test.
The downloads, the ratings and the tables behind the citation and data sharing results were not saved there.
Rerunning that part on a later date gives a slightly different sample, because both sources change.

## Use of AI

An AI system (Claude) wrote the plan, code, analyses, ratings and this text at the direction of a person, who chose the question.
One agent wrote and ran the code, and a second agent rated the 200 pairs from a sheet without citation outcomes.
The boundary code was checked against published values for five equally spaced looks.
An AI review of the first draft questioned the rediscovery count, and a separate agent checked each point, added the exploratory checks and corrected the count.
A later rerun of the cumulative meta-analyses reproduced every number in Supplementary Tables S4 and S5.
The citation and data sharing results have not been checked in this way.
No person has yet checked the numbers.
[To be updated by the authors before submission, here and in the cover letter.]

## Author Contributions

[To be completed before submission.]

## Declaration of Competing Interests

[To be completed before submission.]

## Funding

[To be completed before submission.]

## Acknowledgements

[To be completed before submission.]

## Supplementary Material

**Table S1. Prior research citation index (PRCI) in the main sample and six sensitivity analyses.** All results are exploratory. Intervals are 95% confidence intervals.

| Sample | Index reports | Pairs | Median PRCI (95% CI) | Mean PRCI | Citing none | Odds ratio per doubling of citable trials (95% CI) | Odds ratio per year (95% CI) |
|---|---|---|---|---|---|---|---|
| Main | 11,788 | 294,613 | 0.023 (0.010 to 0.031) | 0.118 | 46.4% | 0.72 (0.70 to 0.74) | 0.952 (0.944 to 0.959) |
| S1: at least 5 citable trials | 9,461 | 286,694 | 0.028 (0.017 to 0.037) | 0.092 | 43.6% | 0.73 (0.70 to 0.75) | 0.948 (0.941 to 0.956) |
| S2: no one-year lag | 12,820 | 336,207 | 0.027 (0.017 to 0.036) | 0.120 | 44.8% | 0.73 (0.71 to 0.75) | 0.954 (0.947 to 0.960) |
| S3: narrow questions (terms with at most 200 trials) | 5,361 | 63,753 | 0.040 (0.019 to 0.056) | 0.155 | 47.1% | 0.68 (0.64 to 0.71) | 0.967 (0.956 to 0.979) |
| S4: drug and biological trials | 7,757 | 164,386 | 0.042 (0.033 to 0.050) | 0.137 | 41.6% | 0.71 (0.69 to 0.74) | 0.951 (0.943 to 0.960) |
| S5: one shared question | 6,425 | 83,062 | 0.000 (0.000 to 0.000) | 0.148 | 53.5% | 0.57 (0.54 to 0.60) | 0.999 (0.987 to 1.011) |
| S6: one intervention term | 3,351 | 41,836 | 0.000 (0.000 to 0.000) | 0.170 | 54.6% | 0.63 (0.57 to 0.69) | 0.958 (0.940 to 0.976) |

**Table S2. Building the citation sample from ClinicalTrials.gov.**

| Step | Trials or reports |
|---|---|
| Randomized treatment or prevention trials with a RESULT or DERIVED reference | 76,443 |
| With a reference that has a PubMed ID | 75,984 |
| With an intervention and a condition term after the 22 comparator exclusions | 38,543 |
| With a report dated in OpenAlex on or after primary completion (eligible) | 31,471 |
| Index reports (at least 3 citable trials, at least 10 references) | 11,788 |
| Index reports excluded for fewer than 10 references | 360 |
| Index-citable pairs | 294,613 |

**Table S3. Validation of 200 random pairs by an AI rater who did not see the citations.**

| Judgement | Yes | No | Unclear |
|---|---|---|---|
| Same question (a review would include both trials) | 60 (30%) | 140 (70%) | 0 |
| Index trial's report is its main results report | 147 | 51 | 2 |
| Citable trial's report is its main results report | 136 | 58 | 6 |

**Table S4. Cumulative meta-analysis of 12 published sets of trials.** The information fraction is accrued participants over the required number, at the last trial. Later trials are those published after the year of the crossing. The oral anticoagulant set has 34 rows for 31 trials, because three trials are listed once per comparison.

| Meta-analysis (outcome) | Trials | Participants | Final information fraction | Boundary crossed at trial (year) | Trials after | Participants after |
|---|---|---|---|---|---|---|
| Oral anticoagulants in coronary artery disease (death) | 34 | 23,817 | 2.10 | 16 (1980) | 14 | 16,524 |
| BCG vaccine (tuberculosis) | 13 | 357,347 | 0.24 | not crossed | 0 | 0 |
| Diuretics in pregnancy (pre-eclampsia) | 9 | 6,942 | 0.22 | not crossed | 0 | 0 |
| Topical plus systemic antibiotics (respiratory infection) | 16 | 3,024 | 0.72 | 4 (1991) | 10 | 2,289 |
| Complementary medicine in irritable bowel syndrome (response) | 19 | 1,302 | 0.33 | 19 (2006) | 0 | 0 |
| Intravenous magnesium in myocardial infarction, Egger (death) | 16 | 62,607 | 0.18 | not crossed | 0 | 0 |
| Tiotropium in COPD (exacerbation) | 22 | 23,309 | 3.21 | 5 (2005) | 17 | 19,311 |
| Azithromycin in lower respiratory infection (clinical failure) | 15 | 2,496 | 0.09 | not crossed | 0 | 0 |
| Intravenous streptokinase in myocardial infarction (death) | 33 | 36,974 | 2.92 | 21 (1986) | 7 | 18,036 |
| Acupoint P6 stimulation (nausea) | 16 | 1,826 | 0.58 | 16 (2002) | 0 | 0 |
| Intravenous magnesium in myocardial infarction, Li (death) | 22 | 72,476 | 0.57 | 14 (1995) | 7 | 10,233 |
| Anti-infective central venous catheters (bloodstream infection) | 18 | 4,990 | 0.25 | not crossed | 0 | 0 |

**Table S5. Exploratory checks of the later trials.** Fixed-effect risk ratios are at the trial where the boundary was crossed.

| Meta-analysis | Trials analysed | Boundary crossed at (year) | Fixed-effect risk ratio at crossing (95% CI) | Later trials (participants) | Published 1 or 2 years after | Published 3 or more years after |
|---|---|---|---|---|---|---|
| Oral anticoagulants | All, as planned | Sixty Plus Reinfarction (1980) | 0.80 (0.72 to 0.88) | 14 (16,524) | 3 (1,639) | 11 (14,885) |
| Oral anticoagulants | Original comparison: high or moderate intensity, no aspirin (21 of 34 rows) | Drapkin and Merskey (1974) | 0.81 (0.73 to 0.89) | 6 (6,372) | 0 | 6 (6,372) |
| Tiotropium | All, as planned | Niewoehner (2005) | 0.85 (0.78 to 0.93) | 17 (19,311) | 7 (4,259) | 10 (15,052) |
| Tiotropium | Dry-powder inhaler (19 of 22) | Niewoehner (2005) | 0.85 (0.78 to 0.93) | 14 (12,789) | 7 (4,259) | 7 (8,530) |
| Streptokinase | All, as planned | GISSI-1 (1986) | 0.83 (0.77 to 0.89) | 7 (18,036) | 7 (18,036) | 0 |
| Intravenous magnesium (Li) | All, as planned | ISIS-4 (1995) | 1.02 (0.96 to 1.08) | 7 (10,233) | 1 (61) | 6 (10,172) |
| Topical plus systemic antibiotics | All, as planned | Blair (1991) | 0.25 (0.17 to 0.37) | 10 (2,289) | 5 (796) | 5 (1,493) |
| Topical plus systemic antibiotics | Adequate allocation concealment (9 of 16) | Winter (1992) | 0.43 (0.33 to 0.56) | 3 (1,306) | 0 | 3 (1,306) |

## Appendix A. Changes to the registered plan

**Table A1. Changes to the registered plan.**

| Plan | What was done | Why |
|---|---|---|
| Quote ClinicalTrials.gov and OpenAlex terms in dataset notes in `datasets/` before any analysis | Not done; the repository's `datasets/` folder now holds only the restricted and no-AI lists | The repository rules changed after registration; neither source is on either list, and OpenAlex data are CC0 |
| Commit the list of identifiers analyzed, the validation ratings and summary tables | Code committed; identifiers, ratings and per-trial tables kept off the repository, and the citation tables are only in this manuscript | The repository rules now forbid derived tables |
| A person rates 50 of the 200 validation pairs and kappa is reported | Not yet done | Needs a person |
| Two-sided Lan-DeMets O'Brien-Fleming boundary at alpha 0.05 | Implemented with alpha/2 spent on each side, the form used by standard software | The plan did not say which of the two common two-sided forms to use |
| Cluster bootstrap resampling questions | Each index report assigned to its question with the most citable trials, and those questions resampled | Index reports can belong to several questions |
| S4, drug and biological interventions only | Trials whose listed interventions are all of type Drug or Biological | The plan did not define it further |
| M2 outcome: number of trials and participants after the conclusion | Multi-arm trials listed once per comparison counted once, with shared arms counted once (55 trials and 66,393 participants after, not 57 and 66,493) | The first draft counted dataset rows as trials |
| Not in the plan | Four checks of the rediscovery count (Section 2.5; Table S5) | Added after an AI review of the first draft; exploratory |

## References
