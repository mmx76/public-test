# Code for the plan: how should brain charts be used in new studies?

Written by: AI (Claude). These scripts made the planning numbers in [`../PREREGISTRATION.md`](../PREREGISTRATION.md). None of them reads data about people.

- `theory.py`: false positives and real effects found, on made-up studies, for each way of using a chart, with rank tests for centiles and regular tests for z-scores (tables 1 to 4).
- `planning.py`: how often the decision rules reach each verdict, when the chart alone should win, and whether the chart's spread helps (tables 5 to 7).
- `chart_or_not.py`: what H3 can and can't tell apart, on made-up people whose brains follow the 2022 charts' curves (tables 8 and 9).
- `chart_terms.py`: what linear and non-linear local adjustments do to a right or wrong chart, and when a straight line for age is too simple (tables 10 and 11).
- `export_curves.R`: writes those curves to a file outside this repository, for `chart_or_not.py` and `chart_terms.py`. Never commit that file.
- `charts2022.R`: reads the 2022 Lifespan brain charts from a local clone of `github.com/brainchart/Lifespan`.
- `check_charts2022.R`: compares that reader with the repository's own code on made-up people, for every chart file.
- `compare_refits.R`: compares the refitted release of the charts with the original one, curve by curve and on made-up people.

```
python3 theory.py 4000                       # or add one of: formula, mistakes, power, helps
python3 planning.py                          # or add one of: rules, mismatch, spread
Rscript check_charts2022.R PATH_TO_Lifespan
Rscript compare_refits.R PATH_TO_Lifespan
Rscript export_curves.R PATH_TO_Lifespan CURVES_CSV
python3 chart_or_not.py CURVES_CSV 300
python3 chart_terms.py CURVES_CSV 2000
```

Needs Python 3 with numpy and scipy, and R. The check uses the *gamlss* package if it is installed, and small stand-ins for its link functions if not.

The 2022 charts are licensed CC BY-NC-ND 4.0. Nothing from their files is copied here: the scripts read them where you keep them. The code for the study itself is written and tested on made-up people before any brain measure is opened.
