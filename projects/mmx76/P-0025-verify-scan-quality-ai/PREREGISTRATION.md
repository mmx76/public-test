# Pre-registration: Sequential verification of an AI tool for MRI quality control in a new study

Question: [new question](../../../priorities/new-verify-scan-quality-ai.md), "How many scans must people rate before a study can trust an AI to spot the bad ones?"

Contributor: mmx76

Status of the data: the AI has not been run on any of these scans, and no image has been opened. The human ratings have been counted. Section 7 lists everything seen.

## In short

**A study can borrow an AI that spots bad MRI scans, and check it on its own scans until the answer is clear. We test one open tool this way, and count the scans that people would still need to rate.**

Large brain imaging studies look at every scan by eye, often with several people per scan, to remove the bad ones. An AI could take over much of this work. However, its accuracy comes from other studies, as a borrowed reference interval comes from other people.

The tool we test, BrainQCNet, has been compared with people's ratings in two other studies. In one it missed 9% of the bad scans, and in the other 38%. Which will a new study get?

*The check is a bet.* The study starts with 1 dollar and bets that the AI misses more than 10% of bad scans. People rate scans in random order. The money doubles each time the AI misses a bad scan, and shrinks by a ninth each time the AI catches one.

- **At 5 cents, the AI passes.** It is shown to miss fewer than 20%, and people can stop rating to find the scans it missed.
- **At 20 dollars, the AI falls short,** and people go on rating.

Each side is wrong at most 5% of the time. We run the check on 2,330 scans from the Healthy Brain Network, a study of children in New York. People have rated all of them, so we know which bad scans the AI misses.

**One prediction:** the AI passes.

**What it would save.** If the AI misses 10%, people rate about 1,310 of the 2,330 scans on average. If it misses 38%, nothing is saved, but the study learns this after about 310 scans. The bet doesn't grow with the study, so bigger studies save more.

## 1. What is already known

- **Bad scans bias results.** Poor image quality distorts measures of the cortex, and can create or hide links with behavior (Elyounssi et al. 2025).
- **Automated tools travel unevenly.** MRIQC and deep learning models trained at some sites do worse at others (Esteban et al. 2017; Kaur et al. 2026). In older adults, agreement between automated tools and the eye varied a lot from one dataset to the next (Bhalerao et al. 2025).
- **In the Healthy Brain Network,** other automated quality control agreed only moderately with the eye (Nakua et al. 2023).
- **Checking one at a time is an old idea** (Wald 1945). [P-0007](../P-0007-verify-reference-interval/PREREGISTRATION.md) studies it for borrowed reference intervals, and [P-0024](../P-0024-verify-ai-cut-off/PREREGISTRATION.md) plans it for AI that reads chest X-rays.

**How BrainQCNet did in its own paper** (Garcia et al. 2024). It learned from 60 scans in ABIDE 1.

| Tested on | Bad scans caught | Good scans passed |
|---|---|---|
| **The largest set,** rated by people | 91% | 82% |
| **ADHD-200,** rated by people | 62% (24 of 39) | 80% |
| **ABIDE 2,** rated by another tool | 53% | 84% |
| **The rest of ABIDE 1,** any flaw counted as bad, and the worst scans left out | 48% | 95% |

The largest set is the ABCD Study. Its terms are strict, so we use none of its data, only what the paper reports.

The method is not new. We found no study that tests BrainQCNet on these scans, or that asks how many scans people must rate before they can rely on such a tool. This rests on a targeted search of PubMed and the web, not a systematic review.

## 2. The check

After $n$ bad scans, of which the AI missed $k$, the money is

$$
M = 2^{k} \left( \frac{8}{9} \right)^{n - k}
$$

The promise is that at most 10% are missed, which is close to the tool's best result. Twice that, 20%, is clearly short. The AI **falls short** when $M \geq 20$ and **passes** when $M \leq 1/20$. The rule is Wald's sequential test, and $M$ is an e-value: money from a bet that is fair, or worse, if the promise holds. A tool between 10% and 20% can go either way.

**A study can shuffle its scans.** The error rates hold if scans come in random order. A clinic can't choose the order of its patients, but a study can, once the scans are collected.

**A fixed number needs more.** A check with the same error rates and no early stopping needs 135 bad scans (P-0024), and this study has 129. The bet uses about 71 of them if 10% are missed, and 62 if 20% are.

## 3. Data

**Scans.** T1-weighted MRI scans, one per child, from the Healthy Brain Network (Alexander et al. 2017), as shared by Reproducible Brain Charts (Shafiei et al. 2025). The license is CC BY-NC-SA. There is no data use agreement, and we found no rule on AI tools. We use github.com/ReproBrainChart/HBN_BIDS at commit `0da06af`.

**Human ratings.** Two to five people looked at four slices of each scan and passed or failed each slice.

| Rating | Meaning | Scans |
|---|---|---|
| **Good** ("Pass") | Everyone passed every slice | 1,386 |
| **Borderline** ("Artifact") | Any disagreement | 815 |
| **Bad** ("Fail") | Everyone failed every slice | 129 |

Six more scans are left out, because the dataset marks them as copies of another child's scan.

**Is "bad" the same here as in the tool's best result?** Close, but not identical. There, two or more reviewers reached a consensus, and typically rejected the scans with the most severe flaws (Hagler et al. 2019). Here, every rater had to fail every slice, which may make bad scans easier to spot. As in the tool's paper, borderline scans don't count toward either error rate.

**The AI.** BrainQCNet, CPU version, commit `a1c01c0`, with its authors' weights. It gives the share of slices that look bad, to the nearest percent, and flags a scan above 50%. We change nothing and train nothing.

**Which scans the AI reads.** All 129 bad scans, 400 good ones and 200 borderline ones, drawn at random with a fixed seed (`code/scans.py`). They are read in mixed order, and the AI never sees a rating.

**If the AI gives no answer** after two tries, that counts as its error. If this happens for more than 5 scans, we find and fix the cause before any result is computed.

**First, a test of our copy.** We run the AI on 20 ABIDE 1 scans whose scores its authors published, 10 flagged and 10 not. Their score for these scans is the average of the shares along the three directions of slicing, so we compare that. At least 18 must come within 2 percentage points. If not, we stop before any scan from this study, and say so in an amendment.

## 4. The prediction

**H1. The AI passes: after all 129 bad scans, the money is at 5 cents or less.**

| Bad scans missed, of 129 | Money | H1 is |
|---|---|---|
| **15 or fewer** (up to 12%) | 5 cents or less | Supported |
| **16 to 22** | In between | Inconclusive |
| **23 or more** (18% and up) | 20 dollars or more | Contradicted |

The money after all 129 doesn't depend on their order, so no random draw decides H1. This is stricter than stopping early: with 16 misses, for example, H1 is inconclusive, though a study that stopped when the bet ended would often have passed the AI. We report the share missed with an exact 95% interval beside it.

**What we expect.** We lean toward a pass, because all raters agreed on these bad scans. We aren't confident. The tool's other results would be clear failures.

## 5. Can it fail?

Yes. These are exact calculations for each true share missed (`code/simulated/power.py`). The last two columns are for a study that stops when the bet ends. It rates every scan unless the AI passes.

| If the AI misses | H1 supported | Inconclusive | H1 contradicted | Scans until the bet ends | Scans people rate in all |
|---|---|---|---|---|---|
| 5% | >99% | <1% | 0% | 710 | 710 |
| **9%** (its best result) | 88% | 12% | <1% | 1,140 | 1,160 |
| **10%** (the promise) | 78% | 21% | <1% | 1,270 | 1,310 |
| 15% | 17% | 61% | 22% | 1,570 | 2,020 |
| **20%** (clearly short) | 1% | 23% | 76% | 1,110 | 2,280 |
| 30% | 0% | <1% | >99% | 470 | 2,330 |
| **38%** (ADHD-200) | 0% | 0% | 100% | 310 | 2,330 |

The scans are averages. At 10%, the bet hasn't ended after all 2,330 scans 12% of the time.

**In a bigger study, the saving grows.** The bet needs the same number of bad scans however large the study is. If 1 in 18 scans is bad, as here, and the AI misses 10% of them, it ends after about 1,400 scans out of 10,000.

## 6. What else we report

All of these are estimates, without a verdict.

1. **Scans that people would rate.** We shuffle the 2,330 scans 10,000 times and run the bet with the AI's real misses. We report how many scans are rated before it ends and in all, and how often the AI passes or falls short.
2. **Good scans flagged.** An AI that flags everything misses nothing, so passing H1 isn't enough. We run a second bet on the 400 good scans, with a promise of at most 20% flagged, against 30%. An AI that flags everything would fail it after about 13 scans.
3. **Scans that still need a look.** People would recheck what the AI flags, or lose those scans. We report the share of all 2,330 scans that it flags, weighted from the samples.
4. **Borderline scans:** the share flagged. There is no right answer for these.
5. **Each scanner site:** bad scans missed at each of the four. Two sites hold 115 of the 129.
6. **A looser cut-off** of 60%, which the authors also suggest.

Anything else is labeled exploratory. After the plan merges, a second AI agent computes H1 again from this text, without seeing our code or result. Changes go in a dated amendment first.

**Limits.**

- This is one tool and one study of children. Misses may cluster by scanner, which the error rates don't allow for.
- People can be wrong. They saw four slices of each scan, and the AI sees hundreds.
- A pass means fewer than 20% of clearly bad scans missed, which may be too many for some uses. It says nothing about the 815 borderline scans.
- Faces are removed from these scans. The tool's authors think it uses signal from the background, so this could matter.
- The public files have no scan dates, so we can't say whether the AI gets worse over time.
- Three other studies in Reproducible Brain Charts have 50, 8 and 1 bad scans, too few for the bet. We haven't counted the fifth.

## 7. What had been seen before registration

- **In this dataset:** the column names, the number of scans with each rating at each site, and how many people rated each scan. The same counts, without sites, for the three other studies. The table also holds a score from other software (the Euler number), which we have not compared with the ratings.
- **About this dataset, from papers:** the Euler number follows the human ratings (rank correlation 0.63, all studies together), other automated quality control agreed moderately with the eye, and raters agreed on 72% of slices.
- **About this AI:** its paper, with all its accuracy tables, and its authors' published scores for ABIDE 1 and ADHD-200, used to design the test of our copy.
- **No file** about the ABCD Study was opened.
- **Earlier work.** [P-0001](../P-0001-protected-covariate-false-positives/) and [P-0019](../P-0019-brain-charts-new-studies/) used brain measures from Reproducible Brain Charts, for other questions.
- **How we got here.** P-0024 was to test this kind of check first. Its data are no longer public, so it has not been run, and it stays as it is. We then looked for open brain imaging data, and chose this set because every child's scan was rated and the tool is open. At first we knew only the tool's best result. We found the others on reading the full paper, before writing the prediction.
- **A second AI agent** checked the plan and the code on made-up data, and derived the numbers again. It found that our test of the AI compared two different scores, that scans without an answer counted in the AI's favor, and that we had overstated the saving. All three were fixed.

## Sources

- Alexander LM et al. (2017). An open resource for transdiagnostic research in pediatric mental health and learning disorders. *Scientific Data* 4:170181, doi [10.1038/sdata.2017.181](https://doi.org/10.1038/sdata.2017.181).
- Bhalerao G et al. (2025). Automated quality control of T1-weighted brain MRI scans for clinical research datasets: methods comparison and design of a quality prediction classifier. *Imaging Neuroscience* 3, doi [10.1162/IMAG.a.4](https://doi.org/10.1162/IMAG.a.4). We read the abstract.
- Elyounssi S et al. (2025). Addressing artifactual bias in large, automated MRI analyses of brain development. *Nature Neuroscience* 28(8):1787-1796, doi [10.1038/s41593-025-01990-7](https://doi.org/10.1038/s41593-025-01990-7).
- Esteban O et al. (2017). MRIQC: advancing the automatic prediction of image quality in MRI from unseen sites. *PLOS ONE* 12(9):e0184661, doi [10.1371/journal.pone.0184661](https://doi.org/10.1371/journal.pone.0184661). We read the abstract.
- Garcia M, Dosenbach N, Kelly C (2024). BrainQCNet: a deep learning attention-based model for the automated detection of artifacts in brain structural MRI scans. *Imaging Neuroscience* 2, doi [10.1162/imag_a_00300](https://doi.org/10.1162/imag_a_00300). Its records are in Tables 1 to 3. Code: [github.com/garciaml/BrainQCNet_CPU](https://github.com/garciaml/BrainQCNet_CPU).
- Hagler DJ et al. (2019). Image processing and analysis methods for the Adolescent Brain Cognitive Development Study. *NeuroImage* 202:116091, doi [10.1016/j.neuroimage.2019.116091](https://doi.org/10.1016/j.neuroimage.2019.116091).
- Kaur P et al. (2026). Quality assessment of brain structural MR images: comparing generalization of deep learning versus hand-crafted feature-based machine learning methods to new sites. arXiv [2603.18050](https://arxiv.org/abs/2603.18050).
- Nakua H et al. (2023). Systematic comparisons of different quality control approaches applied to three large pediatric neuroimaging datasets. *NeuroImage* 274:120119, doi [10.1016/j.neuroimage.2023.120119](https://doi.org/10.1016/j.neuroimage.2023.120119). We read the abstract.
- Shafiei G et al. (2025). Reproducible Brain Charts: an open data resource for mapping brain development and its associations with mental health. *Neuron* 113(22):3758-3779, doi [10.1016/j.neuron.2025.08.026](https://doi.org/10.1016/j.neuron.2025.08.026). We read most of the preprint.
- Wald A (1945). Sequential tests of statistical hypotheses. *Annals of Mathematical Statistics* 16(2):117-186.
- Learned from other plans here: the bet and its exact error rates, from [P-0024](../P-0024-verify-ai-cut-off/PREREGISTRATION.md); checking one at a time, from [P-0007](../P-0007-verify-reference-interval/PREREGISTRATION.md).

## What came from the human contributor

- **The direction:** an important use of e-values in machine learning, and brain imaging in place of the chest X-rays.
- **The aim of saving human effort,** and the view of a model with a cut-off as a one-sided reference interval.
- **The go-ahead** to draft this plan, from an AI agent's search.
- **How it should read:** a professional title, few formulas and simple examples.

## What came from AI

- **The use case, the data, the tool and the literature search** (sections 1 and 3).
- **The design,** the prediction and its limits (sections 2 to 6).
- **The code, the made-up scores and the text.** A second AI agent checked them.

No human check of the numbers or the code is on record yet.

Written by: AI (drafted by Claude). A human contributor, who stays anonymous, chose the direction. The two sections above say what came from each.
