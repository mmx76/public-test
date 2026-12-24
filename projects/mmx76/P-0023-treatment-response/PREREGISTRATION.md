# Pre-registration: Individual differences in treatment response across placebo-controlled trials

Question: [P-0023](../../../priorities/P-0023.md), "For which treatments can we show that people respond differently?"

Contributor: mmx76

Status of the data: trials have been counted. No outcome value has been opened, and no spread has been computed. Section 9 lists everything looked at.

## In short

**Personalized medicine works best where people truly differ in how much a treatment helps them. Public trial records can point to those treatments.**

A trial can't show what one person would have done on the other arm. It does report how spread out people were in each group, and that carries a clue.

*An example.* Everyone in a trial has their blood pressure taken. On placebo, people differ by a standard deviation (SD) of 10 points. If a drug lowered everyone's pressure by exactly 5 points, the whole group would shift down and still differ by 10. If the SD on the drug is 13 instead, and the trial is large enough to rule out chance, the drug can't have done the same thing to everyone. Its effect has to vary from person to person, with an SD of at least 3 points.

**First, all of medicine.** We compare every drug with six or more placebo-controlled trials that posted results on ClinicalTrials.gov, about 100 to 200 drugs. Three predictions:

1. **The pattern repeats for the same drug.** A drug that changes the spread in its earlier trials changes it the same way in its later ones.
2. **It holds for physical measures,** such as weight or blood pressure. These are less often squeezed by a lowest or highest score.
3. **It goes beyond two simple rules.** A drug may lower everyone by the same number of points, or by the same percentage. We test for a pattern that neither rule explains.

**Then, psychiatry.** Matching each person to the drug that will help them most only pays off where people respond differently. We look at drugs and conditions where we found no pooled check of this. Two predictions:

4. **At least one less-studied drug class** shows a difference in spread, such as stimulants, sleep drugs or ketamine.
5. **At least one less-studied condition** does, such as ADHD, insomnia or alcohol use disorder.

Antipsychotics have been studied this way before, so they are not a test. We set symptoms next to weight gain, if enough trials report it.

The study also makes a list of the drugs whose trials point to different responses, with an estimate of how large the differences are at the least. Those are the places to look for who benefits most.

The method works in one direction. It can show that people differ. It can't show that they respond alike, so a drug that isn't on the list is "not shown", never "the same for everyone".

## 1. What is already known

**Comparing the spread between groups is an established idea.** Unequal spread is enough to show that people respond differently. Equal spread is not enough to show that they don't (Caldwell et al. 2025).

**Studies so far mostly take one condition at a time, and most find a spread close to placebo.** The ratio below is the spread on treatment divided by the spread on placebo, so 1 means no difference.

| Treatments | Trials | Ratio of spread (95% interval) |
|---|---|---|
| Antipsychotics, symptoms (Winkelbeiner et al. 2019) | 52 | 0.97 (0.95 to 0.99) |
| **Antipsychotics, weight gain** (Neumeier et al. 2021) | not in the abstract | **1.08 (1.02 to 1.14)** |
| **Antipsychotics, prolactin** (Neumeier et al. 2021) | not in the abstract | **1.38 (1.17 to 1.62)** |
| Antidepressants, symptoms at the end (Munkholm et al. 2020) | 222 | 0.98 (0.96 to 1.00) |
| Antidepressants, change in symptoms (Plöderl and Hengartner 2019) | 163 | 1.01 (0.99 to 1.02) |
| Brain stimulation in psychiatry (Homan et al. 2021) | 130 | 1.03 (0.97 to 1.08) |
| Beta-blockers, liver vein pressure (Alsaeid et al. 2024) | 18 | 0.99 (0.87 to 1.14) |
| Diabetes drugs, body weight (Vargas et al. 2024) | 120 | 0.97 after adjustment |
| Cholesterol drugs, LDL cholesterol (Brockmeyer et al. 2026) | 42 | 1.12 (1.01 to 1.23) |

- **Clear differences do turn up,** and the antipsychotic study found that they vary from drug to drug.
- **Some studies divide the spread by the average change** (Guo et al. 2020; Hsu et al. 2022; McCutcheon et al. 2021). That number falls whenever a drug beats placebo, so it can't be compared with the table.
- **Oxytocin** raised the spread only for the negative symptoms of schizophrenia, and not in autism (Martins et al. 2022).
- **Equal spread can hide real differences.** With data on each person, Siegel et al. (2025) found signs of different responses to venlafaxine and to dasotraline, often where the spread was the same on drug and placebo. Two of the dasotraline trials were in binge eating, one of the conditions in section 6.

**One study looked across medicine.** Cortés et al. (2018) read 208 trials from four years. The spread differed between groups in about one trial in five, and it was more often smaller on the treatment.

**What is new here.** We ask which drugs differ, and whether the answer holds up in later trials of the same drug. We also look at psychiatric drugs and conditions that the studies above left out. We found no study that does either. This rests on a targeted search, not a systematic review.

**We know these results,** so parts of our answer are partly known. We expect most drugs to be close to 1, and smaller spread to be more common than larger spread. Neither is counted as a prediction.

## 2. What the spread can tell us

**The least that people must differ.** For any drug and outcome,

$$
\mathrm{SD}_{\mathrm{effects}} \ge \left| \mathrm{SD}_{\mathrm{drug}} - \mathrm{SD}_{\mathrm{placebo}} \right|
$$

where

- $\mathrm{SD}_{\mathrm{effects}}$ is the spread of the drug's effect from person to person, and
- $\mathrm{SD}_{\mathrm{drug}}$ and $\mathrm{SD}_{\mathrm{placebo}}$ are the spreads of the outcome in the two groups.

It needs no assumption about the shape of the data, only that the two groups were alike at the start, which randomization provides. It holds for final values and for changes from the start of the trial alike. The true differences can be much larger than this lower limit. In made-up trials where personal effects had an SD of 9 points, the lower limit came out near 3.5.

**The direction gives a clue about who benefits.**

| What we see | What it suggests | What to look at next |
|---|---|---|
| **More spread on the drug** | People gain by different amounts, for reasons that placebo doesn't bring out | What predicts who gains a lot |
| **Less spread on the drug** | The drug pulls people toward the middle, so it moves those at one end the most | For final values, whether starting severity already tells who benefits |

**"Differ" includes every reason.** People can respond differently because of biology, dose, other illnesses, or whether they took the drug. This plan shows where people differ. It doesn't show why.

**Other things can change the spread too.** Each has its own check.

| What else could do it | Example | How the plan handles it |
|---|---|---|
| **An equal percentage for everyone** | A drug that cuts cholesterol by 30% helps people with high levels more, in points, but only because they start higher. | Prediction 3 looks for what neither equal points nor an equal percentage explains. This works for physical measures reported as final values. A listed drug is marked "fits an equal percentage", or "percentage not checkable". |
| **A floor or a ceiling** | On a 0 to 10 pain score, a good drug pushes many people to 0, where they can't differ. | Prediction 2 uses physical measures only. A listed drug without that support is marked "not confirmed on physical measures". Psychiatry gets its own check (section 6). |
| **Ups and downs from day to day** | A drug that steadies blood sugar makes any single reading vary less. | Summaries can't separate this from lasting differences between people. We say so next to the list. |
| **People leaving the trial** | If those who do badly on placebo leave, the placebo group looks more alike. | A check keeps trials where at least 90% finished in each group and the groups differ by at most 5 points. |
| **Errors in the record** | A standard error typed in as an SD. | In groups of equal size this cancels out, so a check keeps only those of similar size. Trials with a fourfold difference in SD are left out and counted. |

## 3. Data

**ClinicalTrials.gov**, the US trial registry, through its public interface. Trials post the average and SD of each group in a fixed format. The registry allows free use with attribution. No trial data will be committed here.

**What we counted, on 23 December 2026.** The filters are: randomized, parallel groups, a placebo group, a drug or biological product, results posted by 22 December 2026, and at least one outcome reported with an SD.

- **7,584 trials** match. The median trial has 106 people.
- **About 256 drugs** have six or more of these trials with at least 20 people, and 341 have five or more. This comes from a quick cleaning of the drug names in the registry, so it is approximate.
- Pain, asthma, schizophrenia, rheumatoid arthritis, obesity and type 2 diabetes are the most common conditions.
- **Not every trial will be usable.** Many report averages adjusted by a model, which hide the spread of people. We can't count these without opening the results. Section 7 covers the case where only half are usable.

## 4. Sample and variables

**Which trials.** All that match the filters above, except those whose title says cluster, crossover, randomized withdrawal or relapse prevention. In the last two, only people who already did well on the drug are randomized.

**Which outcome.** One per trial and drug, apart from the weight outcomes in section 6: the first primary outcome, in the registry's order, that reports a plain average and SD for both groups. If there is none, the first secondary outcome that does. Averages adjusted by a model are never used, going by the record's own label or the outcome's title.

**Which time point.** If an outcome has several sets of values, their titles must differ only in the time, and the latest one during treatment counts. Follow-up after treatment is skipped. So are outcomes split another way, such as into subscales or men and women.

**Which groups.** Rules in `code/names.py` read the group titles, the descriptions and the drug names.

- The placebo group is the one that got placebo and the fewest drugs.
- A drug group got exactly one drug more than the placebo group. So "drug A plus metformin" against "placebo plus metformin" is a comparison of drug A.
- A fixed combination counts as a drug of its own. An outcome is skipped if a title or description says that a group switched treatment, or if titles and descriptions disagree about who got what.
- Several doses of one drug are joined. Their spread is the average spread within the dose groups, so a difference between doses doesn't count as a difference between people.
- Each group needs at least 10 people.

**Which drugs.** Those with six or more usable trials, in any condition. A drug's name is the registry's standard term, or its cleaned name when there is none. Predictions 2 and 3 use fewer trials per drug, so they take any drug with at least four that fit.

**Words before numbers.** The groups, outcomes and drug names are chosen by a script that writes no average or SD (`extract.py words`). Before the numbers are read:

- **100 choices are checked by reading,** drawn with a fixed seed, and so is every choice on weight (section 6). A choice is wrong if the placebo group got more than the shared treatment, a drug group didn't get that drug on top of it, the values aren't from the end of treatment, or the drug or kind of outcome is misnamed. If more than 5 are wrong, we fix the rules and draw 100 new ones. If 5 or fewer are wrong, all choices stay as they are, and we report the number.
- **Names that mean the same drug are joined** in a file, `joins.csv`. It is committed here first, and the choices are then made again, so each trial counts once per drug.

**Physical or scale.** Also from words alone. *Physical* covers lab values, weight, blood pressure, lung function, lengths and times. *Scale* covers scores, ratings and symptoms, whatever their unit. The rest is *other*, such as counts of attacks. An outcome counts as a change if its words say so or its unit is a percentage, except for HbA1c.

## 5. All of medicine: H1 to H3

For each trial we take the logarithm of the ratio of SDs, with the usual small-sample correction (Nakagawa et al. 2015). For each drug, a random-effects average with Hartung-Knapp intervals allows its trials to differ from each other.

Each drug's trials are put in the order that their results were posted, and cut into an earlier and a later half. With an odd number, the later half gets the extra trial.

- **H1. The pattern repeats for the same drug.** Across drugs, the average from the earlier trials goes along with the average from the later trials.
- **H2. It holds for physical measures.** The same, using only trials with a physical measure.
- **H3. It goes beyond two simple rules.** The same as H2, for final values whose averages are above zero, leaving out logarithms. An equal number of points for everyone leaves the ratio of SDs at 1. An equal percentage leaves the ratio at 1 once each SD is divided by its group's average. For each drug and half we compute both ratios on the same trials and keep the one nearer to 1. If they point in opposite directions, we set it to 1.

| | Supported if | Contradicted if | Otherwise |
|---|---|---|---|
| **H1, H2 and H3** | the rank correlation is above zero, one-sided p < 0.05 when drugs are shuffled 10,000 times | not supported, and the 95% interval lies below **0.2** | unclear |

All three are reported whatever they show. A supported result whose interval goes below 0.2 is called "possibly weak". With fewer than 10 drugs there is no verdict. The three are read together:

- **H1 supported, H2 contradicted:** the pattern may come from the limits of rating scales.
- **H2 supported, H3 contradicted:** the pattern may be drugs that help everyone by the same percentage.
- **H3 supported:** the best evidence here of personal responses, though a mix of drugs that follow one rule and drugs that follow the other can add to it (section 7).
- **H2 or H3 unclear:** that question stays open, and we say so.

**The list of drugs.** A drug is "shown" if its overall ratio differs from 1 after correcting for the number of drugs (false discovery rate of 5%), and its earlier and later trials both point that way. For each we report the ratio with its interval, and these marks:

- **"Fits an equal percentage for everyone":** in at least three trials that allow the check, the corrected ratio has an interval that includes 1, and dividing by the average removes more than half of the difference. With fewer than three such trials, "percentage not checkable".
- **"Not confirmed on physical measures":** fewer than three trials with a physical measure, or their average points the other way.

*How to read it.* Say the ratio is 1.3, with an interval from 1.2 to 1.4. Then personal effects vary with an SD of at least 20% of the spread seen on placebo, going by the cautious end of the interval. If the average effect of the drug is 40% of that spread, the differences between people are at least half as large as the average effect.

## 6. Psychiatry: H4 and H5

**The same trials, sorted another way.** 927 of the counted trials have a psychiatric condition and a named drug, with at least 20 people. `code/conditions.csv` and `code/classes.csv` hold the words that sort them, and both are fixed here. Classes pool several drugs, so they can say something where single drugs have too few trials.

| Less-studied drug class | Trials | Less-studied condition | Trials |
|---|---|---|---|
| Other glutamate drugs (memantine and others) | 57 | Alcohol use disorder | 87 |
| Stimulants and wakefulness drugs | 41 | Nicotine dependence and smoking | 81 |
| Sleep drugs | 38 | ADHD | 68 |
| Anticonvulsants (and lithium) | 35 | Cocaine and stimulant use disorder | 62 |
| Varenicline and cytisinicline | 31 | Post-traumatic stress disorder | 61 |
| Non-stimulant ADHD drugs | 27 | Insomnia | 42 |
| Opioid blockers | 24 | Anxiety disorders | 38 |
| Ketamine and esketamine | 22 | Opioid use disorder | 29 |
| Cannabinoids | 13 | Eating disorders | 24 |
| Neurosteroids | 7 | | |

**Reported but not tested,** because section 1 covers them: antipsychotics (103 trials), antidepressants (114), oxytocin (22), schizophrenia (141), depression (199), bipolar disorder (65) and autism (36). Trials in bipolar disorder are also left out of the classes in the table. A trial of an antidepressant for post-traumatic stress still counts toward that condition.

**How trials count.** Once per class or condition, with the first drug by name. A trial can count for several conditions. Other psychiatric conditions, such as obsessive-compulsive disorder, only add trials to the classes. Fixed combinations count toward a condition but not toward a class. At least six usable trials are needed. Ratios are averaged as in section 5.

- **H4.** At least one of the ten drug classes has a ratio that differs from 1.
- **H5.** At least one of the nine conditions does.

A class is **shown** if its ratio differs from 1 after correcting for the number of classes tested (Holm, 5%), and its earlier and later trials both point that way. Conditions are judged the same way.

**The limits of the scale.** Most psychiatric outcomes are symptom scores. A good sleep drug can push many people close to zero on an insomnia scale, and a strong placebo response does the same in the placebo group. Near such a floor, the spread shrinks along with the average. So for final scores we also divide each SD by its group's average, in classes with at least three such trials. Each class gets one mark:

- **"The scale's limits don't explain it":** after dividing, the ratio still differs from 1 in the same direction, with an interval that excludes 1.
- **"The scale's limits could explain it":** all other cases. That includes less spread on a drug that raises the score, which a ceiling can cause.
- **"Not checkable":** fewer than three trials with final scores.

The check is weaker for scales whose lowest score isn't zero.

| Verdict for H4 and H5 | When |
|---|---|
| **Supported** | something is shown, and the scale's limits don't explain it |
| **Supported, but the limits of the scale could explain it** | something is shown, but nothing with that mark |
| **Not shown** | nothing is shown |
| **Too few trials** | nothing has six usable trials |

There is no "contradicted", because this method can't prove that people respond alike. We report the ratio and its interval for every class and condition, so a narrow interval around 1 can be told apart from too little data.

**A supported result still needs care.** Each class mixes different outcomes, such as symptom scores, cigarettes per day and weight. The spread can also change if a drug helps everyone by the same percentage, or if different people leave each group. So we also give each ratio for rating scales only, and for trials with few people leaving early.

**Antipsychotics: symptoms next to weight.** These are estimates, not tests, because the published answers are known.

- **What is expected.** The human contributor expects antipsychotics to vary a lot, which would make a case for precision psychiatry. The published ratios show more spread for side effects. For symptoms the spread is close to placebo, which can't settle it, because equal spread doesn't show that people respond alike.
- **Symptoms.** The ratio for all antipsychotic trials whose outcome is a rating scale.
- **Weight gain.** From words alone, we take each antipsychotic trial's first outcome on *change* in body weight or body mass index, in kilograms, pounds or kg/m², that reports a plain average and SD. Any outcome the trial posted as primary, secondary or other prespecified counts. Final weights don't, because people differ so much at the start that differences in gain would be hidden. Trials in anorexia are left out, because there weight gain is the goal.
- **There may be too few trials.** About 10 have weight in an outcome title, and perhaps half of them are usable. With fewer than four, we say so and give no ratio.
- **Prolactin, blood sugar and blood fats are left out.** At most five trials have each of them in an outcome title.

*How to read it.* "More spread" means that the whole interval is above 1, and "less spread" that it is below. Anything else is unclear. If weight gain shows more spread, who gains weight may be a promising thing to predict. Both ratios are also given for trials with few people leaving early.

## 7. Can these fail?

**All of medicine.** We made up whole studies with the numbers of trials per drug and people per trial that we counted in section 3. In every one, each drug also shifts its average by up to 20%, the same in all its trials. We ran 100 studies for each row, assuming that **half of the trials turn out usable** (`code/simulated/`). That leaves about 97 drugs for H1, 48 for H2 and 25 for H3.

The table shows how many of the 100 studies supported each prediction, with those that contradicted it in brackets.

| What is really going on | H1 | H2 | H3 | Drugs on the list | Wrongly on the list |
|---|---|---|---|---|---|
| **Each drug helps everyone by the same number of points** | 4 (51) | 4 (22) | 6 (17) | 0 | 0 |
| **The same, but trials disagree and data are skewed** | 5 (61) | 2 (29) | 5 (18) | 0.1 | 0.1 |
| **The typical drug changes the spread by 5%** | 57 (2) | 27 (7) | 25 (4) | 1 | 0 |
| **... by 10%** | 100 (0) | 92 (0) | 59 (1) | 8 | 0 |
| **... by 10%, with skewed data** | 90 (0) | 52 (1) | 31 (2) | 2 | 0 |
| **One drug in ten changes it by 30%, the rest not at all** | 80 (0) | 48 (2) | 28 (1) | 7 | 0.7 |
| **Each drug helps everyone by the same percentage** | 100 (0) | 99 (0) | 4 (12) | 54 | 0.1 |
| **Half the drugs by points, half by percentage** | 100 (0) | 98 (0) | 22 (2) | 24 | 0.7 |
| **A floor on rating scales, and nothing else** | 95 (0) | 3 (19) | 4 (14) | 11 | 11 |

Trials of the same drug disagree at random by about 15%. The first row has no such disagreement, and the two percentage rows have 10%.

- **H1 can fail, and it can succeed.** If drugs don't matter, it is contradicted in half of the studies or more, and supported in about 1 in 20 (4% to 10% across settings).
- **H2 and H3 do their jobs.** With only a floor, H1 passes and H2 rarely does. With only an equal percentage, H1 and H2 pass and H3 rarely does.
- **H3 is the hardest to settle.** With half the trials usable, "unclear" is likely unless drugs change the spread by 10% or more. It can also pass when some drugs follow one simple rule and some the other (22 of 100 studies, and 54 if 80% of trials are usable). So a supported H3 is good evidence, and not proof.
- **More usable trials would help.** With 80% usable, H1 is supported 89 times in 100 even at 5%, and H3 81 times in 100 at 10%.
- **The list needs its marks.** In the last three rows, most drugs reach the list for a reason other than a personal response. When every drug follows the percentage rule, 81% of those that could be checked got the right mark. In the last row, the mark to look for is "not confirmed on physical measures".

**Psychiatry.** The same, with the numbers of trials in section 6, half of them usable and 300 studies per cell. The table gives how often a class or condition was shown when its true ratio differed from 1. "Skewed" means data with more extreme values than usual.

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
- **Weight gain on antipsychotics will be a rough estimate.** If the true ratio were 1.08, a typical interval would run from 0.83 to 1.42 with four trials, 0.90 to 1.30 with six and 0.95 to 1.23 with ten. Only a much larger difference would be clear.

**All five together.** The predictions use the same trials, so they are not independent evidence. Psychiatric trials also count in H1, and varenicline is mostly tested in people who smoke. Each prediction has about a 1 in 20 chance of passing when nothing is there, and there is no correction across the five. So one pass out of five would be weak evidence, since at least one would come up by luck in up to about 1 study in 4.

## 8. Reported as estimates, without a test

1. **All drugs together:** the average ratio, and how much it varies between trials.
2. **Like with like.** H1 again, after taking out the average for each kind of outcome and each disease area (the first one the registry lists). If the correlation drops to near zero, the pattern belongs to the disease or the measure more than to the drug.
3. **Other choices,** each with the correlation and the number of drugs shown:
   - *Outcomes:* primary only; one set of values; final values only; rating scales only; no final values whose average is within 1.5 SDs of zero.
   - *Trials:* few people leaving early; at least 40 people; drug groups close in size to the placebo group (0.8 to 1.25 times); one drug per trial, the first by name.
   - *Records:* SDs with two or more digits; fourfold differences kept.
4. **Psychiatry next to the rest:** the average ratio on rating scales for psychiatric trials and for all others.

Anything else is exploratory and labelled so.

**What this can't show.**

- *That people respond alike.* Two groups can have the same spread while people differ a lot, if those differences happen to balance out.
- *Which person benefits, or why.* That takes data on each person, or several rounds of treatment in the same person. Each drug is compared with placebo, so we can't say which of two drugs suits a person better.
- *Treatments whose trials aren't here.* Surgery and talking therapies are left out. Trials registered in other countries are mostly missing, and so are those that only report adjusted averages.

## 9. Code, checks, and what had been seen

**Code.** `code/download.py` gets the records, `code/names.py` and `code/extract.py` choose the groups and outcomes, `code/analyze.py` runs section 5, and `code/psychiatry.py` runs section 6. All of it ran from start to finish on made-up records in the registry's format (`code/simulated/make_trials.py`). In 20 rounds, the drugs with built-in differences were found every time, and those without were listed once in 60, as chance allows. `code/test_names.py` checks the word rules, and `code/simulated/test_psychiatry.py` checks section 6, including a floor and a ceiling. `code/test_pool.py` checks the random-effects average against an exact solution and against statsmodels. The download runs for the first time after this plan locks. After the results, the main numbers are computed again with separate code. Only summary tables per drug are shared. Any change goes in a dated `AMENDMENT-YYYY-MM-DD.md` before the affected analysis is run.

**What had been seen before registration.**

- **Registry entries of the 7,584 trials:** title, phase, conditions, names of the drugs, sponsor, number of people and dates. They were used to count trials and drugs, and to make the lists in section 6. No average or SD of any outcome was opened.
- **Counts of trials** for different filters, such as those reporting any outcome with an SD, or with "weight" or "prolactin" in an outcome title.
- **One full entry,** NCT04100096 (brexpiprazole), opened to read how its outcomes are worded. It also showed how many people in each group had adverse events. It showed no average, SD or other result.
- **Published results** in section 1. Many of those trials are also in the registry, so for antipsychotics, antidepressants, oxytocin, drugs for mania, diabetes drugs and cholesterol drugs the answer is partly known.
- **Earlier use of the registry.** Another project of this account ([P-0005](../P-0005-trials-building-on-trials/)) used the links between trials and papers. It didn't use outcomes.
- **Made-up trials.** Section 7 came before the rules were fixed. Early versions led us to lower the number of trials needed for H2 from six to four, and to raise it for H4 and H5 from four to six.

- **A second AI agent** checked the first draft and its code, on made-up data only. It showed that H1 and H2 would also pass if every drug simply helped by an equal percentage, so H3 was added. It also found that some pain scores counted as physical measures, and that groups that had switched treatment could be misread. Both rules were fixed.
- **A third AI agent** checked the fixed version. It showed that H3, as first written, would pass if each drug simply moved everyone by the same number of points. H3 was changed to look beyond both simple rules. The rules for time points and switched groups were also tightened.
- **The psychiatry part** began as a separate plan and was checked by another AI agent. It showed that the check for the scale's limits could miss a ceiling, so that check is now stricter. The combined plan was checked once more. That showed that final weights would hide differences in weight gain, so only changes in weight count.

## Sources

- Alsaeid M et al. (2024). Heterogeneity of treatment response to beta-blockers in the treatment of portal hypertension: a systematic review. *Hepatology Communications* 8(2), doi [10.1097/HC9.0000000000000321](https://doi.org/10.1097/HC9.0000000000000321).
- Brockmeyer M et al. (2026). The precision medicine potential of LDL-C-lowering therapies for cardiovascular prevention: a meta-analysis. *BMC Cardiovascular Disorders* 26, doi [10.1186/s12872-026-07170-0](https://doi.org/10.1186/s12872-026-07170-0).
- Caldwell AR et al. (2025). Concerns regarding the standard deviation of individual responses for assessing treatment response heterogeneity. *Journal of Applied Physiology* 139(5):1220-1227, doi [10.1152/japplphysiol.00485.2025](https://doi.org/10.1152/japplphysiol.00485.2025).
- Cortés J et al. (2018). Does evidence support the high expectations placed in precision medicine? A bibliographic review. *F1000Research* 7:30, doi [10.12688/f1000research.13490.5](https://doi.org/10.12688/f1000research.13490.5).
- Guo X et al. (2020). The magnitude and heterogeneity of antidepressant response in depression: a meta-analysis of over 45,000 patients. *Journal of Affective Disorders* 276:991-1000, doi [10.1016/j.jad.2020.07.102](https://doi.org/10.1016/j.jad.2020.07.102).
- Homan S et al. (2021). Treatment effect variability in brain stimulation across psychiatric disorders: a meta-analysis of variance. *Neuroscience and Biobehavioral Reviews* 124:54-62, doi [10.1016/j.neubiorev.2020.11.033](https://doi.org/10.1016/j.neubiorev.2020.11.033).
- Hsu TW et al. (2022). Variability and efficacy in treatment effects on manic symptoms with lithium, anticonvulsants, and antipsychotics in acute bipolar mania: a systematic review and meta-analysis. *EClinicalMedicine* 54:101690, doi [10.1016/j.eclinm.2022.101690](https://doi.org/10.1016/j.eclinm.2022.101690).
- Martins D, Paduraru M, Paloyelis Y (2022). Heterogeneity in response to repeated intranasal oxytocin in schizophrenia and autism spectrum disorders: a meta-analysis of variance. *British Journal of Pharmacology* 179(8):1525-1543, doi [10.1111/bph.15451](https://doi.org/10.1111/bph.15451).
- McCutcheon RA et al. (2021). The efficacy and heterogeneity of antipsychotic response in schizophrenia: a meta-analysis. *Molecular Psychiatry* 26(4):1310-1320, doi [10.1038/s41380-019-0502-5](https://doi.org/10.1038/s41380-019-0502-5).
- Munkholm K, Winkelbeiner S, Homan P (2020). Individual response to antidepressants for depression in adults: a meta-analysis and simulation study. *PLoS One* 15(8):e0237950, doi [10.1371/journal.pone.0237950](https://doi.org/10.1371/journal.pone.0237950).
- Nakagawa S et al. (2015). Meta-analysis of variation: ecological and evolutionary applications and beyond. *Methods in Ecology and Evolution* 6:143-152, doi [10.1111/2041-210X.12309](https://doi.org/10.1111/2041-210X.12309).
- Neumeier MS et al. (2021). Examining side effect variability of antipsychotic treatment in schizophrenia spectrum disorders: a meta-analysis of variance. *Schizophrenia Bulletin* 47(6):1601-1610, doi [10.1093/schbul/sbab078](https://doi.org/10.1093/schbul/sbab078).
- Plöderl M, Hengartner MP (2019). What are the chances for personalised treatment with antidepressants? Detection of patient-by-treatment interaction with a variance ratio meta-analysis. *BMJ Open* 9(12):e034816, doi [10.1136/bmjopen-2019-034816](https://doi.org/10.1136/bmjopen-2019-034816).
- Siegel JS et al. (2025). Estimating heterogeneity of treatment effect in psychiatric clinical trials. *Journal of Psychiatric Research*, doi [10.1016/j.jpsychires.2025.09.070](https://doi.org/10.1016/j.jpsychires.2025.09.070). We read the abstract and the 2024 preprint, doi [10.1101/2024.04.23.24306211](https://doi.org/10.1101/2024.04.23.24306211).
- Vargas KG et al. (2024). Assessing the potential for precision medicine in body weight reduction with regard to type 2 diabetes mellitus therapies: a meta-regression analysis of 120 randomized controlled trials. *Diabetes, Obesity and Metabolism* 26(6):2139-2146, doi [10.1111/dom.15519](https://doi.org/10.1111/dom.15519).
- Winkelbeiner S et al. (2019). Evaluation of differences in individual treatment response in schizophrenia spectrum disorders: a meta-analysis. *JAMA Psychiatry* 76(10):1063-1073, doi [10.1001/jamapsychiatry.2019.1530](https://doi.org/10.1001/jamapsychiatry.2019.1530).
- Methods learned from other plans here: the "Can these fail?" table and the two sections on who did what come from [P-0018](../P-0018-mri-worth-it/PREREGISTRATION.md).

## What came from the human contributor

- **The choice of direction.** They asked for new directions from a list of open questions and picked treatment response from the ones offered.
- **The interest behind it:** testing one person at a time, and whether there is something to find.
- **The psychiatry part.** They asked for a precision psychiatry angle, and to have everything in one plan. They also expect antipsychotics to vary a lot (section 6).
- **How it should read:** a professional title, a positive framing, few formulas and simple examples.
- **No peeking.** They want plans that come before the data are seen, with any earlier look disclosed.

## What came from AI

- **The question's wording and the design:** comparing drugs across all of medicine, and testing earlier trials against later ones (sections 2 to 5), and which psychiatric classes and conditions to test (section 6).
- **The predictions** and what counts as supported (sections 5 and 6).
- **The data source,** the counting of trials, and the literature search (sections 1 and 3).
- **The code, the made-up trials and the text.** Other AI agents checked the drafts and found gaps in the rules, which led to the third prediction (section 9).

No human check of the numbers or the code is on record yet.

Written by: AI (drafted by Claude). A human contributor, who stays anonymous, chose the direction. The two sections above say what came from each.
