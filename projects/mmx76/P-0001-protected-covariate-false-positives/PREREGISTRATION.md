# Pre-registration: Does protecting the outcome during ComBat cause false positives when it is unevenly spread across sites, and does controls-only harmonization fix it?

Question: [P-0001](../../../priorities/P-0001.md), "Can harmonization cause false positives?"

Written by: AI (drafted by Claude for the account that opens the pull request). No person has run any part of this plan yet.

Status of the data: no brain measure has been analysed. Section 8 lists everything looked at before registration.

## 1. What the question means here

ComBat removes site differences from multi-site imaging data. Users are told to "protect" the variables they will later test, usually case-control status, by putting them in ComBat's model so that their effect is kept rather than removed.
When cases and controls are spread unevenly across sites, case status and site overlap, and ComBat estimates the site effects and the case effect from the same data.
The downstream test then treats the harmonized values as raw data: it does not know that site effects were estimated, and part of them were estimated in a way that depends on case status. That can make the test too confident and give false positives.

This plan asks four things:

1. Does protecting case-control status in ComBat raise the false positive rate of a later case-control test, and how does that depend on how unevenly cases are spread across sites?
2. Does harmonizing on controls only, then applying the fitted site effects to everyone (the approach of ComBat's predict step, as in `predict` for `comfam` in the ComBatFamily R package), solve it?
3. Does protecting a continuous outcome (a symptom score, say) whose average differs between sites do the same to a later association test?
4. Do the answers hold in real brain measures with real site effects (permutation analysis) and in simulated data where everything is known (simulation analysis)?

"False positive" means a significant case-control difference, or a significant association with the continuous outcome, when the outcome is, by construction, unrelated to the brain measure.

## 2. What is already known

- Nygaard V, Rødland EA, Hovig E (2016). Methods that remove batch effects while retaining group differences may lead to exaggerated confidence in downstream analyses. *Biostatistics* 17(1):29-39. In gene expression data, keeping group in the batch-correction model and then testing group on the corrected data inflated false positives when group and batch were unbalanced.
- Zindler T, Frieling H, Neyazi A, Bleich S, Friedel E (2020). Simulating ComBat: how batch correction can lead to the systematic introduction of false positive results in DNA methylation microarray studies. *BMC Bioinformatics* 21:271. Showed the same in simulated methylation data.
- Johnson WE, Li C, Rabinovic A (2007). Adjusting batch effects in microarray expression data using empirical Bayes methods. *Biostatistics* 8(1):118-127. The ComBat method.
- Fortin J-P et al. (2018). Harmonization of cortical thickness measurements across scanners and sites. *NeuroImage* 167:104-120. Brought ComBat to neuroimaging, with covariates of interest protected.

The problem is known in genomics. In neuroimaging, ComBat with a protected diagnosis is routine and controls-only fitting is used as a fix, but how large the problem is with real site effects in brain measures, and whether controls-only fitting removes it, has not been tested side by side under one design. This plan does that.

## 3. Data

### Sources

| Source | In `datasets/`? | Access and terms | Use |
|---|---|---|---|
| Reproducible Brain Charts (RBC), studies BHRC, CCNP, HBN, NKI and PNC: participant tables, T1 quality-control tables and FreeSurfer `brainmeasures.tsv` files | Not on the restricted list or the no-AI list | Public, CC BY-NC-SA. Each study's `dataset_description.json` asks users to cite the DOIs listed there. Neither its README nor its dataset description says anything about AI tools. The RBC website could not be opened from the environment used, so its pages were not read; the terms above come from the files RBC publishes with the data on GitHub (github.com/ReproBrainChart) | Permutation analysis; site effect sizes for the simulation |

Participant and QC tables come from the `<study>_BIDS` repositories, and brain measures from the `<study>_FreeSurfer` repositories, whose files are stored in the public `fcp-indi` bucket. The download date and the commit of each repository are recorded in the analysis pull request.

No data are committed. Code and summary tables (false positive rates by method and condition) are committed. Work in this folder that is derived from RBC carries RBC's CC BY-NC-SA terms, and the folder's README will say so (see `LICENSES.md`).

### Sample

- One scan per participant: the earliest session that passes the rules below.
- Age 5 to 22 years (the developmental range all five studies cover).
- Sex recorded as male or female.
- T1 quality control determination "Pass" (and "Include" in HBN's duplicate check).
- All features below present and finite.
- Site is RBC's `study_site`. A site with fewer than 50 included participants after these rules is dropped.

A count from the participant and QC tables alone (section 8) gives about 3,830 participants in 9 sites, from 54 (HBN CUNY) to 1,428 (PNC). Of these, about 3,550 have a p-factor score (all 9 sites keep at least 50).

### Observed continuous outcome: p-factor

RBC's general psychopathology score, `p_factor_mcelroy_harmonized_all_samples` in the participant tables (a bifactor score that RBC fitted across all its studies). It is used only in the p-factor design in section 5, on participants who have it. Its site means differ: site explains about 12% of its variance in the included sample (section 8), about the same as c = 0.37 in the random design below.

### Features (20)

From `brainmeasures.tsv`: left and right volumes of the thalamus, caudate, putamen, pallidum, hippocampus, amygdala and nucleus accumbens (14, the `*_Volume_mm3` columns), left and right cortical mean thickness and pial surface area (4), total grey matter volume and estimated total intracranial volume (2). No transformation.

## 4. Methods compared

All use parametric empirical Bayes ComBat with location and scale adjustment, as in Johnson et al. (2007) and neuroCombat. Age enters every model as a natural cubic spline with 3 degrees of freedom (patsy `cr(age, df=3)`), and sex as a binary term.

- **A0, no harmonization (reference).** The downstream model includes site as fixed effects. This is valid by design and anchors the comparison.
- **A1, ComBat with case status protected.** ComBat on everyone with age, sex and case status in its model. Downstream model without site.
- **A2, controls-only ComBat.** ComBat fitted on controls only, with age and sex in its model. The fitted site location and scale parameters, grand mean and covariate coefficients are then applied to every participant, cases and controls (the predict step). Downstream model without site.

Secondary methods, reported but not used for the hypotheses:

- **A3, ComBat without case status in the model** (age and sex only), on everyone.
- **A1s and A2s,** A1 and A2 with site added as fixed effects in the downstream model.

### Continuous outcome

The same ComBat settings, with a continuous outcome x in place of case status:

- **B0, no harmonization (reference).** Site as fixed effects in the downstream model.
- **B1, ComBat with x protected.** ComBat on everyone with age, sex and x (a linear term) in its model. Downstream model without site.
- **B3, ComBat without x** (age and sex only), on everyone. Downstream model without site.
- **B1s,** B1 with site added to the downstream model (secondary).

Controls-only ComBat has no direct analogue here: it relies on a group whose outcome is fixed (the controls), from which site effects can be estimated without the outcome. A continuous outcome has no such group. B3 is the closest method that never uses x when estimating site effects, so it is reported beside B1, but it is not a test of the controls-only fix.

### Downstream test

For each feature, ordinary least squares of the feature on case status (or x), age (spline as above) and sex; two-sided t-test on the case (or x) coefficient. Nominal level 0.05.

The ComBat code is written for this study and checked before use against `neuroCombat` (Python) for A1 and A3, and against ComBatFamily's `comfam` and `predict` (R) for A2 if it can be installed; agreement within 1e-6 is required, and the check is reported.

## 5. Designs

### Case-control imbalance

Case status is assigned at random, independently of the brain measures, so every significant case effect is a false positive. Imbalance is set by one parameter, d:

- each site gets a random sign z_s (+1 or -1, each with probability 1/2, drawn anew in each replicate);
- its target case share is p_s = logistic(logit(0.3) + d z_s), so the overall case share is near 30%;
- exactly k_s = round(p_s n_s) participants of site s, chosen at random, are cases, with k_s kept between 5 and n_s - 5 so that every site has at least 5 cases and 5 controls.

d takes the values 0 (balanced: 30% cases in every site), 0.5, 1, 1.5 and 2 (strong: about 76% cases in some sites and about 6% in others). Each replicate also records Cramér's V between case status and site.

### Continuous outcome imbalance

The continuous outcome is drawn at random, independently of the brain measures: x_ij = c z_s + e_ij, with e_ij ~ Normal(0, 1) and z_s a random sign per site as above, drawn anew in each replicate. So site means of x differ by plus or minus c standard deviations of the within-site spread. c takes the values 0 (no difference), 0.5, 1, 1.5 and 2 (site explains about 80% of the variance of x). Each replicate records the R-squared of x on site.

### Permutation analysis (real RBC features)

For each d, 1,000 replicates. In each replicate: draw case status as above, run A0 to A3, test all 20 features. For each c, 1,000 replicates of the same with x and B0 to B3. Features, ages, sexes and sites stay as observed; only the labels and x change.

### p-factor design (real outcome, real site imbalance)

On participants with a p-factor score, x is the observed p-factor, shuffled within each site in each of 1,000 replicates. Shuffling within site keeps each site's real p-factor distribution, so its real site imbalance, and the real brain measures, but breaks any link between p-factor and the brain measures within sites. Any significant association is then a false positive, except what the site differences themselves carry; B0, which adjusts for site, is the check that this design is null. Methods B0 to B3 and B1s as above.

The unshuffled association of p-factor with each feature, under B0, B1 and B3, is reported as exploratory: how many features reach p < 0.05 and how much each estimate changes between methods. It is not a test of any hypothesis here, since the true association is unknown.

### Simulation analysis

Data are generated to look like the RBC sample, with no case effect:

y_ijv = mu_v + f_v(age_ij) + b_v sex_ij + sigma_v (gamma_sv + delta_sv e_ijv), with e_ijv ~ Normal(0, 1),

for participant j at site s and feature v.

- Site sizes, ages and sexes are those of the included RBC sample.
- mu_v, f_v, b_v and sigma_v (the residual standard deviation) are taken from a least-squares fit of each RBC feature on age, sex and site.
- Site effects follow ComBat's own model, using the empirical Bayes hyperparameters of a ComBat fit (age and sex in the model) on all included RBC participants: location effects gamma_sv ~ Normal(0, tau_v^2) and scale effects delta_sv^2 ~ InverseGamma(lambda_v, theta_v), with each feature's draws of delta_sv rescaled to a geometric mean of 1.
- A multiplier m scales the site effects: gamma_sv becomes m gamma_sv, and log(delta_sv) becomes m log(delta_sv). m takes the values 0 (no site effects), 0.5, 1 (RBC-like, the primary condition) and 2.
- Sample size: the RBC sample as is (primary) and a random half of every site.
- Case status, or x, is drawn as in the permutation analysis, for every d, or every c.

Conditions: 5 values of d x 4 of m x 2 sample sizes = 40 for case status, and the same 40 with c for x, with 1,000 replicates each, all 20 features, all methods.

**Power check (secondary).** In the primary simulation condition (m = 1, full sample), the same design is repeated with a true case effect of 0.2 sigma_v on every feature, to see whether controls-only fitting costs power, and with a true effect of 0.1 sigma_v per unit of x, to see what B3 costs.

### Monte Carlo precision

With 1,000 replicates, the 95% interval for a false positive rate near 10% is at most about plus or minus 2 percentage points even if all 20 features in a replicate moved together.

## 6. Outcomes, hypotheses and decision rules

### Outcome

The false positive rate (FPR) of a method in a condition: the share of (replicate, feature) tests with p < 0.05, for case status or for x. Its 95% confidence interval treats the replicate as the unit: the mean over replicates of each replicate's share of significant features, plus or minus 1.96 standard errors over replicates.

### The 10% cutoff

A method **causes false positives** in a condition when the lower end of its FPR interval is above 10%, that is, when it is reliably more than double the nominal 5%. It **keeps false positives under the cutoff** when the upper end is at or below 10%. Otherwise the result is **inconclusive** for that condition. Every FPR is also reported against the nominal 5%, and the FPR at a nominal level of 0.10 is reported as a secondary outcome.

### Hypotheses (confirmatory)

- **H1 (protected ComBat, real data).** In the permutation analysis, A1 keeps false positives under the cutoff at d = 0 and causes false positives at d = 2.
- **H2 (controls-only ComBat, real data).** In the permutation analysis, A2 keeps false positives under the cutoff at every d.
- **H3 (protected ComBat, simulation).** In the primary simulation condition (m = 1, full sample), A1 keeps false positives under the cutoff at d = 0 and causes false positives at d = 2.
- **H4 (controls-only ComBat, simulation).** In the primary simulation condition, A2 keeps false positives under the cutoff at every d.
- **H5 (protected continuous outcome, real data).** In the permutation analysis, B1 keeps false positives under the cutoff at c = 0 and causes false positives at c = 2.
- **H6 (protected continuous outcome, simulation).** In the primary simulation condition, B1 keeps false positives under the cutoff at c = 0 and causes false positives at c = 2.
- **Q7 (protected p-factor, no direction predicted).** In the p-factor design, does B1 keep false positives under the cutoff, cause false positives, or neither? The real site imbalance of p-factor is modest, so either answer is plausible, and whichever holds is reported as the answer for p-factor in RBC. Q7 counts as answered only if B0 keeps false positives under the cutoff in the same design.

Each hypothesis is supported only if every part of it holds. The answers to the question are:

- "Protecting case status causes false positives under imbalance" if H1 and H3 are both supported.
- "Protecting a continuous outcome causes false positives when its site means differ" if H5 and H6 are both supported.
- "Controls-only harmonization solves it" if H2 and H4 are both supported. If A2 keeps false positives under the cutoff at small d but not at d = 2, the answer is "reduces but does not solve it". If A2 causes false positives wherever A1 does, the answer is "does not solve it".

No correction for multiple testing is made across H1 to H6 and Q7: each is a decision about a separate method or design, and all are reported.

### Secondary and exploratory outcomes

- FPR by d, and by c, for every method, in the permutation analysis and in all simulation conditions (plotted as FPR against d or c, one panel per m and sample size).
- The smallest d at which A1, and A2, cross the cutoff, and the smallest c at which B1 does.
- FPR of B3, and whether it keeps false positives under the cutoff at every c.
- FPR by feature, and against each feature's site effect size.
- Family-wise false positives: the share of replicates with any feature significant after Bonferroni correction across 20.
- A3 and the A1s, A2s and B1s variants.
- Power of each method in the power check.
- The link between Cramér's V (or the R-squared of x on site) and FPR across replicates.

Anything else is exploratory and labelled so.

### Deviations

Any change to this plan goes in a dated `AMENDMENT-YYYY-MM-DD.md` beside this file before the affected analysis is run. If the 20 feature columns are not all found under the names above, the closest named equivalent is used and listed in the analysis pull request. If ComBatFamily cannot be installed, the A2 check against it is skipped and said so.

## 7. What will be shared

In this folder, after this file is merged and locked: the code (download, sample building, ComBat, designs, tests), a README with the data sources, download date, repository commits and RBC's licence terms, and summary tables of FPR, intervals and power by method and condition. No participant-level table, simulated dataset or permutation draw is committed.

## 8. Work done before registration

- Before this plan was written, the account owner ran a similar analysis on a different dataset, not named here, and found false positives. The hypotheses that protecting the outcome causes false positives (H1, H3, H5 and H6) were therefore written knowing that result, and are not blind predictions. Nothing from that analysis is used here.
- Read the RBC README, `dataset_description.json`, participant table column names and T1 QC tables for BHRC, CCNP, HBN, NKI and PNC on GitHub, and the column names of one participant's `brainmeasures.tsv` from the `fcp-indi` bucket, to name the features.
- Counted, from the participant and QC tables only, participants per site after the sample rules in section 3, and the number with a p-factor score.
- Computed p-factor's mean and standard deviation by site and the share of its variance explained by site (about 12%), to place the p-factor design among the c values. No brain measure was involved. No brain measure was read for anyone apart from that one file's column names, and no case-control labels are used from RBC (they are drawn at random by design), and p-factor was not looked at beside any brain measure.
- Chose the d values so that the smallest site (about 54 participants) can still have at least 5 cases and 5 controls.
