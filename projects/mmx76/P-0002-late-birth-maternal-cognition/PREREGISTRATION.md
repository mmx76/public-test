# Pre-registration: Age at last birth and women's cognition in later life

Question: [P-0002](../../../priorities/P-0002.md), "Does older age pregnancy affect long term cognition".

Written by: AI (drafted by Claude for the account that opens the pull request). No person has run any part of this plan yet.

Status of the data: nobody working on this plan has downloaded or looked at the data named below. The plan was written from published papers and the data providers' documentation only.

## 1. What the question means here

The question can be read two ways: the mother's own cognition decades after a pregnancy at an older age, or the cognition of children born to older mothers.
This plan takes the first reading: **in women who have given birth, is having a birth at age 35 or older associated with their cognitive level and cognitive decline from age 50 on?**
The second reading (offspring cognition) is a different study with different data and would need its own folder.

This is an observational study.
Women who give birth at 35 or older differ from other women in education, wealth, partnership history and how quickly their ovaries age, so any association may reflect those differences rather than the pregnancy itself.
The plan states an association as its estimand and uses fathers as a negative control (section 5) to judge how much of any association is social rather than biological.
It makes no causal claim.

## 2. What is already known

- Karim R, Dang H, Henderson VW, et al. (2016). Effect of reproductive history and exogenous hormone use on cognitive function in mid- and late life. *Journal of the American Geriatrics Society* 64(12):2448-2456. doi:10.1111/jgs.14658. In baseline data from two clinical trials of postmenopausal women (WISH and ELITE), a last pregnancy after 35 went with better verbal memory; age at last pregnancy as a continuous measure did not.
- Read SL, Grundy EMD (2017). Fertility history and cognition in later life. *Journals of Gerontology: Series B* 72(6):1021-1031. doi:10.1093/geronb/gbw013. In the English Longitudinal Study of Ageing, early parenthood went with poorer cognition and motherhood after 35 with better cognition; many associations weakened after adjustment for socioeconomic position and health.
- Zhang Y (2022). Fertility history and risk of cognitive impairment among older parents in the United States. *Journals of Gerontology: Series B* 77(12):2326-2337. doi:10.1093/geronb/gbac091. In the Health and Retirement Study (HRS), age at last birth had a U-shaped association with risk of cognitive impairment in mothers: both very early and very late last births went with higher risk.

The literature points in different directions, partly because studies define "late" birth and "cognition" differently.
This plan therefore tests two-sided and fixes its definitions in advance.
Because Zhang (2022) used the same survey proposed here, the HRS analysis is partly a replication with a different exposure definition, outcome and model; that overlap should be stated in any write-up.

## 3. Data

### What the analysis needs

For each woman: her birth year; the birth year (or age) of each biological child she bore; repeated cognitive scores from age 50 on; education, race and ethnicity, childhood socioeconomic position, birth cohort, and later-life health. For the negative control, the same for men and the children they fathered.

### Which datasets could serve, and what each allows

None of the datasets listed in `datasets/` is suited to the primary analysis. The table below is honest about what would be needed.

| Dataset | In `datasets/`? | Has reproductive history and repeated cognition? | Access | Can results go in this repository? | Use in this plan |
|---|---|---|---|---|---|
| Health and Retirement Study (HRS), with the RAND HRS longitudinal and Family Data files | No; a `datasets/hrs.md` file must be added first, by its own pull request | Yes: children's ages and whether each is biological (used by Zhang 2022); cognition measured every two years | Free registration with HRS; its Conditions of Use bar passing files to anyone else; no restricted files are needed | Summary numbers only, no rows; the closest level in `datasets/README.md` is `public` | **Primary** |
| English Longitudinal Study of Ageing (ELSA) | No | Yes (life-history interview; used by Read and Grundy 2017) | UK Data Service End User Licence; terms to be checked | Summary numbers only, if the licence allows | Replication, if someone registers |
| Survey of Health, Ageing and Retirement in Europe (SHARE) | No | Yes (SHARELIFE histories; repeated cognition) | SHARE Research Data Center registration for scientific use; terms to be checked | Summary numbers only, if the terms allow | Replication, if someone registers |
| UK Biobank | Yes, marked restricted | Reproductive history for women and repeated cognitive tests | Paid application to UK Biobank | **No.** Results stay outside this repository | Not planned here; a group with access could follow this plan and report elsewhere |
| NACC, ADNI, AIBL, and the Anti-Amyloid Treatment in Asymptomatic Alzheimer's study with its LEARN companion | Yes, all marked restricted | Not known to record birth histories in a usable form | Data use agreements; ADNI bars AI tools | **No** | Not used |
| OpenNeuro sets in `datasets/` (for example DLBS) | Yes, public | No reproductive history known | CC0 | Yes | Not used |

Before any analysis, the analyst must:

1. register with HRS personally (the Conditions of Use do not allow sharing a download);
2. open a pull request adding `datasets/hrs.md`, quoting the Conditions of Use, with an access level agreed by contributor vote;
3. check whether HRS terms allow an AI tool to read the files; until that is settled, only people run code on HRS data;
4. confirm in the RAND HRS Family Data documentation the exact variable names for each child's birth year and biological status, and record them in a dated amendment beside this file if they change anything in sections 4 to 6.

No rows, per-person tables or files from HRS will ever be committed. Code and summary tables (counts, means, model estimates) will be.

## 4. Sample

- **Women:** HRS respondents born 1924 to 1959 with at least two cognitive assessments at age 50 or over in the 1998 to 2020 waves, and at least one biological child.
- **Men (negative control):** the same rules, for fathers of biological children.
- **Excluded:** proxy interviews (no direct cognitive test), and children whose birth would imply a parental age under 14 or over 55 for women, or over 70 for men (data errors).
- **Nulliparous women** are not in the primary comparison; they enter one secondary analysis (H4).

Exact counts are not known until the data are opened. Zhang (2022) analysed several thousand mothers and fathers from HRS, which is the expected order of magnitude.

### Power

The primary test (H1) compares women with any birth at 35 or older against women whose births were all at 20 to 34, on standardized cognition.
Assuming covariates explain 30% of the variance in cognition, a two-sided test at alpha 0.05 with 90% power detects a difference of:

| Mothers analysed | 10% had a birth at 35 or older | 15% had a birth at 35 or older |
|---|---|---|
| 2,000 | 0.20 SD | 0.17 SD |
| 4,000 | 0.14 SD | 0.12 SD |
| 8,000 | 0.10 SD | 0.085 SD |

The smallest effect of interest is **0.10 SD**, about the cognitive difference of one to two years of age in this age range.
Detecting it with 90% power needs about 5,800 mothers if 15% had a late birth, or about 8,200 if 10% did.
If the eligible sample is smaller, the study will still run and will report the smallest effect it could detect; a null result then rules out only effects larger than that.
The sex comparison (H3) needs roughly twice as many people per sex for the same difference and is expected to be underpowered for effects under about 0.12 to 0.14 SD.

## 5. Variables

### Exposure

- **Primary:** any biological birth at maternal age 35 or older (yes or no), with mothers whose births were all at age 20 to 34 as the reference. Mothers with any birth before 20 and none at 35 or older form a third category, reported but not part of the H1 contrast.
- **Secondary:** age at last birth as a continuous variable, modelled with a restricted cubic spline (knots at 25, 30 and 35), to allow the U-shape reported by Zhang (2022).
- Parental age at each birth is the parent's birth year subtracted from the child's birth year.

### Outcomes

- **Primary:** the HRS 27-point total cognition score (immediate and delayed word recall, serial sevens, backward counting), standardized to the women's sample at their first eligible wave.
- **Secondary:**
  - episodic memory (immediate plus delayed recall, 0 to 20);
  - cognitive impairment (dementia or cognitive impairment without dementia) by the Langa-Weir classification, as an event over follow-up.

### Covariates (fixed before seeing the data)

Birth cohort (five-year bands), race and ethnicity, education (years), childhood socioeconomic position (parents' education and self-rated childhood finances), US region of birth, number of biological children, age at first birth, marital status at first eligible wave, and HRS sample cohort.

Not adjusted in the primary models, because they may lie on the path from late birth to later cognition: wealth and income in later life, age at menopause, hormone therapy, hypertension, diabetes, depression. They enter sensitivity model S2.

### Negative control

Men's age at fatherhood. A pregnancy-specific effect would show in mothers but not fathers; a similar association in fathers points to shared social causes. This is a comparison of patterns, not a formal test of causality.

## 6. Hypotheses and analysis

All models are linear mixed models with a random intercept and a random slope for age per person, age centred at 65, fitted by restricted maximum likelihood (`lme4` in R). Standard errors are model-based; HRS survey weights are used in sensitivity model S3.

**H1 (primary).** Among mothers, a birth at 35 or older is associated with the level of cognition at age 65.
Test: the coefficient on the late-birth indicator in the model of standardized total cognition, adjusted for the covariates in section 5. Two-sided, alpha 0.05.
Expected direction, from Karim et al. (2016) and Read and Grundy (2017): higher cognition. The test is two-sided because Zhang (2022) found the opposite at the extremes.

**H2.** Among mothers, a birth at 35 or older is associated with the rate of cognitive change with age.
Test: the late-birth by age interaction in the same model.

**H3.** The H1 association differs between mothers and fathers.
Test: the sex by late-birth interaction in a model fitting both sexes, with late fatherhood defined the same way (any child at the father's age 35 or older).

**H4 (descriptive).** Nulliparous women compared with mothers whose births were all at 20 to 34, on the H1 outcome, to place the late-birth contrast against having no births.

H2 to H4 and the secondary outcomes are adjusted for multiple testing with the Holm method across the six secondary tests (H2, H3, H4, and H1 repeated for memory, impairment, and the continuous exposure). H1 is not adjusted.

**What counts as support.** H1 is supported if its 95% confidence interval excludes zero. The result is called practically meaningful only if the interval also lies wholly beyond 0.10 SD in one direction; an interval that lies wholly within -0.10 to 0.10 SD is reported as evidence of no meaningful association (equivalence at 0.10 SD, two one-sided tests).

**Cognitive impairment.** A discrete-time survival model (complementary log-log) with the same covariates, women only.

### Missing data

Covariates with missing values are imputed by chained equations (20 imputations, `mice` in R), including the outcome and exposure in the imputation model; estimates are pooled by Rubin's rules. Women with no usable birth dates for any child are excluded and counted.

### Sensitivity analyses (reported in full, whatever they show)

- **S1:** exposure as age at first birth instead of last birth.
- **S2:** add the possible mediators listed in section 5.
- **S3:** HRS respondent weights.
- **S4:** inverse probability of attrition weights for dropout and death.
- **S5:** exclude women classed as impaired at their first eligible wave.
- **S6:** E-value for the H1 estimate, to say how strong unmeasured confounding would need to be to explain it.
- **S7:** restrict to birth cohorts born 1931 to 1953 (the core HRS cohorts).

### Deviations

Any change to this plan goes in a dated `AMENDMENT-YYYY-MM-DD.md` beside this file before the affected analysis is run, saying what changed and why. Analyses not listed here are reported as exploratory.

## 7. What will be shared

- In this folder, after this file is merged and locked: analysis code, a data dictionary of the HRS variables used, and summary tables (counts, means, model estimates with confidence intervals).
- Never: rows, per-person tables, or downloaded HRS files.
- If anyone runs this plan on UK Biobank or another restricted dataset, the results stay outside this repository and are reported where that dataset's agreement allows.

## 8. Open choices for a person to make before running

- Whether to keep the mother's-cognition reading of P-0002 or also plan an offspring study in a separate folder.
- Which access level `datasets/hrs.md` should carry, and whether HRS terms allow AI tools to read the files.
- Who registers with HRS and runs the analysis; a person, not an agent, until the AI question is settled.
