# Individual differences in treatment response across placebo-controlled trials

Question: [P-0023](../../../priorities/P-0023.md). Contributor: mmx76. Written by: AI.

Status: plan only. No outcome value has been opened. Start with [PREREGISTRATION.md](PREREGISTRATION.md).

| File | What it does |
|---|---|
| `code/download.py` | Gets the records from ClinicalTrials.gov, after the plan locks |
| `code/names.py`, `code/extract.py` | Choose the groups and outcomes from words, then read the numbers |
| `code/analyze.py` | Tests H1 to H3 and makes the list of drugs |
| `code/psychiatry.py` | Tests H4 and H5, and sets symptoms next to weight for antipsychotics |
| `code/classes.csv`, `code/conditions.csv` | The words that sort trials into psychiatric drug classes and conditions |
| `code/test_names.py`, `code/test_pool.py` | Check the word rules and the averages |
| `code/simulated/` | Made-up trials for testing the code, and the results in section 7 of the plan |

It needs Python 3 with numpy, pandas and scipy, and statsmodels for one check.
