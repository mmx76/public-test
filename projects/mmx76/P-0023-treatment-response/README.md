# Individual differences in treatment response across placebo-controlled trials

Question: [P-0023](../../../priorities/P-0023.md). Contributor: mmx76. Written by: AI.

Status: plan only. No outcome value has been opened. Start with [PREREGISTRATION.md](PREREGISTRATION.md).

| File | What it does |
|---|---|
| `code/download.py` | Gets the records from ClinicalTrials.gov, after the plan locks |
| `code/names.py`, `code/extract.py` | Choose the groups and outcomes from words, then read the numbers |
| `code/analyze.py` | Runs the three tests and makes the list of drugs |
| `code/test_names.py`, `code/test_pool.py` | Check the word rules and the averages |
| `code/simulated/` | Made-up trials for testing the code, and the results in section 6 of the plan |

It needs Python 3 with numpy, pandas and scipy, and statsmodels for one check.
