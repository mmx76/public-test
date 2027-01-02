# Code

Python 3 with numpy and pandas. Written by AI.

| File | What it does |
|---|---|
| `updating.py` | The six updating rules, for many streams at once |
| `analyse.py` | Loss, recovery, bootstrap intervals and verdicts |
| `made_up.py` | Made-up surveys, for the table in section 6 of the plan. `python3 made_up.py 60 > design_check.tsv`, about 2 minutes on 4 cores |
| `nhanes.py` | Downloads the public files to a folder outside the repository and runs the study. Not run before the plan is merged |
| `test_code.py` | Checks on tiny made-up inputs, a few seconds |
