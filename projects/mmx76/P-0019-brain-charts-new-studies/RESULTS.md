# Results: How should brain charts be used in new studies?

Question: [P-0019](../../../priorities/P-0019.md), "How should brain charts be used in new studies?"

Plan: [PREREGISTRATION.md](PREREGISTRATION.md), merged before any brain measure from the test studies was opened. [AMENDMENT-2026-12-23.md](AMENDMENT-2026-12-23.md) settles what the plan left open. It was written before any result, and posted later.

Written by: AI (Claude). A human contributor chose the question and approved the plan. No person has checked these results yet.

Contributor: mmx76

## In short

**The question.** A brain chart says what is usual for a brain measure at each age and sex. New studies are often told to turn each measure into a centile from a chart, and then to compare groups or correlate without age and sex. Is that safe, and is a chart worth using at all?

**How it was tested.** We took 5,236 real people from eight cohorts and gave them made-up groups and made-up scores that have nothing to do with their brains, except through age. Any "finding" is then a false positive, and a test should give 5% of them. We did this with two charts, one built from OpenBHB and the published 2022 charts.

**What we found.**

- **Correlating centiles with an outcome that changes with age isn't safe.** It gave 16% false positives, three times what was promised.
- **Comparing groups that differ in age was less clear.** False positives averaged 8%, just over our 7.5% line, but the cohorts varied too much to be sure.
- **Adding the study's own age and sex terms fixed both,** with either chart, in every cohort.
- **A chart can help a very small study.** With 15 people per group, the chart alone was more accurate than adjusting for age and sex. The gain was gone by 50 per group. Over the three sizes in the plan it passed the test only narrowly.

**What to do.** Keep age and sex in the model, with or without a chart. Consider a chart alone only with about 25 people per group or fewer, for surface area or volume.

## The three predictions

| | Prediction | Needed | OpenBHB chart | 2022 charts | Verdict |
|---|---|---|---|---|---|
| **H1** | Comparing groups half an SD apart in age, centiles give more than 7.5% false positives | whole interval above 7.5% | 7.8% (5.9% to 9.7%) | 7.9% (6.0% to 9.9%) | **Inconclusive** |
| **H2** | With an outcome that changes with age, centiles give more than 7.5% false positives | whole interval above 7.5% | 15.7% (8.5% to 22.8%) | 16.1% (9.1% to 23.1%) | **Supported** |
| **H3** | In small studies, the chart alone is more accurate than no chart with a straight line for age | whole interval below 1 | 0.951 (0.905 to 0.999) | 0.954 (0.918 to 0.992) | **Supported, narrowly** |
| | and than no chart with a spline for age | whole interval below 1 | 0.913 (0.865 to 0.963) | 0.916 (0.878 to 0.956) | |

Intervals are 95%, over the eight cohorts. H1 and H2 use rank tests on centiles. Z-scores with regular tests gave the same verdicts: 8.0% with both charts for groups, and 16.0% and 16.2% for an outcome.

H3's number is the squared error of the group difference with the chart, divided by the squared error without it. A ratio of 0.95 is about what a study would gain from 5% more people.

**H3 only just passed.** It meets the plan's rule, but it is not a firm result. With the OpenBHB chart the interval ends at 0.999. A second set of draws gave 0.956 (0.910 to 1.005), which would have been inconclusive. Separate code with 14,000 draws gave 0.952 (0.906 to 1.0005) with the OpenBHB chart and 0.956 (0.919 to 0.994) with the 2022 charts. The average gain is steady, and whether its interval reaches 1 is down to chance.

![Three panels. A: false positives by cohort when groups differ in age, from 5% to 12%. B: false positives by cohort with an outcome that changes with age, from 6% to 31%. C: squared error of the chart alone divided by that of no chart with a straight line, which rises from 0.85 with 10 people per group to 1.13 with 100.](results/figure-1.svg)

**Figure 1.** Centiles without age and sex terms gave too many false positives in most cohorts (A, B), and the gain from a chart faded as studies grew (C). In A and B, each dot is one cohort's average over 101 measures. In C, dots are averages over cohorts with 95% intervals. The 100-per-group point has only the five cohorts that are large enough.

## Where the false positives came from

**The charts missed part of the age pattern.** After scoring, age still explained about 1.3% of the centiles' variation with the OpenBHB chart and 1.4% with the 2022 charts. That is little for one person, but a study of hundreds of people picks it up.

**Bigger studies and bigger gaps made it worse.** With no age gap, centiles gave the right 5% at every size.

| False positives, centiles (OpenBHB chart) | 50 people | 100 | 200 | 400 |
|---|---|---|---|---|
| Groups with the same ages | 5% | 5% | 5% | 5% |
| Half an SD apart in age | 5% | 6% | 7% | 9% |
| One SD apart in age | 7% | 9% | 12% | 21% |
| An outcome that changes with age | 7% | 9% | 12% | 21% |
| Cohorts large enough | 8 | 8 | 5 | 4 |

The 2022 charts gave the same numbers within a point.

**Thickness was the worst.** Age explained 2% to 3% of its centiles, against under 1% for surface area.

| False positives, centiles | Thickness | Area | Volume |
|---|---|---|---|
| Groups that differ in age | 9% to 10% | 6% to 7% | 7% |
| An outcome that changes with age | 22% to 25% | 9% to 11% | 14% |

**Single regions did much worse than the average.** The worst were all thickness. With an outcome that changes with age, the worst region gave 34% with the OpenBHB chart (frontal pole) and 38% with the 2022 charts (lateral occipital). About 85 of the 101 measures were above 7.5%. For groups, the worst gave 14% and 15%, and about half were above 7.5%.

**Cohorts differed a lot.** BHRC, CNP and IDEAS stayed at 5% to 6% for groups. DLBS, which covers ages 21 to 88, reached 12% for groups and 31% for an outcome. Age explained under 0.4% of the centiles' variation in BHRC, and CNP and IDEAS have only about 100 people each.

**Age and sex terms brought every method back.** Centiles, their ranks, z-scores and the measure minus the chart's value all gave 4.7% to 5.1% once they were in the model.

## When the chart alone helps

| People per group | Squared error, chart / no chart with a line | False positives, chart alone |
|---|---|---|
| 10 | 0.85 (0.81 to 0.88) | 5.0% |
| 15 | 0.90 (0.87 to 0.93) | 5.1% |
| 25 | 0.95 (0.91 to 0.99) | 5.4% |
| 50 | 1.02 (0.95 to 1.10) | 6.0% |
| 100 (five cohorts) | 1.13 (0.94 to 1.36) | 7.4% |
| 200 (four cohorts) | 1.35 (0.96 to 1.91) | 10.0% |

These are for the OpenBHB chart, and the 2022 charts give nearly the same numbers.

A small study loses a lot by estimating its own age pattern, so borrowing one helps. A larger study can learn it on its own, and a borrowed one then brings in the chart's mistakes.

**The gain is in area and volume.** Over 15, 25 and 50 per group, the ratio with the OpenBHB chart was 0.92 for area (0.91 to 0.93), 0.94 for volume (0.91 to 0.97) and 0.99 for thickness (0.89 to 1.11).

**Local adjustments take the gain away, as the plan expected.** A chart plus the study's own age and sex terms had the same error as no chart with those terms.

## What the field could say

| Objection | What we found | Is the objection right? |
|---|---|---|
| Charts also model how the spread changes with age and sex | Dividing by the chart's spread found the same share of real effects (76.3% against 76.3%), and false positives were 5.0% either way | No, not in these data |
| Good charts need tens of thousands of people | For groups, false positives fell from 8.8% with a tenth of OpenBHB to 7.8% with all of it. The 2022 charts, with some 60,000 scans, gave 7.9% | By the plan's rule, yes, because H3 passed. But a bigger chart didn't make centiles safe |
| Centiles rescue studies with badly matched controls | With 35 controls and 15 patients two SDs apart in age, the typical error was 0.41 SD with z-scores and 0.57 SD with no chart and a straight line. But z-scores gave 11% false positives, against 5% | Yes for accuracy, no for false positives |
| Users check the chart first | Where controls' centiles showed no link with age, false positives fell to 6.7% for groups (5.6% to 7.7%) and 5.3% for an outcome (4.9% to 5.7%) | Yes, mostly. But a quarter to a third of the measures failed the check, and then need another method |

The numbers are for the OpenBHB chart. The 2022 charts agree within half a point, and gave 6.7% and 5.2% after the check.

## Finding real effects

We also gave the made-up patients a real difference.

- **When every patient was affected a little,** all methods found about the same share: 75% to 77% in full-size studies.
- **When a fifth of patients were affected a lot,** centiles missed many of them. Centiles found 55%, against 66% to 68% for z-scores and for the measure itself. With 25 people per group it was 19% against 35% to 41%. A centile can't go below 0, so a very low value counts the same as a low one.

## Other analyses

- **Groups that differ in sex.** With 30 points more men among patients and no age gap, centiles gave 5% in studies of up to 200 people and 6% with 400. So a difference in sex did less harm than a difference in age.
- **Patients whose ages are half as spread out.** With no chart, a straight line for age gave 7.0% false positives in studies of 200 people (four cohorts), and a spline gave 5.1%. Use a spline when the groups' ages are spread out differently.
- **Which part of the chart does the harm.** We simulated people from one chart and scored them with the other. Swapping only the average gave 9% false positives with an outcome. Swapping only the spread or the shape gave 5%. So the average is what goes wrong, as the plan's theory said.
- **Age groups.** False positives from centiles were similar at every age: 8% for groups under 23, 7% at 23 to 59 and 8% to 10% at 60 or older. Only four cohorts have enough people aged 23 to 59, and two have enough aged 60 or older, so those numbers are rough.
- **Other charts.** A Box-Cox *t* chart from OpenBHB gave 8.2% for groups and 16.5% for an outcome. The original 2022 release, for regional volume, gave 7.2% and 13.5%, against 7.3% and 13.6% with the refitted one.
- **Global measures.** With an outcome, the three global cortical measures averaged 17% to 18%. With the 2022 charts, the ventricles were worst, at 42%, and subcortical gray matter gave 21% and white matter 16%. A chart alone helped small studies for white matter (ratio 0.89) but not for the ventricles (1.06).
- **Adjusting the chart to the site.** With no adjustment, or with the 2022 code's penalty, false positives from centiles changed by less than half a point for groups and one point for an outcome.
- **No chart, line or spline.** In these small studies, a straight line was more accurate than a spline (by about 4%), and both kept false positives at 5%.

## Real people, as an illustration

Nobody knows the true answer here, so a method that finds more isn't shown to be better. Counts are regions that pass a 5% false discovery rate, out of 101 measures.

- **Mental health symptoms (RBC's p-factor, 3,469 people).** Every method found nearly the same regions: 31 of 33 for area and 29 to 31 of 34 for volume, all smaller in people with higher scores. For thickness, centiles found 3 regions with the OpenBHB chart and 1 with the 2022 charts, and every method with age and sex terms found none, though some came close (corrected p = 0.06). The score itself rose with age in one cohort only (PNC, r = 0.22).
- **Schizophrenia (30 people against 110).** The patients were 5.5 years older. Centiles from the OpenBHB chart found 4 regions, and every other method found none.
- **Left temporal lobe epilepsy with hippocampal sclerosis (121 people against 100).** Most methods found 23 to 27 regions. Ranks of centiles with age and sex terms found 18 or 19.

## How far to trust this

- **A second AI agent computed the main numbers again** from the plan, with its own code and its own random draws. It used the same table of people and the same fitted charts, after checking samples of both against the original files. All verdicts match. Rates agree within 0.2 points and ratios within 0.002 (`results/second-calculation.csv`).
- **The code gives the right answer when it is known.** With made-up people who follow the chart exactly, it gave 5% false positives and a ratio of 0.89, as the plan's theory says.
- **Eight cohorts is few, and five come from one project.** Leaving out one cohort at a time never changed H1. H2 stayed at 13% to 17%, but its interval reached below 7.5% with at least one chart when CCNP, HBN, NKI or PNC was left out. H3 held for both charts only when CCNP or DLBS was left out, and was otherwise inconclusive with at least one chart.
- **The 2022 charts were built with most of these people,** which favors them. In NKI and IDEAS, whose regional data they had not seen, they did no better than the OpenBHB chart.
- **FreeSurfer versions differ between studies.** A cohort's age range, size and version come together here, so we can't say which matters most.

## What this means for a study

1. **Keep your own age and sex terms.** This is the simplest fix, and it worked everywhere. Use a spline for age when the ages are wide or the groups' ages are spread out differently. A chart then adds no accuracy, but it does no harm, and its scores can still describe each person.
2. **If you must leave them out, check first.** Test whether your controls' centiles change with age, measure by measure. Use another method where they do.
3. **Use z-scores and not centiles** if you expect a few patients to be far from normal.
4. **Consider a chart alone** when there are about 25 people per group or fewer and the measure is an area or a volume.

This is about comparing groups and correlating, with cortical measures from T1 scans. It says nothing about using a chart to describe one person, which is what charts were made for.

## What differed from the plan

Everything below was settled in the amendment, before any result:

- **30 people with schizophrenia, not 50,** because 20 have the scan artifact that the plan excludes.
- **121 people with left temporal lobe epilepsy and sclerosis, not 122.** All 195 with left temporal surgery are in the tables beside them.
- **IDEAS gives ages in 5-year bands,** so the middle of each band was used.
- **Results are by study and not by FreeSurfer version,** because records of RBC's version disagree.
- **The worst regions were added.** The plan asked only for averages.

Two details were noticed later, and don't affect the verdicts. In HBN, 49 people whose sex is recorded as "Other" are left out, because the charts have terms for men and women only. One chart from a tenth of OpenBHB (volume of the paracentral region) never settled.

The second set of draws for H3, the share of age left in the centiles by type of measure, and the 14,000-draw run were added after the results were seen, and are exploratory.

## Code and tables

- **`code/README.md`** has the steps to run it all. **`results/README.md`** says what each table holds.
- **Data.** No row for a person is shared. The numbers from OpenBHB people carry its license. They include results from the Brain Genomics Superstruct Project (GSP), so its Open Access Data Use Terms (22 April 2014) apply too.

| Data | Terms |
|---|---|
| [OpenBHB](https://baobablab.github.io/bhb/) | CC BY-NC-SA 3.0 and each source's own terms |
| [Reproducible Brain Charts](https://reprobrainchart.github.io/) | CC BY-NC-SA |
| CNP ([ds000030](https://openneuro.org/datasets/ds000030)), Dallas Lifespan Brain Study ([ds004856](https://openneuro.org/datasets/ds004856)), IDEAS ([ds005602](https://openneuro.org/datasets/ds005602)) | CC0 |
| [2022 charts](https://github.com/brainchart/Lifespan), commit `4a6faa1` | CC BY-NC-ND 4.0. No copy or modified version is shared |

Data were provided in part by the Brain Genomics Superstruct Project of Harvard University and the Massachusetts General Hospital, (Principal Investigators: Randy Buckner, Joshua Roffman, and Jordan Smoller), with support from the Center for Brain Science Neuroinformatics Research Group, the Athinoula A. Martinos Center for Biomedical Imaging, and the Center for Human Genetic Research. 20 individual investigators at Harvard and MGH generously contributed data to the overall project. The project's methods are described in Holmes et al. (2015), *Scientific Data* 2:150031.
