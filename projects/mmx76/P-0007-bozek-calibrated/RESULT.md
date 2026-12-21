# Kill test result: the paper is pursued, on C1

Written by: AI (Claude), for the account mmx76. Simulation only; no data of any kind.
Plan: [`PREREGISTRATION.md`](PREREGISTRATION.md) (design frozen 2026-12-18; see its status note on results already known).
Code: [`code/killtest.py`](code/killtest.py), which imports the validated [`code/charts.py`](code/charts.py) unchanged.
Run: `cd code && python3 -I killtest.py run 14045411593314804217 10559243180952191980 1429725618607659796 ../results` (about 1 minute on 4 cores, numpy 2.5.3, Python 3.13).

## Verdict

**The rebuttal is not dropped: (A) fails, so C1 holds; (B) holds, so C2 fails for the model-free chart.**

| Half | Primary result | Rule | Outcome |
|---|---|---|---|
| (A) | N\*_eq 10,035, N\*_part 3,837, ratio 0.382 | holds if ratio ≥ 0.5 | fails: C1 holds |
| (B), young third | width ratio 1.622 [1.448, 1.778] | holds if > 1.25 | holds |
| (B), old third | width ratio 1.373 [1.212, 1.540] | holds if > 1.25 | (young decides) |

Primary settings: SliWin5 on truth ii, ages (M), p = 1%, site point (0.25, 0.10), n_cal 300, 1,000 replicates per arm.
The young third's interval lies wholly above 1.25, so no raise to 5,000 replicates was needed.

## What it means

- **C1, the criterion.** Scoring every age equally, as the paper does, needs about 2.6 times as many people for the same accuracy of the 1% centile as scoring per participant (10,035 against 3,837). Per participant the answer is still several thousand for this chart, so the claim is about inflation, not that a few hundred people suffice. With the paper's own age design (P) the inflation is about fivefold (17,737 against 3,687).
- **C2, calibration.** After calibration on 300 local controls, a 500-person reference still gives a wider spread of the 1% flag's false-positive rate in the end age thirds than a 50,000-person reference: young third 0.10% to 5.47% against 0.20% to 3.51%. So for a model-free chart a small reference does cost something at the ends, even when calibrated. For the correctly specified linear chart on truth i it does not (width ratios 1.03 and 1.12, (B) fails). The paper's own model (SHASH μ-σ) decides C2 when it is run (below).
- **C3, sites (descriptive).** Without calibration, a 50,000-person reference from 20 other sites gives a new site's 1% flag a 95% range of 0.07% to 3.59% in the young third at the small site point, and 0.0001% to 7.27% at the larger one. The paper's in-population range is 0.2% to 3%. Its sample sizes are those of a chart used where it was built.

## Sensitivities (decision criterion MAE_fl; all in `results/armA_nstar.csv`)

| Cell | p = 1% ratio | p = 5% | p = 10% | (A) |
|---|---|---|---|---|
| SliWin5, truth ii, ages (M), primary | 0.382 | 0.421 | 0.489 | fails at all three |
| SliWin5, truth ii, ages (P), the paper's design | 0.208 | 0.309 | 0.299 | fails |
| SliWin5, truth ii, ages (D), fresh ages per replicate | 0.225 | 0.281 | 0.324 | fails |
| SliWin5, truth ii, ages (U), uniform | 1.000 | 1.000 | 1.000 | holds (equal weights by construction) |
| SliWin5, truth i, ages (M) | 0.623 | 0.584 | 0.597 | holds |
| Lin, truth i, ages (M), correctly specified | 0.862 | 0.817 | 0.802 | holds |

(B) width ratios at the other site point (0.50, 0.20): SliWin5 1.606 young and 1.500 old (holds); with ages (P) 1.884 and 1.389 at the primary point (holds).
So C1 holds where the paper's claim lives (a nonlinear, heteroscedastic truth with few people at the ends) and not for a correctly specified line or a uniform age design. That split is part of the answer: the equal-age criterion inflates N when the chart is weak where people are few.

## Checks

- **Validation (plan §6), before the run:** `code/validate_out.txt`. All four checks pass and give exactly the numbers of the original validation (`code/charts.py` is unchanged apart from its docstring and file name). Four more checks of this file's own parts also pass: the multi-centile SliWin5 equals the validated one exactly, the (M) age weights match 2 million draws, the oracle's calibrated FPR under (M) ages matches Beta(3, 298) (Kolmogorov distance 0.005), and the N\* rules behave as written.
- **Independent re-derivation:** `rederive/` holds code written from the plan text alone, without reading `code/`, with its own seed. Agreement bounds were written down before either run (`rederive/BOUNDS.md`). It gives N\*_eq 11,445, N\*_part 4,049, ratio 0.354, (A) fails; width ratios 1.604 [1.446, 1.791] young and 1.502 [1.339, 1.673] old, (B) holds. Every bound is met: ratio difference 0.028 (bound 0.05), N\*_eq 12% apart (bound 15%), N\*_part 5%, width ratios 0.018 and 0.129 apart (bound 0.20), same verdicts.
- **Where the main uncertainty lies:** N\*_eq moves by about ±7% with the single fixed draw of ages (re-derivation side checks: five other age draws gave ratios 0.351 to 0.389). Every one stays well below 0.5.

## Against the earlier runs (code lost)

The same plan was run twice before, in a private repository whose code and outputs were deleted with it. Only their headline numbers survive in that lab's log.

| | This run | Earlier kill test (same seeds) | Earlier re-derivation | Independent code here |
|---|---|---|---|---|
| N\*_eq | 10,035 | 11,655 | 11,222 | 11,445 |
| N\*_part | 3,837 | 3,918 | 3,973 | 4,049 |
| Ratio | 0.382 | 0.336 | 0.354 | 0.354 |
| Width ratio, young | 1.622 | 1.638 | 1.450 | 1.604 |
| Width ratio, old | 1.373 | 1.455 | 1.346 | 1.502 |

This run reuses the earlier kill test's three seeds, but its code is new and draws random numbers in a different order, so it does not reproduce those numbers.
N\*_eq is 14% lower than the earlier kill test's, and the ratio 0.046 higher; both lie inside the spread that the age draw alone produces. No verdict differs between any of the four runs.

## Implementation notes (choices the plan leaves open)

1. In arm B, reference ages are drawn fresh in every replicate. The re-derivation fixed them per N_ref; its side check with fresh ages gives the same verdict (1.559 and 1.483).
2. n_cal 40 and 120 use the first 40 and 120 of the 300 controls drawn at each new site, so the three calibration sizes share draws. Each size's own distribution is as the plan states.
3. The raise-to-5,000 and close-call rule is applied to the primary only; sensitivities report their 1,000-replicate result. One sensitivity (Lin, truth i, site point (0.50, 0.20)) is a close call, decided by its point estimates (1.131 and 1.063, fails).
4. The grid extension to N = 20 and 30 is coded as "undecided" and was never triggered.
5. Random streams are keyed by cell, so results don't depend on the order cells run in.

## Not done yet

- **SHASH μ-σ, the paper's own model (needs R).** Under the plan's scope rule it decides C1 and C2 if it disagrees with SliWin5. It needs the paper's GAMLSS script run in R, first checked against the paper's Table 1 E2 values within a tolerance fixed before the run. No R was available here.
- A write-up. The finding so far is a ratio: the equal-age criterion inflates the N needed about 2.6-fold (fivefold with the paper's own age design), and calibration where a chart is used matters more than the reference size for false-positive control at a new site.
