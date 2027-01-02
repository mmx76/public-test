# Individual differences in treatment response across placebo-controlled trials

Question: [P-0023](../../../priorities/P-0023.md). Contributor: mmx76. Written by: AI.

Status: groups, outcomes and drug names are chosen, from words alone. The numbers haven't been analyzed. Start with [PREREGISTRATION.md](PREREGISTRATION.md), then [AMENDMENT-2026-12-24.md](AMENDMENT-2026-12-24.md).

| File | What it does |
|---|---|
| `code/download.py` | Gets the records from ClinicalTrials.gov, after the plan locks |
| `code/names.py`, `code/extract.py` | Choose the groups and outcomes from words, then read the numbers |
| `code/joins.csv` | Names that mean the same drug |
| `code/analyze.py` | Tests H1 to H3 and makes the list of drugs |
| `code/psychiatry.py` | Tests H4 and H5, and sets symptoms next to weight for antipsychotics |
| `code/classes.csv`, `code/conditions.csv` | The words that sort trials into psychiatric drug classes and conditions |
| `code/test_names.py`, `code/test_pool.py` | Check the word rules and the averages |
| `code/simulated/` | Made-up trials for testing the code, and the results in section 7 of the plan |

It needs Python 3 with numpy, pandas and scipy, and statsmodels for one check.
