# Pre-registration: Do people who reappraise their emotions live longer than people who suppress them?

Question: [P-0004](../../../priorities/P-0004.md), "Does emotional maturity result in health benefits"

Written by: AI (Claude), at the direction of the account that opens the pull request. No person has run any part of this plan yet.

## 1. What the question means here

"Emotional maturity" has no agreed measure. We take it to mean how people usually handle their emotions, using two strategies from the Emotion Regulation Questionnaire [1]. Reappraisal is changing how one thinks about a situation, and is usually treated as the more mature strategy. Suppression is holding back the expression of emotion. We take "health benefits" to mean living longer.

Previous studies are few and mixed. In a national sample, people who suppressed their emotions had higher mortality over 12 years [2]. However, a recent study in the survey we plan to use, Midlife in the United States (MIDUS), found almost no association with mortality for two related strategies, measured with other questionnaires. The hazard ratio was 1.01 (95% interval 0.88 to 1.16) for positive reinterpretation and 1.04 (0.89 to 1.20) for anger suppression. It found higher mortality in people whose use of different strategies varied more [3].

To our knowledge, no study has related the Emotion Regulation Questionnaire to mortality in MIDUS. Here, we ask whether reappraisal and suppression on this questionnaire are associated with mortality. The study is observational, so it can't show that emotional maturity *results in* longer life.

## 2. Hypotheses

- **H1.** Higher reappraisal is associated with lower all-cause mortality.
- **H2.** Higher suppression is associated with higher all-cause mortality.

Given the near-null results above, we expect small associations at most.

## 3. Data

| MIDUS file (ICPSR study) | Use |
|---|---|
| MIDUS 2 Biomarker Project, 2004 to 2009 (29282) | Emotion Regulation Questionnaire, date of visit |
| MIDUS 2 main survey, 2004 to 2006 (4652) | Covariates |
| MIDUS 2 Milwaukee African American Sample, 2005 to 2006 (22840) | Covariates for the Milwaukee participants |
| Core Sample Mortality Data (37237) | Vital status and date of death |

**Terms.** The files are public-use and need a free ICPSR account. Users agree not to upload MIDUS data to AI platforms, naming Claude among others, and not to publish cells with fewer than 10 people. MIDUS is therefore on this repository's no-AI list (`datasets/no-ai.txt`), and **a person downloads the data, writes the analysis code and runs it.** AI wrote this plan and does nothing further with the data.

**What we have looked at so far.** Published papers and public documentation only. No one working on this plan has opened the data.

**The questionnaire is a short form.** The full 10 items were given only to a small group in the neuroscience project. Most of the 1,255 biomarker participants answered 4 items, 2 for each strategy [4,5]. The 2 items correlate 0.38 for reappraisal and 0.54 for suppression, which implies a reliability of about 0.55 and 0.70. True associations will therefore look weaker than they are.

## 4. Sample

We include all MIDUS 2 biomarker participants with both scores and known vital status. Follow-up starts at the biomarker visit and ends at death or at the last date covered by the mortality file.

**What this sample can detect.** An earlier paper counted 217 deaths among 1,129 biomarker participants through 2022 [6], and the current file runs to 2025. With 250 deaths, the test below has 80% power for a hazard ratio of 1.23 per SD of the measured score. Allowing for the short form, this corresponds to about 1.32 for true reappraisal and 1.28 for true suppression. These are larger than the associations in the earlier MIDUS study, so a null result will not rule out a small one.

## 5. Variables

- **Reappraisal and suppression:** the mean of the 2 items for each strategy, using the same items for everyone, including people who answered the full questionnaire. Each is standardized to the analyzed sample.
- **Outcome:** death from any cause.
- **Covariates:** sex, race and ethnicity, education, household income (log), MIDUS sample (main, sibling, twin, Milwaukee) and number of chronic conditions. Age is the time scale.

Smoking, alcohol use, physical activity, body mass index, depressive symptoms and neuroticism may lie between emotion regulation and death, so they are used only in sensitivity analyses.

## 6. Analysis

We fit one Cox proportional hazards model with reappraisal, suppression and the covariates. Participants enter at their age at the biomarker visit, and standard errors are clustered by family. Missing covariates are filled in by multiple imputation (20 datasets), with the outcome in the imputation model.

**What counts as support.** H1 is supported if the hazard ratio for reappraisal is below 1 and its two-sided test rejects after a Holm correction over the two hypotheses at 0.05. H2 is supported if the hazard ratio for suppression is above 1 and its test rejects in the same way. Any other result is no support. In every case we report the hazard ratios with 95% intervals.

We check proportional hazards with scaled Schoenfeld residuals. If the assumption fails for either strategy, we also report its hazard ratios for the first 10 years after the visit and for later years.

## 7. Sensitivity analyses and deviations

1. Leaving out deaths in the first 2 years, since illness can change how people handle emotions.
2. Adding smoking, alcohol use, physical activity and body mass index.
3. Adding depressive symptoms and neuroticism.

Anything else is exploratory and labeled so. Once this plan merges it is locked, and any change goes in a dated `AMENDMENT-YYYY-MM-DD.md` beside it, before the analysis it affects. We share the code and summary tables only, with no cell under 10 people.

## References

1. Gross JJ, John OP (2003). Individual differences in two emotion regulation processes: implications for affect, relationships, and well-being. *Journal of Personality and Social Psychology* 85(2):348-362. doi:10.1037/0022-3514.85.2.348
2. Chapman BP, Fiscella K, Kawachi I, Duberstein P, Muennig P (2013). Emotion suppression and mortality risk over a 12-year follow-up. *Journal of Psychosomatic Research* 75(4):381-385. doi:10.1016/j.jpsychores.2013.07.014
3. Ng AE, Gruenewald T, Juster RP, Trudel-Fitzgerald C (2025). Affect regulation and mortality risk: the role of allostatic load. *Biopsychosocial Science and Medicine* 87(4):259-270. doi:10.1097/PSY.0000000000001378
4. Ellis EM, Prather AA, Grenen EG, Ferrer RA (2019). Direct and indirect associations of cognitive reappraisal and suppression with disease biomarkers. *Psychology & Health* 34(3):336-354. doi:10.1080/08870446.2018.1529313
5. Jurgens S, Howard E, Einstein D, Prieto S, Hayes JP (2025). Perceived stress and cognitive decline: the moderating role of emotion regulation. *Innovation in Aging* 9(10):igaf099. doi:10.1093/geroni/igaf099
6. Yin H, Gao Z, Jia M, et al. (2025). Diminished salivary cortisol response to mental stress predict all-cause mortality in general population. *Journal of Psychosomatic Research* 189:112031. doi:10.1016/j.jpsychores.2024.112031
