# Tables

No table has a row for a person. Rates are in percent unless noted. Averages are over measures, then sites, then the eight cohorts, with 95% t intervals over cohorts.

| File | What it holds |
|---|---|
| `verdicts.csv` | H1 to H3 with each chart (rates as shares of 1). For H3, the verdict is for both comparisons together |
| `false-positives-by-site.csv`, `false-positives-by-measure.csv` | The same rates by site and by measure |
| `error-ratio-by-site.csv`, `error-ratio-by-size.csv`, `error-ratio-sensitivity.csv` | H3's ratio by site and size, for 10 to 200 people per group, and by type of measure |
| `leave-one-cohort-out.csv` | The verdicts with each cohort left out |
| `all-methods.csv` | Every method: false positives, share of made-up effects found, and H3's ratio |
| `worst-regions.csv` | The worst of the 101 measures and the worst five |
| `chart-size.csv`, `badly-matched-controls.csv`, `checking-the-chart-first.csv` | Section 7 of the plan |
| `size-and-age-gap.csv`, `outcome-by-size.csv`, `groups-that-differ-in-sex.csv`, `ages-half-as-spread-out.csv` | Study size and mismatch |
| `by-age.csv` | People under 23, 23 to 59, and 60 or older |
| `box-cox-t-chart.csv`, `original-2022-release-volume.csv`, `global-volumes-2022.csv` | Other charts and measures |
| `which-part-is-wrong.csv` | A simulation of which part of a chart does the harm |
| `leftover-age.csv` | Share of each centile's variation that age still explains (exploratory) |
| `pfactor-*.csv`, `patients-*.csv` | Real outcomes and real patients. In the `by-measure` and `patients` tables, `q` is the p-value corrected for 101 measures |
| `second-calculation.csv`, `second-more-draws.csv` | The second calculation, and H3 with 14,000 draws |

The numbers from OpenBHB people carry its license, CC BY-NC-SA 3.0.
