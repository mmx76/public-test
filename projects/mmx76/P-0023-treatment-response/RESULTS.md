# Results: Individual differences in treatment response across placebo-controlled trials

Question: [P-0023](../../../priorities/P-0023.md), "For which treatments can we show that people respond differently?"

Plan: [PREREGISTRATION.md](PREREGISTRATION.md), with one [amendment](AMENDMENT-2026-12-24.md). Both merged before any average or standard deviation (SD) was analyzed.

Contributor: mmx76

## In short

**The question.** If a drug helps some people much more than others, people on the drug can end up more spread out, or more alike, than people on placebo. We looked for drugs where that happens again and again.

*An example.* On placebo, blood pressure differs between people by an SD of 10 points. If everyone on the drug drops by exactly 5 points, the SD stays at 10. If it becomes 13 instead, in a trial large enough to rule out chance, the drug can't have done the same thing to everyone.

**What we did.** We compared the spread on drug and placebo in 2,735 trials from ClinicalTrials.gov. For 97 drugs with six or more trials, we asked whether the earlier and the later trials agree.

**What we found.**

- **The pattern did not repeat.** A drug with more spread in its earlier trials was no more likely to have it in its later ones. For physical measures alone, such as weight, the answer is still open.
- **No drug stood out** once we allowed for having looked at 97.
- **No psychiatric drug class or condition stood out either,** among the eight classes and nine conditions we could test.
- **Antipsychotics stay open.** The spread of symptoms was close to placebo, and too few trials posted weight gain to compare.

**What it means.** These trial summaries didn't point to any drug that needs matching to the person. That doesn't show that people respond alike, because equal spread can hide real differences. The surest way to find out is with data on each person, or by treating the same person more than once.

## The five predictions

The ratio is the spread on the drug divided by the spread on placebo, so 1 means no difference. A correlation of 0 means that earlier trials say nothing about later ones, and 1 means that they agree perfectly. The 95% interval is the range of values that fit the data.

| | Prediction | Found (95% interval) | Verdict |
|---|---|---|---|
| **H1** | The pattern repeats for the same drug | correlation −0.09 (−0.29 to 0.12), 97 drugs | **Contradicted** |
| **H2** | It repeats for physical measures, such as weight or blood pressure | correlation 0.22 (−0.08 to 0.48), 48 drugs | **Unclear** |
| **H3** | It goes beyond two simple rules: everyone drops by 10 points, say, or everyone drops by 10% | correlation 0.66, but only 8 drugs had enough trials and the plan asks for 10 | **No verdict** |
| **H4** | At least one less-studied psychiatric drug class differs from placebo | none of 8 | **Not shown** |
| **H5** | At least one less-studied psychiatric condition does | none of 9 | **Not shown** |

The plan fixed what the words mean.

- **Supported:** the correlation is above 0, beyond what chance would give. It is "possibly weak" if the interval goes below 0.2.
- **Contradicted:** not supported, and the whole interval lies below 0.2. So any agreement between earlier and later trials is weak at best.
- **Unclear:** neither. The question stays open, as it does for H2. So does H3, since 8 drugs say very little.

![Two panels of dots, one dot per drug, with the ratio in the earlier trials across and in the later trials up. In the real trials the dots form a round cloud around 1. In the made-up trials, where drugs differ, the cloud tilts upward.](results/figure-1.svg)

**Figure 1. Earlier trials of a drug didn't predict its later ones.** Each dot is one of 97 drugs. *Left:* the real trials. *Right:* a made-up study, added after the results, with the same numbers of trials and people, in which the typical drug changes the spread by 10%. Dots then lean from the lower left to the upper right (correlation 0.35). We made 501 such studies and show the middle one. Here and below, "typical" means that the SD across drugs is 10%, so about a third of drugs change more.

## The list of drugs is empty

No drug passed the plan's two conditions: a ratio clear of 1 after correcting for 97 drugs, and the same direction in earlier and later trials.

![Ratios for 97 drugs with their intervals, sorted from lowest to highest. Most intervals include 1. Seven drugs are highlighted: dexmedetomidine and metformin below 1, and mometasone, semaglutide, lubiprostone, deoxycholic acid and exenatide above 1.](results/figure-2.svg)

**Figure 2. Most drugs sit close to 1.** Dots are ratios and lines are 95% intervals. The seven blue drugs have an interval that leaves out 1 before the correction. About five would do so by luck alone.

The blue drugs are hints, not findings. Semaglutide is one example. Its ratio is 1.15 (1.05 to 1.26) over 15 trials, so people on it may differ more in the result than people on placebo. All ratios are in [`results/drugs.csv`](results/drugs.csv).

## Psychiatry

![Ratios for psychiatric drug classes and conditions with their intervals. All intervals for the tested classes and conditions include 1. Among those studied before, only autism leaves out 1, just below it.](results/figure-3.svg)

**Figure 3. No tested class or condition differs clearly from placebo.** Dots are ratios and lines are 95% intervals. Blue ones were tested. Gray ones have been studied this way before, so the plan only reports them. Opioid blockers and cannabinoids had fewer than six usable trials. The tables are [`results/classes.csv`](results/classes.csv) and [`results/conditions.csv`](results/conditions.csv), with the ratio for rating scales only, the ratio for trials that few people left early, and the check for the limits of each scale.

**How wide the lines are matters.** For post-traumatic stress disorder the ratio lies between 0.97 and 1.12, so a large difference in spread is unlikely. For opioid use disorder it runs from 0.73 to 1.19, which leaves the question open.

**Autism** had slightly less spread on the drug, 0.93 (0.858 to 0.997), so the interval only just leaves out 1. It wasn't a test. Without two choices that turned out wrong, the interval includes 1 (see below).

**Antipsychotics.** The human contributor expected these drugs to vary a lot from person to person. Our data can't confirm or rule that out.

- **Symptoms:** the ratio is 0.97 (0.92 to 1.01) in 46 trials with 10,099 people. A published analysis of 52 trials also found 0.97 (Winkelbeiner et al. 2019). People can still respond differently when the spread is the same.
- **Weight gain:** only three trials qualified, below the four that the plan asks for. So we give no ratio. Published work found more spread for weight gain, 1.08 (Neumeier et al. 2021), and that stays the better lead.
- **Trials that few people left early:** the plan asks for these ratios too. Only two trials on symptoms and none on weight qualified, so there are none to give.

## Other estimates from the plan

**All drugs together.** The average ratio is 1.01 (1.00 to 1.02). Single trials typically differ from it by about a quarter, beyond what chance explains.

**Like with like.** Taking out the kind of outcome and the disease area doesn't change the first answer (correlation −0.10, −0.30 to 0.11).

**Other choices.** We repeated the first test in 11 other ways.

| | Number of the 11 | Correlation |
|---|---|---|
| **Contradicted** | 5 | −0.09 to −0.01 |
| **Unclear** | 5 | −0.03 to 0.19 |
| **Supported, possibly weak** | 1 | 0.48 |

- **The exception uses final values only,** in 27 drugs (0.11 to 0.73). It is one of 11 checks. A drug that lowers everyone by the same percentage can also cause it, as the plan explains. The blind reading below also found changes labeled as final values, which this check relies on. Without the wrong choices that we found, the correlation is 0.44 (0.05 to 0.71). This would need its own test in new trials.
- **No choice put a drug on the list.**
- Each check is in [`results/predictions.csv`](results/predictions.csv).

**Psychiatry next to the rest.** On rating scales, the ratio is 0.975 (0.954 to 0.997) in 293 psychiatric comparisons and 1.022 (1.007 to 1.037) in 1,009 others. So it is slightly below 1 in psychiatry and slightly above 1 elsewhere. Both differences are small. These and the average over all drugs are in [`results/averages.csv`](results/averages.csv).

## How far to trust this

**How large a pattern could we have missed?** This check came after the results and is exploratory. Trials of the same drug disagreed more than we had assumed, by about 24% instead of 15%. So we made up studies again, now with the real trials and this larger disagreement.

| If the typical drug changed the spread by | Studies that would support H1 | Studies that would contradict it | Studies with a correlation as low as ours |
|---|---|---|---|
| **nothing** | 6% | 49% | 22% |
| **3%** | 12% | 32% | 11% |
| **5%** | 31% | 12% | 2% |
| **7%** | 65% | 2% | 0.1% |
| **10%** | 97% | 0.1% | less than 0.1% |

A typical difference of 7% or more fits our data poorly, and 5% is unlikely too. Smaller ones could have been missed, and so could a few unusual drugs among many ordinary ones.

**Trials of one drug often measure different things.** One semaglutide trial may report weight and another blood sugar. A pattern that belongs to one outcome of a drug can be lost this way. H2 narrows this only in part.

**Some choices of outcome and group are wrong.** They were made by a script, from words alone. An AI reader checked 296 of them without seeing the numbers. They cover the seven blue drugs, autism and the antipsychotics, with ten other drugs mixed in.

- **25 (8%) were wrong,** and 48 more were unsure. Sixteen of the 25 had only the wrong kind of outcome, such as a change labeled as a final value. Nine had the wrong time or group.
- **Two results rest on wrong choices.** Without them, metformin goes from 0.82 (0.68 to 0.98) to 0.81 (0.65 to 1.01), and autism from 0.93 (0.858 to 0.997) to 0.93 (0.85 to 1.01). For metformin, the three wrong choices had only the wrong kind of outcome, so the comparison itself was sound.
- **The other results hold.** The other six blue drugs stay clear of 1, though mometasone only just does, at 1.11 (1.002 to 1.24). Antipsychotics stay the same.
- **Deoxycholic acid is the least certain.** One of its seven trials was wrong and five more were unsure, mostly because the fat was measured 12 weeks after the last treatment.
- **The main answer doesn't change.** Without the wrong choices that we found, the correlation is −0.10 and the list is still empty.
- Both versions of every result are in [`results/blind_reading.csv`](results/blind_reading.csv), and the two correlations without the wrong choices are in [`results/blind_reading_correlations.csv`](results/blind_reading_correlations.csv).

## What this means for finding who benefits

- **Collect repeated measures.** Treating the same person more than once, with the drug and with placebo, shows directly whether the response is personal.
- **Share data on each person.** With it, one can test whether something known before treatment tells who benefits.
- **Choose one outcome per drug.** A follow-up with trials that all measure the same thing, such as weight on semaglutide, would be a sharper test than ours.

## What differed from the plan

- **The reading check before the numbers was not passed.** The plan allowed 5 wrong choices in 100, and the last draw had 9. The amendment explains why we went on, and adds the blind reading above.
- **The blind reading went further than it had to.** The amendment asks for it when a result is shown, and nothing was. We ran it for the seven drugs in blue, autism and the antipsychotics, because readers may pick them out.
- **Fewer trials than in the amendment.** There were 3,467 choices, each one drug in one trial. Of these, 530 had fewer than 10 people in a group, or no usable SD. Another 57 had a fourfold difference in SD and were left out, as planned. That left 97 drugs instead of 124, and 2,735 trials instead of 3,295.
- **Added after the results:** the made-up studies in Figure 1 and in the table above, and the final-values check without the wrong choices.

## Code and tables

**To run it:** `code/extract.py values` reads the numbers, `code/analyze.py` and `code/psychiatry.py` run the plan, and `code/make_results.py` makes the tables and figures. `code/after_results.py` holds the checks added later.

**The second calculation agrees.** It was done in two parts, each by an AI agent that hadn't seen the first version.

- **Reading the numbers from the records** (`code/extract_again.py`): every average, SD and group size matches, in all 2,940 rows. These include three rows on weight gain. The share of people who finished differed in 17 rows. That moves one of the 11 other checks from 0.19 to 0.30, and it stays unclear.
- **The statistics** (`code/recompute.py`), written from the plan alone. It covers the five predictions, the list of drugs, every class and condition, the average over all drugs, and the antipsychotics. The verdicts are the same. So are the numbers, once three details that the plan left open are read the same way. After a comparison on made-up trials, one missing rule was added to it, for scales with a highest possible score.

A third AI agent then reran everything from a clean copy and checked this page against the results.

**Data:** ClinicalTrials.gov, downloaded on 24 December 2026, 7,584 trials. No trial data are shared here, only summaries per drug, class and condition.

## References

- Neumeier MS et al. (2021). Examining side effect variability of antipsychotic treatment in schizophrenia spectrum disorders: a meta-analysis of variance. *Schizophrenia Bulletin* 47(6):1601-1610, doi [10.1093/schbul/sbab078](https://doi.org/10.1093/schbul/sbab078).
- Winkelbeiner S et al. (2019). Evaluation of differences in individual treatment response in schizophrenia spectrum disorders: a meta-analysis. *JAMA Psychiatry* 76(10):1063-1073, doi [10.1001/jamapsychiatry.2019.1530](https://doi.org/10.1001/jamapsychiatry.2019.1530).

## Who did what

**Human:** chose the direction, suggested the psychiatry part, and posted the plan and the amendment. No person has checked these results yet.

**AI:** the plan, the code, the analysis, the second calculation, the blind reading and this page.

Written by: AI
