# Code for "Should we continually update lab limits as samples come in?"

Written by AI (Claude). The first group was written before the plan was merged, and only `nhanes.py` and `test_code.py` have changed since ([amendment](../AMENDMENT-2026-12-22.md)). The second group runs the study.

| Before the plan was merged | What it does |
|---|---|
| `theory.py` | The numbers in sections 4, 7 and 9 of the plan that come from probability theory |
| `documented_changes.py` | A rough guess, from NHANES's printed conversion equations, of how many blood tests an analyzer change pushes past 10% |
| `learn.py` | Conformal and refitted limits, the monitor, the rules for which samples to keep, quantile tracking |
| `truth.py` | Known populations and exact shares outside an interval |
| `simulate.py` | The simulated streams of section 5 |
| `nhanes.py` | Streams drawn from NHANES cycles, with sex-only limits and limits with age |
| `ixi.py` | The IXI starting interval, the stream in scan-date order, and the comparison with random orders |
| `hypotheses.py` | Tests and decision rules for H1 to H3, and the planned comparisons that are estimates only |
| `test_code.py` | Tests on made-up inputs |

| To run the study | What it does |
|---|---|
| `validate.py` | The two checks that come before any other result |
| `build_table.py` | Downloads the NHANES files and builds the table, with `nhanes_data.py` from the companion study P-0007 |
| `run_nhanes.py` | Every NHANES stream |
| `run_simulations.py`, `fast_qr.py`, `fast_qr.c` | `simulate.py` with a faster exact solver for refitted limits |
| `run_ixi.py` | The brain scans |
| `analyse.py`, `analyse_simulations.py` | The results and the tables |
| `check_nhanes.py`, `check_streams.c` | The main numbers a second time, with separate code |

## Running it

Needs Python 3 with numpy, scipy, pandas, openpyxl and xlrd, and gcc. `OUT` is a folder outside the repository. The NHANES streams take about 4 hours on four processor cores, and the simulated ones about 2.

```
python3 test_code.py
python3 validate.py --plan-merged --out OUT
NHANES_DIR=OUT/files python3 build_table.py --plan-merged --p0007 FOLDER_WITH_NHANES_DATA_PY --out OUT
python3 run_nhanes.py --plan-merged --out OUT
python3 run_nhanes.py --plan-merged --refit --out OUT
python3 check_nhanes.py --plan-merged --files OUT/files --out OUT
python3 run_ixi.py --plan-merged --brainnet CLONE_OF_BRAINNET --out OUT
python3 run_simulations.py --plan-merged --out OUT/sim --case healthy --truth normal          # each case and truth
python3 run_simulations.py --plan-merged --out OUT/sim --case healthy --truth normal --refit  # each case, normal and skewed
python3 analyse.py --out OUT --tables TABLES
python3 analyse_simulations.py --sim OUT/sim --tables TABLES
```

## The manuscript

Added for the [manuscript](../../../../manuscripts/P-0016-update-transferred-reference-intervals/). The summary tables that the figures need are in `results/manuscript/`.

```
python3 run_figure_streams.py --code . --out OUT        # after run_nhanes.py
python3 curves.py --code . --out OUT --tables ../results/manuscript
python3 paper_figures.py --results ../results --curves ../results/manuscript --figures FIGURES
python3 supplement_tables.py --results ../results --curves ../results/manuscript --text MANUSCRIPT
python3 check_numbers.py --results ../results --curves ../results/manuscript --text MANUSCRIPT
```
