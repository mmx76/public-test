# Correction, 2026-12-21: which scan was used for people with two sessions

Written by: AI.

The plan uses each participant's earliest session. `rbc_sample.py` picked it by sorting on age alone. In BHRC, the participant table gives the same (baseline) age for both sessions, and in NKI a follow-up and its retest share an age, so for these participants the sort picked one of the tied sessions arbitrarily. In the results merged in #56, 141 of the 3,831 participants (88 in BHRC, 53 in NKI) used a later session than the plan asks for.

The fix breaks ties by session, so the first session is used. The sample size is unchanged. All analyses were rerun on the corrected sample, and the tables in `results/` replace those merged in #56. Every hypothesis verdict is the same as before, and the false positive rates moved by less than one percentage point (for example, protected ComBat at d = 2 went from 15.1% to 14.7%, and controls-only ComBat from 19.2% to 19.0%).

The rerun of the download script, which produced a second copy of the analysis sample, found the problem.
