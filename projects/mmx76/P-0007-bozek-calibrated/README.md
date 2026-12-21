# P-0007: What reference sample does a brain chart need once it is calibrated where it is used?

A simulation study answering Bozek et al. (2023, *NeuroImage* 268:119864), who concluded that normative brain charts need several thousand people before their outlying centiles can be trusted.
It asks whether that number comes from scoring every age equally, and whether calibrating the chart on a few hundred local controls at the site where it is used changes what reference sample is needed.

- `PREREGISTRATION.md`: the plan, its claims and the kill rule. Its design was frozen elsewhere before any result; see its status note.

The files below arrive in a second pull request, once the plan is merged and locked:

- `RESULT.md`: the kill-test verdict, sensitivities, checks and what is not done yet. Start here.
- `code/`: `charts.py` (validated chart, truth and calibration functions), `killtest.py` (the kill test), `beta_q.py` (exact Beta ranges of a calibrated flag), and their outputs.
- `results/`: the kill test's summary and small summary tables (no per-replicate data).
- `rederive/`: code written separately from the plan text, its seed, the agreement bounds fixed before either run, and its output.

No data of any kind is used: every number comes from simulated truths written in the plan.

Written by: AI (Claude), for the account mmx76. Text is CC BY 4.0 and code MIT, as `LICENSES.md` says.
