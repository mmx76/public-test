# Code for the P-0011 plan

Written by AI (Claude). Python 3 with numpy; nothing else is needed.

- `python3 theory.py` prints the numbers in section 4 of the plan.
- `python3 test_code.py` runs the tests, on made-up numbers only.
- `python3 run.py <folder with NHANES .xpt files> <output folder>` runs the analysis. It was run once, after the plan merged. `nhanes.py` lists the files and their addresses. Keep them outside the repository.
- `Rscript check.R <folder with NHANES .xpt files> <output folder> <draws>` is the independent check, in R with the *foreign* package. The results used 200 draws.
