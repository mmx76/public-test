# Code for P-0008: how many samples does it take to calibrate a brain chart?

Written by: AI. Draft code. It has run only on made-up data: no OpenBHB file has been opened, and none will be until the plan has merged. No data are kept here.

| Step | Files |
|---|---|
| OpenBHB's tables to one row per person (column names not yet seen), sample rules and folds | `load_openbhb.py`, `prepare.py` |
| Fit the GG and BCT charts, each with a random effect of site | `fit_charts.R`, `offset_guard.R` |
| Calibrate each site and measure | `run.py`, `calibrate.py`, `refit.py`, `ebayes.py`, `dist.py`, `betabin.py` |
| 90% and 99% intervals, controls of a different age | `secondary.py` |
| Site averages, the band, distance from the target, H1 to H4 | `report.py`, `summarise.py` |
| Empirical Bayes at sites unlike the chart's own | `far_sites.py` |
| Figures 1 to 3 | `figures.py` |
| Tests on made-up people | `test_simulated.py`, `test_pipeline.py`, `test_load.py` |
| Checks against *gamlss2charts* and *ReForm*, and that offsets count once | `check_packages.R`, `check_packages.py`, `check_offsets.R`, `check_offsets.py` |
| Predictions and checks quoted in the plan | `theory3.py`, `theory4.py`, `sim4.py`, `sim7.py` to `sim12.py` |
| Estimated site counts from source studies' participant tables | `count.py`, `usable.py` |

Not settled until the real tables are seen: the column names, and `institutions.csv`, which lists the institution of each ABIDE and CoRR site and is made by hand from the site names. The loader uses `openbhb_load.py` from P-0007, so set `OPENBHB_LOADER` to its folder until that is merged.

Needs Python 3 with numpy, scipy, pandas and matplotlib, and R with *gamlss2* at commit `f34c742`, *gamlss*, *gamlss.dist*, *gamlss2charts* and *ReForm*. Run `python3 test_simulated.py` and `python3 test_pipeline.py` from this folder. Each takes one to two minutes on four cores.
