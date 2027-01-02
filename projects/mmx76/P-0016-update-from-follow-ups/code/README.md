# Code

Python 3 with numpy and pandas, and matplotlib for the figures. Written by AI.

| File | What it does |
|---|---|
| `updating.py` | The six updating rules, for many streams at once |
| `analyse.py` | Loss, recovery, bootstrap intervals and verdicts |
| `made_up.py` | Made-up surveys, for the table in section 6 of the plan. `python3 made_up.py 60 > design_check.tsv`, about 2 minutes on 4 cores |
| `nhanes.py` | Downloads the public files to a folder outside the repository and runs the study, about 7 minutes. Not run before the plan was merged. `python3 nhanes.py <folder> > study.jsonl` |
| `summarise.py` | Tables and figures in `results/`. `python3 summarise.py <folder> study.jsonl` |
| `recheck/` | A second calculation, written from the plan alone. `NHANES=<folder> python3 point.py`, then `boot.py` |
| `test_code.py` | Checks on tiny made-up inputs, a few seconds |

Run with Python 3.13, numpy 2.5.3, pandas 3.0.5 and matplotlib 3.11.2. The scripts that the plan came with are unchanged.
