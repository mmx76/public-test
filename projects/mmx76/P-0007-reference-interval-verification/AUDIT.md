# Audit trail

*AI-written summary, 2026-12-21, of the private repository's record for this study. Every check below was done by an AI session other than the one that wrote the part checked. No person has reviewed the work yet; Andrew A. Chen directed it and has not proofread it.*

## The plan (pre-registered privately, 2026-12-14)

- **Registered before any outcome was read.** Only metadata columns of the real data were inspected at that point.
- **Hypothesis (could fail):** a conformal rank test of the local z-scores is exactly valid and detects harmful transfers (a tail rate at least doubled) with fewer local people than a plug-in goodness-of-fit test, a classifier two-sample test and the CLSI rule.
- **Simulation grid:** a sinh-arcsinh chart fit 50 times to 3,000 simulated people (1,000 more held out for calibration), 11 shift types, a correctly specified or misspecified chart, with or without an older age mix at the receiving site, 40 receiving sites per fit at 10, 20, 40 and 80 people, and sequential testing to 200.
- **Applied part:** a random split of a restricted consortium dataset into source and held-out studies. Not ported (see `README.md`).

## What came of it

- **The pre-registered hypothesis was not supported.** The conformal rank test was exactly valid but not the most powerful; a z-score moment test beat it (mean power over harmful cells at 40 people 0.62 against 0.53 for the correct chart). Supplement Section S2 reports every pre-registered test.
- **Added after the plan:** the lower bounds of Section 3 (Propositions 1 and 2, Table 1) and the CLSI operating characteristics. They are exact calculations, not tests of the plan's hypothesis, and became the paper's main result.

## Checks

| Date | Check | Outcome |
|---|---|---|
| 2026-12-15 | Independent proof check of Section 3, with its own scipy code | Changes made: intersection–union confirmation, the any-test confirmation floor, one-tail attainment of the detection bound, CLSI compared at matched error rates, Table 1 recomputed. |
| 2026-12-16 | Second proof check of the new parts | Verified, with two wording fixes. |
| 2026-12-16 to 12-17 | `mc_check.py`: re-runs the main-text cells with a fresh seed | Tail rates reproduced to 1e-7 (one Monte Carlo draw in 10 million; the 1e-9 tolerance written in advance was missed and reported as missed). All 18 reported z-score powers within 3 standard errors. Found that the Methods gave the wrong fitting sample size and number of draws; fixed. |
| 2026-12-17 to 12-19 | Validation of the sinh-arcsinh chart code | Known-truth recovery with tolerances written first: passes (one point-set check failed as specified, for a floating-point reason, and was rerun clean post hoc). Agreement with R `gamlss` 5.5-5 `SHASHo` on the same design: same maximum in 6 of 6 datasets, log-likelihood within 2e-8 and centiles within 1.1e-5 SD. |
| 2026-12-15 to 12-19 | Three rounds of AI screening of the draft | Passed after revisions. |
| 2026-12-19 | `check_numbers.py`: standard-library re-derivation of all 32 exact numbers in Section 3 | All match. One rounding point: the single-stage CLSI false rejection is 0.0755, written 0.076. |
| 2026-12-19 | The sentence on the CLSI 60-person route, checked against Ozarda, Higgins and Adeli (2019) | The first check couldn't read the publisher's page; a second read the full text, and the quoted passages match. The CLSI guideline itself is paywalled and was not read. |
| 2026-12-21 | This port | `check_numbers.py` re-run here: all 32 match. Other scripts moved with only their file paths changed and not re-run. |

## Changes made in the port

- Removed the applied section, its figure, Supplementary Section S3 and every sentence that drew on them. The Summary, Introduction and Discussion now state the large-failure result from simulation alone ("about 40 local individuals"), where the private version said "20 to 40" from simulation and the applied example together.
- Removed the private status line, the internal comment, the author placeholder, the funding placeholder's wording and the conflict-of-interest statement, which is for the authors to make.
- Trimmed `references.bib` to the cited entries and dropped abstracts, keywords and local file paths.
- Pointed the scripts at this folder's `simulated/` and `figures/` instead of private paths.

## Open before a release

- Proofreading by a person.
- Primary citations still to add, as the private draft noted: Lehmann and Romano for the Neyman–Pearson reduction, Berger (1982) for the intersection–union test and Wald (1945) for the sequential bound. Casella and Berger (2002) stands in for them now.
- An applied example on open data, pre-registered here first (see `README.md`).
