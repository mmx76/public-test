# Pre-registration: How early can you determine if a study/trial is doomed to fail?

Question: [P-0017](../../../priorities/P-0017.md), "How early can you determine if a study/trial is doomed to fail?"

Written by: AI (drafted by Claude for the account that opens the pull request). A person chose the direction, and section 9 says who decided what. No person has run any part of this plan yet.

Status of the data: no brain measure has been opened or computed for this plan. Section 8 lists what was looked at. The numbers in section 4 come from made-up people.

## In short

**Brain scans are expensive. Could a study check itself halfway and stop if it is going nowhere?**

We replay finished MRI studies person by person. At the halfway point, a simple check looks at the difference between the two groups so far. If it is smaller than about one standard error, the study stops. Then we look at how the full study ended.

A study is **doomed** if it finds nothing with everyone scanned (p of 0.05 or more).

Two predictions:

1. **The check rarely kills a good study.** Of the studies that would have found something, it stops at most 1 in 10.
2. **It still works when people arrive in a real order.** Real order, or one site after another, adds fewer than 10 wrong calls per 100, compared with the same people shuffled.

How many doomed studies it catches, and how many scans and dollars it saves, are reported as estimates.

## 1. What is already known

- **PET.** One study has been replayed in its real order, with 40 patients with depression and 40 healthy people. It could have stopped at 54 people instead of 80, saving about 130,000 dollars or euros (Svensson et al. 2021).
- **Clinical trials.** Of seven surgical trials replayed in order, two would very likely have stopped early for futility (Parsons et al. 2022). In ten cancer trials, a halfway check would have caught some that ended with no benefit, but also stopped two that ended up looking helpful (Jitlal et al. 2012). So wrong stops are a real risk.
- **EEG and fMRI.** Planned early looks saved up to about 30% in simulations built from EEG data, with one worked fMRI example in healthy people (Veillette, Ho and Nusbaum 2023).

**What is still open.** We found no one who has replayed finished MRI group comparisons to see whether stopping early gives the right answer. This rests on a targeted search, not a systematic review. The papers were read with a tool that answers questions about the full text, not line by line.

## 2. Data

| | People | Real order? | Used for |
|---|---|---|---|
| **Precision Aging Network** (OpenNeuro ds007522) | 1,143 adults aged 49 to 79, four US sites | Yes, date and time of each scan | Both predictions |
| **Seven small group studies** (OpenNeuro) | 51 to 139 each | Yes | Prediction 2 |
| **ABIDE I and II** | 1,276 people, 563 with autism, 24 sites | No dates | Both, with shuffled orders and site by site |

The seven small studies, with the groups compared:

- ds003653: depression (39) and healthy (47)
- ds007694: low (72) and high (67) schizotypy
- ds004466: synaesthesia (102) and controls (25)
- ds005234: autism (35) and typically developing children (39)
- ds003568: depression (29) and healthy teenagers (22)
- ds002862: reading or spelling difficulty (45) and typical readers (26)
- ds004837: first-episode psychosis and healthy, 60 in all

They were found by going through the file lists of 2,636 OpenNeuro datasets for kept scan times. Some 2026 datasets were not listed by the search, so there may be more.

**Terms.** The OpenNeuro datasets are CC0. OpenNeuro asks people who download to accept a statement, and a person does that. ABIDE is CC BY-NC-SA, and results made from it carry those terms. None is on this repository's restricted or no-AI list. No data are committed.

**Shifted dates.** Some datasets move all dates by a fixed amount for privacy. That keeps the order. A dataset is left out if its dates turn out to be shifted person by person.

## 3. Methods

**Brain measures.** Ten volumes, left and right added: hippocampus, amygdala, thalamus, caudate, putamen, pallidum, accumbens, lateral ventricle (on a log scale), cerebral cortex and cerebral white matter. For the OpenNeuro scans they come from SynthSeg 2.0 in its robust mode, on the first T1-weighted scan. ABIDE already has FreeSurfer results, prepared as in [P-0001](../P-0001-protected-covariate-false-positives/AMENDMENT-2026-12-21-abide.md). The two programs are never mixed in one comparison.

**Who is left out,** decided without looking at groups: failed scans, any SynthSeg quality score below 0.65, and values more than 5 scaled median absolute deviations from the site median. A small study with fewer than 15 people left in a group is dropped.

**One comparison** is one group difference in one measure, from a linear model with age, sex, head size and scanning site. (Age or sex is left out when it is the group.) Each of the ten measures counts as its own study with one measure chosen beforehand.

**The halfway check.** After half of the people, fit the same model. **Stop if p is above 0.33.** That is a difference of less than about one standard error. If the trend so far went on, the full study would then have less than a 20% chance of p below 0.05. If a group has fewer than 5 people at that point, the study goes on.

**A wrong call** is when the check and the ending disagree. It stopped a study that would have found something, or let a doomed one go on.

### Three ways to get "another study"

| | People | Ending | What it shows |
|---|---|---|---|
| **Shuffle the order** | The same | The same | What the halfway look would show if order didn't matter |
| **Draw smaller studies** from a large dataset | Different | Different | Closer to new studies of the same kind |
| **The seven small studies** | Different | Different | Other questions, scanners and patients |

Shuffling is a cheap way to make many versions of a study, and it works like a permutation test: the real order is one of all the orders that could have happened. If order doesn't matter, the real one should look like the rest.

But shuffles vary less than new studies would. They share the same people and always reach the same ending. By theory, the halfway result varies half as much (in variance) between shuffles as between new studies. So prediction 1, which is about new studies, uses drawn studies. Prediction 2, which is about order, uses shuffles.

## 4. What made-up people showed

**What arithmetic already settles.** Two things need no real data, so neither is a prediction.

- *Doomed studies caught.* In every made-up world, the check caught about two thirds of them. Even if nothing real is ever found, the number is about 70%. Finding "at least half" would prove nothing.
- *Shuffles alone.* When order doesn't matter, the chance that the check stops a study depends only on its final p-value:

| The full study ends at p = | 0.5 | 0.2 | 0.05 | 0.01 | 0.001 |
|---|---|---|---|---|---|
| Shuffled orders that the check stops | 74% | 53% | 28% | 12% | 3% |

So a study that barely succeeds is easily killed, and a clear one almost never is. How often good studies are killed depends on how clear real findings are, and that is what prediction 1 measures.

**Can the predictions fail?** We simulated both datasets and the seven small studies, 50 times for each world (`code/simulate.py`, full table in `code/simulated/can_it_fail.tsv`):

| Made-up world | Good studies wrongly stopped | Prediction 1 supported / contradicted | Extra wrong calls, real order | Extra, site by site | Prediction 2 supported / contradicted |
|---|---|---|---|---|---|
| Small effects | 17% | 0% / 82% | 0 | 0 | 98% / 0% |
| Medium effects | 11% | 0% / 8% | 0 | 0 | 98% / 0% |
| Large effects | 7% | 74% / 0% | 0 | 0 | 100% / 0% |
| Sites differ a little | 12% | 0% / 18% | 0 | +3 | 96% / 0% |
| Sites differ a lot | 11% | 0% / 16% | +1 | +13 | 0% / 30% |
| Patients scanned first, scanner drifts | 12% | 0% / 12% | +6 | 0 | 32% / 0% |
| The effect fades over the study | 17% | 0% / 98% | +4 | 0 | 64% / 0% |

The rest were inconclusive. Extra wrong calls are per 100.

- **Prediction 1 can go either way,** depending on how large real effects are. With medium effects it would probably be inconclusive.
- **Prediction 2 can fail through sites.** The real-order half can show that order does little harm, but it would hardly ever prove a harm above 10. There are only 26 real orders, giving 45 comparisons of two groups. In made-up data, their count of wrong calls moved by about 5 per 100 either way through luck alone.

## 5. Hypotheses

Each result has a 95% interval. Both are reported, with no correction across them.

**H1. The check rarely kills a good study.** Of the drawn studies that find something with everyone scanned, the halfway check stops fewer than **10%**.

- *Studies:* 100 people each, 50 against 50, in a shuffled order. There are four group comparisons with 1,000 drawn studies each: autism (ABIDE, from as few randomly chosen sites as give 50 people a group), and older against younger (65 and over), men against women, and left- against right-handed, without people who use both (all Precision Aging Network).
- *Why these four:* they were picked to range from probably nothing (handedness) to clear differences (age). The mix affects the answer, so it is fixed here, and each comparison is also reported alone.
- *Measure:* all studies and measures counted together.
- *Interval:* 500 bootstrap samples of people, and of sites for ABIDE, each with new drawn studies.
- *Verdict:* **supported** if the whole interval is below 10%, **contradicted** if it is all above, and otherwise **inconclusive**.

**H2. Order does little harm.** Compared with shuffled orders of the same people, wrong calls go up by fewer than **10 per 100**, both in real order and site by site.

- *Real order:* the Precision Aging Network is dealt like cards into 19 studies of about 60. Each keeps its real order and lasts as long as the whole study did, from the first site alone to all four. Each is used twice, for age and for sex. With the seven small studies that makes 45 comparisons, counted equally. The interval comes from 1,000 shuffles of each study.
- *Site by site:* in drawn studies, each site finishes before the next starts, in a random order of sites. Precision Aging Network: 100 people from each of the four sites, for age and for sex. ABIDE: everyone at 6 randomly chosen sites, for autism. The three count equally, with 300 drawn studies each and 20 shuffles of each. The interval comes from 500 bootstrap samples, as in H1.
- *Verdict:* **supported** if both intervals are below 10, **contradicted** if either is all above, and otherwise **inconclusive**.
- *Also reported:* the permutation p-value for "the real order gives more wrong calls than shuffled ones". It can show that order matters, even when the harm is below 10.

**What H2 can't show.** One aging study, seven small studies and one autism collection don't cover all the ways that recruitment goes wrong. Dealing one dataset into 19 studies gives 19 sets of people, but only one history of sites and scanners. ABIDE has no dates, so its site order is made up. The four Precision Aging Network sites are too few to speak for sites in general.

## 6. Reported as estimates, without a test

1. **How early?** Doomed studies caught and good ones wrongly stopped, with the check after 20%, 30% and so on to 80% of people, each with the same 20% rule. This is the closest answer to the question itself. In made-up data with medium effects, a check at 30% caught 51% and wrongly stopped 18%. At 70% it was 79% and 7%.
2. **Scans and money saved.** Scans saved by the halfway check, times an hour of 3T scanning at 500 to 650 dollars. That is the range on the public pages of three US universities (Utah, Kentucky and Wayne State). Recruitment and staff cost extra and aren't counted.
3. **Stopping for success too.** Five planned looks, with standard limits (O'Brien-Fleming type) and the 20% rule. This gives scans saved, findings lost, and how much early successes overstate the effect.
4. **Findings that hold up.** H1 again, counting only findings that the whole dataset also shows. Killing a fluke is no loss.
5. **Whole-brain maps.** The volumes of 68 cortical regions in the Precision Aging Network. How many scans are saved if a study waits until every region is settled, and how many regions are missed if it stops at the first one.
6. **Other sizes and settings.** Drawn studies of 60 and 200 people, rules of 10% and 30% in place of 20%, and each dataset and measure alone.
7. **A check on the code.** Group labels shuffled, so that nothing is real.

Anything else is exploratory and labelled so.

## 7. Code, checks and what is shared

The code is in `code/`, with tests on made-up people (`code/test_code.py`). The scripts that read real files are written after this plan locks. After the results, the main numbers are computed again with separate code. Only summary tables are shared.

Any change goes in a dated `AMENDMENT-YYYY-MM-DD.md` beside this file before the affected analysis is run.

## 8. What had been seen before registration

- **OpenNeuro.** File lists, scan times, dataset descriptions, and participant tables (age, sex, site and group). No image and no brain measure. For ds004837, the group table wasn't opened.
- **What the scan times showed.** Groups often don't arrive evenly. In ds007694, the first quarter of scans had 26 people with low schizotypy and 8 with high. In ds003568, the first quarter had 11 patients and 1 healthy person. The Precision Aging Network began at one site in 2022, and almost all scans at the other three date from 2023 on.
- **ABIDE is not a blind test.** P-0001 already compared autism with typical development on similar measures in the same people, as an exploratory result. The session that wrote this plan read P-0001's amendment, not those results.
- **Simulations.** Those in section 4 changed the plan. An earlier version also predicted that at least half of doomed studies are caught, which can't fail. It also had a line of 5 extra wrong calls, which the few real orders are too few to test. That became 10.
- **A view held beforehand.** A person who directed this plan likes sequential testing and wants to save human effort. The lines and verdict rules are fixed here, and the result is reported whichever way it comes out.

## 9. Who decided what

**A person:**

- asked whether sequential testing could end imaging studies early and save money, where scans are expensive;
- chose this question for it;
- questioned a first version with three predictions, pointed out that replaying against shuffled orders is like a permutation test, and agreed to merge order and sites into one;
- saw shuffling the order as a way to emulate many new studies.

**AI:**

- suggested the replay, the first three predictions and the merge into two;
- noted that shuffles vary less than new studies, and added the drawn studies;
- chose the datasets, the ten measures, the halfway rule, the four comparisons, study sizes, both lines, the intervals and the estimates in section 6;
- searched the literature, ran the simulations, and wrote the code and this text.

## Sources

- Billot B et al. (2023). SynthSeg: segmentation of brain MRI scans of any contrast and resolution without retraining. *Medical Image Analysis*. arXiv 2107.09559. Code: github.com/BBillot/SynthSeg.
- Jitlal M et al. (2012). Stopping clinical trials early for futility: retrospective analysis of several randomised clinical studies. *British Journal of Cancer*, doi 10.1038/bjc.2012.344.
- Parsons N et al. (2022). Group sequential designs in pragmatic trials: feasibility and assessment of utility using data from a number of recent surgical RCTs. *BMC Medical Research Methodology*, doi 10.1186/s12874-022-01734-2.
- Svensson JE, Schain M, Knudsen GM, Ogden RT, Plavén-Sigray P (2021). Early stopping in clinical PET studies: how to reduce expense and exposure. *Journal of Cerebral Blood Flow and Metabolism*, doi 10.1177/0271678X211017796.
- Veillette JP, Ho L, Nusbaum HC (2023). Permutation-based group sequential analyses for cognitive neuroscience. *NeuroImage*, doi 10.1016/j.neuroimage.2023.120232.
- Scan prices, read on 23 December 2026: mrc.wayne.edu/pricing, medicine.utah.edu/radiology/research/ucair/mri-recharge, research.uky.edu/mrisc/rates-policies.
