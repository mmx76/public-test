# Pre-registration: Does a person's whole-brain thickness map flag schizophrenia better than their average thickness?

Question: added in the same pull request as this plan, as `priorities/new-whole-brain-map-vs-mean.md`, "Does a person's whole-brain thickness map flag illness better than their average thickness?". Its number is given when the pull request merges, so this folder's name carries no number.

Written by: AI (drafted by Claude for the account that opens the pull request). No person has run any part of this plan yet.

Status of the data: the author of this plan has not downloaded or looked at any brain measure, diagnosis or age from the datasets named below. The plan was written from the datasets' own documentation and licences, and from the same group's earlier unpublished work, which section 2 discloses.

## 1. What the question means here

Brain charts turn one person's regional cortical thickness into deviation scores: how far each of 68 regions sits from what is expected for the person's age and sex.
A clinician reading such a map wants one answer: is this map, as a whole, abnormal?

Two things make that hard.

1. **Regions move together.** A person who is a little thin in one region tends to be thin in many. A rule that treats the 68 regions as independent (count the regions below the 2.5th centile and compare with a binomial tail, or Bonferroni over regions) then flags far more, or far fewer, healthy people than it claims.
2. **The map may add nothing.** If a disease thins the cortex everywhere, the person's average thickness deviation already carries the signal, and a map-wide statistic only adds noise.

This plan asks two things, in this order:

- **Validity (H1).** Which whole-map statistics keep a stated false-positive rate in people scanned at sites the chart has never seen, when each statistic is ranked against a small set of local people of the same age band (a conformal p-value)?
- **Value (H2).** In schizophrenia, does any valid whole-map statistic flag more patients than the person's mean thickness deviation alone, at the same false-positive rate?

Everything is one-sided: thinner than expected.
This is a methods study on existing images; it makes no claim about causes of thinning.

## 2. What is already known, and what this group did before

- Bates S, Candès E, Lei L, Romano Y, Sesia M (2023). Testing for outliers with conformal p-values. *Annals of Statistics* 51(1):149-178. doi:10.1214/22-AOS2244. A conformal p-value, the rank of a new person's score among exchangeable calibration scores, is valid for any score; conformal p-values that share one calibration set are positively dependent (PRDS).
- Vovk V, Wang R (2021). E-values: calibration, combination and applications. *Annals of Statistics* 49(3). doi:10.1214/20-AOS2020. The average of e-values is an e-value under any dependence; the integrated calibrator turns a p-value into an e-value.
- Verdi S, Kia SM, Yong KXX, et al. (2023). Revealing individual neuroanatomical heterogeneity in Alzheimer disease using neuroanatomical normative modeling. *Neurology* 100(24):e2442-e2453. doi:10.1212/WNL.0000000000207298. Typical of current practice: counts of outlier regions per person compared between groups, with no person-level null.

**Disclosure of earlier work by the same group.**
The group that wrote this plan (MUSING, working for the account that opens this pull request) ran the same design, unpublished and in a private repository, on the Lifespan Brain Chart Consortium (LBCC) collection.
That collection is held under data use agreements, so none of its numbers appear here (`datasets/restricted.txt`).
In words only, it found that:

- the conformal versions of all five statistics below kept their false-positive rate at held-out sites, slightly on the conservative side;
- the independence-based count and the naive in-sample recalibration (section 6) did not;
- in schizophrenia, no map statistic flagged more patients than the mean deviation; the focal statistics flagged fewer.

So this plan is a **replication on open data**, and its expected outcome is written down before any open data are loaded: H1 holds, and H2 finds that the map adds nothing over the mean.
Two overlaps limit how new the replication is:

- **COBRE.** The earlier work's schizophrenia patients included COBRE patients, processed by a different pipeline. COBRE is therefore not new evidence for H2, and section 9 reports the patients new to this question (LA5c) separately.
- **LA5c.** LA5c's patients were not used by the earlier test of this question, but the same group used their regional thickness in other unpublished work, and its control people helped fit that work's charts.
- **RBC.** The same group has read RBC's regional thickness tables in other work. To the plan author's knowledge, no statistic of this plan has been computed on the held-out RBC sites (BHRC, CCNP).

The earlier work also had an Alzheimer's arm. It rested on datasets with strict terms, so it is dropped here entirely.

## 3. Hypotheses

- **H1 (validity).** Each of statistics 0-4 (section 5), turned into a conformal p-value against 40 local reference people of the same absolute age band, flags at most about 5% of held-out reference people: pooled over held-out units, and within each qualifying age band. The independence-based count does not.
- **H2 (value, schizophrenia).** No whole-map statistic (1-4) flags more people with schizophrenia than the mean deviation (statistic 0) at the same false-positive rate. Stated so that it can fail: H2 fails if any map statistic flags significantly more patients (decision rules, section 8).

## 4. Data

All datasets below were checked at their source on 2026-12-21, including for any term on AI tools. None is on `datasets/no-ai.txt` or `datasets/restricted.txt`, and none of their terms mentions AI tools.

| Dataset | Licence and access, as read at the source | Role here | Thickness measures |
|---|---|---|---|
| Reproducible Brain Charts (RBC), studies PNC, HBN, NKI | CC BY-NC-SA (each study's `dataset_description.json` in the RBC GitHub repositories); no data use agreement, no account | **Development**: charts, loadings, the fixed count cut, kill test, null-label check | FreeSurfer 7.1.1 tables as released by RBC |
| RBC studies BHRC (two sites), CCNP | CC BY-NC-SA, as above | **Held out**: H1 (ages 6-17) | as above |
| AOMIC PIOP1 (OpenNeuro ds002785) and PIOP2 (ds002790) | CC0 (`dataset_description.json`) | **Held out**: H1 (ages 18-26, within band 18-54) | FreeSurfer 6.0.1 outputs as released (via fMRIPrep 1.4.1, Snoek et al. 2021) |
| UCLA CNP LA5c (OpenNeuro ds000030) | CC0 (`dataset_description.json`) | **Held out**: H1 (controls), H2 (schizophrenia); exploratory bipolar and ADHD | FreeSurfer 7.1.1 `recon-all -all`, default settings, run by the person on the released T1w |
| COBRE (INDI retrospective release on NITRC) | "Creative Commons License: Attribution - Non-Commercial"; needs a free NITRC account and access request, which the person makes | **Held out**: H1 (controls), H2 (schizophrenia, not new; section 2) | FreeSurfer 7.1.1 as for LA5c, on the released anatomical image |

RBC's PNC release is RBC's own CC BY-NC-SA copy; PNC's phenotype release on dbGaP is not used.
Work derived from RBC and COBRE keeps their non-commercial terms, and RBC's share-alike term (`LICENSES.md`); the folder's `README.md` says so.

**Data stay on the person's computer.** The analysis code reads local files outside the repository. Only unit-, band- and statistic-level summaries are committed (section 10). No per-person table, row or image is committed.

**Held-out data are opened once.** Steps 0-2 (section 7) use simulated data and the development studies only. The held-out studies are loaded for counts (step 1, ages, groups, scanners and QC only) and then once for step 3.

## 5. Statistics

Notation: for person i and region r (the 68 Desikan-Killiany regions, `?h.aparc.stats` thickness), z_ir is the chart z-score after local recalibration (section 6), u_ir = Φ(z_ir) its lower-tail centile, and g_i the mean of the person's 68 z_ir.

| # | Statistic T (larger = more abnormal) | Targets |
|---|---|---|
| 0 | **Mean deviation**: −g_i | global thinning only; the baseline every map statistic must beat |
| 1 | **Count of low regions**: #{r : u_ir < 0.025} | many moderately low regions |
| 2 | **Max**: −min_r z_ir | one very low region |
| 3 | **E-value average**: (1/68) Σ_r F(u_ir), F(p) = (1 − p + p ln p) / (p (ln p)²) (Vovk and Wang's integrated calibrator) | diffuse evidence |
| 4 | **Global-residualized max**: −min_r (z_ir − β_r g_i), β_r the slope of z_r on g in development reference people of the same band | a focal deficit beyond global thinning |

**Competitors, reported for their false-positive rate only** (never beside statistics 0-4's sensitivities):

- the independence-based count: flag when count ≥ 5 (P(X ≥ 5) ≈ 3.4% for X ~ Binomial(68, 0.025)), the practice this plan tests; it is also the positive control of the kill test;
- the count at a fixed cut c*, the smallest count reached by at most 5% of development reference people, set at step 2 and frozen before step 3 (the best existing fixed-cut rule);
- Bonferroni over 68 regions: any u_ir < 0.05/68;
- the e-value at its own guarantee, average ≥ 20 (exploratory);
- statistics 0-4 with naive in-sample recalibration (section 6).

## 6. Charts, recalibration and the null

**Units and bands.** A unit is study × scanner (RBC's `site` for RBC; scanner serial or model for the others). Within one study, scanners of the same make, model, head coil and T1w sequence are merged into one unit if any of them has fewer than 60 reference people in a band; the step-1 counts decide this, before any brain measure is read. Absolute age bands: 6-11, 12-17, 18-54 and 55-85 years at scan (age as given by each release). Reference people are the people a unit's calibration sets are drawn from:

- RBC: everyone with RBC's T1 QC `Pass`, one session per person (their earliest passing session). RBC gives no diagnoses, so RBC reference people are community or study samples, not screened controls; the conformal guarantee needs exchangeability within unit, not health.
- AOMIC: every participant (all recruited as healthy).
- LA5c and COBRE: the healthy controls.

**QC outside RBC.** A scan is excluded if FreeSurfer fails, or if its total Euler number (left plus right hemisphere) is lower than the unit's median minus 4 × 1.4826 × the unit's median absolute deviation, computed over all scans of the unit. The same rule applies to patients and controls; exclusions are counted by group. **LA5c's known artifact:** about a fifth of LA5c's T1w images show a ghost over the temporal lobes (release README; flag `ghost_NoGhost`), more often in patients. The primary analysis excludes every ghost-flagged scan, patients and controls alike; a sensitivity analysis keeps them.

**Charts.** For each region, a Gaussian location-scale model fitted by maximum likelihood on development reference people (PNC, HBN, NKI): the mean and the log standard deviation each equal an intercept + a cubic B-spline in log age (interior knots at the quartiles of the training ages) + a male indicator. z = (thickness − mean) / SD. Fitted once, before step 2; every fit must converge (largest coefficient step below 1e-10 within 2,000 iterations), or the run stops and the problem is fixed by an amendment.

**Local recalibration.** At each unit and band, each region's z is re-centred and re-scaled by the mean and SD of that region's z among the 40 calibration people of the draw. A calibration person's own recalibrated z, used to rank them, comes from the other 39 (**leave-one-out**). The **naive in-sample** version, which uses all 40 including the person, is the contrast the earlier work found to fail; it is reported, never used for decisions.

**The null and the p-value.** For person i at unit s and band b: person i's map is exchangeable with the maps of the unit's calibration people in band b. With n_cal = 40, p_i = (1 + #{calibration j : T_j ≥ T_i}) / 41, ties broken by random keys drawn once per person. A person is flagged when p_i ≤ 0.05, that is at rank 1 or 2 of 41, so the expected flag rate under exchangeability is 2/41 = 4.88%.

**Draws.** At each unit and band with at least 60 reference people: 200 random splits into 40 calibration and the rest test, stratified by nothing else. Patients are never in a calibration set; they are scored against each of the 200 calibration sets of their unit and band.

## 7. Steps, in this order

**Step 0. Code check on simulated data (before any real data).**
(a) Known truth for the chart: simulate thickness from the chart model with 68 regions, a correlation of 0.4 between regions and development-like ages (n = 6,000, 100 replicates). Pass: in held-out simulated people, the SD of z within 0.98-1.02 and the share below the 2.5th centile within 2.2-2.8% in every replicate's average over regions; coefficient bias within two Monte Carlo SEs.
(b) An independent implementation: fit the same model on one simulated set with R's `gamlss` (family `NO`, the same B-spline basis passed as columns) and compare fitted means and log SDs; pass if the largest absolute difference is below 1e-3 on the z scale.
(c) The pipeline end to end on simulated units with exchangeable people: pooled flag rate of each statistic within 4.0-6.0%; with simulated patients shifted by 0.5 SD in all regions, statistic 0 must flag more than the others; with 0.8 SD in three regions only, statistic 2 or 4 must flag more than statistic 0.
A failure stops the work until the code is fixed; the fix and its rerun are committed before step 1. Simulated tables go in `simulated/`.

**Step 1. Counts only (no brain measure read).** From ages, sex, group, scanner and QC fields only: reference people per unit and band, which units merge (section 6), which units qualify for H1 (≥ 60 reference people in a band), and which patients have a calibration set (their unit has ≥ 40 reference people in their band). Patients without one are counted by group, band and unit, and not analysed. Expected (from the releases' documentation, not checked): LA5c and COBRE patients fall mostly in band 18-54; some COBRE patients older than 54 may have no calibration set.

**Step 2. Kill test (development reference people only; no patients).** At every development unit and band with ≥ 60 reference people: the 200 draws, statistics 0-4 with leave-one-out recalibration, the naive in-sample contrast and the independence-based count. The fixed cut c* (section 5) is set here. Rules:

- **Stop** (the method fails as designed, and the write-up explains why) if any of statistics 0-4 has a pooled flag rate outside 4.0-6.0%, or any band (with ≥ 3 units from ≥ 2 studies) above 7.5%.
- **Uninformative** (stop and rethink) if the independence-based count does not exceed 7.5%: the test must be able to catch a wrong null.
- **Expected, not a stop:** naive in-sample recalibration fails.

**Step 2b. Null-label check (development).** In each development unit and band with ≥ 60 reference people, 20% of reference people, chosen at random, are labelled pseudo-patients and scored through the patient path against calibration sets drawn from the rest; 200 relabellings. Pass: each statistic's flag rate in pseudo-patients, averaged over relabellings, within 4.0-6.0% (expected 4.88%).

**Step 3. The held-out run (opened once).** Only after steps 0-2b pass and their code and outputs are committed. One script, one run: H1 on the held-out reference people (BHRC, CCNP, AOMIC, LA5c and COBRE controls) and H2 on the LA5c and COBRE patients. Every number it prints is reported.

## 8. Decision rules

**H1, for each of statistics 0-4:** **valid** if (a) the pooled flag rate over all held-out units and bands is within 4.0-6.0% and (b) no qualifying band has a flag rate above 7.5%. A band qualifies with ≥ 3 held-out units from ≥ 2 studies; a band that does not is reported as "not testable at held-out sites", with its rate shown as descriptive. Rule (b) is a maximum over noisy cells, so it is shown next to its permutation-null rate: the share of 1,000 runs in which some qualifying band exceeds 7.5% when every person's statistic is replaced by an independent random score (same units, sizes and splits). If that rate exceeds 10%, a band exceedance is reported as "not decisive at this sample size" and the verdict is "valid pooled; band rule not decided". Pooled 95% intervals come from a bootstrap over units (2,000 resamples).
Under exchangeability the conformal p-value is valid by construction, so a pass shows that the pipeline has no leakage, age mismatch within band or broken exchangeability at sites it has never seen; it is not a discovery.

**H2 (schizophrenia), read only for statistics that passed step 2 and H1:** for each patient and statistic, the flag rate over the 200 calibration sets; sensitivity is its mean over patients, pooled over units weighted by patients. The paired difference of statistic k (1-4) against statistic 0 gets a 95% interval from a two-level bootstrap that resamples patients **and** reference people within each unit and redraws the 200 calibration sets on each resample (2,000 resamples), so the interval carries the uncertainty of the small calibration sets.

- **The map beats the mean** if, for some k, the lower 95% limit of its paired difference is above 0 after Holm over the four contrasts. H2 then fails.
- **The map adds nothing** if, for every k, the upper 95% limit is below 3 percentage points (an intersection-union rule, no adjustment). The 3-point margin is a judgement: a smaller gain would not change which statistic a report should show.
- Otherwise **inconclusive**, reported with its limits.

Expected, from the earlier work: "the map adds nothing" or "inconclusive". With about 100 patients a 3-point bound may be out of reach unless the map statistics are clearly worse.

**Reported alongside H2 (no decision):** each statistic's AUC against the unit's test reference people, with an interval from the same bootstrap; differences against the count (statistic 1); LA5c's patients alone (new to this question) and COBRE's alone; the ghost-included sensitivity analysis.

**Multiplicity.** One validity test per statistic (5) and one power family (Holm over 4). Everything else is secondary and labelled.

## 9. Also reported, descriptive or exploratory (labelled)

- Each competitor's held-out flag rate (section 5), and for c* by band.
- Single-draw rates: for each unit and draw, the flag rate among that draw's test people; median and share above 7.5%.
- Mismatched calibration: at each held-out unit with ≥ 60 reference people of any age, calibration sets drawn regardless of band; flag rate by band.
- Flag rates by age within band 18-54 (18-29, 30-39, 40-54).
- **Exploratory:** sensitivity of statistics 0-4 in LA5c's bipolar and ADHD patients, at the same rank rule, with intervals and no decision.

Not done here, though the earlier design listed them: a Gaussian-copula model null, person-level Benjamini-Hochberg calls, and the Alzheimer's arm.

## 10. What gets committed

After this plan merges, in later pull requests: the analysis code; `simulated/` outputs of step 0; the step-1 counts (units, bands and group counts only, no counts under 5 shown as exact numbers); and for steps 2-3 summary tables at the level of unit × band × statistic or coarser, with a provenance line (code commit, dataset versions, and the sha256 of each local input file). No table with one row per person.

## 11. Random seeds

Drawn once on 2026-12-21 with Python's `secrets` module and fixed here; never re-rolled:

| Purpose | Seed |
|---|---|
| Step 2 splits and tie keys | 1395596153 |
| Step 2b relabellings | 626793666 |
| Step 3 splits and tie keys | 346472879 |
| Step 3 bootstraps | 209948827 |
| Permutation nulls (steps 2 and 3) | 1717825665 |

Step 0 may use any seed; it is logged with its outputs.

## 12. Limits, stated before the data

- Held-out youth sites are few (BHRC's two sites and CCNP), and AOMIC covers only ages 18-26; band 18-54 rests on AOMIC and the controls of two patient studies.
- The patient studies are small single-site studies, so H2 compares statistics within two units.
- RBC reference people are not screened controls; held-out "false-positive rate" there means the flag rate in people from the same population as the site's reference set.
- FreeSurfer versions differ between units (7.1.1 and 6.0.1). Local recalibration absorbs a shift and a rescaling per region, not every version difference; exchangeability is required only within unit, where the version is fixed.
- Sensitivity at a 5% false-positive rate is a person-level quantity; "the map adds nothing" would say nothing about group differences.

## 13. Changes after merge

This file is locked on merge. Any change goes in a dated `AMENDMENT-YYYY-MM-DD.md` beside it, written before the data it affects are opened, with its reason.

## References

- Aine CJ, Bockholt HJ, Bustillo JR, et al. (2017). Multimodal neuroimaging in schizophrenia: description and dissemination. *Neuroinformatics* 15(4):343-364. doi:10.1007/s12021-017-9338-9 (COBRE).
- Bates S, Candès E, Lei L, Romano Y, Sesia M (2023). Testing for outliers with conformal p-values. *Annals of Statistics* 51(1):149-178. doi:10.1214/22-AOS2244.
- Poldrack RA, Congdon E, Triplett W, et al. (2016). A phenome-wide examination of neural and cognitive function. *Scientific Data* 3:160110. doi:10.1038/sdata.2016.110 (LA5c).
- Reproducible Brain Charts: an open data resource for mapping brain development and its associations with mental health (2025). *Neuron*. doi:10.1016/j.neuron.2025.08.026.
- Snoek L, van der Miesen MM, Beemsterboer T, van der Leij A, Eigenhuis A, Scholte HS (2021). The Amsterdam Open MRI Collection, a set of multimodal MRI datasets for individual difference analyses. *Scientific Data* 8:85. doi:10.1038/s41597-021-00870-6.
- Verdi S, Kia SM, Yong KXX, et al. (2023). Revealing individual neuroanatomical heterogeneity in Alzheimer disease using neuroanatomical normative modeling. *Neurology* 100(24):e2442-e2453. doi:10.1212/WNL.0000000000207298.
- Vovk V, Wang R (2021). E-values: calibration, combination, and applications. *Annals of Statistics* 49(3). doi:10.1214/20-AOS2020.
