# Supplementary material

**Supplement to "Verifying a transferred reference interval requires hundreds of local reference individuals".** AI-written; ported on 2026-12-21 from the authors' private repository, where it was checked against re-run simulations (numbers marked † were re-derived for that check; `code/mc_check.py` and `simulated/mc_check_out.txt` hold it). Section S3 of the private version, on the applied example, is not included. Figure S1 is drawn by `code/sim_analyze.py` from a full local run of `code/sim_run.py`; pictures are not committed to project folders, so it is not in the repository.

## S1 Lower bound on the expected sample size of sequential tests

Local reference individuals often arrive one at a time, so a clinic may test sequentially and stop early. Sequential testing does not escape Proposition 1. Let $Q^{*}$ be the hardest unacceptable transfer of Proposition 1 and $N$ the number of local individuals a sequential level-$\alpha$ test of correct transfer uses before it stops. If the test stops with probability one under $Q^{*}$ and rejects with probability at least $1-\beta$ there, Wald's inequality gives
$$E_{Q^{*}}(N) \ \ge\ \frac{(1-\beta)\log\{(1-\beta)/\alpha\} + \beta\log\{\beta/(1-\alpha)\}}{\mathrm{KL}(Q^{*}\,\|\,P)} .$$
Because the likelihood ratio $dQ^{*}/dP$ depends on an observation only through whether it falls in the affected tail $T$, $\mathrm{KL}(Q^{*}\|P)$ equals the Kullback–Leibler divergence between Bernoulli distributions with success probabilities $h$ and $\tau$. For $\tau = 0.025$, $h = 0.05$, $\alpha = 0.05$ and power 0.80 the divergence is 0.00998 and the numerator 1.906, so $E_{Q^{*}}(N) \ge 191$ †. A sequential test can therefore at most roughly halve the 336 local reference individuals a fixed-sample test needs, and on average it still needs about 200.

## S2 Every test in the pre-registered simulation

### S2.1 Tests

Besides the three tests of the main text, the pre-registration compared the following. Each local individual's value is converted to a score $S = \hat F(Y \mid X)$ under the fitted source model, and the same is done for a held-out calibration sample from the source population ($j = 1, \dots, m$).

*Conformal rank test.* For each local individual $i$ form the smoothed conformal p-value $p_i = (\#\{j \le m : S_j < S_{m+i}\} + V_i)/(m+1)$, $V_i \sim U(0,1)$, and reject when the Anderson–Darling statistic of $(p_1, \dots, p_n)$ exceeds its exact null quantile, which depends only on $(m, n)$. The *conformalized z-score test* applies the z-score test's statistic to $\Phi^{-1}(p_i)$.

**Result S2.1 (exact validity for any source model).** If the $m + n$ scored samples are exchangeable given the training data, the conformal rank test has level $\alpha$ for every fitted $\hat F$, every $m$ and $n$, and every distribution. *Proof.* The scores are exchangeable, so the ranks of the local scores among all $m + n$ are a uniformly random $n$-subset, whose law depends only on $(m, n)$. $\square$

Under covariate shift with an unchanged conditional distribution, the size inflation is at most $2n\varepsilon\delta$, where $\varepsilon$ measures the source model's misfit and $\delta$ the covariate shift; the bound is loose, and when the covariate shift is known the weighted conformal test [@hu_two-sample_2024; @tibshirani_conformal_2019] is the principled correction. A *plug-in centile test* of the scores against $U(0,1)$ is not valid when $\hat F$ is misspecified: its size tends to 1 as $n$ grows.

*Conformal e-process.* Ordering the calibration sample first and the local individuals in arrival order, sequential smoothed conformal p-values are independent $U(0,1)$ under exchangeability [@vovk_algorithmic_2005]. We bet on them with a predictable histogram density on the bins $[0, 0.025, 0.1, 0.5, 0.9, 0.975, 1]$ (Dirichlet prior), mixed over five uniform-mixture weights; the wealth is a nonnegative martingale under correct transfer.

**Result S2.2 (anytime validity).** Rejecting the first time the wealth exceeds $1/\alpha$ has type I error at most $\alpha$ under any stopping rule [Ville's inequality; @shafer_testing_2021; @grunwald_safe_2024]. $\square$

Re-running a fixed-sample test after every new local individual raised the false rejection rate to 0.27–0.30 by 200 individuals in the simulation, while the e-process held 0.02–0.03.

*Other comparators.* The *exceedance count* rejects when the number of local individuals outside the interval, in either tail, is at least the level-0.05 critical value of a binomial distribution with probability 0.05 (unlike the main text's binomial test, it pools the two tails). Gaussian *likelihood-ratio tests* of the z-scores compare a model with free mean and variance against the standard normal, with a $\chi^2$, exact $F$ or Monte Carlo reference; the *transport* version also allows a linear age trend. A classifier two-sample test was also pre-registered.

### S2.2 Design

As in main-text Section 4.1: the source model was fit by maximum likelihood to 3,000 simulated individuals, with a further 1,000 held out as the calibration sample for the conformal tests †; 50 source fits × 40 receiving sites gave 2,000 replicates per setting; local samples of 10, 20, 40 and 80, and sequential testing to 200. Arms: correctly specified (sinh-arcsinh) or misspecified (normal) source model; with or without a shift of the receiving site's age distribution towards older individuals; 11 shift types. Tail proportions are those of each fitted interval, by Monte Carlo with 200,000 draws per fit †.

### S2.3 False rejection rates

**Table S1.** Range of rejection rates over all settings with correct transfer (both source models, with and without age shift, $n$ = 10 to 80), level 0.05.

| Test | Rejection rate |
|---|---|
| Conformal rank test | 0.043–0.062 |
| Conformalized z-score test | 0.038–0.060 |
| z-score test | 0.033–0.068 |
| Likelihood-ratio test, $\chi^2$ reference | 0.054–0.128 |
| Likelihood-ratio test, exact $F$ reference | 0.037–0.064 |
| Transport likelihood-ratio test, $\chi^2$ reference | 0.055–0.124 |
| Transport likelihood-ratio test, Monte Carlo reference | 0.041–0.070 |
| Heteroscedastic likelihood-ratio test, $\chi^2$ reference | 0.066–0.897 |

Monte Carlo standard errors, clustered by source fit, were 0.004–0.006. The conformal rank test's largest rate (0.062) was at $n$ = 10 with age shift, consistent with the covariate-shift bound above; without age shift it ranged 0.043–0.050. The plug-in centile test reached 0.087 at $n$ = 80 under misspecification. With a $\chi^2$ reference the heteroscedastic likelihood-ratio test is unusable at $n \le 20$ in this design.

### S2.4 Power

**Table S2.** Power with 40 and 80 local reference individuals, correctly specified source model, no age shift. Tail proportions are those of the fitted interval †; every setting is an unacceptable transfer.

| Shift | Below, above | Conformal rank test | z-score test | Exceedance count † | E-process |
|---|---|---|---|---|---|
| Location +0.25 SD | 1.5%, 5.5% | 0.35 / 0.58 | 0.27 / 0.55 | 0.15 / 0.20 | 0.05 / 0.12 |
| Skewness change | 0.6%, 5.6% | 0.11 / 0.19 | 0.13 / 0.15 | 0.10 / 0.12 | 0.07 / 0.20 |
| Scale ×1.25 | 5.7%, 7.0% | 0.27 / 0.45 | 0.55 / 0.83 | 0.58 / 0.81 | 0.09 / 0.19 |
| 10% contamination | 10.3%, 2.3% | 0.37 / 0.60 | 0.61 / 0.85 | 0.58 / 0.81 | 0.16 / 0.36 |
| Location +0.5 SD | 0.8%, 10.2% | 0.88 / 0.99 | 0.82 / 0.99 | 0.46 / 0.66 | 0.38 / 0.75 |
| Scale ×1.5 | 9.1%, 11.9% | 0.75 / 0.96 | 0.96 / 1.00 | 0.94 / 1.00 | 0.40 / 0.80 |
| Location +0.75 SD | 0.5%, 16.9% | 1.00 / 1.00 | 0.99 / 1.00 | 0.84 / 0.97 | 0.86 / 1.00 |

Exceedance-count powers are exact, averaged over the 50 fitted intervals †; the simulated values in the pre-registered run agree within 0.03 (largest difference 0.025, location +0.75 SD with 40). Simulated powers have Monte Carlo standard errors of at most 0.013 (main text, Section 4.1). Averaged over all unacceptable settings with 40 local individuals, power was 0.62 for the z-score test, 0.57 for the conformalized z-score test, 0.58 for the transport likelihood-ratio test with a Monte Carlo reference, 0.53 for the conformal rank test, 0.52 for the exceedance count and 0.29 for the e-process; with a misspecified (normal) source model the z-score test reached 0.78 and the conformal rank test 0.65. The pre-registered hypothesis that the conformal rank test would be the most powerful was not supported. No test was uniformly best: the rank test was strongest for location shifts, and the z-score test and the exceedance count for scale shifts and contamination. Transfers just past the tolerance were missed by every test with up to 80 individuals, as Proposition 1 predicts.

![Simulated power by shift type and number of local reference individuals for each pre-registered test.](figures/fig1_power_M1_shash.png)

*Figure S1. Simulated power by shift type and number of local reference individuals, correctly specified source model, no age shift. Dashed gray: the most powerful test against that specific shift with the source model known (a per-shift benchmark, not the bound of Proposition 1). Squares: the single-stage CLSI rule at 20. Tail proportions in panel titles use the true source quantiles. Panel labels use the pre-registration's test codes (key below).*

## Key to the pre-registration's test codes (Figure S1)

| Code | Test |
|---|---|
| T1 | conformal rank test (Anderson–Darling) |
| T1z | conformalized z-score test |
| T2 | plug-in centile test |
| T3 | z-score test |
| T5b | exceedance count (size 0.05, both tails pooled) |
| T6 | conformal e-process |
| T8, T8b, T8c | likelihood-ratio, transport and heteroscedastic likelihood-ratio tests |
