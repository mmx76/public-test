# An idea: every study leaves a small results file

**A shelved idea, not a plan.** Bears on [P-0010](../../../priorities/P-0010.md), "What can a scientist give to future scientists to reduce costs and/or redundancy?"

Written by: AI (Claude), after a quick search. Sources were checked through automated summaries, not read in full.

## The problem

A computer produces an estimate, someone types it into a paper, and years later someone else digs it back out for a meta-analysis. That often goes wrong. When one team rechecked 829 meta-analyses of side effects in trials, [two thirds](https://doi.org/10.1136/bmj-2021-069155) had at least one trial whose numbers they couldn't reproduce.

## The idea

The software that runs the analysis also writes one small file, kept in a public repository or database. It holds what the study set out to measure (the estimand), the method (the estimator) and the number (the estimate), with its standard error, units, sample size and some tags to find it by. A made-up example:

```json
{
  "estimand": {
    "effect_of": "one more cup of coffee a day",
    "on": "sleep per night",
    "in": "adults aged 18 to 65",
    "adjusted_for": ["age", "sex"]
  },
  "estimator": "linear regression",
  "estimate": -0.12,
  "standard_error": 0.05,
  "units": "hours",
  "sample_size": 400,
  "tags": ["sleep", "caffeine"]
}
```

**An optional extra** is the average of every variable and their covariance matrix (how much each one varies, and how each pair varies together). For linear regression, that gives the same answer as the raw data, even if someone later adjusts for a variable that the study measured but left out of its model. Twelve variables take only 91 numbers, counting the sample size. It can't help with anything the study didn't measure, and it isn't exact for other kinds of model.

## Why it's hard

- **Describing the estimand:** software knows the method and the number, but not the question. Of 255 trials in leading medical journals, [none fully stated](https://doi.org/10.1136/bmj-2022-070146) its main estimand. Every field would also have to describe the same thing the same way. A pre-registration could help, since it writes the question down first.
- **Getting people to do it:** one team does the work and another gets the benefit.
- **Keeping it usable:** NeuroVault, a public collection of brain maps, held about 238,000 images in 2024. One team's filters for combining studies [left 6,400](https://doi.org/10.1101/2025.03.06.641922), partly because most images show a single person.

## What exists already

The idea isn't new. We didn't find one small file used across all fields.

- **Clinical trials:** [Barros and colleagues](https://arxiv.org/abs/2204.09959) argued in 2022 for storing results as data, so that a meta-analysis becomes a database query. [ClinicalTrials.gov](https://doi.org/10.1056/NEJMsa1012065) already holds trial results in set tables.
- **Psychology:** [Lakens and DeBruine](https://doi.org/10.1177/2515245920970949) proposed hypothesis tests that a computer can read, and [tidystats](https://cran.r-project.org/package=tidystats) saves the output of R analyses to one file.
- **Genetics:** the [GWAS Catalog's format](https://www.ebi.ac.uk/gwas/docs/summary-statistics-format/) has set columns for each effect and its standard error.
- **Brain imaging:** [NIDM-Results](https://doi.org/10.1038/sdata.2016.102) packages a study's results, and the SPM12 software exports it directly.
- **Sharing the matrix:** [Zientek and Thompson](https://doi.org/10.3102/0013189X09339056) made the case in 2009.

## Is an estimate enough?

Sometimes. In the [P-0011 study of minimum sharing](../P-0011-minimum-shared-results/RESULTS.md), estimates planned the next study about as well as raw data when the question stayed the same. When the next team adjusted for more variables, raw data looked better, but that result was inconclusive.
