# Pre-registration: Do new clinical trials build on earlier trials of the same treatment?

Question: [P-0005](../../../priorities/P-0005.md), "How can knowledge be accumulated instead of owned, forgotten, and rediscovered?"

Written by: AI (drafted by Claude for the account that opens the pull request). No person has run any part of this plan yet.

Status of the data: no trial reference list or citation outcome has been looked at. Registry records were downloaded once for the counts in section 8. The plan was written from published papers and the data providers' public documentation only. Section 8 lists everything done before registration.

## 1. What the question means here

P-0005 asks how knowledge can be accumulated instead of forgotten and rediscovered. Before asking how, it helps to measure how often accumulation fails, in a field where it should be easiest to see.
Randomized trials of the same treatment for the same condition are that field: each new trial has a clear set of earlier trials it could build on, and the results can be pooled.

This plan measures two kinds of failure:

1. **Forgetting.** A new trial's report does not cite the earlier trials of the same question. Measured by the prior research citation index (Robinson and Goodman 2011): the share of earlier trials of the same treatment for the same condition, published at least one year before, that the new report cites.
2. **Rediscovery.** Trials keep enrolling people after the pooled evidence already answered the question. Measured as the number of trials and participants randomized after a cumulative meta-analysis first crossed a pre-set boundary.

A third part of the question, knowledge that is "owned", is touched only descriptively (D1): how often trials say they will share individual participant data.

This is an observational, meta-research study. It describes the literature and makes no causal claim about why reports cite what they cite.

## 2. What is already known

- Robinson KA, Goodman SN (2011). A systematic examination of the citation of prior research in reports of randomized, controlled trials. *Annals of Internal Medicine* 154(1):50-55. doi:10.7326/0003-4819-154-1-201101040-00007. Across 227 meta-analyses (1,523 trials published 1963 to 2004), trial reports cited a median 21% of the earlier trials they could have cited. The median number cited was 2, and it did not rise as the number of citable trials grew. Reports after 2000 cited more than earlier ones.
- Fergusson D, Glass KC, Hutton B, Shapiro S (2005). Randomized controlled trials of aprotinin in cardiac surgery: could clinical equipoise have stopped the bleeding? *Clinical Trials* 2(3):218-229. In 64 trials of aprotinin, the pooled effect on transfusion was settled by the 12th trial (1992), yet trials continued for a decade; reports cited a median 20% of earlier trials.
- Lau J, Antman EM, Jimenez-Silva J, Kupelnick B, Mosteller F, Chalmers TC (1992). Cumulative meta-analysis of therapeutic trials for myocardial infarction. *New England Journal of Medicine* 327(4):248-254. Cumulative meta-analysis showed several treatments were effective years before textbooks and later trials reflected it.

The existing estimates come from meta-analyses chosen by hand and from trials published before 2005. This plan asks whether the pattern holds in trials registered since ClinicalTrials.gov results reporting began, using a sample built by rule rather than by hand, and whether it has changed over time.

## 3. Data

### What the analysis needs

For each randomized trial: what treatment it tested, for which condition, when its main report was published, and the reference list of that report. For the rediscovery measure: trial-level outcome counts with dates, for sets of trials of one question.

### Sources

| Source | In `datasets/`? | Access and terms | Use in this plan |
|---|---|---|---|
| ClinicalTrials.gov (registry records via its public API) | No; a dated note in `datasets/clinicaltrials-gov/` should be added by its own pull request | Public US government records; anyone may download them. Its terms are to be read and quoted in that note before any download | **Primary** (M1): trials, design, MeSH terms, linked result publications (PubMed IDs), data sharing statements |
| OpenAlex (works and their reference lists) | No; same as above, `datasets/openalex/` | CC0 | **Primary** (M1): publication dates and reference lists, looked up by PubMed ID |
| `metadat` R package (open collection of published meta-analysis datasets, github.com/wviechtb/metadat) | No; same as above | Open source package; its licence is to be quoted in the dataset note | **Exploratory only** (M2): trial-level counts with publication years |
| NIH RePORTER and PubMed | Yes, `nih-reporter` (check the terms) | Public records; automated use needs a terms check | Not used. PubMed IDs are used only as identifiers to look records up in OpenAlex |
| All other datasets in `datasets/` | Yes | Mixed | Not used. None holds trial registrations or trial reports |

None of these sources holds data about individual people. All of them hold records of trials and publications.
No raw downloads will be committed. Code and summary tables (counts, medians, model estimates) will be, together with the list of registry and publication identifiers analysed, since those are public record identifiers and needed to check the work. That list must stay under the repository's 500-row limit per table, so it is split into several files if needed.

Before any analysis, someone must read and quote the ClinicalTrials.gov and OpenAlex terms in dataset notes, including what they say about automated access and AI tools. If either forbids AI tools, only people run code on it.

## 4. Sample for M1 (forgetting)

### Trials

ClinicalTrials.gov records, downloaded once, on one recorded date, that are:

- interventional, with allocation "Randomized";
- primary purpose "Treatment" or "Prevention";
- linked to at least one reference of type "RESULT" (added by the trial's sponsor) or "DERIVED" (added by ClinicalTrials.gov when a PubMed abstract names the trial's NCT number) with a PubMed ID, published on or after the trial's primary completion date (its start date if none is given);
- mapped by ClinicalTrials.gov to at least one intervention MeSH term and one condition MeSH term (its derived browse fields, the `meshes` lists, not their ancestors).

A trial's **report** is the earliest-published of those references, dated by OpenAlex's publication date. Huser and Cimino (2013, *PLoS ONE* 8(7):e68409) found that sponsor-added links cover only a small share of published trials and NCT numbers in abstracts a much larger one, which is why both kinds count. The validation step below also checks that the chosen reference is the trial's main results report.

### Questions (clusters)

A **question** is one intervention MeSH term paired with one condition MeSH term. A trial belongs to every question its MeSH terms form.
Intervention or condition terms that map to more than 1,000 eligible trials are too broad to define a question and are dropped (for example, a term that covers a whole drug class or a whole organ system). The threshold is fixed here and not tuned.
Intervention terms that name a comparator, a vehicle or dosage form, usual care, or a general kind of treatment rather than a specific one are dropped before questions are formed, because they would join trials of unrelated treatments. The list, fixed from the feasibility count in section 8 (all intervention terms mapping to at least 50 eligible trials were screened by name only), is: Sodium Chloride, Saline Solution, Glucose, Sugars, maltodextrin, Standard of Care, Control Groups, Therapeutics, Drug Therapy, Methods, Tablets, Injections, Educational Status, Population Groups, Nutrition Assessment, salicylhydroxamic acid (a registry mapping of "sham"), BID protein, human (a registry mapping of "twice daily"), Surgical Procedures, Operative, Radiation, Dietary Supplements, Vaccines, and Chemotherapy, Adjuvant. A trial left with no intervention term is not eligible.

### Index reports and citable trials

- A report is an **index report** if, for at least one of its questions, there are at least 3 other trials whose reports were published at least 365 days before it. Those trials are its **citable trials**. A trial with several shared questions is counted once.
- A citable trial must have a different NCT number and a different report (a different PubMed ID) from the index trial.
- Index reports with fewer than 10 references in OpenAlex are excluded, because a missing reference list would read as no citations. The count excluded is reported.

### Checking that questions are real (validation)

Registry MeSH terms can join trials that a reviewer would not call the same question.
Before the main analysis, a random sample of 200 index-citable pairs (seed 5005) is read by a rater who sees both registry records (title, arms, condition, population) and does **not** see whether the index report cites the citable trial.
A pair counts as the same question if a systematic review of that treatment for that condition would include both trials. For the same 200 pairs, the rater also judges whether each chosen report is the trial's main results report (not a protocol, secondary analysis or commentary); the share that are is reported, and if it is under 80%, M1 is labelled as resting on imprecise report matching. The first rater may be an AI model working from a written rubric; a person reads a random 50 of the 200 independently, and the agreement (Cohen's kappa) is reported.

- If at least 70% of pairs are judged the same question, M1 goes ahead as confirmatory.
- If 50% to 70% are, M1 goes ahead, but the main estimate is the H1 median corrected as in section 6, and all M1 results are labelled as resting on an imprecise clustering.
- If under 50% are, M1 results are reported as exploratory only.

### Power

The main analyses need a few hundred index reports. With a standard deviation of the citation index near 0.25 (as in earlier studies) and a design effect of 2 for shared questions, the 95% confidence interval for the median citation index has a half-width of about 0.07 with 150 index reports and 0.05 with 300.
For H2 (does the citation index fall as more trials become citable), with about 8 citable trials per report and a within-report correlation of 0.3, a two-sided test at alpha 0.05 has about 48% power with 150 index reports, 77% with 300 and 97% with 600 to detect the smallest effect of interest, an odds ratio of 0.80 per doubling of citable trials.
These figures come from a normal approximation, not from the data. If fewer index reports are available, the analysis still runs and reports the smallest effect it could detect.

## 5. Variables

### M1

- **Outcome per pair:** whether the index report's OpenAlex reference list includes the citable trial's report (matched by OpenAlex work ID; if a citable trial has several RESULT reports published at least 365 days before the index report, citing any of them counts).
- **Prior research citation index (PRCI):** cited citable trials divided by citable trials, per index report.
- **Predictors:** number of citable trials (log base 2), publication year of the index report, the index trial's phase, whether its lead sponsor class is "INDUSTRY", and the number of references in the index report (log base 2).
- **Secondary outcome:** whether the index report cites the largest citable trial (by enrolment).

### M2 (exploratory)

From every `metadat` dataset (version 1.7-4) whose documentation describes a meta-analysis of controlled trials of a treatment with a binary outcome, event counts in both arms and a year for every trial, and at least 5 trials. Where a dataset holds several binary outcomes, the first one listed in its documentation is used. A dataset that repeats another's trials (`dat.colditz1994` repeats `dat.bcg`) counts once.

At registration this rule selects 12 datasets: `dat.anand1999`, `dat.bcg`, `dat.collins1985b`, `dat.damico2009`, `dat.dorn2007`, `dat.egger2001`, `dat.karner2014`, `dat.laopaiboon2015`, `dat.lau1992`, `dat.lee2004`, `dat.li2007` and `dat.nielweise2007`. Each is analysed as follows:

- trials ordered by year (ties kept in the dataset's order);
- cumulative random-effects meta-analysis of the log risk ratio (DerSimonian-Laird, 0.5 added to all cells of a trial with a zero cell);
- the point of **conclusion**: the first trial after which the cumulative Z statistic crosses a Lan-DeMets O'Brien-Fleming boundary (two-sided alpha 0.05), with the information fraction set by accrued participants over a required information size for a 20% relative risk reduction at the pooled control event rate, 80% power, adjusted for heterogeneity (D-squared); or, for futility, accrued participants reach the required information size without crossing;
- **outcomes:** the number of trials, and of participants enrolled in trials, whose year is later than the year of conclusion.

### D1 (descriptive)

Among eligible trials, the share whose ClinicalTrials.gov record says it plans to share individual participant data ("Yes"), by trial start year.

## 6. Hypotheses and analysis

**H1 (primary).** Reports of randomized trials cite fewer than half of the earlier trials of the same question.
Test: median PRCI across index reports, with a 95% confidence interval from a cluster bootstrap (resampling questions, 2,000 replicates, seed 5005). Supported if the upper limit is below 0.50.
Expected: near 0.21, as in Robinson and Goodman (2011). An upper limit at or above 0.50 is reported as no support.
If validation precision is below 70%, pairs not judged the same question would lower the PRCI, so H1 is also estimated within the validated sample alone and that estimate becomes the main one.

**H2.** The share of citable trials that are cited falls as the number of citable trials grows (citation does not keep up with accumulating evidence).
Test: mixed-effects logistic regression of the pair outcome on log2 citable trials, publication year, phase, sponsor class and log2 reference count, with random intercepts for index report and for question. Two-sided, alpha 0.05, on the log2 citable coefficient. Supported if the odds ratio is below 1.

**H3.** The citation index has changed with calendar time.
Test: the publication-year coefficient in the H2 model. Two-sided. Expected to rise, as Robinson and Goodman (2011) saw, but tested two-sided.

**H4.** Reports cite the largest earlier trial more often than a typical earlier trial.
Test: among index reports, the share citing the largest citable trial compared with their own PRCI (paired Wilcoxon signed-rank test). Two-sided.

H2 to H4 are adjusted with the Holm method across those three tests. H1 is not adjusted.

**M2 and D1** are descriptive and exploratory: no hypothesis test, reported in full. M2 runs on a convenience collection of well-known meta-analyses, which may over-represent famous cases of redundant trials, so its results do not generalize to trials in general.

### Missing data

No imputation. A trial with no publication date in OpenAlex for its report is dropped from M1, and the count is reported. A citable trial whose report is not in OpenAlex is dropped from that index report's denominator and counted.

### Sensitivity analyses (reported whatever they show)

- **S1:** require at least 5 citable trials, as Robinson and Goodman did for one of their summaries.
- **S2:** count a citation within 0 to 365 days as citable too (no one-year lag).
- **S3:** restrict to questions where both terms map to at most 200 eligible trials (narrower questions).
- **S4:** drug and biological interventions only.
- **S5:** exclude index reports with more than one shared question.
- **S6:** restrict to trials with exactly one intervention term, so that a shared background treatment (for example, the same chemotherapy given in both arms) cannot join trials of different add-on treatments.

### Deviations

Any change to this plan goes in a dated `AMENDMENT-YYYY-MM-DD.md` beside this file before the affected analysis is run, saying what changed and why. Analyses not listed here are reported as exploratory.

## 7. What will be shared

In this folder, after this file is merged and locked: code to download and process the records, the list of trial and publication identifiers analysed, the validation ratings, and summary tables.

## 8. Work done before registration

- Read the abstracts of Robinson and Goodman (2011) and Fergusson et al. (2005).
- Computed the power figures in section 4 from a normal approximation; no data were used.
- No trial records, reference lists or meta-analysis data were downloaded or looked at before the first version of this file was committed.
- After that first commit, and before this version: a feasibility screen read the `metadat` documentation and the column names, row counts and missing values of its datasets, and summed their participant counts. No effect size or cumulative analysis was computed. Because some datasets that meet the rule otherwise are documented as "trials" without the word "randomized", or include trials allocated alternately, the M2 rule was changed from randomized trials to controlled trials, the outcome and duplicate rules were added, and the list of 12 datasets was fixed from that screen. Huser and Cimino (2013) was read, and the M1 rule was widened from sponsor-added links alone to include links made from NCT numbers in abstracts.

After this file is committed, a feasibility check will count eligible trials, index reports and reference-list coverage, without computing any citation outcome. Its counts will be reported in an amendment or in the analysis pull request, labelled as a feasibility check.

**Feasibility check, 2026-12-20 (before this plan was merged).** ClinicalTrials.gov registry records matching the section 4 design filters were downloaded once through its public API on 2026-12-20: 76,443 randomized treatment or prevention trials with a RESULT or DERIVED reference. Only counts were computed; no reference list was read and no citation outcome was computed. OpenAlex could not be reached from the environment used, so report dates were approximated by the year printed in the registry's citation text, and reference-list coverage (the 10-reference rule) was not counted.

- 13,540 had no such reference with a PubMed ID published in or after the trial's primary completion year; 29,969 lacked an intervention or a condition MeSH term (after the exclusion list above). That leaves 32,934 eligible trials.
- One term maps to more than 1,000 eligible trials (condition: Diabetes Mellitus, Type 2) and is dropped. No intervention term does.
- 50,018 questions, of which 4,520 have at least 4 trials.
- Index reports: about 12,300 if citable reports must be at least two calendar years earlier, about 13,400 if one year earlier; a median of 10 citable trials in the index report's largest question. 19,453 eligible trials have exactly one intervention term (S6).

These counts led to two changes made before merging: the comparator exclusion list in section 4 (the most common intervention terms included Sodium Chloride, Saline Solution, Standard of Care and Control Groups) and sensitivity analysis S6. The sample is far larger than the few hundred index reports the power calculation in section 4 assumed, so power is not a concern for H1 to H4; the validation sample stays at 200 pairs.
