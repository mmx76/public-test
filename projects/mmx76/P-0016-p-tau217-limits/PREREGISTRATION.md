# Pre-registration: Updating published plasma p-tau217 limits with local healthy people

Question: [P-0016](../../../priorities/P-0016.md), "Should we continually update lab limits as samples come in?"

Contributor: mmx76

Status of the data: the files have been opened to count people, and some summary values of p-tau217 were seen. We haven't counted how many people any limit flags, but those values allow a rough guess. Section 8 lists everything seen.

## In short

**Plasma p-tau217 is a blood test for Alzheimer's disease, and labs read it against published limits. Those limits were set to detect amyloid. Do they also work as limits for healthy people, and what changes if a lab updates them with its own healthy people?**

We take two published limits as they are and apply them to healthy people in three open datasets.

| Limit we borrow | Test | Where we try it | Healthy people |
|---|---|---|---|
| Above 0.63 pg/mL | ALZpath, on the Simoa HD-X | ESTHER, Germany | 394 |
| Above 0.63 pg/mL | ALZpath, on the Simoa HD-X | Rio de Janeiro, Brazil | 49 |
| 0.325 pg/mL or more | Lumipulse G | Five countries in Latin America | 194 |

- **The target** is that 5% of healthy people are flagged.
- **Never updating** keeps the published limit. **Updating** replaces it with one learned from local healthy people, starting at 20 of them.
- **The test** is whether each published limit flags a different share than 5%, in Germany (H1) and in Latin America (H2). Rio is too small for a test and is described. A different share doesn't show that the limit fails at its own job of detecting amyloid.
- **The catch** is that some healthy older people have silent amyloid, the first change of Alzheimer's disease. A flag in a healthy person isn't always a false alarm. So we also report what updating does to the share of people with Alzheimer's disease who are flagged.

An example shows both sides. Suppose the published limit flags 1% of healthy people at a lab. It is too high there, and updating lowers it until about 5% are flagged. More people with Alzheimer's disease are then found. Now suppose it flags 15%. Updating raises the limit, and fewer healthy people are flagged. But some of those healthy people may have had amyloid, and more people with Alzheimer's disease are missed.

## 1. What is already known

**The earlier study of this question.** The [first plan](../P-0016-update-lab-limits/PREREGISTRATION.md) and [its results](../P-0016-update-lab-limits/RESULTS.md) used 19 routine blood tests in one national survey. After a change of analyzer, limits that were never updated had a false positive rate above 10% for 34% of the samples, against 0.5% with updating. When one sample in five came from an unhealthy person, updating hid part of the disease. The loss was small, but those tests separate healthy and unhealthy people poorly. Plasma p-tau217 separates people with Alzheimer's disease much better, so the same mistake could cost more here.

**Published limits.** There is no single standard. Each limit belongs to one test, and most were set to detect amyloid, not to describe healthy people.

| Test | Limit | How it was set | Source |
|---|---|---|---|
| ALZpath, Simoa | Below 0.40 negative, above 0.63 positive | 95% sensitivity and 95% specificity for amyloid on PET, in 323 people of whom 96% had no cognitive impairment. Checked in two other cohorts | Ashton et al. 2024 |
| ALZpath, Simoa | Above 0.42 positive | One cutoff from the same people | Ashton et al. 2024 |
| ALZpath, Simoa | 0.372 or less negative, above 0.920 positive | 92% sensitivity and 96% specificity for amyloid on PET, in 427 people with mild impairment or mild dementia (median age 78) | Figdore et al. 2024 |
| ALZpath, Simoa | 97.5% of healthy people below 0.36 under age 70, 0.51 at 70 to 80, and 0.93 over 80 | A **healthy range**, from 360 cognitively unimpaired people without amyloid on PET. Of them, 1.7% were above 0.63 | 2026 article, doi 10.1002/alz.71532 |
| Lumipulse | 0.185 or less negative, 0.325 or more positive | The same 427 people and targets as for the ALZpath limit of 0.920. The lab says that performance in people without symptoms isn't established | Figdore et al. 2024; Mayo Clinic Laboratories, test page |
| Lumipulse | Above 0.18 positive | Against amyloid PET. In 73 cognitively unimpaired people without amyloid, 4.1% were above it | Labcorp, test page; doi 10.1002/alz.71532 |
| Lumipulse, p-tau217 divided by Aβ42 | 0.00370 or less negative, 0.00738 or more positive | Cleared by the FDA for people with signs of cognitive decline. Of 240 cognitively normal people, 17.9% were positive: 2.2% at ages 51 to 65, and 60% at 81 to 84 | FDA decision summary K242706 |

**Why not the FDA-cleared ratio.** It would be the best limit to borrow. However, we found no open dataset with both Lumipulse p-tau217 and Lumipulse Aβ42 for each person. We scanned the supplementary spreadsheets of about 1,130 open-access papers on p-tau217, searched the text of the 166 that mention the ratio and Lumipulse for links to data, and searched public archives. Rio measured both on a different instrument, so the cleared limits don't apply. ESTHER reports no Aβ42 concentration, and the Latin American file has none. Two deposits with Lumipulse p-tau217 are closed until a request is approved, and describe no Aβ42.

**Why 0.63 and 0.325.** They are the upper limits, above which the test counts as positive. They were set at 95% and 96% specificity, which is the closest match to flagging 5% of healthy people. For ALZpath, 0.63 comes from mostly unimpaired people and is used as published in several of the scanned studies. The limit of 0.920 comes from people who already had symptoms, so it is reported beside it (section 6). The match isn't exact. In the two groups without amyloid in the table, 0.63 flagged 1.7%, and even the lower Lumipulse limit of 0.18 flagged 4.1%. So the published limits may be too high to serve as healthy limits. In the other direction, 0.63 flagged 18% of the people it was set in, of whom 20% had amyloid. So a mostly unimpaired group can have far more than 5% flagged while the limit works as intended.

## 2. Hypotheses

- **H1 (ALZpath).** In ESTHER's healthy people, the published limit of 0.63 pg/mL flags a share different from 5%.
- **H2 (Lumipulse).** In healthy Latin Americans, the published limit of 0.325 pg/mL flags a share different from 5%.

Both are two-sided. A limit that flags too few is as wrong as one that flags too many, because disease is then missed. H2 is largely expected: what we had seen points to a low share (section 8). Its size, and what updating then does to patients, are less clear.

**We don't test whether updating brings the share to 5%,** because that is arithmetic and not a finding (section 4).

## 3. Data

| | ESTHER, Germany | Rio de Janeiro | Latin America |
|---|---|---|---|
| Source | Trares et al. 2026, source data for Figure 2A | Nat Commun 2025, source data, Table 1 and Figure 2c | Sci Adv 2026, `SAGsvsPlasma.xlsx` and `df_SAGs-covars.xlsx` |
| Healthy people | 394 randomly chosen controls with no dementia diagnosis from their doctors in up to 17 years | 49 cognitively unimpaired people at a clinic | 194 controls with a Clinical Dementia Rating of 0 and a Mini-Mental State score above 25 |
| Ages of healthy people | 50 to 75, mean 61 | 63 to 85, mean 72 | 34 to 82, mean 62 |
| People with Alzheimer's disease | 121 who were diagnosed with it later | 38 with a clinical diagnosis | 196 with a clinical diagnosis |
| Kit | ALZpath Simoa pTau-217 Advantage PLUS | ALZpath pTau217 V2 Advantage | Lumipulse G p-Tau217 Plasma |
| Instrument and lab | HD-X. The article doesn't name the lab | HD-X at IDOR's clinical lab | G600II at BrainLat, Chile |
| Blood | Drawn 2000 to 2002 and frozen since | Stored research samples | Stored research samples |
| License | CC BY 4.0 | CC BY-NC-ND 4.0 | CC BY 4.0 on Zenodo (record 20186949). The GitHub copy has no license file |
| AI tools | The license has no clause on them | The license has no clause on them | The license has no clause on them |

None of the three is on this site's restricted list or no-AI list. All values are in pg/mL, the unit of both limits. No table with a row per person will be committed. For Rio, whose license bars sharing adapted material, only statistics and code are shared.

**The files are fixed by their checksums,** which are in `code/run.py`. The code stops if a file, the number of people or an age is not as expected.

**Who is left out.** Nobody with a p-tau217 value in these groups. The ESTHER authors had already left out values below the detection limit. We don't leave out people with extreme values, because those are the ones a limit is about.

**The limits don't match the datasets perfectly.** The 0.63 limit was set with an ALZpath kit whose version the article doesn't give. ESTHER and Rio used later-named versions. The Mayo limit was set on Lumipulse, and an article on the lab's assay names the G1200, while Latin America used the G600II. Labs borrow limits across such differences in practice, so they are part of what is tested.

## 4. What updating does

We use the method of the earlier study, for one upper limit. With *n* local healthy people, the updated limit is their *k*-th lowest value, where

$$
k = \min\left(\left\lceil 0.95\,(n+1) \right\rceil,\ n\right)
$$

With 20 people that is the highest value, and with 100 it is the 96th. Only values above it are flagged. The published limit is used until 20 local people have come in.

**The published limit then plays no further part.** With a single limit for all ages, updating is the same as setting the lab's own limit. The earlier study's monitor for changes isn't used, because none of these files has dates.

For new healthy people from the same place, the average share flagged follows from *n* alone:

| Local healthy people | Average share flagged | Range for 90% of labs | Labs that flag more than 10% |
|---|---|---|---|
| 20 | 4.8% | 0.3% to 13.9% | 12% |
| 39 | 5.0% | 0.9% to 11.6% | 9% |
| 49 | 4.0% | 0.7% to 9.3% | 4% |
| 99 | 5.0% | 2.0% to 9.0% | 3% |
| 194 | 4.6% | 2.4% to 7.3% | 0% |
| 394 | 4.8% | 3.2% to 6.7% | 0% |

So the data have to answer two things that arithmetic can't: how far off the published limit is, and what updating does to the people with disease.

## 5. Tests and decisions

**The outcome** is the share of healthy people flagged by the published limit, with an exact 97.5% interval (Clopper-Pearson). Using 97.5% for each of the two tests keeps the chance of any false finding at 5% or less. A hypothesis is supported if its interval leaves out 5%.

**Allowing for silent amyloid.** We can't see who has amyloid. In a pooled analysis of cognitively normal people it rose from 10% at age 50 to 33% at age 80 (Jansen et al. 2015). As a rough upper guide to what a limit working as published could flag, take everyone with amyloid and 5% of the rest. People under 50 get the value for age 50. For the ages in each sample that is **21% in ESTHER, 22% in Latin America and 29% in Rio**. We call it the allowance. It rests on averages from other studies, so it is a guide and not a hard maximum. It is generous, because the test doesn't find everyone with amyloid, and because ESTHER's healthy people stayed free of dementia for years.

| What the interval shows | What we conclude about that limit there |
|---|---|
| All of it is below 5% | **Update, if a healthy limit is wanted.** The published limit is too high for that. Silent amyloid can't explain this, because it only adds flags. The updated limit would no longer mean "amyloid likely", and it would flag more people without amyloid |
| All of it is above 5%, but not all of it is above the allowance | **Don't update on cognition alone.** The extra flags may be real disease. Healthy people would first need an amyloid test |
| All of it is above the allowance | **Don't use the published limit there without a check.** Silent amyloid alone is unlikely to explain it. Updating lowers the flags, but amyloid tests are needed to know the cost |
| It includes 5% | **Inconclusive.** We found no reason to change the limit, but that doesn't show it is right. The interval shows what remains possible |

These rules are about one limit in one set of people. They don't say why a limit is off. The lab, the kit, 20 years in a freezer and the people themselves all differ, and no sample was measured in two places.

**What the sample sizes can show.** Chance that each test finds a difference, by the true share flagged:

| True share | 1% | 2% | 3% | 8% | 10% | 15% | 20% |
|---|---|---|---|---|---|---|---|
| ESTHER (394) | 100% | 83% | 36% | 57% | 94% | 100% | 100% |
| Latin America (194) | 87% | 46% | 16% | 29% | 67% | 99% | 100% |
| Rio (49) | 0% | 0% | 0% | 9% | 21% | 62% | 88% |

Hence the tests find large errors, not small ones. The third row of the decision table needs at least 26% flagged in ESTHER and 29% in Latin America. Rio can't show a share that is too low even if nobody is flagged, which is why it has no hypothesis. Its share and interval are reported beside ESTHER's, as a second lab with the same test.

## 6. Planned estimates

None of these has a test, and none changes section 5.

1. **People with Alzheimer's disease.** The share flagged by the published limit and by the limit updated with all local healthy people, and the difference, with a 95% interval from resampling healthy people and patients 2,000 times. In ESTHER these people had no diagnosis when their blood was drawn, up to 17 years earlier, so a low share there isn't a failure of the test.
2. **From 20 people on.** We put the healthy people in 10,000 random orders and update at 20, 50, 100 and 200, where there are enough. We report the average limit, the share of patients flagged with the range that holds 90% of orders, and, as a check on section 4, the share flagged among healthy people not used yet.
3. **Unrecognized patients.** In Latin America, one in five of the 50 or 100 local people is replaced by a person with Alzheimer's disease whom nobody recognized. We report how many of the other patients are then flagged. This should fall on average, because patients have higher values. The size of the fall is the point.
4. **Age.** The share of healthy people flagged under 65 and from 65 on, by each limit, in ESTHER and Latin America. The updated limit comes from the same people, so it flags about 5% of them overall by construction, and only the difference between the ages is informative. Rio is left out because only one of its 49 people is under 65.
5. **The published healthy range.** In ESTHER, the share of the 242 healthy people aged 60 and over who are above the published healthy limit for their age (0.36 or 0.51), against its own target of 2.5%.
6. **The other limits in section 1.** The share of healthy people above 0.40, 0.42 and 0.920 (ALZpath) and above 0.18 and 0.185 (Lumipulse), without a test.

Two figures will be drawn from the summary tables: the share of healthy people flagged by each limit, with intervals, the 5% target and the allowance; and the share of patients flagged against the number of local healthy people.

Anything else is exploratory and labeled so.

## 7. Limitations known in advance

- **No amyloid status is used.** ESTHER and Latin America have none. In Rio, spinal fluid was tested in only some people.
- **A healthy limit isn't an amyloid limit.** Updating to 5% of healthy people changes what the published limit means. We can show what that does to people with a diagnosis of Alzheimer's disease, but not to people with silent amyloid.
- **The healthy groups differ.** ESTHER's people were chosen from general practices and followed for years. The other two came through clinics or research sites and were examined.
- **The patients were diagnosed clinically,** so some may not have Alzheimer's disease.
- **Kidney function and body weight** also move p-tau217 and aren't adjusted for, because the published limits don't adjust for them.
- **ESTHER's assay was noisy** (12% to 15% between runs, one measurement per person).

## 8. What we had seen before this plan

- **The search.** On 2026-12-23 an AI session searched for open p-tau217 data. It opened these files to count people and check the columns.
- **Summary values it printed, in pg/mL:**
  - ESTHER, all 775 people together, healthy and later ill: mean 0.308, SD 0.244, median 0.232, quartiles 0.150 and 0.377, highest 1.929.
  - Rio, the 49 healthy people: mean 0.311, SD 0.281, median 0.208, quartiles 0.167 and 0.289, range 0.102 to 1.54.
  - Latin America, the 194 healthy people: mean 0.138, median 0.112, quartiles 0.084 and 0.151, highest 1.165. The same values were printed for each group of patients. The median in people with Alzheimer's disease was 0.352.
- **What those values already tell.** In Rio and Latin America, fewer than one in four healthy people are flagged, and at least one is. The upper quartile in Latin America is less than half of the limit, so a low share is more likely there. In ESTHER, fewer than one in four of everyone is flagged.
- **A rough guess from them.** An AI session that checked this plan drew a smooth curve through the quartiles above. It suggested that the published limits flag about 0.7% of healthy people in Latin America, 0.3% in Rio, and 7% of everyone in ESTHER. In Rio the real share is at least 2%, because the highest value is above the limit. In ESTHER it is probably lower among healthy people than among everyone. H1 is therefore more open than H2.
- **Patients.** The Latin American medians also show that the limit of 0.325 flags more than half of the people with Alzheimer's disease.
- **The published articles.** They report that p-tau217 was higher in people with dementia, or who later developed it, than in healthy people. The Rio article plots every group and gives cutoffs from its own data (0.29 and 0.34). ESTHER's appendix plots controls beside cases.
- **The order of decisions.** The limits were chosen after these values were seen. The first idea was to fit limits in ESTHER and try them in the other two. It was replaced on 2026-12-24 by published limits, which leaves all three datasets for testing. The limits came from the sources in section 1, and nobody counted how many people they flag.
- **While the code was written,** the real files were opened once more to count people and read their ages, which the allowance needs. No p-tau217 value was printed.
- **The earlier results** for P-0016 and those of [P-0007](../P-0007-verify-reference-interval/RESULTS.md) on verifying limits were known.

## 9. Code and changes

[`code/`](code/) holds the analysis. `test_code.py` runs all of it on made-up files with the same layout, and checks the ranks, the intervals, the allowance and the shares in section 4 against separate calculations. Random numbers start from the seed 20261224.

A second AI session will calculate the main numbers again with its own code before the results are posted. Any change to this plan goes in a dated amendment before the analysis it affects.

## References

- Ashton NJ et al. (2024). Diagnostic accuracy of a plasma phosphorylated tau 217 immunoassay for Alzheimer disease pathology. *JAMA Neurol* 81(3):255-263, doi 10.1001/jamaneurol.2023.5319.
- Chen AA et al. (2026). Calibration of MRI-based reference intervals to new samples. *Imaging Neuroscience*, doi 10.1162/IMAG.a.1290. The updating method, for a fixed local sample.
- Figdore DJ et al. (2024). Optimizing cutpoints for clinical interpretation of brain amyloid status using plasma p-tau217 immunoassays. *Alzheimers Dement*, doi 10.1002/alz.14140.
- FDA (2025). Decision summary K242706, Lumipulse G pTau 217/β-Amyloid 1-42 Plasma Ratio. https://www.accessdata.fda.gov/cdrh_docs/pdf24/K242706.pdf
- Jansen WJ et al. (2015). Prevalence of cerebral amyloid pathology in persons without dementia: a meta-analysis. *JAMA* 313(19):1924-1938. Table 2, read in the PubMed Central copy, PMC4486209.
- Labcorp. Test 484390, pTau-217, plasma. https://www.labcorp.com/tests/484390/phosphorylated-tau-217-ptau-217-plasma (read 2026-12-24).
- Mayo Clinic Laboratories. Test 621635, p-tau217, plasma. https://www.mayocliniclabs.com/test-catalog/Overview/621635 (read 2026-12-24). The instrument is named in doi 10.1002/alz.71045.
- Data: ESTHER, doi 10.1038/s44321-026-00483-9. Rio de Janeiro, doi 10.1038/s41467-025-56756-3. Latin America, doi 10.1126/sciadv.aef9864.
- Healthy range for ALZpath p-tau217 by age (2026). *Alzheimers Dement*, doi 10.1002/alz.71532.

## Human and AI contributions

Written by: AI (drafted by Claude). A human contributor, who stays anonymous, chose the question and the direction.

**From the human contributor**

- The question, and the idea of testing how limits transfer with p-tau217 data from different labs.
- Borrowing limits already in use instead of fitting new ones.
- Asking for the FDA-cleared measure if any open data had it.
- The place of this section.

**From AI**

- The search for data, the check of terms, and the choice of the three datasets.
- The two limits, the target, the hypotheses, the allowance for silent amyloid and the decision rules.
- The code, its tests and this text.
