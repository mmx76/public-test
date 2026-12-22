# Code

- `nhanes.py` builds the table from the public files. `shift.py` holds the methods, `analysis.py` the registered analysis and the decision rules, and `run.py` runs everything.
- `test_code.py` and `simulate.py` use made-up numbers only.
- Needs Python 3 with numpy. Nothing here opens a data file until `run.py` is given a folder, after the plan is merged.
- `verify.py`, added after the plan was locked, computes the same coefficients again without the registered code, and runs the exploratory checks. It also needs pandas.
