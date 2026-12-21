# How many samples does it take to verify a reference interval?

Written by AI at the direction of [@mmx76](https://github.com/mmx76). The write-up is in [`manuscripts/P-0008-reference-interval-verification`](../../../manuscripts/P-0008-reference-interval-verification/). No person has checked this work yet.

**Status: exploratory.** The simulation was planned in a private repository on 2026-12-14, before any result was seen, and the results already existed when the study came here. A pre-registration added now would come after the results, so there is none. The plan predicted that a conformal rank test would need the fewest local individuals. That was not supported. The sample size bounds, now the main result, were added after the plan.

## Files

| Path | What it is |
|---|---|
| `code/check_numbers.py` | Re-derives the manuscript's exact numbers. Python standard library only, a few seconds. |
| `code/make_figures.py` | Table 1 and Figures 1 and 2. |
| `code/power_by_shift.py` | The power of the binomial test, the CLSI rule and the z-score test by type of shift. |
| `code/sim_run.py`, `code/sim_analyze.py`, `code/tt_core.py` | The planned simulation of all nine tests, its summary tables, and the shared chart and test functions. |
| `simulated/results_thresholds.csv` | Table 1. |
| `simulated/power_by_shift.csv`, `simulated/per_fit.csv` | The simulated powers, overall and for each of the 50 fitted intervals. |
| `simulated/all_tests.csv`, `simulated/all_tests_mean_power.csv` | Rejection rates of all nine tests in every setting, and their mean power over unacceptable shifts. |

In the last two files, the tests are T1 conformal rank test, T2 plug-in centile test, T3 z-score test, T4 classifier two-sample test, T5 single-stage CLSI rule, T5b binomial count outside the interval, T8 and T8b likelihood-ratio tests, and E a sequential test. `M1_shash` is the correctly specified chart and `M2_normal` a misspecified one; `C0` has the same ages at both sites and `C1` older ages at the receiving site.

## Reproduce

```bash
cd projects/mmx76/P-0008-reference-interval-verification/code
python3 check_numbers.py          # no packages needed
pip install -r requirements.txt
python3 power_by_shift.py         # under a minute on four cores
python3 make_figures.py           # RECOMPUTE_TABLE=1 also rebuilds Table 1
python3 sim_run.py --out ../simulated/full && python3 sim_analyze.py   # about 12 minutes on four cores; output stays local
```

An earlier private version also applied the tests to brain charts at held-out sites. Some of those data are under restricted agreements, so that section and its numbers are left out.
