# Plan: what reference sample does a brain chart need once it is calibrated where it is used?

Written by: AI. Simulation only; no data of any kind.

**What this file is.** The design was written, checked by AI agents that did not write it, and fixed in a private repository on 2026-12-18. The main simulation was first run on 2026-12-19. Its code was lost, so it was rewritten and rerun here from this text. The seeds, settings and decision rules are unchanged.

**It is not a pre-registration.** The primary chart, truth, ages and error measure were chosen after small trial runs, and those runs already predicted both main results (last bullet of section 5). The results also existed before this file came to this repository. Read the results as exploratory.

**Changes made here on 2026-12-21.** The wording is edited for a public reader, and three statements about Bozek et al. are corrected:

- The paper does consider false-positive rates: it notes that a nominal 1% could be as high as 3% or as low as 0.2%.
- The paper chooses equal weights per age deliberately, and says why.
- The paper reports its true-percentile error (E2) in figures, not in a table, so a check of the SHASH model has to read values from the figures or rerun the paper's script.

## 0. The paper and sources

- **Paper:** Bozek J, Griffanti L, Lau S, Jenkinson M (2023). Normative models for neuroimaging markers: impact of model selection, sample size and evaluation criteria. *NeuroImage* 268:119864. doi:10.1016/j.neuroimage.2023.119864 (PMC11636675, CC BY 4.0).
- **What it does:** simulation only. Hippocampal volume, ages 45-80, Gaussian given age, two truths (linear mean with constant SD; nonlinear mean and SD). Ages are drawn once per sample size in a shape the paper likens to a large population cohort, and held fixed across replicates. Sample sizes from 50 to 50,000; sliding-window and GAMLSS models.
- **Its criteria:** E2, the true share of people below the estimated centile minus p, computed at each age and averaged with **equal weight per age**, not per participant.
- **Its conclusions:** "Surprisingly large samples of several thousand data points are needed to accurately capture outlying percentiles across the age range" (abstract); "Data sets with less than 5000 data points are unlikely to provide accurate estimates for outlying percentiles across the age range" and "normative models should not be trusted unless the normative sample is extremely large", said of estimates near the ends of the age range (Discussion). It gives E2 numbers only for GAMLSS SHASH μ-σ: at N = 5,000 on the nonlinear truth, it says the estimated 1st-centile curve "could be closer to the real percentiles in the range 0.2% to 3%, especially near the ends of the age range" (the whisker spread of its box plots, not the interquartile range).
- **What the paper leaves out:** calibration of a chart at the site where it is used, and site effects ("a separate issue").
- **Released code:** https://github.com/jelenabozek/NormativeModelling (Python plus one R script). The page states no license, so no code or file from it is copied here. Two facts are taken from its README: the sliding window uses rectangular bins at 1-year steps, and the smoothing σ is 2.12 years (FWHM 5). Its age list is not used; §2 defines our own.
- **What we take as given:** outlying centiles need large samples to *estimate* precisely. The question is how much this depends on the criterion and on local calibration.

## 1. Claims and how they fail

- **C1 (the criterion):** the paper's "several thousand" comes from weighting every age equally. Weighted by participants, the same accuracy needs far fewer people. **Fails if** the participant-weighted sample size N\*_part is at least half the equal-age N\*_eq for the 1% centile (§5).
- **C2 (calibration):** once a chart is calibrated on a few hundred local controls at a new site, a small reference sample costs little: its flag's false-positive rate (FPR) is controlled nearly as tightly as with a very large reference, including at the ends of the age range, where the paper reports its spread. **Fails if** after calibration on 300 controls the 95% range of realized FPR for the 1% flag in the youngest or the oldest age third is more than 1.25 times as wide with N_ref = 500 as with N_ref = 50,000 (§5). The paper's own range, 0.2% to 3.0%, is reported beside it. (Over all ages together, calibration meets any such bound by construction: §4.)
- **C3 (sites; reported, not part of the decision rule):** without calibration, even N = 50,000 from other sites gives a new site's realized FPR well outside that range.

## 2. Truths and ages

- **Truth i (linear):** y | x ~ N(5000 − 7x, 300²).
- **Truth ii (nonlinear):** with s(u) = 1/(1 + e^(−u)), μ(x) = −70(x−65)·s((x−65)/10) + 20(x−65) + 6000 and σ(x) = 5(x−65)·s((x−65)/10) + (x−65) + 200, as printed in the paper. The code checks that σ(x) > 0 on 45-80 before anything else runs.
- **Ages:** x = 45 + 35·B with B ~ Beta(2.6, 2.0); its mode is 66.5 and it has few people at both ends, our stand-in for the paper's cohort-like shape.
  - **(M), primary:** the same Beta mixed with 10% uniform on 45-80 (each person's age is drawn from the uniform with probability 0.10), drawn once per N and fixed across replicates, so that the windows at 45 and 80 hold people and the ends are not a design artifact.
  - **(P), sensitivity:** the Beta alone, drawn once per N and fixed across replicates, which is the paper's design.
  - **(D), sensitivity:** fresh (P) ages in every replicate, which adds design variance.
  - **(U), sensitivity:** uniform ages on 45-80.
- **Grid:** N ∈ {50, 100, 200, 500, 1,000, 2,000, 5,000, 50,000}; 1,000 replicates per cell (200 at N = 50,000, where the paper used 100: a deviation, for a steadier estimate); centiles p ∈ {1%, 5%, 10%}.

## 3. Charts

- **SliWin5 (primary; model-free):** window centers at integer ages 45 to 80. Each window holds the people with |x − c| ≤ 2.5; within it, the p-th empirical quantile is taken with numpy's `linear` method (type 7). A window with fewer than 2 people returns no value. The 36 window values are smoothed with a Gaussian kernel of σ = 2.12 years over the centers, renormalized over centers that have a value, which truncates the kernel at the ends. The result is the chart curve y_f(c, p) at the integer ages; between ages it is linearly interpolated.
- **Lin (truth i only; the correctly specified model):** OLS of y on x; y_f(x, p) = b₀ + b₁x + z_p·s, with s the residual SD (ddof 2) and z_p the standard normal quantile.
- **SHASH μ-σ (the paper's best model): not run here.** It needs a validated GAMLSS implementation and R. It is a separate, later step: run the paper's own GAMLSS script, fetched from its repository at run time and not copied, on the §2 truths and ages, check it against the paper's E2 values within a tolerance fixed before that run, and score it as §4 does. It is reported when it arrives and is not part of the decision rule here, but see §5, Scope.

## 4. Outcomes

**Arm A (one population, no sites).**
- E2_p(x) = G(y_f(x, p) | x) − p at the 36 integer ages, with G the true normal CDF of §2. This is exact, with no Monte Carlo inside a replicate.
- MAE_eq(N, p): the mean over the 36 ages of the mean over replicates of |E2|, **equal weight per age, as in the paper.**
- MAE_part(N, p): the same with each age weighted by the age density of the design in use (the Beta density at that age, normalized over the 36 ages; for (M), 0.9 times those weights plus 0.1/36, renormalized), **weight per participant.**
- **MAE_fl (decides (A)):** b∞(x) is the mean of E2 over the N = 50,000 cell's own replicates at age x, and MAE_fl is MAE with |E2| replaced by |E2 − b∞(x)|, equal or participant weights. It keeps small-sample bias, which shrinks with N, and removes the bias floor that does not (the one-sided window at the edges and the smoothing on a curved truth). MAE as defined and MAE with each N's own bias removed are reported beside it.
- **Accuracy target τ_p = p/4** (0.25, 1.25 and 2.5 percentage points for p = 1, 5 and 10%), a judgment call: a quarter of the nominal rate.
- **N\*_eq and N\*_part:** the smallest N at which MAE reaches τ_p, with log MAE interpolated linearly in log N between adjacent grid points. If MAE is above τ_p at every grid point, the value is "> 50,000"; if MAE at N = 50 is already at or below τ_p, the value is "≤ 50". If MAE crosses τ_p more than once, N\* is the first crossing from small N, and later crossings are reported.
- For SliWin5, E2 at each age is also split into its bias (mean over replicates) and spread (SD over replicates).
- Also reported: the 95% range over replicates of the true percentile G(y_f(x, p) | x) at ages 47, 65 and 78, for comparison with the paper's statement.

**Arm B (sites and calibration; SliWin5 on truth ii primary, Lin on truth i as a baseline, and the oracle on both truths).**
- **Site model:** site j shifts the mean by a_j·σ(x) and scales the SD by e^(b_j), with a_j ~ N(0, τ_a²) and b_j ~ N(0, τ_b²). Grid: (τ_a, τ_b) ∈ {(0.25, 0.10), (0.50, 0.20)}; the first, conservative point decides. The sizes are a fixed grid, not estimates from any dataset.
- **Reference:** K = 20 sites with equal numbers of people (N_ref ∈ {500, 5,000, 50,000}), ages from §2 at every site (ages (M) in the primary), and the chart fitted on the pooled reference with no site term, as most published reference charts are.
- **New site:** a fresh site (a, b) with ages from §2.
- **Without calibration:** FPR₀ = Σ_x w(x)·Φ((y_f(x, p) − μ(x) − a·σ(x)) / (e^b·σ(x))), with w the age weights over integer ages for the design in use. This is exact.
- **With calibration (split conformal on the signed gap):** draw n_cal ∈ {40, 120, 300} local controls at the new site and set d_i = y_i − y_f(x_i, p). With k = ⌊p(n_cal + 1)⌋, if k ≥ 1 the calibrated flag is y < y_f(x, p) + d_(k), where d_(k) is the k-th smallest d. If k = 0 the flag can't be calibrated: it is reported as "not calibratable" and its FPR as 0 (expected for p = 1% at n_cal = 40). FPR_cal is computed exactly as above with the shifted curve. Over all ages it is distributed exactly Beta(k, n_cal + 1 − k) by exchangeability, whatever the chart, reference or site (for p = 1%, n_cal = 300: 95% range 0.207% to 2.387%); this is reported as a check, not as a test. Within an age third, FPR_cal is computed the same way with w restricted to that third and renormalized; there no guarantee holds.
- **Oracle:** the same calibration applied to the true quantile curve, with its own site and control draws, showing the spread due to calibration alone. Its end-third range is the floor any chart can reach after calibration on 300 controls; with Lin on truth i it equals the marginal Beta range, because the true chart's calibrated FPR is the same at every age there.
- **Outcomes:** the 95% range (2.5th to 97.5th percentile over replicates) of FPR₀ and FPR_cal for p = 1% and 5%, for every chart, N_ref and the oracle, marginal and within age thirds. On the 36 integer ages the thirds are 45-56, 57-68 and 69-80. With (P) weights they hold 15.2%, 50.7% and 34.1% of participants; with (M) weights 17.0%, 48.9% and 34.1%. Replicates: 1,000 per cell. Beside each width, the median and the 97.5th percentile of FPR_cal in each end third are reported, descriptive only, because the width rule does not see a shift in where the end-third FPR sits.

## 5. Decision rule

Primary settings: **SliWin5 on truth ii**, ages (M), p = 1%, site grid point (0.25, 0.10); (A) on MAE_fl. Lin on truth i is a labeled baseline for both halves; ages (P), (D), (U) and MAE as defined are labeled sensitivities.

- **C1 is not supported if (A) holds, and C2 is not supported if (B) holds.** If both hold, there is no separate write-up.
  - **(A)** N\*_part ≥ 0.5·N\*_eq, with N\* interpolated (§4). If both are "> 50,000", (A) holds; if only N\*_eq is, (A) fails; if only N\*_part is, (A) holds; if both are "≤ 50", (A) holds; if only N\*_eq is "≤ 50" and N\*_part is finite above 50, the ratio is above 1 and (A) holds; if only N\*_part is "≤ 50", (A) fails unless N\*_eq ≤ 100, in which case the grid is extended to N = 20 and 30 for that cell and the rule applied again; a value still "≤ 20" is then set to 20.
  - **(B)** At n_cal = 300, in the youngest third (45-56) **or** the oldest third (69-80), the width of the 95% range of FPR_cal for N_ref = 500 is more than 1.25 times the width for N_ref = 50,000, same chart method and site grid point. If the 95% bootstrap interval of that width ratio (2,000 resamples, each arm resampled on its own, since the arms share no site or control draws) contains 1.25 for the third that would decide, the replicates of both arms are raised to 5,000 once and the rule applied to them; if the interval still contains 1.25, (B) is decided by the point estimate and reported as a close call with its interval.
- C3 is descriptive.
- Each half is also reported on truth i, the other age designs and the other site grid point, labeled as sensitivities. A sensitivity that would flip a half is reported next to it.
- **Scope:** (A) and (B) are computed for SliWin5 on truth ii, a model-free chart on the paper's nonlinear truth, not the paper's preferred model. When the SHASH μ-σ arm (§3) arrives, its (A) and (B), scored the same way on truth ii, are reported beside these. If they disagree, SHASH μ-σ's decide, because the paper's "several thousand" rests on its GAMLSS models, and the decision above is made again with it; until then C1 and C2 are reported for SliWin5 on truth ii only. Lin on truth i decides nothing; its (B) cannot hold by construction, and its (A) shows what a chart with no bias floor needs.
- **What a smaller reachability run showed before the freeze** (200 replicates per arm A cell, 1,000 and 300 per arm B arm): at the primary, N\*_eq ≈ 11,230 and N\*_part ≈ 3,970 on MAE_fl (ratio 0.35, so (A) was expected to fail and C1 to hold), and width ratios of 1.61 [1.38, 1.87] (young) and 1.51 [1.29, 1.79] (old), so (B) was expected to hold and C2 to fail for SliWin5. N\*_part ≈ 3,970 is itself several thousand, so if (A) fails, C1 is stated as a ratio (the equal-age criterion inflates the N needed about threefold for this chart), not as a claim that a few hundred people suffice.

Why these cut-offs: "half the N" is the smallest change that would alter a lab's planning. A 25% wider FPR range is the smallest loss a site would notice in its flag's reliability; N_ref = 50,000 is the paper's largest sample and stands for "as large as anyone has", and N_ref = 500 is well below the size it recommends. The paper's 0.2% to 3.0% is reported, not used as the cut-off, because calibration on 300 controls alone spreads the end-third FPR wider than that.

## 6. Validation (before the main simulation)

- SliWin5 is written twice, independently: one version with a sorted array and `searchsorted`, the other with a boolean mask per window. Both must agree to 1e-12 on 50 random samples.
- Known truth: at N = 50,000 on truth i, ages (P), the mid-range MAE (ages 55-75) of SliWin5 for p = 5% must be ≤ 0.2 percentage points. Lin's MAE must fall at about the 1/√N rate: the slope of log MAE on log N between N = 500 and 50,000 must lie in [−0.6, −0.4].
- Conformal: on truth ii with no site offset and the true quantile curve as chart, FPR_cal at n_cal = 300 over 20,000 draws must match Beta(k, n + 1 − k) with a Kolmogorov distance ≤ 0.02.

## 7. Seeds, code and reporting

- Seeds: one each for the arm A ages, the arm A replicates and arm B, drawn at random and recorded before the run; nothing is redrawn. The code is numpy only and writes only summaries.
- Report: the decision-rule verdict first, then C1 (N\* table by truth, method, p and weighting), C2 and C3 (FPR range tables), the sensitivities and the seeds. Every headline number is re-derived by code written separately from the plan text.

## 8. What is not done

No GAMLSS fits (§3). No reproduction gate for arm A: the paper gives numbers only for its GAMLSS models, so no gate is possible for SliWin5 or Lin; the gate belongs to the SHASH μ-σ step. No real data: an open-data arm would be a later amendment, registered before it is looked at. No judgment on the paper's smaller points (model chosen on the same simulations it is evaluated on; untuned spline df; ages fixed across replicates; Gaussian truth) unless a result here shows one matters.
