# Pre-registration: Does a person's whole-brain thickness map flag schizophrenia better than their average thickness?

Question: P-0009, "Does a person's whole-brain thickness map flag illness better than their average thickness?"

Written by: AI (Claude), at the direction of the account that opens the pull request. No person has run any part of this plan yet.

## 1. What the question means here

Brain charts turn a person's cortical thickness into a map of deviations: how far each region is from what is expected for their age and sex. These maps are increasingly summarized for a single person, often as the number of regions with very low values. However, cortical regions vary together, so a person who is thin in one region tends to be thin in many. If an illness thins the whole cortex, the person's average deviation may already carry all of the information.

Here, we ask whether any whole-map statistic flags more patients with schizophrenia than the average deviation does, when all of them flag the same proportion of healthy people. "Flags" means that a person's statistic is more extreme than expected in healthy people scanned at the same site. Everything is one-sided, toward thinner cortex.

## 2. Hypotheses

**Hypothesis.** At least one of three whole-map statistics flags more patients with schizophrenia than the average deviation, at the same false-positive rate.

**We expect this not to be supported.** We ran a similar test before on a restricted collection that included the COBRE patients below. It is unpublished and its numbers can't be shared. No map statistic flagged more patients than the average deviation, and the statistics that look for a single abnormal region flagged fewer.

## 3. Data

All sources were read on 2026-12-21. None is on `datasets/restricted.txt` or `datasets/no-ai.txt`, and none of the terms we read mentions AI tools.

| Data | Use | Terms |
|---|---|---|
| Reproducible Brain Charts (RBC): PNC, HBN and NKI, released FreeSurfer tables [3] | Fitting the charts | Public, CC BY-NC-SA |
| Amsterdam Open MRI Collection (AOMIC) PIOP1 and PIOP2, released FreeSurfer output [4] | Testing the code on healthy people at new sites | OpenNeuro ds002785 and ds002790, CC0 |
| UCLA Consortium for Neuropsychiatric Phenomics (LA5c), T1-weighted images [5] | Main test | OpenNeuro ds000030, CC0 |
| COBRE, T1-weighted images [6] | Main test | CC BY-NC; needs a free NITRC account and an access request, which a person makes |

A person downloads the data and runs FreeSurfer 7.1.1 (`recon-all`, default settings) on the LA5c and COBRE images on their own computer. Only summary tables are committed here, never a table with one row per person. Work derived from RBC and COBRE keeps their non-commercial terms, and RBC's share-alike term.

**What we have looked at so far.** We have not opened any brain measure from these releases for this plan. We counted ages and quality ratings in the RBC tables, and read the group, scanner and artifact columns of LA5c's participant table and COBRE's web page. NKI is the only RBC study with adults older than 23, so the adult part of the charts rests on one site. We have used RBC and LA5c thickness in other, unpublished work, and COBRE patients in the earlier test above. COBRE is therefore not new evidence, and we report LA5c separately.

## 4. Sample

- **Charts:** people aged 5 to 86 with RBC's T1 quality rating "Pass", using their earliest passing session.
- **Main test:** patients with schizophrenia and healthy controls aged 18 to 65 from LA5c (50 patients and 130 controls before exclusions) and COBRE (72 patients and 75 controls).
- **Code test:** all AOMIC participants.
- **Exclusions:** scans where FreeSurfer fails, and scans whose Euler number is more than 4 scaled median absolute deviations below the median of their study. Patients and controls follow the same rule.
- **Artifact:** LA5c marks scans with a ghost over the temporal lobes, in 20 of 50 patients and 20 of 130 controls. The main analysis excludes them, which leaves 30 patients and 110 controls before other exclusions.

**What this sample can detect.** We simulated the main test with no real data, assuming a correlation of 0.4 between regions (`code/power_simulation.py`, output in `simulated/power_simulation.txt`). If 10 of 68 regions were 1.2 SD thinner in patients and the rest were normal, the hypothesis would be supported in 69% of studies. At 0.8 SD thinner, it would be supported in 23%. This study can therefore show a large advantage of the map, but it can't show that the map adds nothing.

## 5. Variables

**Thickness.** The average cortical thickness of each of the 68 Desikan–Killiany regions.

**Deviation.** For each region, we fit a normal model by maximum likelihood to the chart sample. The mean and the log SD each depend on sex and on a cubic B-spline of log age, with interior knots at the quartiles of age. A person's z-score is their distance from the predicted mean in predicted SDs.

**Local calibration.** A new site differs from the chart sample in scanner and processing. For each patient, we draw 40 controls at random from the same study. We re-center and re-scale each region's z-scores using these 41 people together, then rank the patient against the 40 controls. LA5c used two scanners of the same model, and we treat it as one site (see section 7).

**Statistics.** Each gives one number per person, larger for a more abnormal map.

| Statistic | Definition | Looks for |
|---|---|---|
| Average deviation (comparator) | Minus the mean z-score over the 68 regions | Thinning everywhere |
| Count of low regions | Number of regions below the 2.5th centile | Many low regions; a common summary [2] |
| Lowest region | Minus the smallest z-score | One very low region |
| Lowest region beyond the average | The mean z-score minus the smallest | One region lower than the rest of the person's cortex |

**Flag.** A person is flagged when at most one of the 40 calibration controls has a statistic at least as large as theirs, with ties broken at random. If patients did not differ from controls, each statistic would flag 2/41, or 4.9%, of them, whatever the correlation between regions, because the 41 people are treated alike [1].

## 6. Analysis

**Before any patient scan is opened**, the code must pass three checks. If one fails, we fix the code and commit the fix first.

1. On simulated charts with known truth, the mean and SD of z-scores in new simulated people are within 0.02 of 0 and 1.
2. The fitted chart agrees with R's `gamlss` (family `NO`, same basis) to within 0.001 SD on one simulated dataset.
3. In AOMIC, with each person ranked against 40 others over 200 draws, each statistic flags between 4.5% and 5.3% of people in both studies. This is 4.9% by construction, so it tests the code and not the method.

**Main analysis.** For each patient and statistic, we compute the proportion of 200 random calibration draws in which the patient is flagged. A statistic's sensitivity is the average over all patients from both studies. We compare each map statistic with the average deviation by the difference in sensitivity. Intervals come from 2,000 bootstrap samples that resample patients and controls within each study and redraw the calibration sets. A control sampled twice counts as two controls.

**What counts as support.** The hypothesis is supported if, for at least one map statistic, the 98.3% interval of the difference lies above 0 (Bonferroni over three comparisons). Otherwise it is not supported. We then report the intervals and don't claim that the map adds nothing.

Most of these patients are from COBRE, which the earlier test already used. If the hypothesis is supported, we call it new evidence only if the difference for the same statistic is also above 0 in LA5c alone.

Random seeds: 1395596153 for the AOMIC check, 346472879 for calibration draws and ties, and 209948827 for the bootstrap.

## 7. Sensitivity analyses and deviations

1. LA5c alone, since its patients are new to this question.
2. Including the LA5c scans with a ghost.
3. LA5c participants from its main scanner only. The second scanner of the same model has half of the patients but 24 of the 130 controls, so a difference between scanners could look like an effect of illness.

Anything else is exploratory and labeled so. Once this plan merges it is locked, and any change goes in a dated `AMENDMENT-YYYY-MM-DD.md` beside it, with the reason, before the data it affects are opened.

## References

1. Bates S, Candès E, Lei L, Romano Y, Sesia M (2023). Testing for outliers with conformal p-values. *Annals of Statistics* 51(1):149-178. doi:10.1214/22-AOS2244
2. Verdi S, Kia SM, Yong KXX, et al. (2023). Revealing individual neuroanatomical heterogeneity in Alzheimer disease using neuroanatomical normative modeling. *Neurology* 100(24):e2442-e2453. doi:10.1212/WNL.0000000000207298
3. Reproducible Brain Charts: an open data resource for mapping brain development and its associations with mental health (2025). *Neuron*. doi:10.1016/j.neuron.2025.08.026
4. Snoek L, van der Miesen MM, Beemsterboer T, et al. (2021). The Amsterdam Open MRI Collection, a set of multimodal MRI datasets for individual difference analyses. *Scientific Data* 8:85. doi:10.1038/s41597-021-00870-6
5. Poldrack RA, Congdon E, Triplett W, et al. (2016). A phenome-wide examination of neural and cognitive function. *Scientific Data* 3:160110. doi:10.1038/sdata.2016.110 (LA5c)
6. Aine CJ, Bockholt HJ, Bustillo JR, et al. (2017). Multimodal neuroimaging in schizophrenia: description and dissemination. *Neuroinformatics* 15(4):343-364. doi:10.1007/s12021-017-9338-9 (COBRE)
