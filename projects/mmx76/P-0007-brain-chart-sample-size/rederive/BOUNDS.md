# Agreement bounds for the independent re-derivation (fixed 2026-12-21 before either run)

The main simulation (code/simulate.py) and the independent re-derivation (rederive.py, written from the
plan text alone without reading simulate.py) agree if all of these hold for the primary settings
(SliWin5, truth ii, ages M, p = 1%, site point (0.25, 0.10), n_cal 300):

1. Same (A) verdict, and the N*_part / N*_eq ratio on MAE_fl differs by at most 0.05.
2. N*_eq and N*_part each within 15% of each other's value.
3. Same (B) verdict, and each end-third width ratio (N_ref 500 / 50,000) differs by at most 0.20.

Records from earlier private runs (not re-runnable; code lost): main simulation (A) 11,655 / 3,918
(ratio 0.336), (B) 1.638 young / 1.455 old; independent re-derivation (A) 11,222 / 3,973 (0.354),
(B) 1.450 / 1.346. The rebuilt numbers are compared with these descriptively; with new code the
random streams differ, so only agreement within Monte Carlo error is expected.
