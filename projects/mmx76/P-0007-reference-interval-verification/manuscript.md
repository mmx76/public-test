---
title: "Verifying a transferred reference interval requires hundreds of local reference individuals"
subtitle: "Running head: Verifying transferred reference intervals"
date: last-modified
bibliography: references.bib
link-citations: true
number-sections: true
format:
  docx: default
  html:
    toc: true
    embed-resources: true
---

**Status: AI-written draft, ported from draft v0.7 of the authors' private repository on 2026-12-21, with its applied section removed (see README.md). Not yet proofread by a person.**

# Summary {.unnumbered}

Reference intervals, the range expected to contain the central 95% of healthy individuals, are often established in one population and then transferred to another laboratory, scanner or clinic. Before using a transferred interval, laboratory guidelines recommend checking it on about 20 local reference individuals and accepting it if no more than 2 fall outside. However, it is unclear how much such a check can show. We ask how many local reference individuals any test needs to detect, or to rule out, an unacceptable increase in the proportion of healthy individuals who fall outside the interval. Against the hardest such increase, the best possible test counts the local individuals in the affected tail. When the tolerance is twice a 2.5% tail, no test reaches 80% power with fewer than 336 local reference individuals, and no test can confirm with 80% probability that even one tail of a correctly transferred interval is acceptable with fewer than 359. Confirming both tails with exact binomial confidence bounds needs about 480 to 550. The two-stage rule in the laboratory guideline has a false rejection rate below 1% and, against the hardest unacceptable increase, rejects about 4.5% of the time, close to the best achievable at that error rate. In simulations, large failures, such as a 50% increase in the spread of the measurement, were detected with about 40 local individuals, whereas smaller failures were not. Verification with tens of local reference individuals screens for gross failure but cannot confirm that a transferred reference interval is acceptable.

**Keywords:** Binomial test; Brain charts; Equivalence testing; Laboratory medicine; Minimax lower bound; Reference intervals; Sample size; Transference.

# Introduction {#sec-intro}

Reference intervals are the most widely used tool for deciding whether a measurement is unusual. A laboratory reports a blood value against the interval expected to contain the central 95% of healthy individuals, a pediatrician plots height on a growth chart, and a radiology report gives brain volumes as percentiles of a normative population, often through commercial software [@fountain-zaragoza_validity_2023]. In each case an individual is flagged when their value falls outside the interval. The proportion of healthy individuals flagged is the false-positive rate of the interval, and the interval is useful only if that rate is close to its nominal 5%.

Reference intervals are expensive to establish, so most are transferred. A laboratory adopts an interval published by a manufacturer or another laboratory, and a clinic applies a growth chart or brain chart built from a large consortium [@bethlehem_brain_2022; @rutherford_charting_2022; @ge_normative_2024]. However, a transferred interval can be wrong for the new setting. Analytical methods, instruments and populations differ, and in neuroimaging, scanners, acquisition protocols and processing pipelines shift brain measurements. Hierarchical models address this by estimating site effects from local healthy individuals [@bayer_accommodating_2022], and recalibration methods adjust an interval to a small local sample [@chen_calibration_2026].

Laboratory medicine instead asks the receiving laboratory to verify the transferred interval. The CLSI EP28-A3c guideline recommends testing 20 local reference individuals, selected and screened in the same way as in the original study, and accepting the interval if no more than 2 fall outside it [@clinical_and_laboratory_standards_institute_defining_2008; @ozarda_verification_2019]. If 3 or 4 fall outside, a second group of 20 is tested and the interval is accepted if no more than 2 of these fall outside. Otherwise the laboratory should review its methods and population and consider establishing its own interval. The guideline also allows a validation with a large number of local reference individuals (for example 60, but fewer than 120), which routine laboratories generally do not prefer, and establishing a new interval nonparametrically from at least 120 [@clinical_and_laboratory_standards_institute_defining_2008; @ozarda_verification_2019]; our bounds show what each of these sizes can and cannot establish. The 20-individual rule is simple and widely used. To our knowledge, no study has asked how much a verification of this size can tell a laboratory about the false-positive rate of the interval it adopts, or how many local reference individuals a better test would need.

Here, we define an unacceptable transfer as one in which the proportion of local healthy individuals below or above the interval reaches a tolerance, for example twice the nominal 2.5%. Detection tests the null hypothesis that the transfer is correct (neither proportion above nominal); confirmation tests the null hypothesis that it is unacceptable (either proportion at or above the tolerance), so that rejecting it is evidence the interval can be used. Using a standard two-point argument, we show that against the hardest unacceptable transfer, the most powerful test of any kind counts the local individuals in the affected tail, and that it needs 336 local reference individuals for 80% power. Confirming that a transfer is acceptable is harder still: no test can confirm even one tail of a correctly transferred interval with 80% probability using fewer than 359 individuals, and confirming both tails with exact confidence bounds needs about 480 to 550. We then give the operating characteristics of the CLSI two-stage rule, and compare it with a binomial test and with a test of the full distribution in simulation. Contrary to our expectations, the CLSI rule is close to the best achievable at its sample size and error rate; the limitation is the sample size itself. In simulation, large failures were detected with about 40 local individuals, but tests that passed could not confirm that an interval was acceptable.

# Reference intervals and verification {#sec-setting}

## Setting {#sec-setting-def}

A reference interval $[L(x), U(x)]$ has been established in a source population $P$ and is intended to contain the central $1 - 2\tau$ of healthy individuals with covariates $x$, such as age and sex. For the usual 95% interval, $\tau = 0.025$. The interval may come from nonparametric percentiles, a parametric model or a brain chart; for our purposes it is fixed, that is, not estimated from the local data. A receiving site draws $n$ independent healthy reference individuals $(X, Y)$ from its own population, which we denote $Q$. The quantities of interest are the proportions of local healthy individuals below and above the interval,

$$
\pi_{\mathrm{lo}} = Q\{Y < L(X)\}, \qquad \pi_{\mathrm{hi}} = Q\{Y > U(X)\}.
$$ {#eq-tails}

These are the false-positive rates of the low and high flags at the receiving site. The interval transfers correctly if $\pi_{\mathrm{lo}} = \pi_{\mathrm{hi}} = \tau$.

**Definition 1 (unacceptable transfer).** For a tolerance $h > \tau$ (the equivalence margin, in the terms of equivalence testing), the transfer is unacceptable if $\pi_{\mathrm{lo}} \geq h$ or $\pi_{\mathrm{hi}} \geq h$.

Our default is $h = 0.05$, so that a transfer is unacceptable if the false-positive rate of either flag has at least doubled. When only one flag is used clinically, as for low brain volume, the definition applies to that tail only.

Verification can answer two different questions, with different null hypotheses.

* **Detection.** Is either false-positive rate above nominal? The null hypothesis is $H_0: \pi_{\mathrm{lo}} \leq \tau$ and $\pi_{\mathrm{hi}} \leq \tau$. A useful test should have high power whenever the transfer is unacceptable; rates between $\tau$ and $h$ form an indifference zone in which rejection is neither required nor an error. The CLSI rule answers this question.
* **Confirmation.** Is the transfer acceptable? The null hypothesis is $H_0: \pi_{\mathrm{lo}} \geq h$ or $\pi_{\mathrm{hi}} \geq h$, and rejecting it confirms that both false-positive rates are below the tolerance. This is the claim a laboratory makes when it adopts the interval.

Under detection, passing the test does not show that the interval is acceptable. Confirmation is the corresponding equivalence test.

## Verification tests {#sec-tests}

We consider one primary test and two established comparators, each applied to $n$ local reference individuals.

**Binomial exceedance test (primary).** Let $K_{\mathrm{lo}}$ and $K_{\mathrm{hi}}$ be the numbers of local individuals below and above the interval. Under correct transfer each is binomial with $n$ trials and probability $\tau$. For detection, the test rejects when either count is at least $c$, the smallest value with $P(K \geq c) \leq \alpha/2$ for a binomial $K$ with probability $\tau$; by the Bonferroni inequality its level is at most $\alpha$. When only one flag is used, the test is applied to that tail at level $\alpha$. For confirmation, we compute one-sided 95% Clopper–Pearson upper confidence bounds [@clopper_use_1934] for $\pi_{\mathrm{lo}}$ and $\pi_{\mathrm{hi}}$ and confirm the transfer if both are below $h$. Because the confirmation null hypothesis is a union of two one-sided hypotheses, this intersection–union test has level 0.05 without a multiplicity correction [@casellaStatisticalInference2002].

**CLSI two-stage rule.** As described in @sec-intro: accept if at most 2 of 20 fall outside; if 3 or 4 fall outside, accept if at most 2 of a second 20 fall outside; reject otherwise. The guideline counts values outside the 95% interval without distinguishing the two tails. We also report the single-stage version (reject if 3 or more of 20 fall outside), which several later recommendations use [@ozarda_verification_2019].

**z-score test.** If the interval comes from a model of the full distribution, such as a brain chart, each local value can be converted to a z-score, $z = \Phi^{-1}\{F(Y \mid X)\}$, where $F$ is the model's conditional distribution function and $\Phi$ the standard normal distribution function. The test combines a one-sample t-test of the mean and a $\chi^2$ test of the variance of the z-scores, each at level $\alpha/2$. Its null hypothesis is that the z-scores have mean 0 and variance 1. This is neither necessary nor sufficient for correct transfer of the interval: a change in skewness can move a tail rate without changing the mean or variance, and a shift with unchanged tail rates can change them. It is therefore not a level-$\alpha$ test of the detection null hypothesis, but it is the test a user of a brain chart would naturally apply.

# How many local reference individuals any test needs {#sec-bounds}

## Detection {#sec-detection}

The hardest unacceptable transfer changes the proportion of individuals in one tail and nothing else. We state the result for the upper tail; the lower tail is symmetric.

**Proposition 1 (hardest unacceptable transfer).** Suppose the interval is fixed, the $n$ local individuals are independent and identically distributed, and the interval is exactly calibrated in the source population, so that $T = \{(x, y) : y > U(x)\}$ has $P(T) = \tau$ and $P\{Y < L(X)\} \leq \tau$. Let $Q^{*} = h\, P(\cdot \mid T) + (1 - h)\, P(\cdot \mid T^{c})$, the population that draws from $T$ with probability $h$ and otherwise from the rest of the source population. Then

(i) the transfer to $Q^{*}$ is unacceptable, and every level-$\alpha$ test of the detection null hypothesis has power at $Q^{*}$ no greater than $\beta_n$, the power at probability $h$ of the most powerful level-$\alpha$ (randomized) test of a binomial probability $\tau$ against $h$ with $n$ trials;

(ii) if only the upper flag is used, the randomized binomial test of $K_{\mathrm{hi}}$ at level $\alpha$ has power at least $\beta_n$ against every unacceptable transfer, so $\beta_n$ is the best achievable worst-case power. When both flags are used, $\beta_n$ is an upper bound.

*Proof.* (i) $Q^{*}(T) = h$, so the transfer is unacceptable. $P$ satisfies the detection null hypothesis, so any level-$\alpha$ test of it is a level-$\alpha$ test of $P$ against $Q^{*}$. The likelihood ratio of $Q^{*}$ to $P$ equals $h/\tau$ on $T$ and $(1 - h)/(1 - \tau)$ on $T^{c}$, so for $n$ independent individuals it is an increasing function of $K_{\mathrm{hi}}$, which is binomial with probability $\tau$ under $P$ and $h$ under $Q^{*}$. By the Neyman–Pearson lemma [@casellaStatisticalInference2002], the most powerful level-$\alpha$ test of $P$ against $Q^{*}$ rejects for large $K_{\mathrm{hi}}$, with randomization at the boundary, and its power is $\beta_n$. If the test also uses data from the source population, those data have the same distribution under both hypotheses and the likelihood ratio is unchanged. (ii) The test has level $\alpha$ whenever $\pi_{\mathrm{hi}} \leq \tau$, and its power is nondecreasing in $\pi_{\mathrm{hi}}$, so it is at least $\beta_n$ whenever $\pi_{\mathrm{hi}} \geq h$. $\square$

The argument is the standard two-point reduction; its value here is that the least favourable alternative is a clinically meaningful transfer and that the resulting numbers are directly interpretable. The bound applies to every detection test, including tests that use more than the counts, such as the z-score test, provided they have level $\alpha$. For the default $\tau = 0.025$ and $h = 0.05$, the best possible power is 0.13, 0.17, 0.24, 0.37 and 0.41 with 10, 20, 40, 80 and 100 local reference individuals, and it reaches 80% at 336 (@fig-bound a). Our two-tail binomial test spends $\alpha/2$ on each tail and does not randomize, so it needs between 426 and 470 individuals for 80% power at $Q^{*}$.

The hardest transfer is much harder than the shifts usually used in power calculations. If the local z-scores are normal with mean $\delta$ or standard deviation $s$, the unacceptable shifts closest to correct transfer are $\delta = 0.315$ and $s = 1.192$, and the most powerful tests against them need 63 and 98 local individuals for 80% power (a one-sided z-test, and a one-sided chi-squared test of variance with the mean known; 99 with the mean estimated) (@fig-bound a). A power calculation for a location or scale shift therefore understates the required sample size by a factor of about 3.5 to 5.

## Confirmation {#sec-confirmation}

**Proposition 2 (confirmation).** Under the assumptions of Proposition 1, with $\tau = 0.025$ and $h = 0.05$,

(i) every level-0.05 test of the confirmation null hypothesis confirms a correctly transferred interval with probability less than 0.80 when $n < 359$, even if only one tail is confirmed;

(ii) the intersection–union Clopper–Pearson test of @sec-tests confirms a correctly transferred interval with probability 0.19, 0.44, 0.63, 0.76 and 0.85 with 200, 300, 400, 500 and 600 local reference individuals. This probability first reaches 0.80 at $n = 482$ and stays above 0.80 for all $n \geq 554$ (@fig-bound b). For one tail alone it first reaches 0.80 at 361 and stays above from 434. If no local individual falls outside the interval, confirmation is possible only from $n = 59$.

*Proof.* (i) Let $Q_h = h\, P(\cdot \mid T) + (1 - h)\, P(\cdot \mid T^{c})$, which lies in the confirmation null hypothesis. Any level-0.05 confirmation test is a level-0.05 test of $Q_h$ against $P$. As in Proposition 1, the likelihood ratio depends only on $K_{\mathrm{hi}}$, so the most powerful such test rejects for small $K_{\mathrm{hi}}$, and its power under $P$ is computed exactly from the binomial distribution; it is increasing in $n$ and first reaches 0.80 at 359. (ii) Under correct transfer, $(K_{\mathrm{lo}}, K_{\mathrm{hi}})$ is multinomial with probabilities 0.025, 0.025 and 0.95. The transfer is confirmed when both counts are at most the largest $k$ whose 95% Clopper–Pearson upper bound is below 0.05, and the probabilities follow exactly. With $k = 0$ the bound is $1 - 0.05^{1/n}$, which is below 0.05 only for $n \geq 59$. $\square$

The probability of confirmation in (ii) is not monotone in $n$, because the largest acceptable count increases in steps, so we report both the first $n$ at which it reaches 0.80 and the $n$ beyond which it never falls below. Confirmation is easier when the interval is too wide for the receiving site, because then fewer individuals than nominal fall outside. That case is acceptable for false positives but not for clinical use, since a too-wide interval misses true abnormality. We return to it in @sec-sim-results.

## Other tail levels and tolerances {#sec-thresholds}

@tbl-thresholds gives both bounds for other tail levels and tolerances. Only a tripled 5% tail can be detected or confirmed with fewer than 100 local reference individuals.

: **Local reference individuals needed to verify a transferred reference interval.** Detection is the smallest $n$ for which the best level-0.05 test reaches 80% power against the hardest unacceptable transfer (Proposition 1), and best power is that test's power with 20, 40 and 100 individuals. Confirmation, best test, is the smallest $n$ for which any level-0.05 test can confirm one tail of a correctly transferred interval with probability 0.80 (Proposition 2(i)). The Clopper–Pearson columns give the first $n$ at which the intersection–union test of @sec-tests confirms with probability 0.80 and, in brackets, the $n$ from which it stays at or above 0.80. The last column is the detection requirement within normal location shifts of the z-scores, for comparison. {#tbl-thresholds}

| Tail (each side) | Tolerance | Detection | Best power (20 / 40 / 100) | Confirmation, best test (one tail) | Clopper–Pearson, one tail | Clopper–Pearson, both tails | Location shift only |
|---|---|---|---|---|---|---|---|
| 1% | 2% | 849 | 0.11 / 0.16 / 0.24 | 930 | 969 (1,091) | 1,271 (1,390) | 84 |
| 1% | 3% | 262 | 0.19 / 0.29 / 0.47 | 299 | 303 (392) | 392 (478) | 32 |
| 2.5% | 3.75% | 1,165 | 0.10 / 0.13 / 0.20 | 1,217 | 1,232 (1,353) | 1,652 (1,770) | 192 |
| 2.5% | 5% | 336 | 0.17 / 0.24 / 0.41 | 359 | 361 (434) | 482 (554) | 63 |
| 2.5% | 7.5% | 104 | 0.32 / 0.48 / 0.79 | 117 | 120 (138) | 155 (173) | 23 |
| 5% | 10% | 164 | 0.24 / 0.38 / 0.63 | 175 | 179 (203) | 239 (263) | 47 |
| 5% | 15% | 50 | 0.49 / 0.74 / 0.96 | 57 | 59 (68) | 76 (85) | 17 |

![**Best possible detection power and probability of confirming a correct transfer, for a 2.5% tail and a tolerance of 5%.** (a) Power of the most powerful level-0.05 test against the hardest unacceptable transfer (solid), and against the closest unacceptable normal location shift (dashed) and scale increase (dotted) of the z-scores. The vertical line marks 336 local reference individuals. (b) Probability that a correctly transferred interval is confirmed by the Clopper–Pearson intersection–union test for both tails (solid) or one tail (dashed), and by the best possible level-0.05 test for one tail (dotted). The gray line marks 0.80. Horizontal axes use a log scale.](figures/fig-bound.png){#fig-bound width="100%" fig-alt="Two line plots against the number of local reference individuals on a log scale. Left: the best possible power against the hardest transfer rises slowly and reaches 0.8 at 336, while the location and scale curves reach 0.8 at 63 and 98. Right: the probability of confirming a correct transfer is zero below 59, rises in a sawtooth pattern, and reaches 0.8 between about 480 and 550 for both tails; the best possible one-tail test reaches 0.8 at 359."}

## The CLSI rule {#sec-clsi}

The operating characteristics of the CLSI rule follow directly from the binomial distribution of the number outside the interval. Under correct transfer (5% outside), the two-stage rule rejects with probability 0.008 and uses 21.5 individuals on average; the single-stage rule rejects with probability 0.076. Against the hardest unacceptable transfer of Proposition 1, 7.4% of individuals fall outside, and the two-stage rule rejects with probability 0.045, compared with 0.18 for the single-stage rule. At matched false rejection rates, the best possible test with 20 individuals has power 0.05 at level 0.008 and 0.23 at level 0.076. The two-stage rule therefore attains about 90% of the power of the best test with 20 individuals at its error rate (about 85% at its average sample size of 23 under the hardest transfer), and the single-stage rule about 80%. The two-stage rule trades power for a low false rejection rate, which suits a laboratory that wants to avoid establishing its own interval unnecessarily, but neither version has useful power against an interval whose false-positive rate has doubled.

# Numerical study {#sec-simulation}

## Design {#sec-sim-design}

The source population was a sinh-arcsinh distribution whose location and log scale depended on age through B-splines and on sex [@rigby_generalized_2005]. We fit the model by maximum likelihood 50 times, each time to 3,000 newly simulated individuals (a further 1,000 were held out for the calibration-based tests of Supplementary Section S2), and took each fit's 2.5th and 97.5th centiles as a reference interval; we call these the 50 fits. Receiving sites differed from the source population by a location shift of 0.25 or 0.5 standard deviations, a scale factor of 1.25 or 1.5, a change in skewness, or 10% contamination from a wider distribution. For each shift we computed the proportions of local individuals below and above each fitted interval by Monte Carlo with 200,000 draws per fit (10 million in all) and averaged them over the 50 fits. The power of the binomial test and the CLSI rule then follows exactly from the multinomial distribution of the two counts at these proportions; averaging the exact power over fits instead changes it by at most 0.006. For the z-score test we drew 40 simulated sites of size 10, 20, 40 and 80 per fit, giving 2,000 simulated sites per setting. Ranges in brackets below are 95% Monte Carlo intervals: for the count-based tests from the spread of the exact power across the 50 fitted intervals, and for the z-score test from a cluster bootstrap over the 50 fits, because the 40 sites of one fit share its fitted interval. The simulation design was pre-registered for a broader comparison of verification tests; results for all pre-registered tests are in Supplementary Section S2.

## Results {#sec-sim-results}

**False rejections stayed near or below the nominal level.** For a perfectly calibrated interval, the exact size of the binomial test is 0.049, 0.026, 0.035 and 0.030 with 10, 20, 40 and 80 individuals (target 0.05); the discreteness of the counts makes it conservative. Averaged over the 50 fitted intervals, whose own estimation error moves the local tail rates, the binomial test rejected samples from the source population with probability 0.029 (0.027 to 0.030), 0.040 (0.037 to 0.042) and 0.037 (0.034 to 0.040) with 20, 40 and 80 individuals, and the CLSI two-stage rule with 0.010 (0.009 to 0.011) (at the averaged tail rates, as for the shifts below: 0.028, 0.039, 0.035 and 0.009). The z-score test rejected 0.054 (0.046 to 0.063), 0.054 (0.045 to 0.063), 0.056 (0.046 to 0.067) and 0.057 (0.047 to 0.068) of such samples with 10, 20, 40 and 80 individuals: slightly above 0.05 at every size, although each interval includes 0.05, consistent with a small excess from the fitted chart's own error.

**Transfers near the tolerance are missed by every test.** A location shift of 0.25 standard deviations raised the proportion above the interval to 5.5%, just over the tolerance. With 80 local individuals, the binomial test detected it with probability 0.27 (0.26 to 0.29) and the z-score test with 0.55 (0.52 to 0.57) (@fig-power a). A change in skewness with 5.6% above the interval was detected with probability 0.29 (0.28 to 0.30) by the binomial test and 0.15 (0.13 to 0.17) by the z-score test (@fig-power e), because it changes the tail without much change in mean or variance.

**Large failures are detected with about 40 individuals.** When a tail rate exceeded about 10%, for example a scale factor of 1.5 (9.1% below and 11.9% above), the binomial test had power 0.87 (0.87 to 0.88) and the z-score test 0.96 (0.95 to 0.96) with 40 individuals, and the CLSI two-stage rule had power 0.75 (0.74 to 0.76) with 28 individuals on average (@fig-power d).

**The z-score test detects shifts that do not change the tail rates.** For location shifts, the z-score test was more powerful than the binomial test (0.82, 0.81 to 0.84, against 0.59, 0.57 to 0.61, for a shift of 0.5 standard deviations with 40 individuals), because it uses the whole distribution. For contamination the two were similar (z-score test 0.61, 0.59 to 0.63; binomial test 0.61, 0.60 to 0.61). The z-score test also rejected transfers that were not unacceptable: for a scale factor of 0.8, which halves both tail rates, it rejected 35% (33% to 37%) of samples of 40 (Supplementary Section S2). Such an interval is too wide, which costs sensitivity but not false positives.

![**Probability that each verification test rejects the transferred interval, by type of shift and number of local reference individuals.** Correctly specified source model; level 0.05. Panel titles give the proportions of local healthy individuals below and above the 95% interval; every setting shown is an unacceptable transfer. (a) Location shift of 0.25 standard deviations. (b) Location shift of 0.5. (c) Scale factor 1.25. (d) Scale factor 1.5. (e) Change in skewness. (f) 10% contamination. The binomial exceedance test and the CLSI two-stage rule are computed exactly; the CLSI rule is plotted at its average sample size. The z-score test is estimated from 2,000 simulated sites per point, with 95% cluster-bootstrap intervals over the 50 fits, from the committed Monte Carlo rerun (`mc_check/`; the values quoted in the text are the original run's, each within 3 standard errors of these). The gray line marks 80% power.](figures/fig-power.png){#fig-power width="100%" fig-alt="Six panels of rejection probability against the number of local reference individuals for the binomial exceedance test and the z-score test, with the CLSI two-stage rule as a single point. Near-tolerance shifts stay below 0.6 power at 80 individuals; large shifts exceed 0.8 by 40 to 80 individuals."}

# Discussion {#sec-discussion}

We have shown that verifying a transferred reference interval with tens of local reference individuals cannot confirm that its false-positive rate is acceptable. Against the hardest unacceptable transfer, the best test counts the local individuals in the affected tail, and with a tolerance of twice a 2.5% tail it needs 336 individuals for 80% power. No test can confirm even one tail of a correct interval with 80% probability using fewer than 359, and the exact confidence-bound test needs about 480 to 550 for both tails. These bounds hold for any test and any fixed reference interval, whether it comes from a laboratory, a growth chart or a brain chart.

Our results support the CLSI procedure as a screen. The two-stage rule attains most of the power achievable at its sample size and error rate, and in simulation the count-based tests detected large failures, such as a 50% increase in spread, with about 40 local individuals. However, a laboratory that passes the rule learns little about the interval's false-positive rate, and should not describe the pass as evidence that the interval is correct. Reporting the Clopper–Pearson upper bound on each tail rate alongside the result makes this explicit.

There are several limitations. First, Proposition 1 is a worst case, and it is attained only when a single flag is used; with two flags the achievable worst-case power is somewhat lower. Specific types of shift are easier to detect. Second, the bounds assume a fixed interval that is exactly calibrated in the source population. An interval estimated from a modest source sample has its own error, which adds to the local uncertainty. Third, our definition of an unacceptable transfer counts only false positives. An interval that is too wide misses true abnormality, and the z-score test rejected such intervals in simulation; a definition that includes sensitivity would need its own sample-size analysis. Fourth, this version has no applied example, so it does not show how large transfer failures are in practice; the bounds themselves hold for any fixed interval. Fifth, we assumed that local reference individuals are screened in the same way as in the source study, as the CLSI guideline requires. In practice clinics often rely on clinically normal scans, which may include undetected abnormality. We did not study recalibration, which adjusts the interval to the local sample instead of testing it [@chen_calibration_2026; @bayer_accommodating_2022].

Altogether, we recommend that laboratories and clinics treat a passed verification as a screen for gross failure, report the upper confidence bound on each tail rate, and plan on several hundred local reference individuals if they need to confirm that a transferred interval is acceptable.

# Software {#sec-software}

Python code that reproduces every number, table and figure is in the `code/` folder beside this manuscript. It uses simulated data only; see `README.md`.

# Supplementary material {.unnumbered}

Supplementary material is in `supplement.md` beside this manuscript. Section S1 gives the lower bound on the expected sample size of sequential tests. Section S2 reports error rates and power for every test in the pre-registered simulation, including the conformal rank test, the likelihood-ratio tests and the misspecified-model and covariate-shift settings.

# Funding {.unnumbered}

[To be added.]

# Acknowledgments {.unnumbered}

Analyses, simulations and this draft were written by AI agents (Claude, Anthropic) at the request of Andrew A. Chen. No person has yet proofread this version.

# References {.unnumbered}

::: {#refs}
:::
