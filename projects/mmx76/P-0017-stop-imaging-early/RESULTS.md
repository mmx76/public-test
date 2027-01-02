# Results: How early can you determine if a study/trial is doomed to fail?

Question: [P-0017](../../../priorities/P-0017.md), "How early can you determine if a study/trial is doomed to fail?"

Plan: [PREREGISTRATION.md](PREREGISTRATION.md) and its [amendment](AMENDMENT-2026-12-23.md), both merged before any brain measure was opened.

## In short

**The question.** Brain scans are expensive. Could a study check its evidence after every scan, and stop once it's clear that there is nothing big enough to find?

**How it was tested.** We replayed studies of 128 scans, drawn from 2,396 real people, one scan at a time. After each scan we updated two e-values, which are running scores of the evidence. One counts toward a difference between the groups. The other counts toward no difference that matters, meaning half a standard deviation (SD) or more. A study is "doomed" if the whole dataset shows less than that.

**What we found.**

- **Most doomed studies could stop early.** The check caught 58% of them before the last scan (95% interval 52% to 63%).
- **They stopped around scan 76.** Hardly any were caught in the first 32 scans, and 20% were caught by scan 64. On average, a doomed study used 97 of its 128 scans.
- **Order did no harm that we could see.** Real scanning order and one site after another gave about as many wrong calls as shuffled orders.
- **How well it works depends on the comparison.** It caught 74% of doomed autism studies, but only 44% of those comparing men with women.
- **One look halfway did about as well** at catching doomed studies. It caught 61% of them, all at scan 64.

## The two predictions

| | Prediction | Needed | Found (95% interval) | Verdict |
|---|---|---|---|---|
| **H1** | More than half of doomed studies are caught before 128 scans | whole interval above 50% | 57.6% (52.1% to 63.1%) | **Supported** |
| **H2** | Order adds fewer than 5 wrong calls per 100 studies | both intervals below 5 | Real order: −0.4 (−1.6 to 0.9). Site by site: 0.2 (−0.9 to 1.4) | **Supported** |

**Without the Precision Aging Network, both verdicts are the same.** The amendment asked for this second look, because that dataset's dates were moved by up to 15 days. H1 then rests on autism alone, at 74.7% (68.6% to 80.8%). For H2, the real order gave −0.4 extra wrong calls (−2.1 to 1.3) and site by site gave 1.2 (−0.6 to 2.9).

![Two panels of estimates with 95% intervals](results/figure1.svg)

**Figure 1. Both predictions, all together and for each comparison.** Left: share of doomed studies caught by the e-value check. Right: extra wrong calls compared with shuffled orders of the same people. Filled points are the tests, and open points are each comparison alone. The three open points on the right are the parts of "site by site".

**H1 leans on autism.** Twenty of the 30 comparisons were doomed: all ten measures for autism, nine for men and women, and one for age. That single measure for age, the hippocampus, differs by 0.49 SD, just short of the line, and only 16% of its studies were caught. The three comparisons were fixed in the plan, so another mix would give another average.

**The real-order half of H2 was easy to pass.** In 24 comparisons with ten measures each, the real order gave one wrong call out of 240. Many of these small studies ended with no answer, which isn't counted as wrong. The plan expected this, so it is weak evidence.

## How early?

![Share of doomed studies stopped, by the number of scans done](results/figure2.svg)

**Figure 2. When doomed studies are stopped.** The share of doomed studies that each method had stopped for "nothing that matters", by the number of scans done. The 20 doomed comparisons count equally.

**An example.** Take a study of 128 people that asks whether the putamen is smaller in autism. In the whole dataset of 1,273 people the difference is 0.02 SD, so the study is doomed. The e-value check stopped 80% of such studies early, and the usual stop for autism was at about scan 67.

**Comparing men with women takes longer because of head size.** Men have larger heads on average, and the model adjusts for head size. That leaves less information about sex itself, so 128 scans are worth only about 70. In the autism studies they are worth 120 (`results/information.tsv`). We added this check after seeing the results, so it is exploratory. A study can work out the same number beforehand, to see how much its covariates will slow it down.

## What it saves, and what it costs

| | Doomed studies caught | Scans used, doomed studies | Saved in a doomed study, at $500 to $650 a scan hour | Finds a difference of 0.5 SD or more |
|---|---|---|---|---|
| **E-values, after every scan** | 58% | 97 of 128 | $15,000 to $20,000 | 82% |
| **Wald's test, after every scan** | 63% | 97 of 128 | $16,000 to $20,000 | 89% |
| **One check halfway** | 61% | 89 of 128 | $19,000 to $25,000 | 92% |

The last column counts studies of 128 scans at most. We assume an hour of scanning for each person, and leave out recruitment and staff.

- **The price is missed answers.** With e-values, 14% of studies with a difference of 0.5 SD or more had no answer at 128 scans. They can go on scanning, and at 200 scans 92% had found it.
- **E-values also stop early for a difference.** Where there was one of 0.5 SD or more, they used 73 scans on average, and the halfway check used 125. Over all 30 comparisons, e-values saved 39 scans a study and the halfway check 27.
- **False alarms stayed below their limits.** The e-value check said "nothing that matters" in 4% of studies where the whole dataset showed 0.5 SD or more (limit 20%). The worst single measure was at 12%. With group labels shuffled, it said "difference" in 1.5% (limit 5%).
- **Early stops overstate the difference.** For age, studies that stopped for a difference put it at 0.81 to 1.19 SD, where the whole dataset shows 0.49 to 0.99.

## Other settings

- **The smallest difference that matters decides almost everything.** With 0.8 SD, 77% of doomed studies were caught. With 0.3 SD, 128 scans caught only 10%.
- **A stricter limit is slower.** Asking for 10 instead of 5 before saying "nothing" caught 38%.
- **Whole-brain maps don't get to stop early.** With 68 cortical regions, no study had an answer for every region by 128 scans. A study of age that stops at its first answer, after about 32 scans, leaves nearly all of the 12 regions with real differences unanswered.
- **Scan date in the model** changed little: −0.3 extra wrong calls in the real order (−1.6 to 1.0).
- **Spread of the groups:** the two groups' SDs differed by at most a third, and the false alarms above stayed low.
- **Left- against right-handed people:** 77% caught. No measure differed by more than 0.19 SD.

## What this means for a study

- **Choose the smallest difference worth finding first.** It decides whether stopping early can help at all. At 0.5 SD, 128 scans are enough to give up on most doomed studies.
- **One planned look halfway is a good, simple choice** if the only aim is to stop doomed studies.
- **Check after every scan** if you also want to stop early for a clear difference, or to keep the option of scanning more people.
- **Choose one main measure for the decision to stop.** A whole-brain map takes far longer to settle.

This is about simple volumes from one kind of scan, in group comparisons in finished studies. It says nothing about fMRI, treatment trials or changes over time.

## What differed from the plan

- **One small study dropped out.** Only 25 of the 74 scans in ds005234 (autism) passed the quality limit, which left 9 people with autism. The plan's rule drops a study with fewer than 15 people in a group, so H2 has 24 real-order comparisons and not 25. The limit also took out 51 of 137 scans in ds007694 and 19 of 87 in ds003653.
- **One of ten scans missed our agreement check.** The scans were measured on several cloud machines. We had set a limit of 0.1% for the difference between two machines, and one scan of ten was off by 0.14%. We went on, and added a [second check](CHECK-2026-12-23-machines.md) after the plan was locked. In 30 scans measured on both processor types, no measure moved by more than 0.004 SD. We checked the same way 15 scans from a third processor type, and 37 that were measured in batches before we changed the script. None moved by more than that.
- **With the processor type in the model,** H1 is 57.1% (51.6% to 62.7%), and H2 is 0.1 (−1.1 to 1.3) in real order and 0.1 (−1.0 to 1.3) site by site. The verdicts are the same.

## Code and tables

- **The analysis:** `code/`, with the commands in its [README](code/README.md). It was tested on made-up people first.
- **The second calculation:** `code/recheck.py`, by a second AI agent that worked from the plan and amendment alone. It found the same people, the same 20 doomed comparisons, the same wrong calls in the real orders and the same verdicts. Its own random draws put H1 at 58.2% (52.5% to 63.9%) and H2 at −0.3 and 0.2 (`results/recheck.tsv`). We also gave both programs the same 2,000 drawn autism studies, and their answers agreed in more than 99.9% of cases.
- **Tables:** `results/main.tsv` has both predictions for every method, `by_measure.tsv` each comparison and measure alone, `scans_and_misses.tsv` the scans used, `processor_type.tsv` the run with the processor type, and `other_estimates.tsv` the rest of the plan's section 6.
- **Data:** OpenNeuro ds007522, ds003653, ds007694, ds004466, ds005234, ds003568, ds002862 and ds004837 (CC0), and ABIDE I and II, prepared as in [P-0001](../P-0001-protected-covariate-false-positives/AMENDMENT-2026-12-21-abide.md) (CC BY-NC-SA, which also covers results made from it). No data are shared here.

## Who did what

Contributor: mmx76. A person chose the question and e-values as the method, and decided to keep the Precision Aging Network. AI (Claude) wrote the plan, the code and this page, and ran the analysis. No person has checked these results yet.
