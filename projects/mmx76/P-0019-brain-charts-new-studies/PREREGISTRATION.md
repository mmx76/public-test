# Pre-registration: How should brain charts be used in new studies?

Question: [P-0019](../../../priorities/P-0019.md), "How should brain charts be used in new studies?"

Written by: AI (drafted by Claude for the account that opens the pull request). Section 9 says which decisions a person made and which the AI made.

Status of the data: no brain measure from the four test studies has been opened, and no chart has been applied to them. Section 10 lists everything looked at.

## 1. What the question means here

**Should a new study use a brain chart at all, or just adjust for age and sex itself?** This plan is set up so that either answer can come out, and either is worth reporting.

The answer covers one use of charts: comparing groups, and relating the brain to an outcome, in studies like the four tested here. The hypothesis on this question (H3) is about comparing groups in small studies. It says nothing about using a chart to describe one person, which is what charts were made for.

A brain chart says what is usual for a brain measure at each age and sex, like a growth chart for height. It turns a person's measure into a **centile**: 50 is typical, 2 is unusually low. The same information can be written as a **z-score** (also called a quantile residual), where 0 is typical and -2 is unusually low.

New studies are often told to use those centiles in place of the measures themselves, for example to compare patients with controls, or to correlate the brain with a test score. The centile already accounts for age and sex, so age and sex are then often left out.

This study asks whether that is safe when the chart was built elsewhere, and what works better. We compare four ways to run a study:

| Use | How it works |
|---|---|
| **Centiles, as advised** | Turn each measure into a centile. Compare groups, or correlate, with no age or sex terms. Z-scores are shown beside them. |
| **No chart** | Use the measure itself, with the study's own age and sex terms. Age is a straight line in one version and a curve (a spline) in the other. |
| **Chart alone** | Subtract what the chart expects from the measure, and include no age or sex terms. |
| **Chart with local adjustments** | Subtract what the chart expects, and also include the study's own age and sex terms. |

**Local adjustments** are the study's own age and sex terms, added on top of the chart. They correct for how this study's age and sex pattern differs from the chart's. They can be *linear* (a straight line for age) or *non-linear* (a spline). They are not a person's "deviation score", and they are not the adjustment of the chart's average and spread to a site, which section 5 describes.

**An example.** Patients are on average a few years older than controls, and the disease does nothing to the brain. Suppose the chart expects slightly too little shrinkage with age for this scanner. Then every older person looks a little low, and the patients look ill. Age terms would have caught it.

## 2. What is already known

**The advice.**

- Alyas N et al. (2025). Normative modelling in neuroimaging: a practical guide for researchers. arXiv 2509.07237. "Normative models are robust to demographic mismatches; even when control cohorts are age- or sex-biased, deviation scores remain reproducible." It compares group effect sizes computed from chart scores.
- Rutherford S et al. (2023). Evidence for embracing normative modeling. *eLife* 12:e85082. Compares patients and controls with two-sample t-tests on chart scores. "Across all benchmarks, we show the advantage of using normative modeling features".
- Bethlehem RAI et al. (2022). Brain charts for the human lifespan. *Nature* 604:525-533. Compares patients with controls, and relates birth measures to the brain, using centiles.

**The advice is more careful than a slogan.** None of these papers says in so many words to drop age and sex. The guide says that "covariate effects are reliably adjusted via the normative model", and the group comparisons in the first two don't add them again. The guide also says to check whether controls' scores still change with age or sex, and prefers representative controls. Rutherford et al. write "we do not claim the superiority of normative modeling over case-control methods", and they removed age, sex and site from the raw data before comparing. And some studies do keep age and sex in the model with chart scores. One gives the reason: "to account for any residual biases not fully captured by normative modeling" (Charting brain structure in 22q11.2 deletion syndrome with clinical neuroimaging, medRxiv 2025.11.25.25339898).

**Which tests they used.** Rutherford et al. used t-tests on z-scores. The 2022 paper used tests that don't assume a normal distribution, on centiles. The guide computes effect sizes from z-scores and names no test. So the pairing used here, rank tests for centiles and regular tests for z-scores, is close to what is already done.

**The statistics are old.** Regressing on residuals is not the same as putting the covariate in the model, and can mislead (Freckleton RP 2002, *J Anim Ecol* 71:542-545).

We found no study that measured false positives from chart scores in group comparisons or correlations. That comes from a few searches, not a systematic review.

## 3. What theory says

These come from `code/`, with made-up people.

**With a correct chart, centiles don't cause false positives.** This holds even if age is left in the outcome, because a correct centile carries no information about age. A correlation between a centile and an outcome is still not the same as the correlation given age. It is weaker, because the outcome keeps its age-related variation.

**With a wrong chart, they can.** What matters is how much of the centile still changes with age. The table gives the false positive rate of the rank tests, which should be 5%:

| Share of the centile's variation left to age | Groups half an SD apart in age, 100 people | 200 | 400 | An outcome with a quarter of its variation from age, 100 people | 200 | 400 |
|---|---|---|---|---|---|---|
| 0% | 5% | 5% | 5% | 5% | 5% | 5% |
| 1% | 6% | 6% | 8% | 8% | 10% | 16% |
| 5% | 8% | 12% | 18% | 18% | 32% | 57% |
| 10% | 12% | 18% | 32% | 32% | 57% | 86% |

A bigger study makes it worse, not better.

**Changing the test doesn't fix it.** The false positives come from the age left in the score, not from the choice of correlation or t-test. With 400 people and a wrong age slope:

| | Centiles, rank test | Z-scores, regular test |
|---|---|---|
| Groups that differ in age | 16% | 16% |
| An outcome that changes with age | 47% | 49% |

Adding the study's own age term brought every case back to about 5%, for centiles and z-scores too.

**Which mistake matters.** Mostly the average. A wrong spread or skew alone gave 5% to 9% for centiles with rank tests. Z-scores can do worse: with a wrong spread and skewed values, they gave 9% for groups and 22% for an outcome.

**Finding real effects,** when every method has the same age terms and there are 100 people per group:

| | Centiles | Centile ranks | Z-scores | Offset | No chart |
|---|---|---|---|---|---|
| Everyone affected a little, normal data | 77% | 77% | 79% | 79% | 79% |
| Everyone affected a little, data with outliers | 87% | 87% | 84% | 80% | 80% |
| A fifth of patients affected a lot, normal data | 47% | 52% | 67% | 67% | 67% |
| A fifth of patients affected a lot, data with outliers | 49% | 54% | 62% | 67% | 67% |

So centiles can win when data have outliers. They lose when a few patients are far from normal, because a centile can't go below 0. Ranks don't solve that.

**Z-scores and the offset nearly tie.** With normal data they are the same. With outliers, each wins by about 4 points on one kind of effect. When the spread changes with age and the chart has that right, z-scores win by up to 4 points. When the chart has it wrong, the offset wins by up to 4. So the offset's advantage over centiles comes from not squashing the tails, and z-scores share it.

**What local adjustments do to a chart.** A chart can bend in many ways, because it was fitted with many parameters. A small study's own terms can't. So a chart might give a study a shape that it could not learn itself. We checked this with made-up people whose brains follow the 2022 charts' own curves, over four age ranges (8 to 22, 21 to 50, 21 to 89 and 6 to 85), with 15, 25 or 50 people per group and patients half an SD older. The table shows the squared error of the group difference, divided by the squared error with no chart and a straight line for age. Below 1 is better.

| | Chart right | Slope wrong (4% left to age) | Shape wrong (4% left) | Shape wrong (16% left) |
|---|---|---|---|---|
| Chart alone | 0.89 | 1.05 | 0.91 | 0.98 |
| Chart with linear local adjustments | 1.00 | 1.00 | 1.02 | 1.08 |
| Chart with non-linear local adjustments | 1.04 | 1.04 | 1.04 | 1.04 |
| No chart, spline | 1.04 | 1.04 | 1.04 | 1.04 |

- *Non-linear local adjustments* give the same answer as a spline with no chart. The study's spline can draw nearly the same curve as the chart, so it undoes whatever the chart did, right or wrong.
- *Linear local adjustments* give the same answer as a straight line with no chart, unless the chart's shape is wrong, and then they do a little worse. They repair a wrong slope but keep the chart's shape. Within these ages the 2022 curves are nearly straight compared with how much people vary, so the right shape is worth little. This was also true for the ventricles and subcortical gray matter.
- *The chart alone* is the only one that can clearly win or lose.

So either local adjustment protects a study from a bad chart, and also takes away most of what a good one could give. A test of these against no chart could hardly come out in favor of the chart, whatever the data say. They are reported, and they are not a hypothesis.

**When shape does matter.** With no chart, a straight line fails over very wide ages when patients also differ from controls in how spread out their ages are. We made patients half an SD older and half as spread out. At ages 6 to 85 with 200 people per group, false positives were 9% for a typical measure and 26% for the worst. With 50 per group they were 6% and 10%. At ages 21 to 89 and 200 per group they were 6% and 9%, and at narrower ages 5% to 7%. A right chart removes this problem, and so does a spline with no chart (5%).

**The chart alone against no chart.** A small study pays for estimating its own age pattern. With a right chart it doesn't have to. With a wrong chart, nothing cleans up the mistake. This table uses the ages of the eight test cohorts:

| Share of the measure's variation left to age | 15 per group, against a straight line | 25 | 50 | All three, against a straight line | All three, against a spline | False positives, chart alone |
|---|---|---|---|---|---|---|
| 0% | 0.86 | 0.90 | 0.92 | 0.89 | 0.85 | 5% |
| 1% | 0.89 | 0.92 | 0.97 | 0.92 | 0.88 | 5% |
| 2% | 0.90 | 0.95 | 1.02 | 0.96 | 0.92 | 6% |
| 4% | 0.93 | 1.00 | 1.11 | 1.01 | 0.97 | 6% |
| 9% | 1.03 | 1.14 | 1.34 | 1.16 | 1.11 | 7% |
| 16% | 1.15 | 1.32 | 1.67 | 1.37 | 1.31 | 9% |

A ratio of 0.89 is about what a study would gain from 12% more people. With no chart, false positives stayed at 5%. A right chart found 80% of real effects, against 76% with a straight line and 74% with a spline.

So this comparison can go either way, and it depends on how well the chart fits real sites. That is what H3 tests.

**The chart alone has most to offer with very few controls of a very different age.** With 35 controls and 15 patients two SDs apart in age, a correct chart gives a typical error of 0.31 SD in the patients' effect, against about 0.5 with the study's own age terms. By a slope error of 0.2 SD per SD of age, that advantage is gone.

## 4. Data

One fixed chart is applied to new studies, as in real life.

### The two charts

Both are main tests.

- **The OpenBHB chart** is built for this study from OpenBHB's public healthy people (3,984 people, 64 sites). It is a generalized gamma GAMLSS with a smooth age term, sex and a random site effect in both the average and the spread, fitted with the code of [P-0008](../P-0008-calibrate-brain-chart/PREREGISTRATION.md). It has seen none of the test studies.
- **The 2022 charts** (Bethlehem et al.) are the ones people use. We use the authors' refitted release of February 2025 for every measure (github.com/brainchart/Lifespan, commit `4a6faa1`, folder `RefittedModels`). The regional charts rest on about 58,000 to 61,000 scans. Below, "2022 charts" means this release.

**Why the refitted release.** It is the only one with charts for regional thickness and area. The files don't say what changed, so we compared the two releases where both exist (`code/compare_refits.R`, no brain data). The curves for total cortical, subcortical and white matter volume and the ventricles are the same. For regional volume they are close: if one release were right, a centile from the other would have about 0.2% of its variation left to age and sex in a typical region, and 0.9% in the worst, the temporal pole. That region differs most in children (3% at ages 5 to 22). Regional volume is run again with the original release, to see if it changes the answer. Thickness and area have no original regional charts to compare with, but taken together they follow the charts for the whole cortex with age to within about 1%.

**The 2022 charts have already seen most of the test people.** The regional files list BHRC, CCNP, HBN, PNC, CNP and DLBS, but not NKI or IDEAS. Some of the charts for global volumes list NKI too. This favors them. We don't use the effects stored for those studies: each is treated as new. NKI and IDEAS are also reported on their own.

The 2022 files are licensed CC BY-NC-ND 4.0. We read them where they are and share no copy or modified version. They have a term for FreeSurfer version, which we leave at its average, because the adjustment to each new study absorbs it.

### The four test studies

| Study | People to test on | Ages | Scanners | FreeSurfer | Terms |
|---|---|---|---|---|---|
| Reproducible Brain Charts (RBC): BHRC, CCNP, HBN, NKI, PNC | 4,649 at 8 sites | 5 to 86 | one or more per site | 6.0.1 | CC BY-NC-SA |
| UCLA Consortium for Neuropsychiatric Phenomics (CNP) | 130 healthy; 50 with schizophrenia | 21 to 50 | 2 | 6.0 | CC0, with OpenNeuro's statement |
| Dallas Lifespan Brain Study (DLBS), first wave | 464 healthy | 21 to 89 | 1 | 5.3, with manual edits | CC0, with OpenNeuro's statement |
| IDEAS | 100 controls; 442 with epilepsy | not confirmed for controls | 2 | 7.3.2 | CC0 |

- None of the terms read mentions AI tools. OpenNeuro asks a downloader to state that they have their institution's permission to receive de-identified data and won't try to identify anyone. A person accepts that before CNP or DLBS is downloaded.
- RBC counts are people whose scan passed RBC's quality check, one scan each. Many HBN children have a diagnosis. That doesn't matter for false positives, because the groups are made up at random.
- FreeSurfer versions differ between studies. That is part of the misfit a real user meets, so it is reported by study and not corrected.
- Most of these people are under 23. NKI, CNP, DLBS and IDEAS cover adults, and NKI and DLBS older adults.

**Overlap with OpenBHB.** None of the four is a source of OpenBHB. But OpenBHB includes CoRR, and CoRR has scans from the Nathan Kline Institute, which also runs NKI. No Nathan Kline site was among the public OpenBHB sites when P-0008 named them. That naming used site totals, and a few names are uncertain. So any CoRR site that could be Nathan Kline is left out of the chart, along with every site from UCLA and from the Institute of Psychology in Beijing, which run CNP and CCNP. People are never matched across datasets.

### Sample and measures

- Age and sex recorded, all measures present and above zero, one scan per person (the earliest).
- RBC: quality check passed. CNP: people the study lists as having a scan artifact are left out.
- Ages inside the range of the chart in use. OpenBHB has few people over 65, so results are also shown by age: under 23, 23 to 59, and 60 or older.
- A test site needs at least 80 people. HBN's CUNY site (64) is left out. CNP and IDEAS each count as one site, with scanner handled in every method: the chart is adjusted per scanner, and the other models have a scanner term.
- **Main measures (101):** thickness, surface area and gray matter volume of the 34 Desikan regions, averaged over the two hemispheres, as in the 2022 charts. Those have no surface area chart for the entorhinal cortex, so it is left out.
- **Global measures, shown apart as easy examples.** They don't count toward the hypotheses.
  - *Both charts, all four studies (3):* total cortical volume, mean thickness and total surface area, built from the regions.
  - *2022 charts only; RBC, CNP and DLBS only (4):* subcortical gray matter, white matter, the ventricles, and cortical gray plus white matter. OpenBHB's and IDEAS's tables hold cortical regions only, so they can't cover these. The 2022 files don't name the FreeSurfer fields they used, so the match is ours.

The number of people per site is posted in an amendment before any rate is computed. If IDEAS gives its controls' ages only in 5-year bands, the middle of the band is used. If it gives none, its controls are left out of the hypotheses.

## 5. Methods

**Centiles.** The chart's site effect is unknown for a new study, so the average and spread are first adjusted to the study's controls, or to everyone when there are no groups, by maximum likelihood, as the 2022 paper describes. This is the main version. We also report centiles with no adjustment, and with the penalty that the 2022 code adds, which pulls the adjustment toward zero.

| | Centiles (these decide H1 and H2) | Z-scores (shown beside them) |
|---|---|---|
| Groups | Wilcoxon rank-sum test | Welch's t-test |
| Outcome | Spearman correlation | Pearson correlation |

Centiles are spread evenly between 0 and 100 and stop at both ends, so they get rank tests. Z-scores follow a normal curve if the chart is right, so they get the regular tests. A rank test gives the same answer on centiles and on z-scores, so it is run once. Z-scores are computed from the logarithm of the tail probability, so that a very extreme person still gets a finite score. A t-test or Pearson correlation on raw centiles is reported only because people do it.

**Chart with local adjustments (the offset).** With y the measure, M the chart's expected value for that age and sex, and x the group or the outcome:

$$
\log y - \log M = b_0 + b_1 x + s(\mathrm{age}) + b_2 \, \mathrm{sex} + e
$$

For non-linear local adjustments, s is a natural cubic spline with 3 degrees of freedom. For linear ones, it is a straight line. The test is on the coefficient of x. Where this plan says "the offset" without more, it means the non-linear version. The chart's average and spread don't need adjusting to the site here, because the constant absorbs it. The p-value is the same whether the brain is called the outcome or the predictor.

**No chart.** The same two models with log y alone.

**Chart alone.** The offset with no local adjustments: Welch's t-test on log y minus log M for groups, and Pearson correlation for an outcome.

**Centiles and z-scores with age and sex.** The same model with the centile on the left. The same is also run with the ranks of the centiles, and with z-scores.

### Made-up groups and outcomes in real people

The false positive rate can only be measured when the truth is known. So we give real people a made-up label that has nothing to do with their brain, except through age.

- **Groups:** two equal halves, at random, with the "patients" older by half the site's SD of age. This is a moderate mismatch, milder than the guide's own example, which set patients under 40 against controls of 40 and over.
- **Outcome:** a made-up score with a quarter of its variation from age, in a straight line, and the rest random.
- **Study size:** for H1 and H2, everyone at the site, up to 400 people. For H3, small studies of 15, 25 and 50 people per group, drawn from the site. Each is sampled again each time.
- **Repeats:** 1,000 per site, the same for every method, measure and chart.

A result with p below 0.05 is a false positive.

### Made-up case effects

The same groups, with the patients' measures shifted: down in half of the repeats and up in the other half, so that a chart that is wrong in one direction gets no credit for it. There are two kinds:

- **Everyone a little:** every patient is shifted by the same amount, set so that an ideal test finds it 80% of the time.
- **A few a lot:** a random fifth of patients is shifted by five times that amount.

These show how often each method finds a real effect. They have no hypothesis attached.

## 6. Hypotheses and decision rules

- **H1. Comparing groups.** Centiles, used as advised, give more than 7.5% false positives when groups differ in age by half an SD.
- **H2. Correlating.** Centiles, used as advised, give more than 7.5% false positives when the outcome changes with age.
- **H3. Chart or no chart.** In small studies, the chart alone gives a more accurate group difference than no chart and the study's own age and sex terms.

**Centiles and z-scores.** H1 and H2 are decided by the rank tests on centiles. The z-score versions are scored by the same rule, for both charts, and shown beside them. They can't change the verdict. If they disagree, we say so in the same sentence as the verdict:

- *Centiles fail and z-scores don't:* the problem is shown for centiles only, and we don't extend it to z-scores.
- *Z-scores fail and centiles don't:* the advice is safer with centiles and rank tests, and we say that z-scores are the risk.

**The line** is one and a half times the 5% that a test promises. It is the outer limit of Bradley's "liberal" criterion for a robust test (Bradley JV 1978, *Br J Math Stat Psychol* 31:144-152).

**Averaging.** For H1 and H2, rates are averaged over the 101 measures within a site, over the sites of a cohort, and then over the 8 cohorts (BHRC, CCNP, HBN, NKI, PNC, CNP, DLBS, IDEAS) with equal weight. So a large study doesn't outvote a small one, and RBC's five cohorts count as five. The 95% interval is a t interval over the cohorts.

**H3's measure** is the ratio in section 3. The groups are made up, so the true difference is zero and the estimate is the error, in SDs of the measure. Errors are squared and averaged over repeats and measures. The average for the chart alone is divided by the average for no chart, for each site and study size. This is done twice, against no chart with a straight line and against no chart with a spline. The logs of these ratios are averaged over the three sizes and then as above. One number is used because it counts both ways to be wrong: a biased answer and a noisy one.

| | Supported if | Contradicted if |
|---|---|---|
| H1, H2 | the whole interval is above 7.5% | the whole interval is at or below 7.5% |
| H3 | the whole interval for the ratio is below 1 against both no-chart versions: the chart is better | the whole interval is above 1 against both: no chart is better |

Anything else is inconclusive.

**Two charts, one verdict.** Each hypothesis is scored with both charts. It is supported or contradicted only if both charts say so. If they disagree, the verdict is "depends on the chart", and we say which. No correction is made across the three hypotheses, and all are reported.

**What H3 will be taken to mean.**

The chart has to beat both no-chart versions to win, and lose to both to lose. A straight line costs a small study little but can miss a curve. A spline costs more but follows it. Using both means the chart isn't set against a rival that is needlessly crude or needlessly costly, and nobody can pick the easier rival afterwards. In made-up data the straight line was the harder one to beat.

- *Supported (the chart beats both):* yes, use a chart alone in small studies like these. We also report the size at which that stops being true.
- *Contradicted (the chart loses to both):* no, adjust for age and sex yourself. Either way of doing it is more accurate than the chart alone, and a chart with local adjustments brings you back to about the same place as no chart.
- *Inconclusive:* anything else. This includes a chart that beats the spline but not the straight line, or the other way round. Then the answer depends on how the study adjusts for age, and we say which way each comparison went.
- *The two charts disagree:* the answer depends on the chart, and we say which one helped.

H3 supported and H1 supported can both be true. A small study can gain from a chart while a large one gets false positives from it, because noise shrinks with size and the chart's mistake doesn't. In every case the false positive rate is shown beside the ratio, and a chart that is more accurate but gives more than 7.5% false positives is not recommended.

**Can these come out either way?** Yes. The chance of each verdict for one chart, if the leftover age effect is as listed:

| Share of the centile's variation left to age | H1 average | H1 supported / inconclusive / contradicted | H2 average | H2 supported / inconclusive / contradicted | H3 supported / inconclusive / contradicted |
|---|---|---|---|---|---|
| 0% | 5% | 0 / 0 / 100 | 5% | 0 / 0 / 100 | 100 / 0 / 0 |
| 1% | 7% | 0 / 78 / 22 | 13% | 36 / 64 / 0 | 99 / 1 / 0 |
| 2% | 10% | 5 / 95 / 0 | 20% | 87 / 13 / 0 | 71 / 29 / 0 |
| 4% | 13% | 40 / 60 / 0 | 28% | 99 / 1 / 0 | 18 / 82 / 0 |
| 9% | 20% | 91 / 9 / 0 | 40% | 100 / 0 / 0 | 0 / 95 / 5 |

H1 may well be inconclusive. For H3, a chart with 16% left to age gives 0 / 54 / 46 (supported / inconclusive / contradicted), and one with 25% gives 0 / 16 / 84.

## 7. What the field could say, and what would show it is right

| Objection | How it is tested | The field is right if |
|---|---|---|
| Charts also model how the spread changes with age and sex, which a plain model ignores. | Offset for the average only, against two others: the same with robust standard errors, and one that also divides by the chart's spread. | Using the spread finds at least 5 points more real effects, or the plain offset passes 7.5% false positives and the version with the spread doesn't. |
| Good charts need tens of thousands of people, and a small study can't learn the age curve itself. | The OpenBHB chart fitted to a tenth, a quarter, a half and all of its people, beside the 2022 charts. H3's ratio with 10, 15, 25, 50, 100 and 200 people per group, over narrow and wide ages. | False positives from centiles fall steadily with chart size and the 2022 charts end at 7.5% or below, or H3 is supported. |
| Centiles rescue studies with badly matched controls. | 35 controls and 15 made-up patients, with ages 0, 1 and 2 SDs apart: how far each method's estimate is from the truth, in SDs. The chart alone is scored with z-scores, which have a scale in SDs. | The chart alone has the smallest error. |
| Users check the chart first. | H1 and H2 again, only where controls' centiles show no link with age (Spearman, p above 0.05). | The rates drop to 7.5% or below. |

These are estimates with intervals. They have no hypothesis attached.

## 8. Other analyses, limits and deviations

Reported without a verdict:

1. **False positive rates for all methods,** including the chart alone, the chart with linear and with non-linear local adjustments, no chart with a straight line and with a spline, a t-test and Pearson correlation on raw centiles, and centiles, their ranks and z-scores with age and sex added. All of those with age and sex should be near 5%. The same table shows how many made-up case effects each finds, and H3's ratio for each.
2. **Study size and mismatch:** 50, 100, 200 and 400 people; ages 0, 0.25, 0.5 and 1 SD apart; groups that differ in sex; patients whose ages are half as spread out as controls'; linear in place of non-linear terms, in every method that has age terms.
3. **Which part of the chart is wrong.** A simulation breaks the average, the spread and the skew one at a time. It explains the result and doesn't test it.
4. **By study, age group, type of measure and FreeSurfer version,** and with each cohort left out in turn.
5. **A Box-Cox t chart** in place of the generalized gamma one, from OpenBHB.
6. **Regional volume with the original 2022 release** in place of the refitted one.
7. **A real outcome,** as an illustration: RBC's p-factor (below).
8. **Real patients,** as an illustration: 50 people with schizophrenia against CNP's healthy people, and left temporal lobe epilepsy (122 people) against IDEAS controls. We show the effect in each region under every method (Wilcoxon for centiles, Welch for z-scores), and how many regions pass a 5% false discovery rate.

**The real outcome.** The p-factor is a score for overall mental health symptoms. RBC built it from 22 questionnaire items matched across its five cohorts. "Harmonized" in its name refers to that matching. The RBC documents we read don't mention any adjustment for age or sex. P-0001 counted about 3,550 people aged 5 to 22 with a score and a usable scan. We haven't checked whether older people have one.

- **What is run:** each method within each site (Spearman for centiles, Pearson for z-scores), then sites are combined by inverse-variance weights. We show the association for every measure, and how many of the 101 pass a 5% false discovery rate, by cohort and combined. The p-factor's own link with age and sex is shown first.
- **What to expect:** centiles can only give false alarms here if the p-factor changes with age or sex in these cohorts and the centiles do too. If the p-factor doesn't, the methods should agree, and that is informative as well.
- **How it is read:** a region found with centiles and not by the methods with age and sex terms is probably a false alarm. We can't be sure, because the truth isn't known.
- **It is not a clean null.** The person who chose this outcome expects it to have little real link with the brain. RBC's own paper supports that for thickness, where links largely disappeared after site differences were removed. But it still found less surface area and gray matter volume in people with higher scores (Reproducible Brain Charts, PMC11888297). So thickness, area and volume are shown separately, and only thickness is read as close to a null.

**What the real patients can't show.** Nobody knows the true answer there, so a method that finds more isn't shown to be better. With 50 patients and 130 controls, a single region needs a difference of about 0.47 SD to be found 80% of the time, before any correction for many regions. It is one center, so nothing can be said about schizophrenia in general.

**Limits.** There are only 8 cohorts, and five come from one project that processed them the same way. Two cohorts have one site of about 100 people. The 101 measures are related, so they don't count as separate evidence. The results are about the cortex and T1 scans. H3 is about small studies with a moderate age mismatch, and a chart could do better or worse with a different one.

**Deviations.** Changes go in a dated `AMENDMENT-YYYY-MM-DD.md` beside this file before the affected analysis is run. The analysis code is written and tested on made-up people before any brain measure is opened. The main numbers are then computed a second time with separate code.

**What will be shared.** One `RESULTS.md`, the code, and summary tables by site, with each dataset's terms beside them. No table has a row for a person.

## 9. Who decided what

| Decision | Made by |
|---|---|
| The question, and testing the advice to use centiles in two-sample and correlation tests | A person |
| The idea that a wrong chart inflates false positives | A person, from earlier work (section 10) |
| The point that a test given age only equals a correlation of residuals, and that the outcome is not being adjusted | A colleague of that person |
| The offset with age and sex terms kept, and natural splines for age | A person |
| Putting "should we be using charts at all" up front, and comparing the chart with no chart in H3. This person is fine with either answer | A person |
| The point that a chart has many degrees of freedom and a study's own terms have few, and testing both linear and non-linear terms | A person |
| The name "local adjustments" | Suggested by AI, chosen by a person |
| Testing the chart alone in H3, because made-up data showed that a chart with local adjustments could hardly win | Proposed by AI, chosen by a person |
| Measuring accuracy, and scoring no chart with both a straight line and a spline | AI |
| Rank tests for centiles and regular tests for z-scores | A person. Letting the centiles decide the verdict, and what to conclude if the two disagree: AI |
| The objections about extra parameters and tens of thousands of people, and that charts also put age and sex in the spread | A person |
| The spread as part of the main test, and the skew as secondary | A person |
| Fixing the chart and varying the test site; building it in OpenBHB and applying it to these four studies | A person. The AI found and checked the four |
| Using the 2022 charts too, and making both charts main tests | A person |
| Using the refitted release for every measure, and adding global volumes | A person. The AI compared the releases and matched the volumes |
| Made-up case effects, with real schizophrenia cases if open | A person |
| RBC's p-factor as the real outcome, expecting little real link | A person. How it is run and read: AI |
| Three hypotheses at most | A person, for earlier plans, kept here |
| The wording of H1 to H3, the 7.5% line, the half-SD age gap, the quarter of variation, the two kinds of case effect, equal weight per cohort, and the verdict rules | AI |
| The theory, the simulations, the literature search, the measures and the sample rules | AI |
| What would show the field is right (section 7) | AI |

## 10. Work done before registration

- **The inflation was seen before.** The person who asked for this study had already found inflated false positives from centiles in two-sample tests, when the chart was misspecified, in another collection, not named here. So H1 is not a blind guess. That collection is not used as a test study, and no number from it was used here.
- **The view held beforehand** is that the advice is wrong and that an offset is the likely fix. On whether charts should be used at all, the same person is fine with either answer. The rules above were fixed before any test study was opened, so that this view can't change how the results are judged.
- **How H3 got here.** Earlier drafts compared the offset with centiles, and then the offset with no chart. Made-up data showed that the first mostly tested how centiles squash the tails, and that the second had its answer in advance. Both changes were made before any real data were seen.
- **Earlier studies by this account.** [P-0007](../P-0007-verify-reference-interval/RESULTS.md) and [P-0008](../P-0008-calibrate-brain-chart/RESULTS.md) measured how many healthy people OpenBHB charts flag at new sites within OpenBHB. Their results were known. P-0001 used RBC's global and subcortical measures, in people aged 5 to 22, for a different question. It also reported, without a hypothesis, that the p-factor was associated with 14 of those 20 measures at p below 0.05, so a link with some brain measures was already known. It did not look at regions, centiles or charts.
- **The test studies.** Read: their papers, licenses, variable lists and file lists, and RBC's documents on the p-factor. From RBC, ages, sites and quality ratings were counted, and one person's table was opened to read its column and region names. No brain value and no p-factor score was used.
- **The 2022 charts.** Their parameters were read and checked. The refitted and original releases were compared, as section 4 says. Our reader gives the same average, spread and skew as the repository's own code for all 149 chart files on made-up people, and the same ages of peak cortical volume, area and thickness as the paper. The *gamlss* package could not be installed, so its link functions and distribution were replaced by small stand-ins, and the distribution was checked by numerical integration.
- **Literature.** Alyas et al. was read in most of its text. The key passages of Rutherford et al. were read in the original. Bethlehem et al. and the 22q11.2 paper were read through automated summaries that quote them. Bradley and Freckleton were checked only through papers that cite them. No person has checked the references.
