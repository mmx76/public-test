# Pre-registration: Sequential verification of a transferred cut-off for AI that reads chest X-rays for tuberculosis

Question: [P-0024](../../../priorities/P-0024.md), "How many local patients does it take to check an AI tool whose cut-off was set somewhere else?"

Contributor: mmx76

Status of the data: no AI score and no accuracy has been opened. The numbers of people, dates and test results have been counted. Section 7 lists everything seen.

## In short

**A clinic can check a borrowed AI tool on its own patients, and stop as soon as the answer is clear. We test how often such a check goes wrong when patients come in their real order.**

Artificial intelligence (AI) that reads chest X-rays for tuberculosis (TB) gives each person a score. A cut-off turns the score into "send for a TB test" or "don't". The clinic borrows that cut-off, as a lab borrows a reference interval, and it should come with a promise: at most 10% of people with TB are missed.

*The check is a bet.* The clinic starts with 1 dollar and bets that the promise is broken. Its money doubles each time the AI misses a person with TB, and shrinks by a ninth each time the AI catches one.

- **At 20 dollars, the promise is broken.** The tool falls short here.
- **At 5 cents, the tool passes.** It is shown to miss fewer than 20%.

So a good tool can win as well as a bad one lose, and each side is wrong at most 5% of the time. On average the bet ends after about 70 people with TB, and one in ten needs more than about 140. A check with a fixed number and the same error rates always needs 135.

**What isn't known** is whether those error rates hold with real patients. The calculation assumes that every month is alike. If the AI misses more people in some months than in others, any check done within a few weeks can catch a bad month and blame the tool. We replay the check on up to 23,907 people from Dhaka, Bangladesh, in the order they were seen.

**One prediction:** in real order, the check makes the wrong call less than 10% of the time, which is twice the rate it promises.

## 1. What is already known

- **Cut-offs don't travel well.** Products and settings need different cut-offs (Qin et al. 2021), and so can two versions of one product (Qin et al. 2022; Codlin et al. 2025). The World Health Organization's toolkit asks programs to do a local study first (WHO 2021).
- **That study has a fixed size.** For a tool that catches 90% of TB, the toolkit asks for 138 people with TB and as many without. Its aim is to estimate accuracy to within 5 points, not to test a promise, so we don't compare sizes with it directly. It has no early stopping.
- **Stopping early is an old idea.** Sequential designs for sensitivity go back to at least Shu et al. (2007), and Fleming et al. (2024) give rules with a few scheduled looks. Zapf et al. (2020) review the field.
- **Betting on a deployed model exists too.** Podkopaev and Ramdas (2022) test whether its errors have grown. Open software does the same for sensitivity (Imanov 2026), and its companion plans fixed-size local checks. Their examples use made-up patients.
- **One TB program adjusted its cut-off as people came in** (Carnimeo et al. 2026). It went by how many were referred, with no control of errors.

Here, the method is not new. What is new is the use, and the test of whether real arrival order breaks it. We found no study of that for TB X-rays. This rests on a targeted search of PubMed, arXiv and the web, not a systematic review.

This is the question of [P-0007](../P-0007-verify-reference-interval/) for one-sided limits with two promises. P-0007 could not study real arrival order, because its data had no exact dates.

## 2. The check

Each person with TB is either caught or missed. The promise is a miss rate of at most $p_0 = 10\%$, from the World Health Organization's target of 90% for a test that decides who needs a TB test. A rate of $p_1 = 20\%$ is clearly short of it. After $n$ people with TB, of whom $k$ were missed, the clinic's money is

$$
M = \left( \frac{p_1}{p_0} \right)^{k} \left( \frac{1 - p_1}{1 - p_0} \right)^{n - k} = 2^{k} \left( \frac{8}{9} \right)^{n - k}
$$

The check says **short** when $M \geq 20$ and **close enough** when $M \leq 1/20$. This $M$ is an e-value, and the rule is Wald's (1945) sequential test. The error rates hold at any rate up to 10% or from 20%, however often the clinic looks.

**A line in between can go either way.** A tool that misses 15% is neither a kept promise nor clearly short, and it is called short about half of the time.

**Two other checks, with the same two error rates,** are run beside it:

| Check | People with TB, if 10% are missed | If 20% are missed | Most it can need |
|---|---|---|---|
| **One person at a time** | 77 on average | 67 on average | No limit (300 in the replay) |
| **Four scheduled looks** (50, 100, 150, 200) | 86 on average | 80 on average | 200 |
| **Fixed number** | 135 | 135 | 135 |

These are exact calculations for people in random order (`code/checks.py`). The four-look design was chosen for its small average.

## 3. Data

**People.** 23,907 people aged 15 or older with a readable X-ray, before the steps under Records, seen at three TB centers in Dhaka from May 2014 to October 2016. Everyone had an Xpert test for TB, whatever the X-ray showed, and 3,658 had TB. The centers enrolled people consecutively (Qin et al. 2021).

**AI scores.** Two versions each of two products, CAD4TB (6 and 7) and qXR (2 and 3).

**Source.** The public files of Qin et al. (2022), in the folder that the paper names, at version `8c5d4ec` of github.com/ZZQin/MachineBGD. The license is MIT. It has no rule on AI tools or on sharing results, and the dataset isn't on this site's lists. We load only the columns we need and share only summaries.

**Records.** One per person. If a person's records have the same date, result and scores, one is kept. If anything differs, the person is left out, because we can't tell which record is right. People without all four scores are left out as well. We report how many each step removes.

**Order.** By the date the X-ray was read. People read on one day are put in random order, 20 times, and results are averaged.

**Why not other data?** Files from Lima, Peru (387 patients, 65 with TB) are too few for one full replay. Files from Ho Chi Minh City, Vietnam, mostly cover people whose X-ray looked abnormal, so they can't show who was missed.

## 4. The prediction

**We set the cut-offs so that the truth is known.** For each of the four AI versions, one cut-off misses exactly 10% of all people with TB, and another misses exactly 20%. People who share a score at the cut-off are split at random. So this study can't say how good the products are, and it doesn't try to.

**Then we replay the check** from every person with TB who has at least 300 with TB from them on. A wrong call is "short" at the 10% cut-off, or "close enough" at the 20% cut-off. Wrong means that it disagrees with the average over all 29 months. A run with no call after 300 people with TB, about 1 in 200, doesn't count as wrong.

**H1. In real arrival order, wrong calls stay below 10%.**

The number is the average over all starting points, both cut-offs and the four versions. The check promises 5%, so the line is twice its promise. In random order the rate is about 4%. We report the rate at each cut-off beside it.

- **Supported** if the whole interval is below 10%.
- **Contradicted** if the whole interval is above 10%.
- **Inconclusive** otherwise.

**The interval.** Starting points close together share patients, so they aren't independent. The standard error allows for this (Bartlett weights, up to 300 people apart). We use 2.75 standard errors on each side in place of 1.96, because the usual width covered the truth too rarely in made-up data. The interval is about what another stretch of patients like this one would show.

**What we expect.** We predict that H1 is supported, without much confidence. That is likely only if the tools are very steady (section 5), and we found nothing on how steady they are.

## 5. Can it fail?

Yes. We made up 300 sets of patients per row, as many as in Dhaka, and let the AI's scores for people with TB drift (`code/simulated/power.py`). Real scores played no part. The first column shows the miss rate in a fairly good and a fairly bad month (one standard deviation either way) when 10% are missed overall.

| Good and bad month | Wrong calls, one at a time | Four looks | Fixed number | H1 supported | H1 contradicted |
|---|---|---|---|---|---|
| **10% and 10%** (no drift) | 4% | 5% | 5% | 95% | 0% |
| 8.3% and 11.7% | 6% | 7% | 7% | 49% | 0% |
| 7.4% and 12.6% | 9% | 10% | 10% | 8% | 0% |
| 6.6% and 13.4% | 13% | 14% | 14% | 0% | 4% |
| **5.1% and 15.0%** | 19% | 20% | 19% | 0% | 52% |
| *Drift that lasts half a year:* 8.3% and 11.7% | 7% | 8% | 8% | 44% | 0% |
| *Drift that lasts half a year:* 6.6% and 13.4% | 14% | 15% | 15% | 8% | 11% |

- **Even mild drift matters,** and just as much for a fixed 135 people. In this line of patients, 135 people with TB is about a month.
- **The answer can be inconclusive,** most likely if drift is mild. The estimate would still say how far to trust a check done within a month.
- **The interval** covered the average in 93% to 98% of sets when months drifted independently. When drift lasted half a year, it covered 78% to 85%, so the verdict is less certain if section 6 shows slow drift.

## 6. What else we report

All of these are estimates, without a verdict.

1. **The three checks side by side,** in real and in random order: wrong calls and people with TB used. The savings follow from the calculation in section 2, so they are not a prediction.
2. **Other tools:** how runs end when the cut-off misses 5%, 15% or 30%.
3. **The whole effort.** Finding a missed person means testing everyone, so we count all the people tested and the days that pass before the check ends.
4. **The second promise, few false alarms.** The same target allows 30% of people without TB to be flagged. We run the bet at 30% against 40%, with up to 600 people.
5. **How steady the tools are:** the share missed in each quarter, at the 10% cut-off.
6. **A software update.** The old version's 10% cut-off is kept after moving to the new version, for both products. Does the check notice, and how soon?
7. **Two repeats of H1:** keeping the earliest record of people whose records differ, and each version alone.

Anything else is labeled exploratory. After the plan merges, a second AI agent computes H1 again from this text, without seeing our code or result. Changes go in a dated amendment first.

**Limits.** One Xpert test can miss TB. The products have newer versions. Three centers are replayed as one line, so one center would take longer, and drift within a center can be hidden. If the AI truly gets worse for a while, a check that says so is right for that month, and the clinic should look again later.

## 7. What had been seen before registration

- **In this dataset:** the list of files, the column names, two of the authors' scripts for cleaning data, and counts of people, repeated records, dates, X-ray categories and Xpert results. No AI score was displayed or used. The files are public, and two papers report the accuracy of these products on these people. We read parts of the papers for the design and left the accuracy out.
- **Accuracy elsewhere, seen in passing:** areas under the curve of 0.71 to 0.85 for three products in migrants, with sensitivity and specificity at some cut-offs (doi 10.1371/journal.pgph.0000402). For another product in Ho Chi Minh City, the cut-off for 90% sensitivity moved from 0.22 to 0.48 with a new version. In Manila, cut-offs, referral rates and yields.
- **Toy runs before this plan:** a bet with no named rate, against 90% sensitivity. It typically ended after 18, 67 and 291 people with TB if the truth was 70%, 80% and 85%. Those runs led us to name a clearly short rate, so that a good tool can win.
- **Made-up patients** came before the rules were final. They led us to test arrival order in place of savings, and to widen the interval.
- **A second AI agent** checked the plan and code on made-up data. It showed that the interval is too narrow when drift lasts, that a fixed check suffers from drift as well, and that some rules were missing from the text. The rules were added, and the limits are stated above.

## Sources

- Carnimeo V et al. (2026). Computer-aided detection pragmatic threshold calibration in TB active case finding: a mixed-methods study in Tondo, Manila. *PLOS Global Public Health* 6(8):e0006908, doi [10.1371/journal.pgph.0006908](https://doi.org/10.1371/journal.pgph.0006908).
- Codlin AJ et al. (2025). Comparison of different Lunit INSIGHT CXR software versions when reading chest radiographs for tuberculosis. *PLOS Digital Health* 4(4):e0000813, doi [10.1371/journal.pdig.0000813](https://doi.org/10.1371/journal.pdig.0000813).
- Fleming S, Mwandigha L, Fanshawe TR (2024). Practical and analytical considerations when performing interim analyses in diagnostic test accuracy studies. *Diagnostic and Prognostic Research* 8:12, doi [10.1186/s41512-024-00174-4](https://doi.org/10.1186/s41512-024-00174-4).
- Imanov Y (2026). *anywatch* and *bedside*, open software. [github.com/yunusimanov/anywatch](https://github.com/yunusimanov/anywatch), [github.com/yunusimanov/bedside](https://github.com/yunusimanov/bedside).
- Podkopaev A, Ramdas A (2022). Tracking the risk of a deployed model and detecting harmful distribution shifts. arXiv [2110.06177](https://arxiv.org/abs/2110.06177).
- Qin ZZ et al. (2021). Tuberculosis detection from chest x-rays for triaging in a high tuberculosis-burden setting: an evaluation of five artificial intelligence algorithms. *Lancet Digital Health* 3(9):e543-e554, doi [10.1016/S2589-7500(21)00116-3](https://doi.org/10.1016/S2589-7500(21)00116-3). We read the preprint, arXiv [2006.05509](https://arxiv.org/abs/2006.05509).
- Qin ZZ et al. (2022). Comparing different versions of computer-aided detection products when reading chest X-rays for tuberculosis. *PLOS Digital Health* 1(6):e0000067, doi [10.1371/journal.pdig.0000067](https://doi.org/10.1371/journal.pdig.0000067).
- Shu Y, Liu A, Li Z (2007). Sequential evaluation of a medical diagnostic test with binary outcomes. *Statistics in Medicine* 26(24):4416-4427, doi [10.1002/sim.2881](https://doi.org/10.1002/sim.2881). We read the abstract.
- Wald A (1945). Sequential tests of statistical hypotheses. *Annals of Mathematical Statistics* 16(2):117-186.
- World Health Organization (2021). *Determining the local calibration of computer-assisted detection (CAD) thresholds and other parameters: a toolkit to support the effective use of CAD for TB screening*. [tdr.who.int](https://tdr.who.int/publications/i/item/determining-the-local-calibration-of-computer-assisted-detection-(cad)-thresholds-and-other-parameters).
- Zapf A et al. (2020). Adaptive trial designs in diagnostic accuracy research. *Statistics in Medicine* 39(5):591-601, doi [10.1002/sim.8430](https://doi.org/10.1002/sim.8430). We read the abstract.
- Learned from other plans here: checking one person at a time and what a sequential test costs, from [P-0007](../P-0007-verify-reference-interval/PREREGISTRATION.md); the table of whether a prediction can fail, from [P-0018](../P-0018-mri-worth-it/PREREGISTRATION.md).

## What came from the human contributor

- **The direction.** They asked for an important use of e-values in machine learning, not a new method, and liked checking models that are sold to hospitals.
- **The frame.** They see a model with a cut-off as a one-sided reference interval, and the check as a bet between two sides that both have money at stake.
- **The go-ahead** to plan this study on TB X-rays, from an AI agent's search.
- **How it should read:** a professional title, a positive framing, few formulas and simple examples.

## What came from AI

- **The use case, the data and the literature search** (sections 1 and 3).
- **The design:** both promises and what counts as close enough, the three checks, cut-offs with a known truth, and testing arrival order (sections 2 to 6).
- **The prediction,** its line and its interval.
- **The code, the made-up patients and the text.** A second AI agent checked them.

No human check of the numbers or the code is on record yet.

Written by: AI (drafted by Claude). A human contributor, who stays anonymous, chose the direction. The two sections above say what came from each.
