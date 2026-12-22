# Carrying e-values across studies when the group or the hypothesis changes

**Working note, not a pre-registration and not a manuscript.** Theory, made-up data and a literature search only. No dataset was opened.

**Background only (added 2026-12-22).** The work is now an applied study that uses e-values as an existing tool, and claims no new theory. The plan is on the branch `plan-evidence-shift`. Where sections 1 and 8 talk of a methods paper, that is out of date.

Bears on: [P-0011](../../../priorities/P-0011.md), "How should existing studies be incorporated into the design of future studies?"

Written by: AI (drafted by Claude for the account that owns this folder). No person has checked the proofs yet.

Every number below comes from `check_theory.py`.

## 1. The short answer

**A changed group or hypothesis doesn't make e-values invalid. It changes what the multiplied evidence is about.** The product tests whether *every* study's null is true. A large product says at least one is false, not that the current one is. Read as evidence about the current study, it can be badly wrong.

**It can be fixed.** Each study shares its e-value for every possible effect, not only for zero. A later team states how far the effect may have moved, and keeps only the evidence that survives the worst case.

**Is there a paper?** Probably a short one, but not in the fix itself, which follows in a few lines from published rules. What we did not find published is what comes after it: how fast old evidence expires, and whether real studies change slowly enough for any to survive.

| Proposed fix | Does it hold? | Already published? |
|---|---|---|
| 1. Use the past only to choose the bet | Yes | Yes |
| 2. Carry evidence with an allowance for change | Yes | The rule it uses, yes. A version without e-values, yes. This use, not found |
| 3. Share the whole curve | Yes | Yes |
| 4. Average over all studies, unshared ones as 0 | **Only if the number of studies was fixed beforehand.** Section 6 repairs it | The parts, yes. This use, not found |

## 2. Setup

Studies come one after another. Study k has an effect θₖ, which may differ between studies because the group, the adjustment or the outcome changed. Study k shares a curve Eₖ(t), its evidence against "the effect is t". The curve is fixed before study k's data are seen, though it may use everything from earlier studies, and

$$
\mathbb{E}\left[E_k(\theta_k) \mid \text{all earlier studies}\right] \le 1 .
$$

"All earlier studies" includes ones nobody shared. If a study has unknowns besides its effect, such as a variance, the curve has to be valid whatever they are.

A **question** is a set H of possible effects (t₁, ..., t_K). "The current effect is zero, and no earlier effect was more than d away from it" is one.

## 3. The fix, and why it holds

**Result 1.** For any question H, let

$$
E(H) = \inf_{t \in H} \prod_{k=1}^{K} E_k(t_k) .
$$

The chance that E(H) ever reaches 1/α, for any true question H and after any number of studies, is at most α.

*Proof.* Let M_K be the product at the true effects. By the condition above it is a nonnegative supermartingale that starts at 1, so by Ville's inequality it ever reaches 1/α with probability at most α. If H is true, the true effects are in H, so E(H) ≤ M_K. This holds for all true questions at once. ∎

Three things follow.

- **The allowance works.** For the question above, E(H) is the current study's evidence against zero, times each earlier study's smallest value within d of zero.
- **One 5% covers every question.** The question can change after each study, or be thought of afterwards, with no correction. Different earlier studies can have different allowances.
- **The allowance needn't be known.** E(H) can only fall as d grows. Let D be the largest d at which it still reaches 1/α. If the current effect is really zero, then with probability at least 1 − α some earlier effect was more than D away. So a team can report: "this holds unless the effect moved by more than D."

What it looks like when the current effect is zero, the earlier effect was a standard errors from zero, and the threshold is 20:

| Earlier effect a | Multiplied as is, wrongly rejects | With an allowance of a |
|---|---|---|
| 0 | 0.3% | 0.3% |
| 1 | 1.5% | 0.2% |
| 2 | 11% | 0.2% |
| 3.24 (90% power) | 48% | 0.2% |
| 5 | 96% | 0.2% |

**An allowance that is too small fails quietly.** With a true shift of 3.24, an allowance of 2 wrongly rejects 2.6% of the time and an allowance of 1 does so 16% of the time.

In a made-up run of twelve studies whose effect fades to zero, asking after each one whether the effect is zero *now* goes wrong 85% of the time if evidence is multiplied as is, and 0.01% of the time with the allowance. That is far below 5%, so the method is cautious, and section 5 shows what the caution costs.

## 4. The price: evidence expires

Take normal estimates with known standard errors sₖ, designs fixed in advance, and true effects aₖ. Let H be a closed convex set of effects.

**Result 2.** No e-value that is valid for H can have expected log evidence above

$$
\min_{t \in H} \sum_k \frac{(a_k - t_k)^2}{2 s_k^2},
$$

and one reaches it.

*Proof.* For any t in H, expected log evidence is at most the Kullback-Leibler divergence from the truth to t, by Jensen's inequality. That gives the bound. Let t\* be the minimiser and use the likelihood ratio of a against t\*. Its expected value when the effects are t is exp(Σ (aₖ − t\*ₖ)(tₖ − t\*ₖ)/sₖ²). The exponent is at most 0 for every t in the convex set H, because t\* is the projection of a onto it. So the ratio is valid, and it reaches the bound. ∎

This is a standard type of argument (reverse information projection). The consequences are what matter here.

**With no limit on change, the past adds nothing.** The minimum is then the current study alone, however large the earlier ones were.

**An earlier study helps only if its effect is larger than the allowance.** Its most possible contribution is (a − d)²/(2s²), or zero if a ≤ d. As a share of what it would add if nothing could change:

| Allowance as a share of the effect | Evidence kept |
|---|---|
| 0 | 100% |
| 10% | 81% |
| 25% | 56% |
| 50% | 25% |
| 75% | 6% |
| 100% | 0% |

**If change builds up, evidence has a horizon.** Suppose the effect can move by up to b from each study to the next. A study a/b or more steps back adds nothing. All the earlier studies put together, however many there are, are worth only this many studies like the current one:

| Change per study, as a share of the effect | Oldest study that still helps | All earlier studies together are worth |
|---|---|---|
| 5% | 19 back | 6.2 studies |
| 10% | 9 back | 2.9 |
| 20% | 4 back | 1.2 |
| 50% | 1 back | 0.25 |

**A new adjustment may need no allowance.** Suppose the group stays the same and only the covariates change. If the current study estimates both the old coefficient and the new one, it measures the change itself. The old coefficient is then the unknown shared by both studies, and Result 1 applies to the pair. With a large earlier study and correlation r between the two estimates, evidence on the new coefficient grows by 1/(1 − r²): 2.8 times at r = 0.8 and 5.3 times at r = 0.9. The size of this gain is known from work on combining models with different covariates. It assumes that the old coefficient really is the same in both studies.

## 5. When not to use e-values

For **one planned next study, a fixed design and an allowance known in advance**, a bias-corrected z test is better, and tests of that kind exist already (Tamano and Kimura 2026). Power, one-sided 5%, both studies with the same true effect, in standard errors:

| Effect | Allowance | Current study alone, z test | Current study alone, e-value | E-value with allowance | Bias-corrected z test |
|---|---|---|---|---|---|
| 2 | 0 | 64% | 31% | 64% | 88% |
| 2 | 0.5 | 64% | 31% | 52% | 80% |
| 2 | 1 | 64% | 31% | 41% | 72% |
| 2.5 | 0 | 80% | 52% | 82% | 97% |
| 2.5 | 0.625 | 80% | 52% | 73% | 93% |
| 2.5 | 1.25 | 80% | 52% | 63% | 87% |

Both borrowing methods were tuned to the true effect, their best case. With an allowance above zero, they did worse than an ordinary test that ignores the past.

What e-values buy instead is freedom: the number of studies can depend on results, and the question, the allowance and the error rate can all be chosen later. If a paper is written, it has to be about that situation.

## 6. Studies that nobody shared

**Multiplying only what was shared breaks the guarantee.** If only results with p < 0.05 are shared and no effect is real, the product reaches 20 in 3.5% of cases after 8 studies, 14% after 20 and 50% after 50.

**Averaging with zeros works only if the number of studies was fixed beforehand.** Counterexample: each study's e-value is 0 or 2 with equal chance. Stop if the first is 2, otherwise run one more. The average then has expected value ½ · 2 + ½ · ½ · 1 = 1.25, which is above 1. Fixed weights that sum to at most 1 over all possible studies, such as 1/(k(k+1)) for study k, repair this. But an average only says that some study's null is false.

**Result 3.** Before each study, set a share λₖ of the evidence to put at stake, and let Sₖ be 1 if study k was shared and 0 if not. Then

$$
E(H) = \inf_{t \in H} \prod_k \left(1 - \lambda_k + \lambda_k S_k E_k(t_k)\right)
$$

keeps the guarantee in Result 1, whatever decides which studies are shared.

*Proof.* Each factor is at most 1 − λₖ + λₖEₖ(tₖ), which at the true effect has expected value at most 1 given the past. The rest is the proof of Result 1. ∎

So an unshared study costs a known factor, 1 − λₖ, instead of wiping everything out. With eight studies of real effects, half at stake and only significant results shared, the median evidence was 10^11.6, against 10^13.8 with everything shared and multiplied.

It still needs a list of every study that was started. A registry gives that. Nothing here can detect a study nobody knows about.

## 7. What is already known

Papers were read as automated summaries of the full text, and long ones only in part, so check a passage at the source before relying on it. Quoted ideas are paraphrased. The search was targeted, not systematic.

**That the product tests only "no effect anywhere" is known.**
- Ter Schure J, Grünwald P (2022). ALL-IN meta-analysis. *F1000Research* 11:549, arXiv 2109.12141. Says the product tests a global null, and that a study with a different effect can cancel the others. Suggests grouping similar studies. Leaves intervals under heterogeneity as a major goal for future work.
- Sokolova A, Sokolov V (2026). E-values for adaptive clinical trials: anytime-valid monitoring in practice. arXiv 2602.06379. Warns that the null is rarely the same across studies when populations or endpoints change, and that multiplying is no automatic licence to pool. Gives no method for it.
- Rognon-Vael P, Rossell D (2026). The role of e-values in multiverse analysis. arXiv 2607.17596. Makes the same point about a large combined value.
- Ter Schure J, Grünwald P (2019). Accumulation bias in meta-analysis. arXiv 1905.13494. When studies are run or pooled because of earlier results, p-values break and likelihood ratios keep their bounds. *Abstract only.*

**The rule behind the fix is known.**
- Ramdas A et al. (2023). Game-theoretic statistics and safe anytime-valid inference. arXiv 2210.01948. For a composite null, take the smallest value over it.
- Koning NW (2026). The E-measure. arXiv 2604.20788. Builds a whole theory on that rule, for all hypotheses at once.
- Grünwald P (2023). The E-posterior. arXiv 2301.01335. Treats e-values as a function of the parameter. That is fix 3.
- Koobs S, Koning NW (2026). Equivalence testing with data-dependent and post-hoc equivalence margins. arXiv 2603.16213. Chooses a margin after seeing the data. The largest allowance D in section 3 is the same idea applied to change between studies.
- Zhao Q (2019). On sensitivity value of pair-matched observational studies. *J Am Stat Assoc* 114(526):713-722, arXiv 1702.03442. The same idea for hidden bias: the least confounding that would overturn a conclusion. *Abstract only.*
- De Heide R (2026). Dynamic e-closure for online hypotheses. arXiv 2608.09927. New hypotheses arriving over time. Finds that weights with a finite sum are forced, as in section 6.
- Vovk V, Wang R (2021). E-values: calibration, combination and applications. *Ann Stat* 49(3):1736-1754, arXiv 1912.06116. Averages and products.

**Borrowing with a limit on change is known, without e-values.**
- Tamano S, Kimura Y (2026). Error-controlled borrowing from external data using Wasserstein ambiguity sets. arXiv 2602.20503. The closest paper. A preset limit on the difference, a bias-corrected test, and a distance past which borrowing stops. One analysis at a fixed time, with the limit chosen in advance.
- Zou M, Ding P (2026). Bias-aware meta-analysis: beyond fixed-effect and random-effects meta-analyses. arXiv 2610.32183. Limits each study's bias, takes the worst case, and reports the largest bias at which a pooled result stays significant. That is the largest allowance D of section 3 for an ordinary meta-analysis, with bias counted in standard errors. No current study is singled out, and nothing is sequential.
- Kopp-Schneider A, Calderazzo S, Wiesenfarth M (2020). Power gains by using external information in clinical trials are typically not possible when requiring strict type I error control. *Biom J* 62(2):361-374, doi 10.1002/bimj.201800395. Section 4's "adds nothing" is the e-value counterpart.

**Using earlier data to choose the bet is known.**
- Basu A (2026). Cross-domain uncertainty quantification for selective prediction. arXiv 2603.08907. Starts a bet from a source domain's results and stays valid however different the target is. That is fix 1.
- Martin R (2024). Regularized e-processes. arXiv 2410.01427. Brings in prior knowledge, valid relative to that knowledge.

**Others are close to the same application.** A 2026 ERCIM News article (Arias, Ly, Meziu and Reyero Lobo) runs e-values over the Many Labs 2 replications, asking when each could have stopped. It reports preliminary work and describes no method for differences between sites.

**How much real effects vary has been measured, but against sampling noise and not against the effect.** The plan in section 8 lists that work. The closest is an atlas of NHANES associations across survey cycles (medRxiv 2025.06.05.25329055).

**What we did not find:** an allowance for change used to carry e-values through a sequence of studies; the horizon in section 4; the treatment of unshared studies in Result 3; or a measurement of how much evidence real changes leave. Not finding them is weaker than knowing they don't exist, and sections 3 and 6 are short enough that an expert may call them obvious. We didn't search systematically, didn't search in other languages, and didn't follow the citations of the closest papers forward.

## 8. What form the work should take

**A methods paper with a pre-registered test inside it.** The proofs and simulations have no result to protect, so pre-registering them would add nothing. The real-data part does, because its answer is unknown and could sink the idea.

Theory settles that the method is valid and what it costs. It can't say how far real effects move. So the question worth pre-registering is:

> When the group, the adjustment or the time changes, how far do effects move relative to their size, and how much earlier evidence survives?

If most effects move by half their size, three quarters of the evidence is gone, and the honest conclusion is that old evidence shouldn't be carried at all. That would be worth publishing too.

**Data: NHANES**, the ten surveys from 1999 to 2018. A draft plan is on the branch `plan-evidence-shift` of the same fork, in `projects/mmx76/P-0011-lasting-evidence/`. It uses blood counts, lipids, HbA1c and blood pressure, which the companion plan on the least a study must share doesn't use, so neither gives the other away. Many Labs 2 was the other candidate, but the group above is already working on it with e-values.

## 9. Still open

- Result 2 is for normal estimates and fixed designs. Result 1 needs neither.
- **The usual curve needs a known standard error.** With one estimated from few clusters, as in a survey, its expected value is infinite. In made-up surveys it averaged 58 where it must average at most 1, though it still reached 20 in only 0.8% of them. A curve built on the t distribution averaged 0.97 and is what the plan uses. It stays approximate when estimates aren't normal.
- An allowance has to be on one scale. Moving an outcome to a log scale needs a stated link between the two effects, not only a distance.
- If change is random and not bounded, with a known spread ω, the same argument caps one earlier study at a²/(2ω²), however large it is. An unknown spread has not been worked out.
