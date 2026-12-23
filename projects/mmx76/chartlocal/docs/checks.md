# How it was checked

Written by: AI (Claude). Run on 23 December 2026. The scripts are in [`checks/`](../checks).

| Question | How | Result |
|---|---|---|
| Do Python and R give the same numbers? | 112 made-up cases with 2,672 people (all families, methods, links and three sizes of range), which both test suites have to reproduce | Same to 8 decimals |
| And on real charts? | 544 local samples from 20 of P-0008's charts | Same to 10 decimals in the offsets, cutoffs and z-scores |
| Do the distributions match gamlss.dist? | GG, BCT and BCCG, with positive and negative skew | Same to 9 significant digits or better |
| Does it match P-0008's own code? | P-0008's charts for 68 of its 204 measures, its 10 sites and the first 5 of its 1,000 draws: 27,200 local samples, each adjusted four ways | The same average rate to 0.01 points for all 32 combinations of method, size and family |
| Does `"plain"` match gamlss2charts? | 24 made-up local samples for each of 4 kinds of chart, fitted with gamlss2 and with gamlss | Within 0.000001 in z-score |
| Is a site's shift counted once? | A made-up site 10% above the chart with 25% more spread | Both recovered, and 5% of new people flagged |
| Do the rates come out right? | 400 made-up sites with 10 local people each | About 5% for `"eb"` and `"adjusted"`, 11% for `"plain"` |
| Are charts read correctly? | Charts fitted with gamlss2 and gamlss on made-up data, read back without the site effect | Differ from the fitted values by exactly the site effect |

## P-0008's numbers

The published averages use 204 measures and 1,000 draws. This check used every third measure and 5 draws, so small gaps are expected.

| Share of healthy people flagged | GG, here | GG, published | BCT, here | BCT, published |
|---|---|---|---|---|
| No adjustment, 44 sites | 9.6% | 9.7% | 9.4% | 9.5% |
| `"eb"`, 5 people | 4.9% | 4.8% | 4.9% | 4.7% |
| `"eb"`, 10 people | 4.9% | 4.9% | 4.9% | 4.8% |
| `"adjusted"`, 5 people | 5.4% | 5.2% | 4.2% | 4.0% |
| `"adjusted"`, 10 people | 5.2% | 5.2% | 4.5% | 4.5% |
| `"plain"`, 5 people | 19.1% | 18.6% | 18.2% | 17.7% |
| `"plain"`, 10 people | 11.0% | 11.1% | 10.5% | 10.6% |
| `"shift"`, 5 people | 7.9% | 7.5% | 7.8% | 7.4% |
| `"shift"`, 10 people | 6.6% | 6.3% | 6.5% | 6.3% |

In a single site and measure, the package and P-0008's code differed by at most 0.6 points for `"eb"` and 0.25 for the others, on 5 samples. The one difference in method is that P-0008 worked out the empirical Bayes cutoff for a person with the median parameters of the whole site, and the package uses the local people it has. The rest is rounding at the edge of a range.

These numbers come from OpenBHB (CC BY-NC-SA 3.0) and include results from the Brain Genomics Superstruct Project, under its Open Access Data Use Terms. [P-0008's results page](../../P-0008-calibrate-brain-chart/RESULTS.md) has the acknowledgment.

## To repeat them

```
cd python && python3 -m pytest
R CMD build r && R CMD check --no-manual chartlocal_0.1.0.tar.gz
Rscript checks/against_gamlss2charts.R gamlss2
Rscript checks/fit_versions.R gamlss OUT 1 20;  Rscript checks/fit_versions.R gamlss2 OUT 1 20;  Rscript checks/compare_versions.R OUT
python3 checks/p0008_rates.py P-0008_FOLDER CHARTS people.csv 5
```

The last one needs P-0008's charts, which come from OpenBHB and have one row per person, so they aren't here. [P-0008's code](../../P-0008-calibrate-brain-chart/code/README.md) makes them.
