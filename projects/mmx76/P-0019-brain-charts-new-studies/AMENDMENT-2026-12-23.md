# P-0019 amendment, 23 December 2026: people per site, and choices the plan left open

Written by: AI (Claude, for the account that opens the pull request).

This was written after the data were downloaded and before any rate, ratio or centile was computed for a test study. The hypotheses, the 7.5% line and the decision rules are unchanged. **It was saved in a private repository on this date and couldn't be posted here until later,** because the person who opens the pull requests was away. So its date rests on that private record.

## What had been looked at

- **OpenBHB:** everything P-0008 had already used. This study's own charts have been fitted to it.
- **Test studies:** column names, ages, sex, sites, scanners, diagnoses, quality ratings, and whether every measure is present and above zero. No brain measure had been compared with a chart, a group or another measure.
- **Code:** all of it was run on made-up people first. With a right chart it gave 5% false positives and a ratio of 0.89 against a straight line, as in section 3 of the plan. With a wrong age slope (4% of the variation left to age) it gave 12% for groups and 34% for an outcome.

## People per site

| Cohort | Site | People | Ages | Scanners |
|---|---|---|---|---|
| BHRC | BHRC-1 | 155 | 7 to 14 | 1 |
| BHRC | BHRC-2 | 386 | 7 to 14 | 1 |
| CCNP | Colornest | 177 | 7 to 18 | 1 |
| HBN | CBIC | 540 | 6 to 22 | 1 |
| HBN | RU | 452 | 6 to 22 | 1 |
| HBN | SI | 250 | 6 to 22 | 1 |
| NKI | NKI | 1,165 | 6 to 86 | 1 |
| PNC | PNC | 1,439 | 8 to 23 | 1 |
| CNP | CNP | 110 | 21 to 50 | 2 (90 and 20) |
| DLBS | DLBS | 462 | 21 to 88 | 1 |
| IDEAS | IDEAS | 100 | under 20 to over 55 | 2 (70 and 30) |

These are 5,236 people at 11 sites in the 8 planned cohorts. HBN's CUNY site has 54 and is left out, as planned.

**The OpenBHB chart** rests on 3,738 people at 53 sites, aged 6 to 88. The 246 people at UCLA and at the Institute of Psychology in Beijing were left out. OpenBHB's site codes run alphabetically within CoRR, and none of its public sites falls where Nathan Kline would, so none was left out for that reason.

## What turned out differently from the plan

- **Schizophrenia:** 30 people, not 50. The other 20 have the scan artifact that the plan excludes.
- **Left temporal lobe epilepsy:** the plan says 122 people. The current table lists 195 with surgery on the left temporal lobe, and 121 of them had hippocampal sclerosis. We take those 121 as the planned group, and show all 195 beside it.
- **IDEAS ages** come in 5-year bands, so the middle of the band is used. The bands "less than 20" and "over 55" are read as 17.5 and 57.5 years.
- **IDEAS scanners** come from the scanner model listed with each scan on OpenNeuro. Signa Excite and Signa HDx count as one scanner that was upgraded.
- **RBC's FreeSurfer version:** the plan says 6.0.1, from the paper. Another record of these tables says 7.1.1, and the tables themselves don't say. No result depends on it, but results "by FreeSurfer version" are given as "by study".
- **Convergence:** *gamlss2* stops after 20 steps unless told otherwise. P-0008's code took the limit to be 100, so it never saw that some fits had stopped early. Here, any chart that reached 20 steps was fitted again with more. For the two full charts affected, the average moved by less than 0.05 SD.

## Choices the plan left open

**Sample**

- **Age range.** People from 5.9 to 88 years are used, the full range of the OpenBHB chart's own data. This is inside the range of the 2022 charts, so both charts score the same people.
- **Global measures.** Mean thickness is weighted by area. Ventricles are FreeSurfer's BrainSegVol minus BrainSegVolNotVent.

**Made-up groups and outcomes**

- **Groups.** People are drawn at random and ranked by a mix of age and chance, and the upper half are the "patients". The mix is set at each site and size so that the average gap is half the site's SD of age.
- **Small studies** are drawn at random from the site, without replacement within a study.
- **Groups that differ in sex:** the share of men is 30 points higher in patients, with no age gap.
- **Ages half as spread out:** patients are drawn with weights so that they are half an SD older and half as spread out. This is run at 50, 100 and 200 people, where the site has at least twice that many.
- **35 controls and 15 patients:** drawn from the whole site with weights that favor older patients and younger controls.

**Tests**

- **SDs of the measure (H3).** One SD is the spread of the log measure at the site given age, sex and scanner, which is the unit the plan's own simulations used. The ratio is also given in raw SDs.
- **Two scanners (CNP, IDEAS).** The chart alone gets a scanner term, like the other models, so its test there is a linear model and not Welch's. If a scanner has fewer than 5 controls in a study, the chart is adjusted to that scanner with the controls of both.
- **Dividing by the chart's spread (section 7).** The offset is divided by the chart's spread for each person before the model is fitted.
- **Checking the chart first (section 7).** The rate is taken among the studies and measures that pass the check.
- **Smaller OpenBHB charts** use one random tenth, quarter and half of its people. Outside a small chart's own ages, its end value is held.
- **Narrow and wide ages (section 7).** Every site is run with all its ages, and again with only people aged 23 to 59. The wide sites are NKI and DLBS.
- **Which part of the chart is wrong (section 8).** People are simulated from one chart at the real sites' ages and scored with that chart after swapping in the other's average, spread or shape.
- **The p-factor** is run at every site where at least 80 people have a score. Correlations are combined on Fisher's z scale.
- **Random numbers** use the seed 20261223, with a separate stream for each site and analysis.

## Added later the same day

This was added after the main runs had started and before any of their output was read.

- **Four extra global measures at HBN.** In RBC's tables for HBN's RU site, and in about 3% of CBIC's, FreeSurfer's summary volumes are twice the sum of their own parts, as if voxels had been counted and not mm3. The four measures that only the 2022 charts cover are built from those summaries, so they are left out for these scans. The cortical measures that the hypotheses use don't come from those summaries.
- **The worst regions.** We also report the worst of the 101 measures and the worst five, because an average can hide regions that fail. This is a description, with no verdict.
