# Tables for P-0012

Written by: AI (Claude). Summaries only: no table has a row per person. The plain account is in [RESULTS.md](../RESULTS.md).

| File | What it holds |
|---|---|
| `hypotheses.csv` | H1, H2 and H3 with their 95% intervals, for 39 local people (the verdicts), for 19, 59 and 79, and with GG charts |
| `false-alarms.csv` | Healthy people with at least one flag, by method and number of local people. For blood tests, also the range over single sets of local people |
| `caught.csv` | Share of pushed tests that were flagged |
| `several-tests-off.csv` | The same with 1, 3 and 10% of the tests pushed, with the share of flags that are false |
| `one-sided.csv` | High flags only, and low flags only |
| `by-site.csv` | The main numbers for every survey round and scanning site |
| `before-adjusting.csv` | False alarms when a range is used as borrowed |
| `far-tails.csv` | How often healthy people fall beyond far cutoffs, next to the intended share |
| `effective-tests.csv` | How many separate tests each panel acts like, by the method used here and by three quick formulas |
| `rule.csv` | The rule for choosing between conformal and Bonferroni, against what happened |
| `correlations-blood.csv`, `correlations-brain.csv` | Correlations between tests in healthy people, given age, sex and site. This is the table a reference site would share |
| `more-draws.csv`, `rounding.csv` | The two checks added after seeing results |
| `which-method-wins-again.tsv` | The plan's simulations, repeated with new random numbers |

"Caught" is out of 1, so 0.466 is 46.6%. `same_9_sites` uses only the scanning sites with at least 85 people, so that numbers of local people can be compared on the same sites.

## Reading the numbers of local people

Brain results for 59 and 79 come from 10 and 9 sites in 7 groups. The plan asks for at least 8 groups before giving an interval, so theirs are left out.

## Data and terms

**Blood tests:** National Health and Nutrition Examination Survey (NHANES), National Center for Health Statistics, 2013-2014, 2015-2016, 2017-2018 and 2021-2023. Public files, used for statistical reporting only.

**Brain measures:** OpenBHB (Dufumier et al. 2022, *NeuroImage* 263:119637), under CC BY-NC-SA 3.0. The brain tables here, `correlations-brain.csv` included, carry the same license and the Brain Genomics Superstruct Project's Open Access Data Use Terms (22 April 2014). Don't try to identify anyone, and don't link them to other data about the same people.

Data were provided [in part] by the Brain Genomics Superstruct Project of Harvard University and the Massachusetts General Hospital, (Principal Investigators: Randy Buckner, Joshua Roffman, and Jordan Smoller), with support from the Center for Brain Science Neuroinformatics Research Group, the Athinoula A. Martinos Center for Biomedical Imaging, and the Center for Human Genetic Research. 20 individual investigators at Harvard and MGH generously contributed data to the overall project.
