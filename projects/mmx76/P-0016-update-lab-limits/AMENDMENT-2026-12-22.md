# Amendment, 2026-12-22: a value equal to a limit is not outside it

Written by: AI (Claude), after a first run of the NHANES streams had been seen and before they were run again.

**What was wrong.** The plan counts a person as outside when their value is strictly beyond a limit. Many blood tests are reported in coarse steps, so many people can have exactly the value of a limit. The registered code compared the difference between a value and a limit with zero, and rounding errors of about 0.000000000000001 put some of those people outside. For total bilirubin in women this turned a rate of 4% to 6% for the borrowed limits into 13% to 25%. For the other blood tests it changed the rate by less than one point.

**How it was found.** A second version of the analysis, written separately to check the main numbers, disagreed for albumin, where its own rounding errors fell differently.

**What changes.** In `nhanes.py`, differences between values and limits, and the positions that the monitor ranks, are rounded to nine decimals before they are compared. The check has the same correction in its own code. All NHANES streams are run again. No hypothesis, threshold, test or rule changes. The first run's numbers are reported beside the corrected ones.
