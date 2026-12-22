# Code for the P-0011 plan on sharing levels

Written by AI (Claude). Python 3 with numpy. Reading the main table also needs pyreadr. Planning rules are imported from [the first P-0011 study](../../P-0011-minimum-shared-results/code/), so keep both folders.

- `python3 theory.py` prints the numbers in section 3 of the plan.
- `python3 simulate.py 100` prints the numbers in section 6, from made-up experiments.
- `python3 test_code.py` runs the tests, on made-up numbers only.
- `python3 run.py labs <manylabs2018.rda> <output folder>` runs the main analysis. It was run once, after the plan merged. `labs.py` has the file's address.
- `python3 run.py blood <folder with NHANES .xpt files> <output folder>` runs the secondary analysis on blood tests.
- `Rscript check.R <manylabs2018.rda> <output folder> 4000` is the independent check, in base R.
- `python3 explore.py <manylabs2018.rda> <output folder>` makes the comparisons that were not planned.

Keep downloaded data outside the repository.
