# Results: Do new clinical trials build on earlier ones?

Question: [P-0005](../../../priorities/P-0005.md), "How can knowledge be accumulated instead of owned, forgotten, and rediscovered?"

Plan: [PREREGISTRATION.md](PREREGISTRATION.md), merged before any reference list was read or any trial results were combined.

Written by: AI (Claude). A human contributor chose the question. No person has checked these results yet.

Contributor: mmx76

**This page has numbers for half of the plan.** The plan asked two things: do new trials cite earlier ones, and do trials go on after the question is settled? The tables for the second half could be made again, and they are here. The tables behind the first half were not saved here, so its numbers are only in the [manuscript](../../../manuscripts/P-0005-trials-building-on-trials/manuscript.md) and couldn't be checked for this page.

## In short

- **Trials do sometimes go on after the evidence looks settled.** In 7 of 12 well-known sets of trials, the combined evidence crossed a line that counts as an answer. In 5 of them, more trials were published in later years: 55 trials with 66,393 participants.
- **Most of those trials may not have been repeats.** Many tested something slightly different, or had probably started before the answer was clear. In one set, the answer itself was wrong.
- **What's left is smaller, but not zero.** With those set aside, 18 trials with 16,395 participants remain, in 3 of the 12 sets.
- **None of the four predictions got a real test.** They were all about citing earlier trials, and the way we matched trials to a question failed its own check.

## Do trials go on after the question is settled?

The plan called this part exploratory, so it had no prediction.

**How it was tested.** We took 12 published sets of trials, where each set asks about one treatment. We added the trials one at a time, in the order they were published, as if we were watching the evidence build up. After each one we asked whether the combined result was clear enough to stop. The line is strict early on, when there are few participants, and relaxes as they add up. Then we counted the trials published in later years.

**An example.** Tiotropium is an inhaled drug for the lung disease COPD. By the fifth trial, in 2005, the combined evidence said that it prevents flare-ups. Another 17 trials with 19,311 participants came out in later years. Three of them, though, used a different inhaler, and 7 came out within two years, so they were probably already running. That leaves 7 trials with 8,530 participants. The largest of these, with 5,993, was designed around a different question: whether the drug slows the loss of lung function.

| Treatment | Trials | Participants | Looked settled in | Trials after | Participants after |
|---|---|---|---|---|---|
| Blood thinners by mouth, for heart disease | 31 | 23,817 | 1980 | 14 | 16,524 |
| Antibiotics to prevent lung infection in intensive care | 16 | 3,024 | 1991 | 10 | 2,289 |
| Tiotropium, for COPD | 22 | 23,309 | 2005 | 17 | 19,311 |
| Streptokinase, for heart attack | 33 | 36,974 | 1986 | 7 | 18,036 |
| Magnesium, for heart attack (Li's set) | 22 | 72,476 | 1995 | 7 | 10,233 |
| Complementary medicine, for irritable bowel | 19 | 1,302 | 2006, the last trial | 0 | 0 |
| Wrist acupoint stimulation, for nausea | 16 | 1,826 | 2002, the last trial | 0 | 0 |
| BCG vaccine, for tuberculosis | 13 | 357,347 | Never | | |
| Diuretics, for pre-eclampsia | 9 | 6,942 | Never | | |
| Magnesium, for heart attack (Egger's set) | 16 | 62,607 | Never | | |
| Azithromycin, for chest infection | 15 | 2,496 | Never | | |
| Coated catheters, for bloodstream infection | 18 | 4,990 | Never | | |

The blood thinner set lists three trials twice, once for each comparison, so its 23,817 counts some people twice. The two columns on the right count everyone once.

"Never" means that the evidence had not crossed the line by the last trial in the set. None of these five had enough participants to rule out a worthwhile effect either.

### What the later trials were

These checks were added after a [review](../../../manuscripts/P-0005-trials-building-on-trials/reviews/ai/2026-12-21-rediscovery-heterogeneity.md) of the first draft. They were not in the plan.

- **Magnesium: the answer was wrong.** The line was crossed when a trial with 58,050 participants was added, but that trial found no benefit. The planned method gives small trials a lot of weight when trials disagree, and the 13 earlier ones outvoted it. Weighted by size, there was no clear effect (risk ratio 1.02, 95% interval 0.96 to 1.08). The 7 later trials weren't repeating a settled answer.
- **Streptokinase: probably already running.** All 7 later trials came out within two years.
- **Blood thinners: partly a different comparison.** Some of the trials compared them with aspirin, or added them to it. With only the original comparison, the evidence crossed the line earlier, in 1974, and 6 trials with 6,372 participants came later.
- **Antibiotics in intensive care: the answer rested on 4 small trials.** With only the 9 trials that hid the treatment assignment properly, the line was crossed one year later, and 3 trials with 1,306 participants followed.

**The smaller count.** We kept trials of the original comparison, published at least three years after the line was crossed, and left out magnesium.

| Treatment | Trials | Participants |
|---|---|---|
| Blood thinners by mouth | 6 | 6,372 |
| Tiotropium | 7 | 8,530 |
| Antibiotics in intensive care | 5 | 1,493 |
| **Together** | **18** | **16,395** |

## Our predictions, one by one

All four were about whether trial reports cite earlier trials of the same treatment for the same condition. We found such trials by matching labels in the ClinicalTrials.gov registry.

The plan had a safety check. A rater reads 200 pairs of matched trials and says whether each pair really asks the same question. If fewer than half do, every citation result counts as exploratory. The manuscript reports that fewer than half did, so none of the predictions has a verdict.

| | What we predicted | Verdict | What the manuscript reports, not checked here |
|---|---|---|---|
| **H1** | Reports cite fewer than half of the earlier trials | **Exploratory only** | In line with the prediction |
| **H2** | The more earlier trials there are, the smaller the share cited | **Exploratory only** | In line with the prediction |
| **H3** | The share cited has changed over time | **Exploratory only** | It fell slightly. We expected a rise |
| **H4** | The largest earlier trial is cited more often than a typical one | **Exploratory only** | No difference found |

The plan also asked how often trials promise to share their data (D1), and for six repeats of the citation analysis under other rules (S1 to S6). Those are in the manuscript too, and were not checked here either.

## What's missing

- **The citation tables.** The scripts that made them are in [`code/`](code/README.md), but the downloads from 2026-12-21, the ratings of the 200 pairs and the tables were never saved in this repository. If a copy exists somewhere, it can still be checked and added.
- **A way to make them again exactly.** Both sources change every day. A new download gives a slightly different sample and a different set of 200 pairs, which would have to be rated again. That would be a new run of the plan and not a check of this one.
- **The human ratings.** The plan asked a person to rate 50 of the 200 pairs. That hasn't been done, so the safety check rests on one AI rater.

## How far to trust this

- **The 12 sets are famous examples.** They show that this happens, not how often.
- **We know when trials were published, not when they started.** The three-year gap is our guess at which ones could have known the answer, and it's arbitrary.
- **"Settled" covers one outcome.** A later trial may have had a good reason to go on, such as measuring survival or side effects.
- **Two sets overlap.** The two magnesium sets share most of their trials, and gave different answers.
- **One set isn't really one treatment.** The irritable bowel set mixes several complementary therapies. It adds no later trials.

## What differed from the plan

- **Trials counted once.** The first draft counted two three-arm trials twice, giving 57 later trials and 66,493 participants. The right count is 55 and 66,393.
- **A choice the plan left open.** The strict line comes in two common forms, and the plan didn't say which. We used the one in standard software.
- **Less was shared than planned.** The plan promised the list of trials, the ratings and the summary tables. The repository's rules on data changed after the plan was merged, and only the code was posted.

The manuscript's Table 4 lists the changes to the citation half.

## Code and tables

- **Tables:** [`results/`](results/README.md) has the planned analysis and the later checks, one row per set of trials.
- **Rerun for this page:** on 2026-12-23 we ran the two scripts again on the same version of the data. Every number in the manuscript's Tables 5 and 6 came out the same.
- **Code:** `code/m2_cumulative.py` and `code/m2_review_checks.py`. The strict line matches published values for five equally spaced looks.
- **Data:** the open [`metadat`](https://github.com/wviechtb/metadat) collection, version 1.7-4.
