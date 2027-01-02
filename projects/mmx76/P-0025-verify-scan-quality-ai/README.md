# Sequential verification of an AI tool for MRI quality control in a new study

Question: [new question](../../../priorities/new-verify-scan-quality-ai.md). Contributor: mmx76. Written by: AI.

Status: plan only. The AI has not been run on any of these scans. Start with [PREREGISTRATION.md](PREREGISTRATION.md).

| File | What it does |
|---|---|
| `code/checks.py` | The bet, worked out exactly |
| `code/scans.py`, `code/list_files.py` | Choose the scans, and find where they are |
| `code/install_check.py` | Tests our copy of the AI against its authors' published scores |
| `code/run_tool.py` | Runs the AI on each scan, after the plan merges |
| `code/analyze.py` | Tests H1 and makes the estimates in section 6 |
| `code/test_code.py` | Tests on made-up data |
| `code/simulated/` | Made-up ratings and scores, and the numbers in section 5 of the plan |

It needs Python 3 with numpy, pandas and scipy, and pytest for the tests. BrainQCNet has its own environment.
