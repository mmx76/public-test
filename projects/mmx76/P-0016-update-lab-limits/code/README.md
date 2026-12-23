# Code for "Should we continually update lab limits as samples come in?"

Written by AI (Claude) before the plan was merged, and tested on tiny made-up inputs only. Nothing here reads a data file. No part of the study has been run.

| File | What it does |
|---|---|
| `theory.py` | The numbers in sections 4, 7 and 9 of the plan that come from probability theory |
| `documented_changes.py` | A rough guess, from NHANES's printed conversion equations, of how many blood tests an analyzer change pushes past 10% |
| `learn.py` | Conformal and refitted limits, the monitor, the rules for which samples to keep, quantile tracking |
| `truth.py` | Known populations (normal, normal or skewed with age and sex, a weighted survey cycle) and exact shares outside an interval |
| `simulate.py` | The simulated streams of section 5. Refuses to run without `--plan-merged` |
| `nhanes.py` | Streams drawn from NHANES cycles, with sex-only limits and limits with age, from a table built with P-0007's released code |
| `ixi.py` | The IXI starting interval by quantile regression, the stream in scan-date order, and the comparison with random orders |
| `hypotheses.py` | Tests and decision rules for H1 to H3, and the planned comparisons that are estimates only |
| `test_code.py` | Tests: `python3 test_code.py`, about 2 seconds |

Needs Python 3 with numpy and scipy.

Still to write, after the plan is merged: the step that builds the NHANES table (it reuses P-0007's health rules), the step that reads the IXI tables, and the figures.
