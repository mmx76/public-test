# Code for P-0008: how many samples does it take to calibrate a brain chart?

Written by: AI. The code was written and tested on made-up data before the plan was locked. No data are kept here: the scripts read from and write to folders you name, outside the repository.

| Step | Files |
|---|---|
| OpenBHB's tables to one row per person, sample rules and folds | `load_openbhb.py`, `institutions.csv`, `prepare.py` |
| People per site before any chart is fitted | `counts.py` |
| Fit the GG and BCT charts, each with a random effect of site | `fit_charts.R`, `offset_guard.R` |
| Calibrate each site and measure | `run.py`, `calibrate.py`, `refit.py`, `ebayes.py`, `dist.py`, `betabin.py`, `fastll.py`, `loglik.c` |
| Checks that the faster calibration gives the rates of the version tested before the plan was locked | `check_fast.py`, `check_refit.py`, `calibrate_ref.py`, `refit_ref.py`, `ebayes_ref.py` |
| 90% and 99% intervals, controls of a different age | `secondary.py` |
| Site averages, the band, distance from the target, H1 to H4 | `report.py`, `summarise.py` |
| Empirical Bayes at sites unlike the chart's own | `far_sites.py` |
| Tables in `results/` | `tables.py`, `secondary_tables.py` |
| Figures of the article | `paper_figures.py` |
| Recheck of the secondary results, in R | `third_check.R`, `compare_third.py`, `shape_limit.R` |
| The worst region and the worst 5% (amendment of 23 December 2026) | `regions.py`, `regions_luck.py`, `regions_why.py`, `test_regions.py` |
| The entorhinal cortex and hippocampus by name | `regions_named.py`, `hippocampus.py` |
| Figures 4, 5 and S4 of the article | `regions_figure.py` |
| Download OpenBHB, set up a fresh Linux machine, run the worst-region analysis | `get_openbhb.py`, `setup_cloud.sh`, `run_regions.sh` |
| Figures 1 to 3 | `figures.py` |
| Second calculation in R, and its comparison with the main one | `second_check.R`, `compare_second.py` |
| Whether every chart fit converged | `check_convergence.R` looked for the wrong limit; `check_limit.R`, `check_limit_rates.py` and `check_small_fits.py` correct it |
| Tests on made-up people | `test_simulated.py`, `test_pipeline.py`, `test_load.py` |
| Checks against *gamlss2charts* and *ReForm*, and that offsets count once | `check_packages.R`, `check_packages.py`, `check_offsets.R`, `check_offsets.py` |
| Predictions and checks quoted in the plan | `theory3.py`, `theory4.py`, `sim4.py`, `sim7.py` to `sim12.py` |
| Estimated site counts from source studies' participant tables | `count.py`, `usable.py` |

The loader uses `openbhb_load.py` from P-0007, so set `OPENBHB_LOADER` to its folder until that is merged.

To repeat the analysis, with `D` a private folder outside the repository that holds OpenBHB's four tables:

```
OPENBHB_DIR=$D python3 load_openbhb.py institutions.csv $D/ready
python3 counts.py $D/ready/people.csv $D/ready/site_counts.csv
Rscript fit_charts.R $D/ready/people.csv $D/ready/measures.txt $D/charts
export OMP_NUM_THREADS=1
python3 run.py $D/charts $D/ready/people.csv $D/out 1000 4 main
python3 report.py $D/out $D/ready/people.csv
```

The charts take about 20 minutes and the main run about 80 minutes on four cores.

`bash run_regions.sh $D` then does the worst-region analysis, or the whole study if its output isn't there yet. It stops if the averages differ from the published ones.

Needs gcc, Python 3 with numpy, scipy, pandas and matplotlib, and R with *gamlss2* at commit `f34c742`, *gamlss*, *gamlss.dist*, *gamlss2charts* and *ReForm*. Run `python3 test_simulated.py` and `python3 test_pipeline.py` from this folder. Each takes one to two minutes on four cores.
