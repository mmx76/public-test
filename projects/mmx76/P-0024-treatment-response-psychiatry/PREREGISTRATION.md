# Pre-registration: Individual differences in response to psychiatric drugs, by drug class and condition

Question: [P-0024](../../../priorities/P-0024.md), "For which psychiatric drugs and conditions can we show that people respond differently?"

Written by: AI (drafted by Claude). A human contributor, who stays anonymous, asked for this side project. The two sections after "In short" say what came from each.

Contributor: mmx76

Status of the data: trials have been counted. No outcome value has been opened, and no spread has been computed. Section 6 lists everything looked at.

This is a short companion to the plan for [P-0023](../P-0023-treatment-response/PREREGISTRATION.md), which covers all of medicine. It uses the same trials, rules and code. Only what differs is described here.

## In short

**Precision psychiatry hopes to match each person to the drug that will help them most. The best places to start are the drugs where people clearly respond differently.** If everyone on a drug improves by about the same amount, no test has anything to predict.

Trials hold a clue, as [P-0023](../P-0023-treatment-response/PREREGISTRATION.md#in-short) explains with an example. When people on the drug end up more spread out, or less spread out, than people on placebo, the drug can't have done the same thing to everyone.

This has been checked for antipsychotics, antidepressants, drugs for mania, and oxytocin. We found no pooled check of the spread for the drugs and conditions below, so that is where we look:

- **Drug classes:** stimulants and wakefulness drugs, non-stimulant ADHD drugs, anticonvulsants, opioid blockers, varenicline, sleep drugs, ketamine, other glutamate drugs, neurosteroids and cannabinoids.
- **Conditions:** ADHD, post-traumatic stress disorder, anxiety, insomnia, eating disorders, and dependence on alcohol, nicotine, opioids or stimulants.

Two predictions: at least one of these drug classes, and at least one of these conditions, will show a difference in spread.

A class that doesn't show one is "not shown", never "the same for everyone".

## What came from the human contributor

- **The side project itself:** a precision psychiatry angle on testing one person at a time, for psychiatric drugs.
- **The same rules for the text and the data** as in P-0023.

## What came from AI

- **The question's wording, the choice of classes and conditions, the predictions and the checks.**
- **The literature search, the counting of trials, the code, the made-up trials and the text.**

No human check of the numbers or the code is on record yet.

## 1. What is already known

The ratio is the spread on the drug divided by the spread on placebo.

| Drugs | Trials | Ratio of spread | Spread divided by the average change |
|---|---|---|---|
| Antipsychotics (Winkelbeiner et al. 2019; McCutcheon et al. 2021) | 52; 66 | 0.97 | 0.86 |
| Antidepressants (Plöderl and Hengartner 2019) | 163 | 1.01 | 0.82 |
| Antidepressants (Munkholm et al. 2020; Volkmann et al. 2020) | 222; 169 | 0.98 to 1.00; about 1 | |
| Antidepressants (Guo et al. 2020) | 134 | | 0.94 |
| Drugs for mania (Hsu et al. 2022) | 39 | | 0.51 to 0.70 for eight drugs |
| Oxytocin in schizophrenia and autism (Martins et al. 2022) | not given in the abstract | above 1 for negative symptoms of schizophrenia only | |

- **The two kinds of ratio can disagree.** The second divides by the average change, so it falls whenever a drug works better than placebo. We use the first for the test and explain the second in section 3.
- **Side effects differ more than symptoms do.** With antipsychotics, the ratio was 1.38 for prolactin and 1.08 for weight gain (Neumeier et al. 2021).
- **Equal spread can hide real differences.** With data on each person, Siegel et al. (2025) found signs of different responses to venlafaxine and to dasotraline, often where the spread was the same on drug and placebo. Two of the dasotraline trials were in binge eating, one of our conditions.

**We know these results,** so antipsychotics, antidepressants, oxytocin, schizophrenia, depression, bipolar disorder and autism are reported but not tested. Trials in bipolar disorder are also left out of the drug classes that are tested. A trial of an antidepressant for post-traumatic stress still counts toward that condition. This rests on a targeted search, not a systematic review.

## 2. Data

**The trials are those of P-0023,** taken from ClinicalTrials.gov under the same rules, one outcome per trial and drug.

**Which are psychiatric.** Those with a registered condition that matches the words in `code/conditions.csv`. Liver disease from alcohol and lung disease from smoking don't count. A last group, "other psychiatric conditions" (such as obsessive-compulsive disorder, Tourette syndrome and cannabis use), only adds trials to the drug classes.

**Which drugs.** The classes are lists of generic names in `code/classes.csv`. Brand names and code names are joined to them in P-0023's `joins.csv`, before any numbers are read. Fixed combinations count toward a condition but not toward a class. Both lists are fixed here.

**What we counted.** 927 trials match, with at least 20 people and a named drug, and 287 of them test a drug from the classes below. Before knowing how many are usable:

| Drug class | Trials | Condition | Trials |
|---|---|---|---|
| Other glutamate drugs | 57 | Alcohol use disorder | 87 |
| Stimulants and wakefulness drugs | 41 | Nicotine dependence and smoking | 81 |
| Sleep drugs | 38 | ADHD | 68 |
| Anticonvulsants (and lithium) | 35 | Cocaine and stimulant use disorder | 62 |
| Varenicline and cytisinicline | 31 | Post-traumatic stress disorder | 61 |
| Non-stimulant ADHD drugs | 27 | Insomnia | 42 |
| Opioid blockers | 24 | Anxiety disorders | 38 |
| Ketamine and esketamine | 22 | Opioid use disorder | 29 |
| Cannabinoids | 13 | Eating disorders | 24 |
| Neurosteroids | 7 | | |

For comparison, there are 103 trials of antipsychotics, 114 of antidepressants, 22 of oxytocin, 141 in schizophrenia, 199 in depression, 65 in bipolar disorder and 36 in autism.

A trial can count for several conditions. Classes and conditions also overlap, since varenicline is mostly tested in people who smoke. So the two predictions are two views of the same trials, not independent evidence.

## 3. Floors, ceilings and placebo response

**Most psychiatric outcomes are symptom scores, and scores have limits.** A good sleep drug can push many people close to zero on an insomnia scale. They then look alike, though some may have gained much more than others. A strong placebo response does the same in the placebo group.

**The check.** Near a floor, the spread shrinks along with the average. So for final scores we also divide each SD by its group's average, in classes with at least three such trials. Each class then gets one mark:

- **"The scale's limits don't explain it":** after dividing, the ratio still differs from 1 in the same direction, with an interval that excludes 1.
- **"The scale's limits could explain it":** all other cases. That includes less spread on a drug that raises the score, which a ceiling can cause.
- **"Not checkable":** fewer than three trials with final scores. Changes from the start don't show how close people are to the limit.

The check is weaker for scales whose lowest score isn't zero, because the average then overstates the distance to the floor.

## 4. Hypotheses

Ratios are averaged within each class and each condition as in P-0023, with random effects. Each trial counts once per class or condition, and at least six usable trials are needed.

- **H1.** At least one of the ten less-studied drug classes has a ratio that differs from 1.
- **H2.** At least one of the nine less-studied conditions does.

A class is **shown** if its ratio differs from 1 after correcting for the number of classes tested (Holm, 5%), and its earlier and later trials both point that way. Conditions are judged the same way.

| Verdict | When |
|---|---|
| **Supported** | a class is shown, and the scale's limits don't explain it |
| **Supported, but the limits of the scale could explain it** | classes are shown, but none has that mark |
| **Not shown** | no class is shown |
| **Too few trials** | no class has six usable trials |

There is no "contradicted", because this method can't prove that people respond alike. For every class we report the ratio and its interval, so a narrow interval around 1 can be told apart from too little data.

**A supported result still needs reading with care.** Each class mixes different outcomes, such as symptom scores, cigarettes per day and weight. The spread can also change if a drug helps everyone by the same percentage, or if different people leave each group. So next to each class that is shown, we give its ratio for rating scales only, and for trials where at least 90% finished in each group and the groups differ by at most 5 points.

If a trial tests two drugs of one class, the first by name counts.

## 5. Can these fail?

We made up studies with the numbers of trials above, assuming that half are usable and that trials disagree at random by about 15% (`code/simulated/`, 300 studies per cell). The table gives how often a class or condition was shown when its true ratio differed from 1. "Skewed" means data with more extreme values than usual.

| | Trials counted | Ratio 1.1 | 1.2 | 1.3 | 1.2, skewed | 1.3, skewed |
|---|---|---|---|---|---|---|
| **Sleep drugs** | 38 | 17% | 70% | 94% | 26% | 58% |
| **Ketamine** | 22 | 9% | 40% | 68% | 10% | 24% |
| **Alcohol use disorder** | 87 | 55% | 99% | 100% | 67% | 94% |
| **Post-traumatic stress disorder** | 61 | 30% | 96% | 100% | 46% | 86% |

- **With no real differences,** something was shown in 7% of studies for classes and 6% for conditions (2% and 4% with skewed data).
- **Conditions have a better chance than classes,** because they have more trials. A ratio of 1.1 would often be missed.
- **Neurosteroids and cannabinoids** will probably have too few usable trials to test.
- **"Supported" is harder to reach than "shown",** since the check for the scale's limits needs final scores.

**Reported as estimates, without a test:** the average ratio on rating scales for psychiatric drugs next to that for all other drugs in P-0023, and the classes and conditions that were already studied. Anything else is exploratory and labelled so.

**What this can't show.** That people respond alike, who responds, or why. It compares each drug with placebo, so it can't say which of two drugs suits a person better.

## 6. Code, checks, and what had been seen

**Code.** `code/psychiatry.py` uses the rows and functions of P-0023. On made-up trials with known answers it found the right classes, marked a floor and a ceiling as it should, and left out liver disease and bipolar disorder (`code/simulated/test_psychiatry.py`). It runs on real data after both plans lock. After the results, the main numbers are computed again with separate code. Only summary tables are shared. Any change goes in a dated `AMENDMENT-YYYY-MM-DD.md` before the affected analysis is run.

**What had been seen before registration.**

- **The same registry entries as in P-0023:** titles, conditions, drug names, numbers of people and dates. They were used to count trials and to make the lists. No outcome, average or SD was opened.
- **The published results in section 1.** They are why some classes and conditions are not tested.
- **Made-up trials.** They led us to ask for at least six usable trials instead of four.
- **A second AI agent** checked the first draft and its code, on made-up data only. It showed that the check for floors could miss a ceiling and could pass on weak evidence, so that check is now stricter. It also corrected several word lists.

## Sources

- Guo X et al. (2020). The magnitude and heterogeneity of antidepressant response in depression: a meta-analysis of over 45,000 patients. *Journal of Affective Disorders* 276:991-1000, doi [10.1016/j.jad.2020.07.102](https://doi.org/10.1016/j.jad.2020.07.102).
- Hsu TW et al. (2022). Variability and efficacy in treatment effects on manic symptoms with lithium, anticonvulsants, and antipsychotics in acute bipolar mania: a systematic review and meta-analysis. *EClinicalMedicine* 54:101690, doi [10.1016/j.eclinm.2022.101690](https://doi.org/10.1016/j.eclinm.2022.101690).
- Martins D, Paduraru M, Paloyelis Y (2022). Heterogeneity in response to repeated intranasal oxytocin in schizophrenia and autism spectrum disorders: a meta-analysis of variance. *British Journal of Pharmacology* 179(8):1525-1543, doi [10.1111/bph.15451](https://doi.org/10.1111/bph.15451).
- McCutcheon RA et al. (2021). The efficacy and heterogeneity of antipsychotic response in schizophrenia: a meta-analysis. *Molecular Psychiatry* 26(4):1310-1320, doi [10.1038/s41380-019-0502-5](https://doi.org/10.1038/s41380-019-0502-5).
- Munkholm K, Winkelbeiner S, Homan P (2020). Individual response to antidepressants for depression in adults: a meta-analysis and simulation study. *PLoS One* 15(8):e0237950, doi [10.1371/journal.pone.0237950](https://doi.org/10.1371/journal.pone.0237950).
- Neumeier MS et al. (2021). Examining side effect variability of antipsychotic treatment in schizophrenia spectrum disorders: a meta-analysis of variance. *Schizophrenia Bulletin* 47(6):1601-1610, doi [10.1093/schbul/sbab078](https://doi.org/10.1093/schbul/sbab078).
- Plöderl M, Hengartner MP (2019). What are the chances for personalised treatment with antidepressants? Detection of patient-by-treatment interaction with a variance ratio meta-analysis. *BMJ Open* 9(12):e034816, doi [10.1136/bmjopen-2019-034816](https://doi.org/10.1136/bmjopen-2019-034816).
- Siegel JS et al. (2025). Estimating heterogeneity of treatment effect in psychiatric clinical trials. *Journal of Psychiatric Research*, doi [10.1016/j.jpsychires.2025.09.070](https://doi.org/10.1016/j.jpsychires.2025.09.070). We read the abstract and the 2024 preprint, doi [10.1101/2024.04.23.24306211](https://doi.org/10.1101/2024.04.23.24306211).
- Volkmann C, Volkmann A, Müller CA (2020). On the treatment effect heterogeneity of antidepressants in major depression: a Bayesian meta-analysis and simulation study. *PLoS One* 15(11):e0241497, doi [10.1371/journal.pone.0241497](https://doi.org/10.1371/journal.pone.0241497).
- Winkelbeiner S et al. (2019). Evaluation of differences in individual treatment response in schizophrenia spectrum disorders: a meta-analysis. *JAMA Psychiatry* 76(10):1063-1073, doi [10.1001/jamapsychiatry.2019.1530](https://doi.org/10.1001/jamapsychiatry.2019.1530).
