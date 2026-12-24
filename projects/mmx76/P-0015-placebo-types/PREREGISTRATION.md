# Pre-registration: Comparative effects of placebo types on reported symptoms and measured outcomes in randomized trials

Question: [P-0015](../../../priorities/P-0015.md), "What can placebo groups tell us about human perception?"

Contributor: mmx76

Status of the data: trials have been chosen from words alone. No placebo result has been compared with another. One trial's results were opened by mistake, and that trial is left out. Section 9 lists everything looked at.

## In short

**Which placebo works best: a pill, an injection, a cream, or a machine that is switched off? Thousands of public trials gave people one of these, so their placebo groups can help to answer it.**

People in placebo groups often get better. Part of that is time, and part may be what they expect. If expectation matters, a more impressive placebo should help more, and it should help most with things that people *feel*.

*An example.* In one arthritis trial, the placebo is a pill, and pain falls by 1 point out of 10. In another, it is an injection of salt water, and pain falls by 2 points. Is the injection the better placebo? Maybe. Or that trial took people who were in worse shape and had more room to improve. So we also look at things that people can't feel, such as cholesterol. If "injection" trials look better there too, something else about those trials is at work.

We compare placebo groups in the same condition, on the same measure, in 1,185 trials that gave a pill or a needle. The two predictions can use 836 of them. A "needle" is any injection or infusion. Two predictions:

1. **Needles beat pills for what people feel,** such as pain, itch and migraine.
2. **The advantage is larger for what people feel** than for what is measured, such as cholesterol, blood sugar and lung function.

We also rank the other kinds, including creams, sprays, inhalers and sham devices such as a magnetic coil held to the head. These are estimates, because they have fewer trials.

The trials didn't assign people to a needle or a pill by chance, so this can't prove that needles cause more relief. Prediction 2 is there to catch the most obvious other reasons. Section 7 shows two that it can miss.

## 1. What is already known

**Different placebos do seem to give different results,** at least in the two conditions studied most.

| Comparison | What was found |
|---|---|
| **Knee arthritis, 149 trials** (Bannuru et al. 2015) | Joint injections beat pills by 0.29 standard deviations (SDs) of pain (95% interval 0.09 to 0.49), and creams beat pills by 0.20 (0.02 to 0.38) |
| **Migraine prevention, 79 trials** (Meissner et al. 2013) | 38% responded to sham acupuncture and 58% to sham surgery, against 22% on pills |
| **Migraine attacks, 22 trials** (de Craen et al. 2000) | 32% got relief from an injection, against 26% from a pill |
| **Migraine attacks, 126 trials** (Makita et al. 2026) | Pain-free after 2 hours: 14% for nasal sprays, 13% for injections, 10% for pills |
| **Depression, 41 trials** (Brunoni et al. 2009) | The reverse: improvement of 1.48 SDs on pills, against 0.82 with a sham magnetic coil. The authors put this down to the people and designs of the trials |

**Direct comparisons are rare and mixed.** One review found 12 trials that gave different people two kinds of placebo. The stronger-looking placebo did better by 0.22 SDs, but the interval included zero (Fässler et al. 2015). In the best-known one, a sham acupuncture needle and a pill did equally well for arm pain over two weeks, though arm function improved more on the pill. The needle did better on pain over the whole trial (Kaptchuk et al. 2006).

**Placebos change what people report more than what is observed.** In trials that also had an untreated group, the effect was 0.26 SDs for what patients reported and 0.13 for what others observed (Hróbjartsson and Gøtzsche 2010). An earlier review found effects on physical measures of the body, and none on blood tests (Meissner et al. 2007).

**However, needles also "beat" pills on things that people can't feel.**

- *Weight:* people lost 1.46 kg on injected placebos and 0.82 kg on pills (Guo et al. 2026, 182 trials).
- *Blood sugar:* HbA1c fell by 0.22 points on injected placebos and 0.09 on pills (Lin et al. 2020).

People may eat differently when they get an injection. Or the injection trials may differ in other ways. Either way, a gap in pain scores alone can't tell us what the placebo did.

**What is new here.** We ask whether the gap between needles and pills is larger for what people feel than for what is measured, with one method across many conditions. We found no study that does this. This rests on a targeted search, not a systematic review.

**We know these results,** so prediction 1 is partly known for arthritis and migraine. Section 6 repeats both predictions without them.

## 2. What a placebo group can and can't show

**Getting better on a placebo isn't the same as a placebo effect.** People join a trial when they feel bad, so many would have improved anyway. We don't try to measure the placebo effect itself. That takes an untreated group, and only 4 of the trials here have an arm with no treatment.

**We compare two placebos instead.** If both groups would have improved by the same amount on their own, that part cancels out, and what is left is the difference between the placebos. This is only fair if the trials took similar people. Three things help:

| What could differ | Example | How the plan handles it |
|---|---|---|
| **The condition** | Injections are common in arthritis, pills in depression | Placebos are only compared within one condition, on one measure |
| **The trial** | Injection trials are newer and longer | Every comparison is adjusted for six facts about the trial (section 5) |
| **Something we can't see** | Injected drugs go to sicker people | Measured outcomes act as a check: a gap there too points to the trials, or to changed habits |

**The check isn't perfect.** Sicker people may improve more on pain and no more on cholesterol. So a "yes" to both predictions is evidence and not proof.

## 3. Data

**ClinicalTrials.gov**, the US trial registry, through its public interface. Trials post the average and spread of each group in a fixed format. The registry allows free use with attribution. No trial data will be committed here.

**What we asked for, on 24 December 2026.** Randomized trials with parallel groups, a placebo or sham group, and results posted by 22 December 2026. That gave 17,009 trials. The request left out every measured value, so we got titles, descriptions, units and dates only.

**What we chose.** From these words, `code/choose.py` picked 1,403 trials in 27 conditions, with 1,597 outcomes. Of these, 1,185 trials gave a pill or a needle, with about 580,000 people planned or enrolled in all their groups together. The table counts the conditions that have at least 3 trials of each, which are the ones that can be compared.

| | Conditions | Pill trials | Needle trials |
|---|---|---|---|
| **What people feel** | 13 | 168 | 201 |
| **What is measured** | 8 | 299 | 244 |
| **What a trained rater scores** | 6 | 265 | 65 |

- **What people feel** is what they report themselves: pain (arthritis, nerve and other long-term pain), itch (eczema, hives), migraine days, asthma control, breathing-related quality of life, nasal symptoms, daily function (rheumatoid and psoriatic arthritis, spondyloarthritis) and skin-related quality of life (psoriasis).
- **What is measured:** weight, HbA1c, LDL cholesterol, systolic blood pressure, C-reactive protein, bone density and lung function (asthma, COPD). These aren't all out of reach of feelings. A lung test depends on effort, and people notice their weight.
- **What a trained rater scores:** skin scores, movement in Parkinson's disease, thinking tests, and interviews about depression and schizophrenia. This group sits between the other two and is not tested.

The usual depression scales are here because a clinician fills them in. Too few needle trials report people's own depression scores.

The full counts are in `code/counts.csv`, and the words that define each condition and measure are in `code/conditions.csv`.

## 4. Sample and variables

**Which outcome.** For each trial, the first condition it lists that is in our table. Then one outcome for each level: the first primary outcome that matches our words, or else the first secondary one. It must report a change from baseline as an average, with an SD, a standard error or a 95% interval.

**Which way is better** is fixed for each measure before any number is read. "Change from baseline" has a clear sign. "Reduction" or "improvement" can be written either way, so those titles are left out. So are outcomes whose description turns the sign around, such as "baseline minus week 13".

**Which time point.** The latest one while the placebo was still given, and at least two weeks in. If the placebo group moved to a real drug at week 16, only results up to week 16 count.

**Which kind of placebo.** From the registry's text about the placebo itself. If that doesn't say, we use the text about its group, and then the drug it has to match.

| Kind | What counts |
|---|---|
| **Pill** | tablets, capsules, anything swallowed |
| **Needle** | injections and infusions, into the skin, muscle, joint or vein |
| **Cream** | creams, gels and patches |
| **Inhaler, nasal spray** | as named |
| **Device** | sham brain stimulation, lasers, electrical stimulation, sham acupuncture |

Groups that got two kinds at once, such as a pill and an injection, are a kind of their own. If the text doesn't say, the trial is left out.

**Which groups.** The placebo group with the most people, and at least 10. We leave out groups that changed treatment, and those whose title names another treatment. That treatment may have started together with the placebo, and people could be getting better because of it.

**Which trials are left out.** Cluster and crossover trials, and trials that told people they were getting a placebo. Trials around surgery or a planned exposure to an allergen. And trials where people were on the real drug first and then moved to a placebo, because those people may get worse.

**The choices are already made.** The list was fixed before any number was read, and its checksum (SHA-256) is `774cda8d82737798e35e1525995af137c3f7048d5c6d43fa0fe627c508478b37`.

**How good are the choices?** Rules that read words make mistakes, so samples were read against the registry's text. The first second reader found 10 clear mistakes in 100. We tightened the rules, and another reader found 5 in 150, such as people who had just come off the real drug. We fixed those and similar ones that a search turned up. In all, 38 trials are left out by name, with the reason for each in `code/left_out.csv`. A few percent of the choices may still be wrong. Nobody knew any result when these calls were made.

## 5. Predictions

**The scale.** Improvement is the average change divided by its SD, positive when people get better, with the usual correction for small samples. A value of 0.5 means that the average person improved by half an SD. Standard errors and intervals are turned into SDs. A placebo group with a change of more than 3 SDs in either direction probably has a typing error, so it is left out and counted.

**The gap.** One weighted regression per level compares needles with pills inside each condition. It adjusts for six facts about each trial, all known before the results: the year it started, the length of treatment, the number of people, the chance of getting the real drug, whether its title points to sicker people ("severe", "inadequate response"), and whether the average was adjusted by a model. Then we average the gaps over conditions. The average allows the true gap to differ from one condition to the next, and its interval widens to match (a random-effects average with Hartung-Knapp intervals).

- **H1. Needles beat pills for what people feel.** The average gap is above zero.
- **H2. The gap is larger for what people feel than for what is measured.** The difference between the two average gaps is above zero. The two averages are treated as separate, although some trials are in both.

| | Supported if | Contradicted if | Otherwise |
|---|---|---|---|
| **H1 and H2** | the whole 95% interval is above **0** | the whole 95% interval is below **0.1** SDs | unclear |

A gap under 0.1 is too small to matter to a patient, and about a third of what was found for arthritis. "Contradicted" therefore means "no gap worth having". With fewer than three conditions there is no verdict. An interval such as 0.01 to 0.09 counts as supported, and we will say that the gap is too small to matter.

**How the two are read together:**

| H1 | H2 | What we will say |
|---|---|---|
| supported | supported | Needles come with more relief, mostly in what people feel. This fits a stronger placebo, though sicker people in needle trials could still explain it. If needles look clearly *worse* on measured outcomes, we say that H2 passed partly for that reason. |
| supported | unclear | Needles come with more relief, and we can't tell why. |
| supported | contradicted | If the gap for measured outcomes is itself above zero: needle trials look better on everything. This points to the trials or to changed habits, and not to perception. If not, we can't tell why. |
| contradicted | any | A pill does about as well as a needle, across these conditions. |
| unclear | any | Too uncertain to rank needles and pills. |

Both predictions are reported whatever they show. They use some of the same trials, and there is no correction across the two.

## 6. Reported as estimates, without a test

1. **The ranking.** Each kind against pills, for what people feel, what raters score and what is measured, wherever at least two conditions have two trials of each. A kind whose interval runs more than 0.3 SDs either way is listed as "not enough trials to rank".
2. **Sham devices.** Only 14 trials can be set against pills on what people feel, in five conditions. In made-up data the interval ran about 0.33 SDs either way, so this will probably be too uncertain to rank. Another 9 trials have clinicians' scores of depression, which is where most of the sham brain stimulation is, and we give those on their own.
3. **Every condition on its own,** so that readers can look up theirs.
4. **The same people, two outcomes.** In trials that report both, we take what people feel minus what is measured in the same placebo group, and compare needles with pills. Only asthma, COPD and rheumatoid arthritis have enough trials, so this will be rough.
5. **The gap as a share.** The gap divided by the improvement on pills, for each level where pills improve by at least 0.1 SDs. Section 7 says why. In made-up data, measured outcomes fell short of that about half the time, so this check may not be available.
6. **Other choices,** each with H1 and H2 again:
   - without the six adjustments;
   - without knee and hip arthritis and migraine, where the answer is partly known, and then without each condition in turn;
   - primary outcomes only; plain averages with an SD only; trials started in 2010 or later; trials up to 26 weeks; very large values kept;
   - for H2, without weight, blood sugar and blood pressure, which people can change by eating or moving differently.

Anything else is exploratory and labelled so.

## 7. Can these fail?

We made up whole studies with the numbers of trials that we counted, assuming that 80% turn out usable, and ran the full analysis on each (`code/simulated/power.py`). In all of them, trials of the same condition differ by an SD of 0.3 for what people feel and 0.24 for what is measured, for reasons that have nothing to do with the placebo. The true gap also differs between conditions, by an SD of 0.1. We ran 300 studies for each row. The table shows the percentage that supported each prediction, with the percentage that contradicted it in brackets.

| What is really going on | H1 | H2 |
|---|---|---|
| **Needles and pills do the same** | 3 (38) | 4 (24) |
| **Needles feel better by 0.1** | 31 (2) | 22 (2) |
| **... by 0.2** | 86 (0) | 66 (0) |
| **... by 0.3** | 100 (0) | 95 (0) |
| **... by 0.2 for what people feel, and 0.1 for what is measured** | 89 (0) | 22 (2) |
| **... by 0.3 and 0.1** | 99 (0) | 66 (0) |
| **Needle trials look better by 0.2 on everything** | 87 (0) | 1 (22) |
| **Needle trials are newer, and everyone improves more over the years** | 2 (36) | 2 (25) |
| **Needle trials take sicker people, and their titles say so** | 1 (32) | 1 (24) |
| **Everyone in needle trials improves 30% more, on everything** | 84 (0) | 51 (0) |
| **Needles feel the same, and look worse by 0.15 on what is measured** | 1 (28) | 45 (0) |
| **Needles feel better by 0.1, and look worse by 0.1 on what is measured** | 31 (1) | 66 (0) |
| **Needles and pills do the same, and trials disagree more (0.45)** | 1 (20) | 1 (20) |
| **Needles feel better by 0.2, and trials disagree more (0.45)** | 61 (0) | 49 (0) |

- **Both can fail.** If needles and pills do the same, H1 is contradicted in 38% of the studies and supported in 3%. The rest are unclear.
- **H2 does its job** when needle trials look better by the same amount on everything. H1 passes, and H2 almost never does.
- **A gap of 0.2 would usually be found,** and that is less than the 0.29 published for arthritis. A gap of 0.1 would often be missed.
- **H2 can be fooled, and this is the biggest weakness.** Suppose needle trials take people who improve 30% more on everything. Pain improves a lot on any placebo and cholesterol hardly at all, so 30% more is a visible gap for pain and nothing for cholesterol. H2 then passes in half of the studies. The same goes for sicker people whose trial doesn't say so in its title. That is why the gap is also reported as a share, and why "supported" is worded with care in section 5.
- **H2 can also pass because needles look worse on what is measured,** and not because they feel better. So the gap for measured outcomes is always shown beside it.
- **With only half of the trials usable,** a gap of 0.2 for what people feel would support H1 in 56% of the studies and H2 in 42%.

## 8. What this can't show

- *That a needle causes more relief.* Nobody was given a needle or a pill by chance. That takes a trial with both, and our result can say whether one is worth running, and how large it should be.
- *How large the placebo effect is.* Time and chance are part of every number here.
- *What people truly feel.* We only have what they report. Some may say that they feel better to be polite.
- *How sick people were at the start.* Most trials post the starting score somewhere else or not at all, so we can't adjust for it.
- *Whether salt water is a true placebo.* In a sore joint, an injection of fluid may help by itself.
- *Trials that aren't here.* We leave out trials that report only final scores, or only the share of people who responded. Many small device trials do that.

## 9. Code, checks, and what had been seen

**Code.** `code/download.py` gets the words, and later the numbers for the chosen trials. `code/words.py` and `code/choose.py` make the choices, `code/values.py` reads the numbers, and `code/analyze.py` runs sections 5 and 6. All steps ran from start to finish on made-up records in the registry's format, and found the answer that was built in (`code/simulated/test_pipeline.py`). `code/test_models.py` checks the regression and the average against statsmodels, and the word rules against examples. A second download gave the same choices as the first, under the first version of the rules. `code/values.py` skips and counts any outcome that changed in the registry since the choices were made. The numbers are read for the first time after this plan locks. After the results, the main numbers are computed again with separate code. Only summary tables are shared. Any change goes in a dated `AMENDMENT-YYYY-MM-DD.md` before the affected analysis is run.

**What had been seen before registration.**

- **The words of 17,009 trials:** titles, descriptions, conditions, group names, outcome titles, units, planned numbers of people and dates. The titles and groups of several hundred chosen outcomes were read to check the rules.
- **One trial's results, by mistake.** While testing the download, we opened the full results of NCT06230523, a trial of a weight loss injection. Its placebo group's change in weight was among them. The trial is left out of everything.
- **Published results** in section 1. Many of those trials are also in the registry.
- **Another plan on the same registry.** [P-0023](../P-0023-treatment-response/PREREGISTRATION.md) asks which drugs make people's results more spread out than placebo does. Its run started on the day this plan was written, in a separate AI session, and it reads the averages and SDs of many of the same placebo groups. The AI that wrote this plan has seen how many trials P-0023 uses, but none of its averages, SDs or results. P-0023 doesn't compare kinds of placebo.
- **Made-up trials.** Section 7 came before the plan was fixed. A third prediction, that sham devices beat pills, became an estimate because the made-up studies showed that there are too few trials to settle it.
- **Two second readers.** Both were separate AI sessions that hadn't written the plan, and both read words only. The first checked the plan against the code and the counts, reran the choices and tests, and compared section 1 with the abstracts. It found wrong choices, a code step that could have read the wrong row of numbers, and a second way for H2 to mislead. It also asked us to move clinicians' depression scores out of "what people feel". We made these changes, and the numbers in sections 3 to 7 are from after them. The second reader checked the new list of trials (section 4).

## Sources

- Bannuru RR et al. (2015). Effectiveness and implications of alternative placebo treatments: a systematic review and network meta-analysis of osteoarthritis trials. *Annals of Internal Medicine* 163(5):365-372, doi [10.7326/M15-0623](https://doi.org/10.7326/M15-0623).
- Brunoni AR et al. (2009). Placebo response of non-pharmacological and pharmacological trials in major depression: a systematic review and meta-analysis. *PLoS One* 4(3):e4824, doi [10.1371/journal.pone.0004824](https://doi.org/10.1371/journal.pone.0004824).
- de Craen AJ et al. (2000). Placebo effect in the acute treatment of migraine: subcutaneous placebos are better than oral placebos. *Journal of Neurology* 247(3):183-188, doi [10.1007/s004150050560](https://doi.org/10.1007/s004150050560).
- Fässler M et al. (2015). A systematic review found no consistent difference in effect between more and less intensive placebo interventions. *Journal of Clinical Epidemiology* 68(4):442-451, doi [10.1016/j.jclinepi.2014.11.018](https://doi.org/10.1016/j.jclinepi.2014.11.018).
- Guo et al. (2026). Placebo response on the weight change and its influencing factors in overweight or obesity with or without diabetes: a meta-analysis of 182 anti-obesity medications trials. *Communications Medicine* 6(1), doi [10.1038/s43856-026-01659-7](https://doi.org/10.1038/s43856-026-01659-7).
- Hróbjartsson A, Gøtzsche PC (2010). Placebo interventions for all clinical conditions. *Cochrane Database of Systematic Reviews* (1):CD003974, doi [10.1002/14651858.CD003974.pub3](https://doi.org/10.1002/14651858.CD003974.pub3).
- Kaptchuk TJ et al. (2006). Sham device v inert pill: randomised controlled trial of two placebo treatments. *BMJ* 332(7538):391-397, doi [10.1136/bmj.38726.603310.55](https://doi.org/10.1136/bmj.38726.603310.55).
- Lin et al. (2020). Age, sex, disease severity, and disease duration difference in placebo response: implications from a meta-analysis of diabetes mellitus. *BMC Medicine* 18:322, doi [10.1186/s12916-020-01787-4](https://doi.org/10.1186/s12916-020-01787-4).
- Makita et al. (2026). Magnitude and determinants of placebo response in acute migraine trials: a systematic review and meta-analysis. *Neurology* 107(3):e218213, doi [10.1212/WNL.0000000000218213](https://doi.org/10.1212/WNL.0000000000218213). A correction was published ([10.1212/WNL.0000000000218640](https://doi.org/10.1212/WNL.0000000000218640)). We couldn't read it, so the numbers here are from the original abstract.
- Meissner K, Distel H, Mitzdorf U (2007). Evidence for placebo effects on physical but not on biochemical outcome parameters: a review of clinical trials. *BMC Medicine* 5:3, doi [10.1186/1741-7015-5-3](https://doi.org/10.1186/1741-7015-5-3).
- Meissner K et al. (2013). Differential effectiveness of placebo treatments: a systematic review of migraine prophylaxis. *JAMA Internal Medicine* 173(21):1941-1951, doi [10.1001/jamainternmed.2013.10391](https://doi.org/10.1001/jamainternmed.2013.10391).
- We read the abstracts of these papers, found through PubMed.
- Methods learned from other plans here: the rules for time points and the random-effects average come from [P-0023](../P-0023-treatment-response/PREREGISTRATION.md), and the "Can these fail?" table from [P-0018](../P-0018-mri-worth-it/PREREGISTRATION.md).

## What came from the human contributor

- **The idea.** They asked which placebo is most effective, as a way into the question on perception, and suggested including a head coil.
- **Going ahead with this question** as a second plan next to another one.
- **How it should read:** a professional title, a positive framing, few formulas and simple examples, with this section at the end.
- **No peeking.** They want plans that come before the data are seen, with any earlier look disclosed.

## What came from AI

- **The design:** comparing needles with pills inside each condition, and using measured outcomes as a check on what people feel (sections 2 to 5).
- **The predictions** and what counts as supported (section 5).
- **The data source,** the choice of trials, conditions and measures, and the literature search (sections 1, 3 and 4).
- **The code, the made-up trials and the text,** and the mistake in section 9.

No human check of the numbers or the code is on record yet.

Written by: AI (drafted by Claude). A human contributor, who stays anonymous, chose the direction. The two sections above say what came from each.
