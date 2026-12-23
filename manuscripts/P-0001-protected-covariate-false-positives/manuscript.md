# Controlling false positives after ComBat harmonization in multi-site neuroimaging studies

*Written by AI (Claude); see Use of AI.*
*Items in square brackets are left for the people who submit it.*

*Pre-registration: [P-0001](https://github.com/sci-commons/public-test/blob/main/projects/mmx76/P-0001-protected-covariate-false-positives/PREREGISTRATION.md), with an [amendment](https://github.com/sci-commons/public-test/blob/main/projects/mmx76/P-0001-protected-covariate-false-positives/AMENDMENT-2026-12-21-abide.md) that adds ABIDE. (Temporary note, to move into its own section before submission.)*

## Abstract

Multi-site neuroimaging studies often remove site effects with ComBat before they test for a difference between cases and controls.
Users are advised to protect the variable they plan to test by including it in the ComBat model, or to fit ComBat on controls only.
In genomics, protecting the tested variable is known to exaggerate group differences when groups are spread unevenly across batches.
Here, we asked which analyses after ComBat keep false positives near their target in brain measures with real site effects.
We assigned random outcomes to 3,831 participants at 9 sites of the Reproducible Brain Charts, so that every significant association was a false positive.
Including site as a covariate in the final model kept the false positive rate near its 5% target in every setting, whichever way ComBat was run.
Without site in the final model, the rate depended on how evenly cases were spread across sites.
With a protected case-control status, it was 4.6% when sites were balanced and 14.7% under strong imbalance.
Contrary to our expectations, controls-only ComBat gave a higher rate of 19.0% under strong imbalance, and protecting a continuous outcome gave up to 30.5%.
Random case status in a second dataset with 24 sites gave similar results, although the real imbalance of autism diagnosis there was mild and caused little inflation.
We recommend that studies keep site in the final model after ComBat, and we give a formula that predicts the false positive rate from the share of the outcome's variance that site explains.

**Keywords:** harmonization; ComBat; site effects; false positive rate; multi-site studies; case-control studies

## 1 Introduction

Large neuroimaging studies pool data across sites to reach sample sizes that no single site can collect.
However, scanners and acquisition protocols differ, and the resulting site effects can be as large as the biological effects of interest.
ComBat is a widely used way to remove them.
It estimates a location and scale shift for each site and feature, and shrinks these estimates with empirical Bayes [@johnson2007; @fortin2018].

ComBat should not remove real biology along with the site effects.
Users therefore include the variables of interest in the ComBat model, which protects them from adjustment.
When cases and controls are spread evenly across sites, this is harmless.
When they are not, part of a site's difference could reflect either the site or the outcome, and ComBat has to divide it between the two.
The later test then treats the harmonized values as raw measurements, and ignores the error in that division.
In gene expression and DNA methylation studies, protecting group status in this way exaggerated group differences when groups were unbalanced across batches [@nygaard2016; @zindler2020], and two-step batch correction in general can either exaggerate or weaken significance [@li2023].

Studies in neuroimaging have been more reassuring.
In a comparison of schizophrenia and control groups from 33 sites, diagnosis was protected in ComBat, and the final model left out site [@radua2020].
When diagnosis was shuffled within sites, 2.5% of the shuffled datasets had any significant region after correction for multiple comparisons, and the authors recommended leaving site out of the model after ComBat.
In a study of traveling participants, false positive rates after ComBat did not significantly exceed 5% [@richter2022].
Neither study varied how unevenly cases were spread across sites, which is what matters in genomics.

An alternative is to estimate site effects in controls only and apply them to everyone.
This has been recommended for diffusion MRI [@jodoin2025], and ComBat-Predict makes it straightforward [@xin2026; @comfam].
Because case labels never enter the ComBat model, it may seem to avoid the problem.
To our knowledge, no published study has measured how the false positives of either approach grow with imbalance in brain measures with real site effects.

Here, we evaluated ComBat with a protected outcome, controls-only ComBat and ComBat without the outcome on data where every association is a false positive.
We used random and shuffled outcomes in the Reproducible Brain Charts (RBC), simulated data, and the Autism Brain Imaging Data Exchange (ABIDE I and II).
We found that both common approaches inflated false positives as imbalance grew, and that including site in the final model prevented it.

## 2 Methods

### 2.1 Data and ethics

We used participant tables, T1 quality control tables and FreeSurfer brain measures from five RBC studies: BHRC, CCNP, HBN, NKI and PNC [@rbc].
We kept one scan per participant, from the earliest session that passed quality control, for participants aged 5-22 with recorded sex, in sites with at least 50 such participants.
This gave n=3,831 participants in 9 sites, with n=54 to n=1,428 per site.
Of these, 3,553 had a p-factor score, a measure of general psychopathology.
The 20 features were the left and right volumes of the thalamus, caudate, putamen, pallidum, hippocampus, amygdala and nucleus accumbens, left and right mean cortical thickness and surface area, total gray matter volume and estimated total intracranial volume.
RBC's total gray matter volume was too high for 487 participants from HBN, including all n=471 at one site.
Their scans had voxels of about 0.51 mm³, and the volume appeared to count each voxel as 1 mm³, which made it about 22% larger than the sum of its parts.
We found this after the results were known, so we report the registered analysis with this feature, and repeat it without the feature and with the feature rebuilt from its parts.

ABIDE I and II pool autistic and typically developing participants across many sites [@dimartino2014; @dimartino2017].
We used FreeSurfer 5.1 outputs for ABIDE I and FreeSurfer 6 outputs for ABIDE II.
We included participants aged 6-30, and excluded ABIDE I participants rated as failing anatomical quality control by either rater.
Within each site, we also excluded participants with any feature more than 5 scaled median absolute deviations from the site median, without regard to diagnosis.
We left out ABIDE II collections that re-scanned ABIDE I participants, and ABIDE II outputs were available for 668 of its 1,007 listed participants.
Each ABIDE I sample and each ABIDE II collection was treated as its own site, so FreeSurfer version is part of the site effect.
We kept sites with at least 10 participants in each group.
This gave n=1,276 participants (563 autistic, 713 typically developing) in 24 sites, with 27-62% autistic participants per site.
The features matched those in RBC, except that white surface area replaced pial surface area, which FreeSurfer 5.1 does not report.

This study analyzed only de-identified data that are already public.
[Ethics statement for the submitting institution.]

### 2.2 Harmonization approaches

All approaches used parametric empirical Bayes ComBat with location and scale adjustment, with age (a natural cubic spline with 3 degrees of freedom) and sex as covariates.
For case-control status, we compared three ComBat approaches.
**Protected ComBat** included case status in the ComBat model.
**Controls-only ComBat** was fitted on controls and applied to all participants, as in ComBat-Predict.
**ComBat without the outcome** left case status out.
For a continuous outcome, we compared protected ComBat with ComBat without the outcome.
Controls-only ComBat has no analogue there, since there is no group in which the outcome is fixed.

After harmonization, each feature was regressed on the outcome, age and sex, and the outcome coefficient was tested with a two-sided t-test at $\alpha = 0.05$.
The reference was no harmonization, with site as a fixed effect in this final model, which is valid by design.
As secondary analyses, we also added site to the final model after protected and controls-only ComBat.
Our ComBat matched neuroCombat to within 1e-7, and our controls-only version matched ComBatFamily to within 1e-11 [@neurocombat; @comfam].

### 2.3 Why both approaches can inflate false positives

Consider ComBat with location adjustment only and no shrinkage.
With the outcome $x$ protected, ComBat fits each feature on site and $x$, removes the estimated site means, and keeps the estimated effect of $x$.
Regressing the harmonized feature on $x$ without site returns the same estimate of the $x$ effect.
However, the standard error in that final test uses all of the variance of $x$, while the estimate used only its variance within sites.
Let $R^2$ be the share of the variance of $x$ explained by site.
The test statistic is then too large by a factor

$$
\lambda_{\text{protected}} = \frac{1}{\sqrt{1 - R^2}}. \qquad (1)
$$

For case-control status, $R^2 = V^2$, where $V$ is Cramér's V between case status and site.

For controls-only harmonization, each case is adjusted by its site's control mean, which carries estimation error that the final test ignores.
Let $n_{1s}$ and $n_{0s}$ be the numbers of cases and controls in site $s$, with totals $n_1$ and $n_0$, and let $\sigma^2$ be the residual variance of the feature.
The difference between case and control means then has variance $\sigma^2 \left( 1/n_1 + \sum_s (n_{1s}/n_1)^2 / n_{0s} \right)$, while the final test assumes $\sigma^2 (1/n_1 + 1/n_0)$.
The test statistic is too large by the square root of their ratio,

$$
\lambda_{\text{controls}} = k = \sqrt{\frac{1/n_1 + \sum_s (n_{1s}/n_1)^2 / n_{0s}}{1/n_1 + 1/n_0}}. \qquad (2)
$$

Sites with many cases and few controls therefore drive the inflation.

Under the null hypothesis, the correct test statistic is approximately standard normal, so a two-sided test at $\alpha = 0.05$ rejects when $\lambda |Z| > z_{0.975}$, where $Z \sim N(0, 1)$, $\lambda$ is the inflation factor from Equation (1) or (2), and $z_{0.975} \approx 1.96$ is the 97.5th percentile of the standard normal.
The expected FPR is therefore

$$
\text{FPR} = 2 \left[ 1 - \Phi\left( \frac{z_{0.975}}{\lambda} \right) \right], \qquad (3)
$$

where $\Phi$ is the standard normal cumulative distribution function.
For protected ComBat this is $2 [ 1 - \Phi( z_{0.975} \sqrt{1 - R^2} ) ]$, and for controls-only ComBat it is $2 [ 1 - \Phi( z_{0.975} / k ) ]$.
Equation (3) ignores scale adjustment, empirical Bayes shrinkage and the age and sex covariates, so we compared it with the observed rates in Results.

### 2.4 Experiments

Outcomes were drawn at random, independently of the brain measures, so any significant association was a false positive.
For case-control status, each site's case proportion was set to $\mathrm{logit}^{-1}(\mathrm{logit}(0.3) \pm d)$, with the sign drawn at random per site, and every site kept at least 5 cases and 5 controls.
We varied $d$ from 0, where every site has 30% cases, to 2, where some sites have about 76% and others about 6%.
For a continuous outcome, site means of the outcome differed by $\pm c$ within-site standard deviations, with $c$ from 0 to 2.

The **permutation experiment** kept the real brain measures, ages, sexes and sites and redrew only the outcome.
It also included the observed p-factor, shuffled within each site.
This keeps its real site differences, which explain 12% of its variance, and removes any association with the brain measures within sites.
The **simulation experiment** generated features from the age and sex effects, residual variance and site effects fitted in RBC.
Site effects were multiplied by 0, 0.5, 1 or 2, at the full and half sample sizes.
A power check added a true effect of 0.2 standard deviations for case status, or 0.1 standard deviations per unit of the continuous outcome.

In ABIDE, we first drew case status at random as in RBC.
We then shuffled the real diagnosis within each site, which keeps ABIDE's real imbalance.
Finally, we kept the real diagnosis, in the full sample and in subsamples with $d$ set to 0, 1 and 2.
The true effects of autism are unknown, so we report rejection rates there, and not false positives.
Every experiment used 1,000 replicates per setting.

### 2.5 Evaluation

The false positive rate (FPR) was the proportion of tests with p<0.05, with a 95% interval that treats each replicate as one unit.
We set a limit of 10%, double the target.
An approach was judged to cause false positives when the lower end of its interval exceeded 10%, to stay under the limit when the upper end was at or below 10%, and to be inconclusive otherwise.
Doubling is a judgment and not a standard.

The hypotheses, designs and limit were registered before any brain measure was analyzed.
We hypothesized that protected ComBat stays under the limit when the outcome is balanced and exceeds it at the strongest imbalance, for both kinds of outcome, and that controls-only ComBat stays under it at every imbalance.
We predicted no direction for the p-factor.
The person directing the study had already found false positives in a similar analysis of other data, so the first of these were not blind predictions.
ABIDE was added by amendment after the RBC results were known, and before any test that used ABIDE diagnosis.
Its hypotheses therefore ask whether the RBC results replicate.
The comparisons with the real diagnosis, and Equations (1) to (3) with their check, are exploratory.

## 3 Results

### 3.1 Protecting case-control status inflates false positives under imbalance

Protected ComBat had an FPR of 4.6% when cases were balanced across sites (95% interval 4.1-5.1%; target 5%), and 14.7% (13.7-15.6%) at the strongest imbalance (Figure 1, Table S1).
In simulation, these were 4.5% (4.2-4.8%) and 14.1% (13.6-14.6%).
Both hypotheses about protected case status were supported.
At the strongest imbalance, at least one of the 20 features remained significant after Bonferroni correction in 23% of replicates.

ComBat without the outcome erred in the other direction, with an FPR of 1.0% at the strongest imbalance.

![**Figure 1. False positive rates in the permutation experiment.** Rates are the proportion of tests with p<0.05 across 20 brain measures and 1,000 replicates with randomly drawn outcomes, for case-control status (left, by imbalance d) and a continuous outcome (right, by site difference c). The dashed line marks the target 5% and the dotted line the 10% limit. Bars are 95% intervals.](figures/fig1-permutation.png)

### 3.2 Controls-only ComBat does not prevent false positives

Contrary to our expectations, controls-only ComBat gave more false positives than protected ComBat at every imbalance above zero (Figure 1, Table S1).
Its FPR was 12.6% (11.7-13.5%) at $d = 1.5$ and 19.0% (17.9-20.1%) at $d = 2$, so it exceeded the limit at a milder imbalance than protected ComBat.
Simulation gave 12.2% (11.7-12.7%) and 18.1% (17.6-18.7%).
Neither hypothesis about controls-only ComBat was supported.

### 3.3 Protecting a continuous outcome inflates false positives more steeply

Protected ComBat had an FPR of 4.7% (4.1-5.2%) when site means of the continuous outcome were equal and 30.5% (29.3-31.6%) at the largest site differences, and simulation gave 5.1% (4.7-5.4%) and 31.6% (30.9-32.3%).
Both hypotheses were supported.
With the p-factor shuffled within sites, protected ComBat had an FPR of 6.3% (5.7-6.9%), under the limit, against 5.2% without harmonization.

### 3.4 Including site in the final model keeps the rate near its target

With site as a fixed effect in the final model, the FPR after protected or controls-only ComBat was 4.2-5.6% in the permutation experiment (Figure 2, Table S1) and 3.7-5.5% across all simulation settings.

![**Figure 2. False positive rates with and without site in the final model.** Permutation experiment, as in Figure 1, adding protected and controls-only ComBat followed by a final model that includes site as a fixed effect.](figures/fig3-site-in-model.png)

### 3.5 Inflation does not depend on the size of site effects

In simulation, the FPR of both approaches changed little between half, full and double RBC site effects, or between the full and half sample sizes (Figure 3).
Without any true site effects, inflation was smaller but still present, at 8.5% for protected ComBat and 9.4% for controls-only ComBat at $d = 2$.

Power was high for every approach.
At the strongest imbalance, the true case effect was found in 97.3% of tests without harmonization, in 97.5% after protected or controls-only ComBat with site in the final model, and in 90.2% after ComBat without the outcome.

![**Figure 3. False positive rates in the simulation experiment.** Rates by imbalance for case-control status (top) and a continuous outcome (bottom), with site effects drawn from RBC's and multiplied by 0, 0.5, 1 or 2 (columns), at the full sample size and across 1,000 replicates per setting. Lines as in Figure 1.](figures/fig2-simulation.png)

### 3.6 Random labels reproduce the inflation in ABIDE, where real imbalance is mild

With randomly drawn case status in ABIDE, protected ComBat had an FPR of 5.0% (4.5-5.5%) when balanced and 13.1% (12.2-14.0%) at the strongest imbalance, and controls-only ComBat had 17.1% (16.1-18.1%) (Figure 4).
Including site in the final model held every rate at or below 5.7%.
All three hypotheses were supported.

ABIDE's real imbalance is mild, with site explaining 3.9% of the variance of diagnosis.
When diagnosis was shuffled within sites, protected ComBat had an FPR of 5.5% (4.9-6.1%) and controls-only ComBat 6.2% (5.6-6.9%), both under the limit as predicted.

With the real diagnosis, no feature differed between groups at p<0.05 without harmonization, while protected and controls-only ComBat each made left white surface area significant (p = 0.049 and p = 0.034).
In subsamples with the strongest imbalance, the rejection rate was 4.3% without harmonization, 11.9% with protected ComBat and 20.3% with controls-only ComBat, and 4.1-4.4% when site was in the final model.

![**Figure 4. Proportion of tests with p<0.05 in ABIDE I and II.** Left, randomly drawn case status, where every rejection is a false positive. Right, the real diagnosis subsampled within each site to the same imbalance, where rejections are not known to be false. Lines as in Figure 1, across 1,000 replicates per level.](figures/fig5-abide.png)

### 3.7 A simple formula predicts the inflation

Equation (3) predicted the observed FPR closely in RBC (Figure 5).
Across replicates grouped by predicted FPR, observed rates were within 1.6 percentage points of the prediction for case-control status and within 3.8 points for a continuous outcome.
The formula overpredicted substantially when there were no true site effects.

![**Figure 5. Observed against predicted false positive rates.** Each point is one tenth of the replicates for an approach and outcome, grouped by the rate predicted by Equation (3), for the permutation experiment and the simulation experiment by size of site effects. The diagonal marks perfect agreement. Bars are 95% intervals for the observed rate.](figures/fig4-predicted-vs-observed.png)

### 3.8 An error in total gray matter volume does not change the results

Leaving out total gray matter volume, or rebuilding it from its parts, changed no hypothesis verdict (Table S2).
In the permutation experiment, no FPR moved by more than 0.2 percentage points.
In simulation, FPRs moved by at most 1.0 point.
Rates with site in the final model stayed between 3.6% and 5.6%.
Random outcomes are independent of the features, so an error in a feature changes only the site effects that ComBat has to remove, and inflation depended little on their size (Section 3.5).

## 4 Discussion

We have shown that two common ways to use ComBat before a case-control comparison inflate false positives when cases are spread unevenly across sites.
Protecting the outcome did so, more steeply for continuous outcomes than for case-control status, and fitting ComBat on controls only was worse.
Including site in the final model prevented this in every setting we tested, whichever way ComBat was run.

Equations (1) and (2) suggest why.
For protected ComBat, the final test counts variation of the outcome between sites as information, although the estimate used only variation within sites.
For controls-only ComBat, all cases at a site carry the error in that site's control mean, and imbalance places many cases at sites with few controls.
A term for site removes both problems, because cases are then compared with controls from the same site, and a shift applied to a whole site cancels.
These results agree with earlier findings for batch correction in genomics [@nygaard2016; @zindler2020; @li2023].

Our results also fit the reassuring studies in neuroimaging, if imbalance in them was mild.
ABIDE is an example: site explained 3.9% of the variance of diagnosis, and protecting it added about half a percentage point to the FPR.
A check that shuffles diagnosis within one dataset [@radua2020] therefore speaks for datasets that are about as balanced, and not for ComBat in general.
The recommendation to leave site out of the model after ComBat may not be safe for a less balanced study.

The same concern may apply beyond case-control tests.
ComBat-harmonized data are used for clustering, prediction and multivariate tests, where a term for site is harder to include.
We did not test these uses.
We also did not test ComBat-Predict in the setting it was developed for, new sites where the outcome is not yet known [@xin2026].

There are several limitations.
First, we considered parametric ComBat on 20 global and subcortical measures in children and young adults, and its extensions or regional maps may behave differently.
Second, the strong imbalance was imposed at random, so our results show what can happen and not how often it does.
Third, power was close to its maximum at this sample size, so we cannot say whether any approach costs power in smaller studies.

We recommend three steps.

- **Keep site in the final model after ComBat,** as a fixed effect, whenever the model allows it.
- **Report how much of the outcome's variance site explains.** Equation (3) turns it into an expected FPR for protected ComBat without site in the model: about 6.6% when site explains 12%, and 17% when it explains 50%.
- **Do not rely on controls-only ComBat to correct for imbalance** when cases are then compared with controls.

## Data and Code Availability

RBC data are openly available from github.com/ReproBrainChart, and ABIDE I and II from the fcp-indi bucket, all under CC BY-NC-SA.
The figures and tables here derive from them and carry the same terms.
The registered plan, its amendments, all code and summary tables are in the folder projects/mmx76/P-0001-protected-covariate-false-positives at https://github.com/sci-commons/public-test.
No data from individual people are shared.
For HBN, RBC's summary volumes that count voxels (subcortical gray, brain segmentation, mask and total gray matter volume) should be checked against their parts before use.

## Use of AI

An AI system (Claude) wrote the plan, code, analyses, figures and this text at the direction of a person, who chose the question and the designs.
The ComBat code was checked against neuroCombat and ComBatFamily.
A second download of the RBC data exposed an error in which session was used for 141 participants, which was corrected before the first draft without changing any verdict (CORRECTION-2026-12-21.md in the project folder).
For this draft, the RBC and ABIDE data were downloaded again and the whole analysis was rerun, which reproduced every results table exactly.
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

**Table S1. False positive rates in the permutation experiment.** Real brain measures with random outcomes, target 5%. Approaches differ in the harmonization step and in whether the final model includes site. Bold marks rates whose 95% interval lies above the 10% limit.

| Outcome and imbalance | No ComBat, site in model | Protected | Controls only | Protected, site in model | Controls only, site in model |
|---|---|---|---|---|---|
| Cases: 30% and 30% | 4.9% | 4.6% | 4.8% | 4.6% | 4.8% |
| Cases: 41% and 21% | 5.2% | 5.4% | 5.8% | 4.9% | 5.1% |
| Cases: 54% and 14% | 5.2% | 7.0% | 8.5% | 5.1% | 5.4% |
| Cases: 66% and 9% | 5.5% | 10.1% | **12.6%** | 5.3% | 5.6% |
| Cases: 76% and 6% | 5.2% | **14.7%** | **19.0%** | 5.0% | 5.3% |
| Continuous: 0% | 4.8% | 4.7% | | 4.6% | |
| Continuous: 17% | 5.6% | 7.5% | | 5.5% | |
| Continuous: 43% | 4.5% | **13.0%** | | 4.3% | |
| Continuous: 63% | 5.3% | **22.7%** | | 5.2% | |
| Continuous: 75% | 4.2% | **30.5%** | | 4.2% | |

For case-control status, each row gives the target share of cases in the two kinds of site. For a continuous outcome, it gives the average share of the outcome's variance explained by site.

**Table S2. False positive rates at the strongest imbalance, with total gray matter volume as registered, left out or rebuilt from its parts.** Site effects are at the size seen in RBC, at the full sample size, with 95% intervals. This check was made after the results were known.

| Experiment and outcome | Approach | As registered | Left out | Rebuilt |
|---|---|---|---|---|
| Permutation, case-control | Protected | 14.7% (13.7-15.6%) | 14.8% (13.8-15.7%) | 14.8% (13.9-15.8%) |
| Permutation, case-control | Controls only | 19.0% (17.9-20.1%) | 18.9% (17.8-19.9%) | 18.9% (17.8-20.0%) |
| Permutation, case-control | Protected, site in model | 5.0% (4.4-5.6%) | 5.0% (4.4-5.5%) | 5.0% (4.4-5.5%) |
| Permutation, case-control | Controls only, site in model | 5.3% (4.8-5.9%) | 5.3% (4.7-5.9%) | 5.3% (4.7-5.9%) |
| Permutation, continuous | Protected | 30.5% (29.3-31.6%) | 30.4% (29.2-31.5%) | 30.3% (29.1-31.4%) |
| Permutation, continuous | Protected, site in model | 4.2% (3.7-4.7%) | 4.1% (3.7-4.6%) | 4.2% (3.7-4.6%) |
| Simulation, case-control | Protected | 14.1% (13.6-14.6%) | 14.5% (14.0-15.1%) | 14.4% (13.9-15.0%) |
| Simulation, case-control | Controls only | 18.1% (17.6-18.7%) | 18.2% (17.6-18.8%) | 18.3% (17.7-18.9%) |
| Simulation, case-control | Protected, site in model | 4.9% (4.6-5.2%) | 4.5% (4.2-4.8%) | 4.6% (4.3-4.9%) |
| Simulation, case-control | Controls only, site in model | 5.2% (4.9-5.5%) | 4.8% (4.5-5.2%) | 5.1% (4.8-5.4%) |
| Simulation, continuous | Protected | 31.6% (30.9-32.3%) | 32.0% (31.2-32.7%) | 31.5% (30.8-32.1%) |
| Simulation, continuous | Protected, site in model | 4.5% (4.2-4.8%) | 4.7% (4.4-5.1%) | 4.6% (4.3-4.9%) |

## References
