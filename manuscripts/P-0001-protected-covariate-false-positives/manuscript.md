# Protecting the outcome in ComBat inflates false positives when the outcome differs across sites

*Written by AI (Claude), with no human author.*
*No number here has yet been re-derived by a person; see Use of AI.*

## Abstract

Statistical harmonization removes site effects from multi-site neuroimaging data before analysis.
ComBat is the most widely used method, and studies routinely protect the variable they plan to test, such as diagnosis, by including it in the ComBat model.
This lets scientists pool data across sites while keeping the effect of interest.
However, when the protected variable is distributed unevenly across sites, ComBat estimates site effects and the effect of interest from overlapping information, and the downstream test does not account for this.
Here, we used 20 brain measures from n=3,831 participants aged 5-22 in 9 sites of the Reproducible Brain Charts (RBC) to measure false positive rates (FPR) under random outcomes, by permutation and by simulation.
Protecting case-control status gave an FPR of 4.6% (target 5%) when cases were balanced across sites and 14.7% under strong imbalance.
Contrary to our expectations, harmonizing on controls only and applying the fit to cases, as in ComBat-Predict, was worse, with an FPR of 19.0%.
Protecting a continuous outcome whose site means differed gave an FPR of up to 30.5%, and a simple formula based on how much of the outcome's variance site explains predicted these rates closely.
In n=1,276 participants from the Autism Brain Imaging Data Exchange (ABIDE I and II), randomly drawn case status with strong imbalance across sites reproduced the inflation (13.1% protected and 17.1% controls-only).
With the real autism diagnosis shuffled within sites, ABIDE's imbalance was too mild to cause much inflation, with an FPR of 5.5% protected and 6.2% controls-only.
We recommend that studies keep site in the downstream model after harmonization, which restored the FPR to 4.2-5.6% in RBC and to at most 5.7% in ABIDE for every approach.

## Introduction

Large neuroimaging studies pool data across sites to reach sample sizes that no single site can collect.
However, differences in scanners and acquisition protocols introduce site effects that can be as large as the biological effects of interest.
Statistical harmonization methods remove these site effects after acquisition, and ComBat, which estimates a location and scale shift for each site and feature and shrinks them with empirical Bayes, is the most widely used [@johnson2007; @fortin2018].

To avoid removing real biological differences along with site effects, ComBat users include the variables they plan to test as covariates, which protects them from adjustment.
When cases and controls are spread evenly across sites, this is harmless.
When they are not, part of each site's difference could reflect either the site or the outcome, and ComBat assigns it within its own model.
The downstream test then treats the harmonized data as raw measurements.
In gene expression and DNA methylation studies, retaining group differences during batch correction inflated false positives when group and batch were unbalanced [@nygaard2016; @zindler2020].

An alternative is to estimate site effects in controls only and then apply them to all participants, which ComBat-Predict makes straightforward for new sites [@xin2026; @comfam].
Because the case labels never enter the estimation of site effects, this approach may seem to avoid the problem.
To our knowledge, no study has measured the false positives from protecting the outcome in brain measures with real site effects, compared them with controls-only harmonization, or examined continuous outcomes.

Here, we evaluated protected ComBat, controls-only ComBat and ComBat without the outcome in RBC data, and then in ABIDE I and II, with outcomes drawn at random or shuffled within sites so that any association is a false positive.
We found that protecting case-control status inflated false positives as imbalance across sites grew.
Contrary to our expectations, controls-only harmonization was worse.
Protecting a continuous outcome with site differences inflated false positives more steeply, while protecting RBC's p-factor, which differs only modestly across sites, raised the FPR only slightly.
A closed-form approximation explained most of this inflation.
We then repeated the case-control experiments on ABIDE I and II brain measures, where randomly drawn case status reproduced the inflation, while the real autism diagnosis was too evenly spread across sites to cause much.
Altogether, these results show that keeping site in the downstream model is needed whenever the outcome differs across sites.

## Methods

### Data

We used the participant tables, T1 quality control tables and FreeSurfer brain measures of five RBC studies: BHRC, CCNP, HBN, NKI and PNC [@rbc].
We kept one scan per participant, from the earliest session passing quality control, for participants aged 5-22 with recorded biological sex, in sites with at least 50 such participants.
This gave n=3,831 participants in 9 sites, ranging from n=54 to n=1,428 per site, of whom 3,553 had a p-factor score.
The 20 features were the left and right volumes of the thalamus, caudate, putamen, pallidum, hippocampus, amygdala and nucleus accumbens, left and right mean cortical thickness and surface area, total cortical gray matter volume and estimated total intracranial volume.

We then added ABIDE I and II, which pool autism and typically developing participants across many sites [@dimartino2014; @dimartino2017].
We used the FreeSurfer 5.1 outputs of ABIDE I and the FreeSurfer 6 outputs that fMRIPrep produced for ABIDE II, together with each release's phenotype tables.
Participants were aged 6-30, with autism or typical development, and ABIDE I participants rated as failing anatomical quality control by either rater were excluded.
Within each site, a participant with any feature more than 5 scaled median absolute deviations from the site median was excluded, without regard to diagnosis.
Each ABIDE I sample and each ABIDE II collection was treated as its own site, so release and FreeSurfer version are nested within site and absorbed by the site effects.
We left out ABIDE II's longitudinal UCLA and Pittsburgh collections, which re-scanned ABIDE I participants, and kept sites with at least 10 participants in each diagnostic group.
This gave n=1,276 participants (563 autistic, 713 typically developing) in 24 sites, with 27-62% autistic participants per site.
The 20 features matched those in RBC, except that white surface area replaced pial surface area, which FreeSurfer 5.1 does not report.

### Harmonization approaches

All approaches used parametric empirical Bayes ComBat with location and scale adjustment, with age (a natural cubic spline with 3 degrees of freedom) and biological sex as covariates.
For case-control status, we compared four approaches.
These were no harmonization with site as a fixed effect in the downstream model (the naive baseline), ComBat with case status protected, controls-only ComBat (fitted on controls and applied to all participants, as in ComBat-Predict), and ComBat without case status.
For a continuous outcome, we compared no harmonization, ComBat with the outcome protected, and ComBat without the outcome.
Controls-only harmonization has no analogue for a continuous outcome, since there is no group in which the outcome is fixed.
After harmonization, each feature was regressed on the outcome, age and biological sex, and the outcome coefficient was tested with a two-sided t-test at $\alpha = 0.05$.
Our ComBat implementation matched neuroCombat to within 1e-7, and our controls-only implementation matched ComBatFamily's predict step to within 1e-11 [@neurocombat; @comfam].

### Why protecting the outcome can inflate false positives

Consider ComBat with location adjustment only and no shrinkage.
With the outcome $x$ protected, ComBat fits each feature on site and $x$, removes the estimated site means, and keeps the estimated effect of $x$.
Regressing the harmonized feature on $x$ without site returns the same estimate of the $x$ effect.
However, the downstream standard error uses all of the variance of $x$, while the estimate only used the variance of $x$ within sites.
Let $R^2$ be the share of the variance of $x$ explained by site.
The naive test statistic is then too large by a factor

$$
\lambda_{\text{protected}} = \frac{1}{\sqrt{1 - R^2}}. \qquad (1)
$$

For case-control status, $R^2 = V^2$, where $V$ is Cramér's V between case status and site.

For controls-only harmonization, each case is adjusted by its site's control mean, which carries estimation error that the downstream test ignores.
Let $n_{1s}$ and $n_{0s}$ be the numbers of cases and controls in site $s$, with totals $n_1$ and $n_0$, and let $\sigma^2$ be the residual variance of the feature.
The difference between case and control means then has variance $\sigma^2 \left( 1/n_1 + \sum_s (n_{1s}/n_1)^2 / n_{0s} \right)$, while the downstream test assumes $\sigma^2 (1/n_1 + 1/n_0)$.
The test statistic is too large by the square root of their ratio,

$$
\lambda_{\text{controls}} = k = \sqrt{\frac{1/n_1 + \sum_s (n_{1s}/n_1)^2 / n_{0s}}{1/n_1 + 1/n_0}}. \qquad (2)
$$

Sites with many cases and few controls therefore drive the inflation.

Under the null hypothesis, the correct test statistic is approximately standard normal, so a two-sided test at $\alpha = 0.05$ rejects when $\lambda |Z| > z_{0.975}$, where $Z \sim N(0, 1)$, $\lambda$ is the inflation factor from Equation (1) or (2), and $z_{0.975} \approx 1.96$ is the 97.5th percentile of the standard normal.
The expected FPR is therefore

$$
\text{FPR} = 2 \left[ 1 - \Phi\!\left( \frac{z_{0.975}}{\lambda} \right) \right], \qquad (3)
$$

where $\Phi$ is the standard normal cumulative distribution function.
For protected ComBat this is $2 [ 1 - \Phi( z_{0.975} \sqrt{1 - R^2} ) ]$, and for controls-only ComBat it is $2 [ 1 - \Phi( z_{0.975} / k ) ]$.
Equation (3) ignores scale adjustment, empirical Bayes shrinkage and the age and sex covariates, so we compared it with the observed rates in Results.

### Experiments

Outcomes were drawn at random, independently of the brain measures, so any significant association was a false positive.
For case-control status, each site's case proportion was set to $\operatorname{logit}^{-1}(\operatorname{logit}(0.3) \pm d)$, with the sign drawn at random per site and $d$ ranging from 0 to 2, and every site kept at least 5 cases and 5 controls.
At $d = 2$, about 76% of participants were cases in some sites and about 6% in others.
For a continuous outcome, site means of the outcome differed by $\pm c$ within-site standard deviations, with $c$ ranging from 0 to 2.
For the p-factor, observed scores were shuffled within each site, which keeps their real site differences (site explains 12% of their variance) and removes any association with the brain measures within sites.

The **permutation experiment** kept the real brain measures, ages, sexes and sites and redrew only the outcome, across 1,000 replicates for each setting.
The **simulation experiment** generated features from each feature's fitted age and sex effects and residual variance.
Site location and scale effects were drawn from distributions fitted to RBC's site effects and multiplied by 0, 0.5, 1 or 2, at the full and half sample sizes, across 1,000 replicates for each setting.
A power check added a true effect of 0.2 standard deviations for case status, or 0.1 standard deviations per unit of the continuous outcome.

In ABIDE, three experiments used the same approaches.
In the **ABIDE shuffle experiment**, diagnosis was shuffled within each site, which keeps ABIDE's real imbalance and removes any association within sites.
In the **ABIDE imbalance experiment**, case status was drawn at random with d from 0 to 2, as in RBC.
In the **ABIDE real-diagnosis experiment**, we kept the real diagnosis and subsampled each site to the same imbalance levels ($d = 0$, 1 and 2), each across 1,000 replicates.
Because the true effects of autism are unknown, we report its results as rejection rates and as changes in the test statistic relative to no harmonization, not as false positives.

### Outcomes and pre-registration

The FPR was the proportion of tests with p<0.05, with a 95% interval treating each replicate as one unit.
We pre-registered the hypotheses, designs and a 10% cutoff before analysis (projects/mmx76/P-0001-protected-covariate-false-positives).
An approach was judged to cause false positives when the lower end of its interval exceeded 10%, and to keep false positives under the cutoff when the upper end was at or below 10%.
We hypothesized that protected ComBat keeps false positives under the cutoff when the outcome is balanced and causes false positives at the strongest imbalance, for both case-control status and a continuous outcome.
We also hypothesized that controls-only ComBat keeps false positives under the cutoff at every imbalance.
For the p-factor, we predicted no direction.
A similar analysis on another dataset had found false positives before the plan was written, so the hypotheses of inflation were not blind predictions.
We added ABIDE in a dated amendment after the RBC results were known, before any test that used ABIDE diagnosis.
Its hypotheses replicate the RBC hypotheses with randomly drawn case status, and predict, from Equation (3), that ABIDE's real imbalance keeps both protected and controls-only ComBat under the cutoff.

The analyses fall into four groups.
First, the pre-registered hypotheses were tested in the RBC permutation and simulation experiments, and in the ABIDE shuffle and imbalance experiments under the amendment.
Second, the plan pre-specified as secondary analyses ComBat without the outcome, adding site to the downstream model, the power check, family-wise false positives and rates by feature, and it pre-specified the unshuffled p-factor associations as exploratory.
Third, the amendment pre-specified as exploratory the ABIDE real-diagnosis comparisons, with and without subsampling, and the check of Equation (3) against the ABIDE results.
Fourth, Equations (1) to (3) and their check against the RBC results were not pre-registered: we derived them after the RBC results were known.

## Results

### Protecting case-control status inflates false positives under imbalance

Protected ComBat kept the FPR near its target when cases were balanced across sites, at 4.6% (95% interval 4.1-5.1%; target 5%), and inflated it as imbalance grew (**Figure 1**).
At $d = 1$, the FPR was 7.0%, at $d = 1.5$ it was 10.1% (inconclusive under the cutoff), and at $d = 2$ it was 14.7% (13.7-15.6%).
The simulation experiment gave 4.5% when balanced and 14.1% (13.6-14.6%) at $d = 2$.
At $d = 2$, at least one of the 20 features remained significant after Bonferroni correction in 23.3% of replicates.
Without harmonization, the FPR stayed between 4.9% and 5.5%, and ComBat without case status was conservative, falling to 1.0% at $d = 2$.

![**False positive rates in the permutation experiment.** Rates are the proportion of tests with p<0.05 across 20 brain measures and 1,000 replicates with randomly drawn outcomes, for case-control status (left, by imbalance d) and a continuous outcome (right, by site difference c). The dashed line marks the target 5% and the dotted line the 10% cutoff. Bars are 95% intervals.](figures/fig1-permutation.png)

### Controls-only harmonization does not prevent false positives

Contrary to our expectations, controls-only ComBat gave more false positives than protected ComBat at every imbalance above zero (**Figure 1**).
Its FPR was 8.5% at $d = 1$, 12.6% (11.7-13.5%) at $d = 1.5$ and 19.0% (17.9-20.1%) at $d = 2$, crossing the cutoff at a milder imbalance than protected ComBat.
The simulation experiment gave 12.2% at $d = 1.5$ and 18.1% at $d = 2$.
At $d = 2$, 36.9% of replicates had a Bonferroni-significant false positive.

### Protecting a continuous outcome inflates false positives more steeply

Protected ComBat gave an FPR of 4.7% when site means of the continuous outcome were equal, 7.5% at $c = 0.5$, 13.0% at $c = 1$ and 30.5% (29.3-31.6%) at $c = 2$ (**Figure 1**).
The simulation experiment gave 31.6% at $c = 2$, and 71.3% of permutation replicates at $c = 2$ had a Bonferroni-significant false positive.
With the p-factor shuffled within sites, protected ComBat gave 6.3% (5.7-6.9%), under the cutoff but above the 5.2% without harmonization.
ComBat without the outcome was again conservative, falling below 0.1% at $c = 2$.

### Inflation holds across site effect sizes and sample sizes

In simulation, the FPR of protected and controls-only ComBat changed little between half, full and double RBC site effects, or between the full and half sample sizes (**Figure 2**).
Without any true site effects, inflation was smaller but still present: 8.5% for protected ComBat and 9.4% for controls-only ComBat at $d = 2$, and 18.1% for a protected continuous outcome at $c = 2$.
In the power check, every approach detected the true effect in at least 90.2% of tests, so the power check could not distinguish the approaches at this sample size.

![**False positive rates in the simulation experiment.** Rates by imbalance for case-control status (top) and a continuous outcome (bottom), with site effects drawn from RBC's and multiplied by 0, 0.5, 1 or 2 (columns), at the full sample size and across 1,000 replicates per setting. Lines as in Figure 1.](figures/fig2-simulation.png)

### Keeping site in the downstream model restores the target rate

Adding site as a fixed effect in the downstream model after protected or controls-only ComBat brought the FPR to 4.2-5.6% in the permutation experiment and 3.7-5.5% across all simulation settings (**Figure 3**).

![**False positive rates with and without site in the downstream model.** Permutation experiment, as in Figure 1, adding protected and controls-only ComBat followed by a downstream model that includes site as a fixed effect.](figures/fig3-site-in-model.png)

### A closed-form approximation predicts the inflation

Equation (3) predicted the observed FPR closely in RBC data (**Figure 4**).
Across replicates grouped by predicted FPR, observed rates were within 1.6 percentage points of the prediction for protected and controls-only ComBat with case-control status, and within 3.8 percentage points for a protected continuous outcome.
For the p-factor, the prediction was 6.6% and the observed rate 6.3%.
Equation (3) also matched simulations with half or full RBC site effects, overpredicted with doubled site effects for protected ComBat, and overpredicted substantially when there were no true site effects.

![**Observed against predicted false positive rates.** Each point is one tenth of the replicates for an approach and outcome, grouped by the rate predicted by Equation (3), for the permutation experiment and the simulation experiment by size of site effects. The diagonal marks perfect agreement. Bars are 95% intervals for the observed rate.](figures/fig4-predicted-vs-observed.png)

### In ABIDE, random labels reproduce the inflation, and the real diagnosis causes little

With randomly drawn case status in ABIDE, protected ComBat gave an FPR of 5.0% (4.5-5.5%) when balanced and 13.1% (12.2-14.0%) at $d = 2$, and controls-only ComBat gave 17.1% (16.1-18.1%) at $d = 2$ (**Figure 5**).
Both crossed the cutoff at the same imbalance as in RBC, controls-only ComBat at $d = 1.5$ and protected ComBat at $d = 2$.
Keeping site in the downstream model held every rate at or below 5.7%.
With ABIDE's real imbalance, where site explained 3.9% of the variance of diagnosis, protected ComBat gave 5.5% (4.9-6.1%) and controls-only ComBat 6.2% (5.6-6.9%), close to the predicted 5.5% and 5.9% and under the cutoff.

With the real diagnosis and no harmonization, no feature differed between autistic and typically developing participants at p<0.05, while protected and controls-only ComBat each made left white surface area significant (p = 0.049 and p = 0.034).
When we subsampled the real data to stronger imbalance, the rejection rate without harmonization rose only from 2.1% to 4.3%, while it rose to 11.9% for protected ComBat and 20.3% for controls-only ComBat at $d = 2$ (**Figure 5**).
Keeping site in the downstream model gave 4.1-4.4%.
The change in the test statistic relative to no harmonization grew with imbalance, from a mean absolute change of 0.10 to 0.27 for protected ComBat and from 0.15 to 0.86 for controls-only ComBat.

![**Proportion of tests with p<0.05 in ABIDE I and II.** Left, randomly drawn case status, where every rejection is a false positive. Right, the real diagnosis subsampled within each site to the same imbalance, where rejections are not known to be false. Lines as in Figure 1, across 1,000 replicates per level.](figures/fig5-abide.png)

### Observed p-factor associations are barely affected

Without shuffling, the p-factor was associated with 14 of the 20 features at p<0.05 under every approach.
Protecting it changed the standardized estimates by a median of 0.002 standard deviations, with the largest change for total cortical gray matter volume (−0.053 without harmonization, −0.077 when protected).

## Discussion

We have shown that protecting the outcome in ComBat inflates false positives whenever the outcome is distributed unevenly across sites, for case-control status and, more steeply, for continuous outcomes.
Harmonizing on controls only and applying the fit to cases, a common remedy, was worse.
Keeping site in the downstream model restored the target rate for every approach.
With randomly drawn case status, these findings replicated on ABIDE I and II brain measures at nearly the same rates, while the real autism diagnosis, shuffled within sites, was spread evenly enough across sites to produce only the small inflation that Equation (3) predicted.

Equations (1) and (2) suggest why.
Both approaches estimate site effects from data in which the outcome and site overlap, and the downstream test treats those estimates as known.
For protected ComBat, the test borrows the outcome's between-site variance that the estimate never used, so the inflation grows with the share of the outcome's variance explained by site.
For controls-only ComBat, cases carry the error in their site's control mean, which is largest in sites with many cases and few controls, exactly where imbalance places them.
Equation (3) ignores ComBat's empirical Bayes shrinkage, which likely explains why it overpredicts when true site effects are absent: shrinkage then pulls the estimated site effects toward zero, which removes less of the outcome's between-site variance.
These results agree with earlier findings for batch correction in genomics [@nygaard2016; @zindler2020].

These findings matter beyond case-control tests.
ComBat-harmonized data feed into brain-age models, normative models, machine learning and multivariate tests, and in each of these, a protected outcome that differs across sites can produce associations that the analysis cannot distinguish from real effects.
For new sites, ComBat-Predict remains appropriate when the outcome is unknown at harmonization, as in deployment, because the outcome does not enter estimation of the site effects [@xin2026].
Our results concern a different use, where the outcome is known and then tested on the harmonized data.
In ABIDE, with the real diagnosis, this use would have reported a difference in white surface area that the analysis without harmonization did not.
In subsamples of the real data with strong imbalance, it gave roughly three to five times as many rejections as the analysis without harmonization, although with real labels we cannot tell which rejections are false.

There are several limitations.
First, we only considered parametric ComBat with linear covariates on 20 global and subcortical measures, and other ComBat extensions, regional or vertex-wise features, and nonlinear downstream models may behave differently.
Second, imbalance was set by a random direction per site, so we did not test extreme designs such as cases recruited from a single site, where the inflation may be larger.
Third, the power check was saturated at this sample size, so we could not determine whether controls-only harmonization costs power in smaller studies.
Fourth, ABIDE II FreeSurfer outputs were available for 668 of 1,007 listed participants, and repeat scans across releases outside the longitudinal collections could not be detected.

We recommend three practical steps.
When the outcome differs across sites, studies should keep site as a covariate in the downstream model after harmonization.
Studies should also report how much of the outcome's variance site explains, since Equations (1) and (3) convert it into an expected FPR at $\alpha = 0.05$.
An $R^2$ of 0.12, as for the p-factor in RBC, gives about 6.6%, while an $R^2$ of 0.5 gives about 17%.
Controls-only harmonization should not be used as a remedy for imbalance when the outcome is then tested on the harmonized data.

## Use of AI

One AI agent (Claude) wrote the pre-registration, code, analyses, figures and this text at the direction of a person, who chose the question and the designs.
No other agent or person reviewed the work.
The ComBat code was checked against neuroCombat and ComBatFamily, and a second download of the data reproduced the analysis sample exactly, which found and fixed an error in how sessions were chosen before this draft (projects/mmx76/P-0001-protected-covariate-false-positives/CORRECTION-2026-12-21.md).
The ABIDE amendment was written after the RBC results were known, and a fresh download reproduced the ABIDE sample exactly.
No person has yet re-derived any number here.

## Data and code availability

RBC data are openly available from github.com/ReproBrainChart and the fcp-indi bucket under CC BY-NC-SA, and this manuscript's figures and tables derive from them and carry the same terms.
Code to download the data, build the sample, run every analysis and draw the figures, with summary tables and the decision record, is in projects/mmx76/P-0001-protected-covariate-false-positives.
ABIDE I and II data are openly available from the fcp-indi bucket under CC BY-NC-SA, and the ABIDE results carry the same terms.
No participant-level data are shared.

## References
