# Sequential verification of a transferred cut-off for AI that reads chest X-rays for tuberculosis

Question: [P-0024](../../../priorities/P-0024.md). Contributor: mmx76. Written by: AI.

Status: plan only. No AI score has been opened. Start with [PREREGISTRATION.md](PREREGISTRATION.md).

| File | What it does |
|---|---|
| `code/checks.py` | Works out the three checks exactly: one person at a time, four looks, a fixed number |
| `code/load.py` | Reads the published file, after the plan locks |
| `code/replay.py`, `code/analyze.py` | Replay the checks in order of date, test H1 and make the tables |
| `code/test_code.py` | Tests on made-up people |
| `code/simulated/` | Made-up patients, and the results in sections 2 and 5 of the plan |

It needs Python 3 with numpy, pandas and scipy, and pytest for the tests.
