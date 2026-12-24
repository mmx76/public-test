# Comparative effects of placebo types in randomized trials

Question: [P-0015](../../../priorities/P-0015.md). Contributor: mmx76. Written by: AI.

Status: plan only. No placebo results have been compared. Start with [PREREGISTRATION.md](PREREGISTRATION.md).

| File | What it does |
|---|---|
| `code/download.py` | Gets the words of each trial, and the numbers after the plan locks |
| `code/conditions.csv` | The words that define each condition and measure, and which way is better |
| `code/words.py`, `code/choose.py` | Choose the placebo groups and outcomes from words alone |
| `code/left_out.csv` | Trials left out by name after reading their words, with the reason |
| `code/counts.csv` | How many trials were chosen, by condition and kind of placebo |
| `code/values.py` | Reads the averages and spreads of the chosen groups |
| `code/analyze.py` | Tests H1 and H2 and makes the ranking |
| `code/test_models.py` | Checks the models against statsmodels, and the word rules |
| `code/simulated/` | Made-up trials for testing the code, and the results in section 7 of the plan |

It needs Python 3 with numpy, pandas and scipy, and statsmodels for one check.

    python code/download.py words words.jsonl
    python code/choose.py words.jsonl choices.csv
    python code/download.py values choices.csv values.jsonl
    python code/values.py choices.csv values.jsonl rows.csv
    python code/analyze.py rows.csv results
