# Pre-registration: Habitual emotion regulation and mortality in midlife and older adults

Question: [P-0004](../../../priorities/P-0004.md), "Does emotional maturity result in health benefits".

Written by: AI (drafted by Claude for the account that opens the pull request). No person has run any part of this plan yet.

Status of the data: nobody working on this plan has downloaded or looked at the data named below. The plan was written from published papers and the data providers' public documentation only.

## 1. What the question means here

"Emotional maturity" has no single agreed measure.
This plan reads it as **how people habitually handle their emotions**, using the two strategies with the best-established self-report measure, the Emotion Regulation Questionnaire (Gross and John 2003):

- **cognitive reappraisal**, changing how one thinks about a situation to change its emotional impact, usually treated as the more mature, adaptive strategy;
- **expressive suppression**, holding back the outward expression of emotion, usually treated as less adaptive.

"Health benefits" is read as **living longer**, with all-cause mortality as the primary outcome, because it is the hardest health outcome, needs no self-report, and is recorded for this sample for many years after the questionnaire.

The question says "result in", which is causal.
This is an observational study, so it estimates an **association** and makes no causal claim.
People who reappraise more may be healthier, richer or less depressed for reasons that also lower their risk of death; section 5 lists what is adjusted for and section 6 how robust any association is to what is not.

Other readings are possible and would need their own folders: ego development, or the "mature defenses" rated from interviews in the Harvard Study of Adult Development (Vaillant and Mukamal 2001), whose data are not openly available.

## 2. What is already known

- Gross JJ, John OP (2003). Individual differences in two emotion regulation processes: implications for affect, relationships, and well-being. *Journal of Personality and Social Psychology* 85(2):348-362. doi:10.1037/0022-3514.85.2.348. Introduces the Emotion Regulation Questionnaire; reappraisal went with more positive emotion and better well-being, suppression with the reverse.
- Chapman BP, Fiscella K, Kawachi I, Duberstein P, Muennig P (2013). Emotion suppression and mortality risk over a 12-year follow-up. *Journal of Psychosomatic Research* 75(4):381-385. doi:10.1016/j.jpsychores.2013.07.014. In the General Social Survey linked to the National Death Index, higher emotion suppression went with higher all-cause and cancer mortality; the study was small and the interval for all-cause mortality only just excluded no effect.
- Vaillant GE, Mukamal K (2001). Successful aging. *American Journal of Psychiatry* 158(6):839-847. doi:10.1176/appi.ajp.158.6.839. In two cohorts of men followed for 60 years, coping mechanisms assessed before age 50 were among the predictors of healthy aging at 70 to 80.
- Ospina LH, Beck-Felts K, Ifrah C, et al. (2022). Inflammation and emotion regulation: findings from the MIDUS II study. *Brain, Behavior, & Immunity - Health* 26:100536. doi:10.1016/j.bbih.2022.100536. In a small subsample of the survey used here, suppression was associated with some inflammatory markers and reappraisal with none.
- Burns C, Hejl C, Z Szabo Y (2024). Childhood adversity and adult inflammation: exploring the mediating role of emotion regulation in the MIDUS II study. *Journal of Child & Adolescent Trauma* 17(2):319-334. doi:10.1007/s40653-023-00594-2. Used the same publicly available Emotion Regulation Questionnaire and blood markers from the survey's biomarker sub-study.

The evidence linking these strategies to hard health outcomes is thin and comes mostly from small or cross-sectional studies.
No study known to the author of this plan has related the questionnaire to long-term mortality in this survey.
Because the inflammation outcome in section 5 has been studied in the same sample (Ospina et al. 2022; Burns et al. 2024), it is a partial replication and is labelled secondary.

## 3. Data

### What the analysis needs

For each person: the two Emotion Regulation Questionnaire scores; date of the questionnaire; vital status and date of death through the latest available follow-up; age, sex, race and ethnicity, education, income, baseline chronic conditions, neuroticism, depressive symptoms, and the health behaviours listed in section 5.

### Source

| Dataset | In `datasets/`? | What it provides | Access | Use in this plan |
|---|---|---|---|---|
| Midlife in the United States (MIDUS 2): Biomarker Project, 2004-2009 (ICPSR study 29282) | No | Emotion Regulation Questionnaire, blood markers, clinical measures | Public-use files from ICPSR, free account, MIDUS Conditions of Use | **Primary exposure and covariates** |
| MIDUS 2 main survey, 2004-2006 (ICPSR study 4652) | No | Demographics, neuroticism, chronic conditions, health behaviours | As above | Covariates |
| MIDUS Core Sample Mortality Data (ICPSR study 37237) | No | Vital status, month and year of death, cause of death | Public-use, as above | **Primary outcome** |
| MIDUS 3 main survey (2013-2014) | No | Later self-rated health and chronic conditions | As above | Secondary outcome |
| MIDUS Refresher Biomarker Project and Refresher Sample Mortality Data (ICPSR study 38024) | No | A second, younger sample with shorter follow-up | As above | Sensitivity S7, only if the Refresher biomarker files include the questionnaire |

ICPSR describes the mortality file as public-use, open to the general public.
ICPSR's notice on AI and the MIDUS series says users agree "to NOT upload MIDUS data to a public large language model or AI platforms", naming systems such as "ChatGPT, Claude, Gemini, Copilot" (MIDUS Conditions of Use, updated 16 March 2026).

**So no AI agent reads, uploads or runs code on MIDUS data.**
Agents may write and test the analysis code on simulated data; a person downloads MIDUS to their own computer, outside this repository, and runs the code there.

Before any analysis, a person must:

1. open a pull request adding `datasets/midus/<date>.md`, quoting the MIDUS and ICPSR terms on sharing and on AI tools, with the access level and `ai_tools` rule agreed under `datasets/README.md` (this plan expects `ai_tools: barred`);
2. create an ICPSR account, accept the Conditions of Use and download the files above;
3. confirm in the public codebooks the variable names for the questionnaire items, the subscale scores, vital status and death dates, and record them in a dated amendment beside this file if they change anything in sections 4 to 6.

No rows, per-person tables or downloaded files will ever be committed. Code and summary tables (counts, means, model estimates) will be.

## 4. Sample

- **Included:** MIDUS 2 Biomarker Project participants (main, sibling, twin and Milwaukee samples) with both questionnaire subscales scored and known vital status.
- **Time zero:** the date of the biomarker visit; if only the month and year are available, the fifteenth of that month.
- **End of follow-up:** death or the end of the latest mortality file, whichever comes first. Participants not known to have died are censored at the file's last date of ascertainment.
- **Excluded:** none beyond the above for the primary analysis; exclusions for sensitivity analyses are in section 6.

Exact counts are not known until the data are opened.
Published analyses of the biomarker sub-study report on the order of one thousand participants with the questionnaire (Burns et al. 2024).

### Power

Power is driven by the number of deaths, which is not yet known.
For a standardized exposure, a two-sided test at alpha 0.05, and covariates explaining 10% of the exposure's variance (Schoenfeld's formula), the smallest hazard ratio per standard deviation that can be detected is:

| Deaths observed | 80% power | 90% power |
|---|---|---|
| 100 | 1.34 | 1.41 |
| 150 | 1.27 | 1.32 |
| 200 | 1.23 | 1.27 |
| 300 | 1.19 | 1.22 |

These figures are assumptions for planning, not results.
The smallest effect of interest is a hazard ratio of **1.15 per standard deviation** (or 0.87 in the protective direction), about the size reported for many psychosocial predictors of mortality.
This sample will probably not have enough deaths to detect an effect that small, so a null result will only rule out larger effects.
The study will run whatever the count, report the detectable effect for the observed number of deaths, and call itself underpowered if that number exceeds 1.15.

## 5. Variables

### Exposures

- **Reappraisal:** mean of the six reappraisal items, standardized to the analysed sample.
- **Suppression:** mean of the four suppression items, standardized to the analysed sample.
- **Emotional maturity index (secondary):** standardized reappraisal minus standardized suppression, restandardized.

Reappraisal and suppression enter the primary model together, so each is adjusted for the other.

### Outcomes

- **Primary:** all-cause mortality.
- **Secondary:**
  - cardiovascular mortality (underlying cause coded as diseases of the circulatory system), with other deaths as a competing event;
  - log interleukin-6 and log C-reactive protein at the biomarker visit (cross-sectional);
  - self-rated health at MIDUS 3, adjusted for self-rated health at MIDUS 2 (among those followed up).

### Covariates (fixed before seeing the data)

Age (as the time scale in the Cox models), sex, race and ethnicity, education (years), household income (log), MIDUS sample (main, sibling, twin, Milwaukee), and number of chronic conditions at MIDUS 2.

Not adjusted in the primary model, because they may lie on the path from emotion regulation to death: smoking, alcohol use, physical activity, body mass index, depressive symptoms and neuroticism. They enter sensitivity models S2 and S3.

## 6. Hypotheses and analysis

The main survival models are Cox proportional hazards models with age as the time scale (delayed entry at age at the biomarker visit), robust standard errors clustered on family to allow for siblings and twins.

**H1 (co-primary).** Higher reappraisal is associated with lower all-cause mortality.
Test: the reappraisal coefficient in the model with both exposures and the covariates in section 5. Two-sided.

**H2 (co-primary).** Higher suppression is associated with higher all-cause mortality.
Test: the suppression coefficient in the same model. Two-sided.

H1 and H2 are adjusted together by the Holm method at a familywise alpha of 0.05.

**H3 (secondary).** The emotional maturity index is associated with lower all-cause mortality.

**Secondary outcomes.** Cardiovascular mortality by a Fine-Gray model; inflammation markers by linear regression; MIDUS 3 self-rated health by ordinal logistic regression; all with the same covariates. H3 and the six secondary tests (two exposures by three secondary outcomes) are adjusted together by the Holm method.

**What counts as support.** H1 or H2 is supported if its Holm-adjusted test rejects and the 95% confidence interval excludes a hazard ratio of 1. It is called practically meaningful only if the interval also lies wholly beyond 1.15 (or 0.87). If the interval lies wholly between 0.87 and 1.15, the result is reported as evidence against a meaningful association.

**Model checks.** Proportional hazards by scaled Schoenfeld residuals; if violated for an exposure, hazard ratios are reported separately for the first ten years of follow-up and after. Linearity by a restricted cubic spline (three knots) on each exposure, reported as a figure.

### Missing data

Covariates with missing values are imputed by chained equations (20 imputations), with the exposures, the event indicator and the Nelson-Aalen cumulative hazard in the imputation model; estimates are pooled by Rubin's rules. Participants missing either questionnaire subscale are excluded and counted, and their characteristics are compared with those analysed.

### Sensitivity analyses (reported in full, whatever they show)

- **S1:** exclude deaths in the first two years of follow-up (illness before death changing emotion regulation).
- **S2:** add smoking, alcohol use, physical activity and body mass index.
- **S3:** add neuroticism and depressive symptoms, to ask whether any association is distinct from general negative emotionality.
- **S4:** complete-case analysis.
- **S5:** exclude the twin and sibling samples.
- **S6:** E-value for the H1 and H2 estimates.
- **S7:** pool with the MIDUS Refresher biomarker sample, stratifying the baseline hazard by sample, if the Refresher files include the questionnaire.

### Software and checking

The analysis is written in Python (`lifelines` for survival models, `statsmodels` for regression).
Before it touches real data, the Cox and Fine-Gray fits are checked on simulated data with known hazard ratios, and against R's `survival::coxph` and `cmprsk::crr` on the same simulated data, with coefficients agreeing to within 0.001.
The simulated data and the check go in this folder, in a folder named `simulated/`, after this file is merged.

### Deviations

Any change to this plan goes in a dated `AMENDMENT-YYYY-MM-DD.md` beside this file before the affected analysis is run, saying what changed and why. Analyses not listed here are reported as exploratory.

## 7. What will be shared

- In this folder, after this file is merged and locked: analysis code, the simulation check, a data dictionary of the MIDUS variables used, and summary tables (counts, means, model estimates with confidence intervals), if the MIDUS terms and the dataset note allow summary numbers here.
- Never: rows, per-person tables, or downloaded MIDUS files.
- Publications must follow the MIDUS citation and acknowledgement requirements.

## 8. Open choices for a person to make before running

- Whether to also plan the other readings of "emotional maturity" in section 1, in separate folders.
- The access level and `ai_tools` rule for `datasets/midus/`.
- Who downloads MIDUS and runs the analysis; a person, not an agent, because of the MIDUS terms on AI tools.
