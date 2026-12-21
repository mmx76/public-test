# Amendment, 2026-12-21 (second): adding ABIDE I and II

Written by: AI. Committed and pushed publicly before any test that uses ABIDE diagnosis was run.

## Why, and what was already known

This amendment adds the Autism Brain Imaging Data Exchange (ABIDE I and ABIDE II) to P-0001, to check the RBC findings in a second dataset with real case-control studies.
All RBC results (`results/`, pull requests #56 and #57) were known when this was written: protected ComBat caused false positives at strong imbalance, controls-only ComBat was worse, and keeping site in the downstream model restored the target rate.
The hypotheses below are therefore replications, not blind predictions.

## Data and terms

ABIDE I and ABIDE II files from the public `fcp-indi` bucket: the ABIDE I phenotype table (`Phenotypic_V1_0b_preprocessed1.csv`) and FreeSurfer 5.1 outputs, and the ABIDE II per-collection `participants.tsv` files and FreeSurfer outputs from fMRIPrep (FreeSurfer 6).
The ABIDE II `dataset_description.json` files give the licence as Creative Commons Attribution-NonCommercial-ShareAlike, which matches how ABIDE is distributed; work here derived from ABIDE carries those terms.
The ABIDE web pages could not be opened from the environment used, so any further terms there (including on registration or AI tools) were not read; the dataset is on neither `datasets/restricted.txt` nor `datasets/no-ai.txt`.
No data are committed. `code/get_abide.sh` downloads everything used.

## Sample

- **ABIDE I:** participants with a FreeSurfer 5.1 folder, excluding those rated "fail" by either anatomical quality rater (`qc_anat_rater_2`, `qc_anat_rater_3`).
- **ABIDE II:** collections with a `participants.tsv` and participants with FreeSurfer outputs. This leaves out ETHZ_1 (no participant table) and the longitudinal UCLA_Long and UPSM_Long collections, whose participants are follow-ups of ABIDE I participants, so no person appears twice through them. ABIDE II's fMRIPrep FreeSurfer outputs exist for 668 of 1,007 listed participants.
- **One scan per person:** each ABIDE I participant has one row and one scan; each ABIDE II participant ID has one row. IDs do not overlap between releases. Any other undocumented rescans across releases cannot be detected and are a limitation.
- **Age 6 to 30.** Most ABIDE samples cover childhood to young adulthood; older participants are few and come from a handful of sites, which would confound age with site. 6 to 30 keeps most participants and overlaps RBC's 5 to 22.
- **Diagnosis** autism (DX_GROUP 1) or typical development (2); sex male or female.
- **Outliers:** within each site, blind to diagnosis, a participant with any feature more than 5 scaled median absolute deviations from the site median is dropped.
- **Site** is the ABIDE I sample (`SITE_ID`, so UM_1 and UM_2 are separate sites) or the ABIDE II collection. An institution in both releases counts as two sites. FreeSurfer version (5.1 or 6) and release are therefore nested within site, absorbed by the site effects, and never entered separately.
- **Sites with fewer than 10 autistic or 10 typically developing participants** after these rules are dropped, since a within-site shuffle and a controls-only fit both need both groups.

This gives 1,276 participants (563 autistic, 713 typically developing; 791 from ABIDE I, 485 from ABIDE II) in 24 sites, from 21 to 193 per site.

## Features (20)

The same as RBC, from each participant's `aseg.stats` and `lh`/`rh.aparc.stats`: left and right thalamus, caudate, putamen, pallidum, hippocampus, amygdala and accumbens volumes, left and right mean cortical thickness, left and right white surface area (FreeSurfer 5.1 has no pial area, so this replaces RBC's pial area), total gray matter volume, and intracranial volume (`ICV` in 5.1, `eTIV` in 6).

## Methods and tests

The same as the plan: A0 (no harmonization, site in the downstream model), A1 (diagnosis protected), A2 (controls-only ComBat with the predict step, typically developing participants as controls), A3 (ComBat without diagnosis), and A1s and A2s (site added downstream); age as a 3-degree-of-freedom natural spline and sex in every model; two-sided t-test on diagnosis at α = 0.05; the 10% cutoff and 95% intervals as in section 6 of the plan.

## Designs

1. **ABIDE real imbalance (Q8).** Diagnosis shuffled within each site, 1,000 replicates. This keeps each site's real proportion of autistic participants (27% to 62%) and the real brain measures, and removes any association between diagnosis and brain measures within sites.
2. **ABIDE induced imbalance (H9 to H11).** Case status drawn at random as in the plan's case-control design (d from 0 to 2, at least 5 of each group per site), on the ABIDE brain measures, 1,000 replicates per d.
3. **Real diagnosis (exploratory, E1).** Each method applied once with the real labels. Because the true effects are unknown, differences between methods are reported as changes in estimates and in the number of significant features relative to A0, never as false positives.
4. **Real diagnosis with induced imbalance (exploratory, E2).** Within each site, participants are subsampled so that the share of autistic participants follows the case-control design at d = 0, 1 and 2, keeping as many participants as the target allows; 1,000 replicates per d. Reported as each method's estimates and rejection rates relative to A0 on the same subsample.
5. **Formula check (exploratory, E3).** The closed-form predictions in `code/formula_check.py`, applied to designs 1 and 2.

## Hypotheses and decision rules

- **Q8.** With ABIDE's real imbalance (Cramér's V squared between diagnosis and site 0.039), the closed-form approximation predicts false positive rates of 5.5% for A1 and 5.9% for A2. We predict both keep false positives under the 10% cutoff, and A0 must do so for Q8 to count.
- **H9 (replicates H1).** A1 keeps false positives under the cutoff at d = 0 and causes false positives at d = 2.
- **H10 (replicates H2's result).** A2 causes false positives at d = 2.
- **H11.** A1s and A2s keep false positives under the cutoff at every d.

If ABIDE contradicts an RBC conclusion, the manuscript says so plainly.

## What was looked at before this amendment

- Folder and file listings of the ABIDE I and ABIDE II areas of the `fcp-indi` bucket, the ABIDE II `dataset_description.json` files, and the headers of one participant's `aseg.stats` and `lh.aparc.stats` from each release.
- The ABIDE I phenotype table and the ABIDE II participant tables: column names; counts by site of rows, diagnosis, age range and quality ratings; and, while checking the format, two full rows of the ABIDE II NYU_1 table.
- All FreeSurfer stats files used were downloaded and parsed to count which participants have them and to apply the outlier rule, which uses no diagnosis.
- Counts of autistic and typically developing participants by site in the final sample, Cramér's V between diagnosis and site, and the two predicted false positive rates above.
- No brain measure was compared between diagnostic groups, and no test using diagnosis was run.
