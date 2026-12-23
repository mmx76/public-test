# Pre-registration: Do MRI-based red flags hold up on rescans?

Question: [P-0022](../../../priorities/P-0022.md), "Do MRI-based red flags hold up on rescans?"

Written by: AI (drafted by Claude). A human contributor, who stays anonymous, chose the question and the direction. The two sections after "In short" say what came from each.

Contributor: mmx76

Status of the data: no image and no brain measure from the study in this plan has been opened by us. Section 8 lists what we had seen, including an earlier look at the same question in other people.

## In short

**A brain scan is compared with a reference and a region is flagged as abnormal. If the same person is scanned again a few weeks later, is the flag still there?**

We answer this in 210 adults scanned twice, 3 to 5 weeks apart, in a study we have never analyzed. Of these, 84 went back to the same scanner and 126 went to another one.

- **A red flag** is a cortical region whose thickness falls outside the 95% reference interval for a person's age and sex. It is a statistical flag, not a radiologist's finding.
- **It holds up** if the same region is flagged on the same side, too thin or too thick, on the person's other scan.
- **The reference** in the main test is not a brain chart. It is a simple model of age and sex, fitted to this study's own people. The published 2022 brain charts are used beside it (section 6).
- **The line** is two in three. We predict that fewer than two in three red flags hold up, on the same scanner (H1) and on another one (H2).

## What came from the human contributor

- **The question,** including its wording. It replaced their own earlier version, "Do imaging abnormalities replicate on subsequent scans of the same person?"
- **The fresh start.** They shelved a paper on data that had already been looked at, and asked for the whole study to be redone on data that hadn't.
- **The disclosure.** They asked for a pre-registration that says in full what had been seen before.
- **The two kinds of rescan.** They asked for a second dataset, either another scan and rescan or a change of scanner.
- **The limit of T1-weighted scans.** They asked whether thickness from these scans alone is good enough, or whether adding FLAIR helps (section 5).
- **Several flags in one person, and single regions.** They asked how several red flags in one person are handled, how the 68 regions are analyzed together, and whether to narrow the study to single regions. The additions and the example in sections 6 and 7 answer this.
- **The 2022 brain charts.** They asked how the chart was fitted, and approved adding the published charts.
- **These two sections.**

## What came from AI

- **The data.** The search, the comparison of datasets and the choice of this study (section 3).
- **The design.** What counts as a red flag, the brain measure, the reference, and testing the same scanner and another scanner apart (sections 1 and 5).
- **The predictions,** the line at two in three, and what counts as supported or contradicted (sections 2 and 6).
- **The sample and analysis.** Who is left out, the interval, the estimates and the sensitivity analyses (sections 4, 6 and 7).
- **Two late additions,** proposed after the contributor's questions and approved by them before any data were opened: the check in which every person counts equally (section 7), and the entorhinal cortex and hippocampus as named examples (section 6).
- **The use of the 2022 brain charts** beside the main test, proposed after the contributor's question, and how it is done (section 6).
- **The checks.** The simulations, and a review by a second AI agent that changed the flag rule (sections 4 and 8).
- **The earlier look.** The analyses listed in section 8 were also run by AI agents.
- **The text** of this plan, and the code so far.

No human check of the numbers or the code is on record yet.

## 1. What the question means here

Studies now flag abnormal brain regions one person at a time [1-3]. The flag comes from a single scan, which mixes a person's anatomy with measurement error. Cortical thickness is reliable by the usual standards, with intraclass correlations of about 0.8 [4, 5]. That describes agreement over the whole range, and a flag depends on the tails.

**What is already known.** Scores on the best-known brain charts were reported to be highly reliable on repeated scans [6]. In a large population study, a measure of how much of an outlier each person was held up well over two to three years for most brain measures [7]. Whole maps of abnormal thickness from repeated scans have been compared by an overall distance [8], and repeated scans have been used to separate real change in a score from measurement error [9]. Across 59 sites, maps of the average difference between psychiatric patients and controls agreed poorly (median correlation at most 0.16) [10]. That compares groups of different people, not one person's repeated scans. We found no study that reports how often a flagged region is flagged again. The search covered PubMed and the web on 21 and 23 December 2026, and can have missed recent preprints.

We chose each part of the design for this question:

| Choice | What we use | Why |
|:-----------------|:---------------------------|:-----------------------------------------------------|
| **Unit** | One region in one person | This is what a report shows and a reader reacts to. With 68 regions and 5% flagged, each scan has more than three flags on average, so "any flag at all" says little |
| **Flag** | Outside the 95% reference interval, on either side | It is the usual rule for a laboratory test, and it matches the $\left\lvert z \right\rvert > 1.96$ rule for brain charts |
| **Brain measure** | Mean thickness of 68 cortical regions | It is widely used in studies that flag regions person by person [2, 3]. Volumes and surface area are reported as estimates |
| **Reference** | A linear model of age and sex, fitted to the study's own participants. **This is not a brain chart** | An outside chart would add differences in population and software to the answer. This one isolates the rescan. The published 2022 charts are used as a second reference, without a verdict |
| **Same or other scanner** | Both, analyzed apart | Patients are often rescanned elsewhere |

## 2. Hypotheses

**H1. Same scanner.** Fewer than two in three red flags hold up when a person is rescanned on the same scanner.

**H2. Another scanner.** Fewer than two in three red flags hold up when a person is rescanned on a different scanner.

**Why two in three.** At that rate, a flag that comes back outnumbers one that disappears by two to one. We consider this the least that a reader should expect before acting on one scan. Under a normal model it takes a scan-rescan correlation of about 0.93.

**What we expect.** We expect both to be supported. Our earlier look (section 8) found rates of 39% for thin regions and 52% for thick ones in children and adolescents on one scanner. Adults move less, and these scanners are newer, so a higher rate is plausible, although an earlier look at adults pointed the same way as the children. We had no earlier look at a change of scanner.

## 3. Data

**The study.** "Test-retest accelerated single-echo and multi-echo fMRI dataset for reliability and reproducibility assessment" (OpenNeuro ds008792, version 1.0.1, September 2026) [11]. It was collected in Brno and Olomouc, Czech Republic, to study fMRI. Every visit also includes a T1-weighted scan.

**People.** 211 adults aged 20 to 60 (median 38; 104 female, 107 male), each scanned at two visits about 3 to 5 weeks apart. One T1-weighted scan is missing, which leaves 210 people with both.

| Scanners at the two visits | People with both scans |
|:-----------------------------------------------------------|---------------------------------------:|
| **Same scanner** | **84** |
| Prisma B twice | 48 |
| Cima.X twice | 36 |
| **Another scanner** | **126** |
| Prisma A and Prisma B, same center and model | 41 |
| Prisma A and Cima.X, same center | 36 |
| Prisma B and Vida, another center | 49 |

All four are 3T Siemens scanners with 64-channel head coils. The three in Brno use the same 1 mm T1-weighted protocol, but the Cima.X has newer software and corrects for image distortion, as the Vida does and the Prismas don't. The Vida in Olomouc uses a different protocol (0.9 mm slices, other echo and inversion times).

**Terms.** CC0. The files we read have no data use agreement and no rule on AI tools. The study isn't on the sci-commons restricted or no-AI lists. We share summary results only.

**Why this study.** We searched OpenNeuro's file lists for people with T1-weighted scans at two or more sessions, and the web for other rescan and traveling-subject data. This is the only open study we found that has both many rescans on the same scanner and many on another, at the same short interval.

| Alternative | People | Design | Access | Analyzed by us before? | Why not |
|:--------------------|:---------------|:------------------|:-----------|:-------------|:-----------------|
| NKI-Rockland rescans | 208, aged 7 to 20 | Same scanner, within weeks | Open | **Yes** | Already seen (section 8) |
| Michigan Neural Distinctiveness, ds007857 | 285, aged 65 to 89 | Same scanner, two days | Open, CC0 | No, only the participant table | No change of scanner. Best choice for a later study in older adults |
| ON-Harmony, ds004712 | 20, aged 19 to 50 | Six scanners each | Open, CC0 | Yes, for another question | Few people, and its authors have published its scanner differences |
| MASiVar, ds003416 | 14 adults, 83 children | 5 adults on 3 to 4 scanners | Open, CC0 | No | Too few people change scanner |
| San Diego traveling subjects, ds005664 | 9, aged 22 to 55 | Two scanners | Open, CC0 | No | Too few |
| Traveling Human Phantom, ds000206 | 5 | Eight centers | Open, CC0 | No | Too few |
| CoRR | 1,629, aged 6 to 88 | Many sites, mostly the same scanner | Login | No | Needs an account. Little change of scanner |
| SRPBS traveling subjects | 9 | Nine or more sites | Registration | No | Too few, and needs registration |
| IXI | Nearly 600 | One scan each, three hospitals | Open, CC BY-SA | Yes, for other questions | No rescans |

## 4. Sample

Everyone with a usable T1-weighted scan at both visits. We decide who is left out before looking at any thickness value:

1. **FreeSurfer fails** on either scan, after one retry.
2. **Poor image quality** on either scan, by the rule below.

**The image quality rule.** FreeSurfer's Euler number counts defects in the first cortical surface, and it tracks visual ratings of image quality [12]. For each scan we average it over the two hemispheres:

$$
Q = \frac{(2 - 2 H_{\text{left}}) + (2 - 2 H_{\text{right}})}{2}
$$

Here $H_{\text{left}}$ and $H_{\text{right}}$ are the numbers of holes in the surfaces of the two hemispheres, and a lower $Q$ is worse. A scan is left out if

$$
Q < \text{median}(Q) - 3 \times 1.4826 \times \text{MAD}(Q)
$$

where the median and the median absolute deviation (MAD) are taken over all scans of the same scanner, from both visits.

A region that FreeSurfer doesn't return for one of a person's scans is left out for that person only. We report how many people each step removes.

**Is it enough?** We simulated 1,000 studies for each row below, with the plan's pairings of scanners and its analysis (`code/simulated/precision.py`, made-up people only). We assumed that 2 people on the same scanner and 4 on another are left out. The true share comes from a very large made-up population.

| Typical scan-rescan correlation of a region | True share that holds up | Average estimate | Average width of the 95% interval | "Supported" | "Contradicted" |
|:---------------------|--------------:|-------------:|----------------:|--------------:|----------------:|
| **Same scanner:** 0.83 | 47% | 48% | 16 points | 99% | 0% |
| 0.90 | 59% | 59% | 14 points | 58% | 0% |
| 0.93 | 65% | 65% | 13 points | 9% | 1% |
| 0.97 | 77% | 77% | 10 points | 0% | 95% |
| **Another scanner:** 0.78 | 41% | 42% | 14 points | 100% | 0% |
| 0.90 | 59% | 60% | 12 points | 65% | 0% |
| 0.945 | 69% | 70% | 10 points | 0% | 20% |
| 0.97 | 77% | 77% | 8 points | 0% | 99% |

The estimates were within about 1 point of the truth, and the intervals covered it in 93% to 96% of studies. That includes simulations in which 5% of scans were badly off, where the intervals for the same scanner were wider (21 points). Either answer is possible. But "contradicted" is likely only at correlations near 0.97, well above the 0.8 usually reported, so we expect "supported". If the true share is close to two in three, the answer will be inconclusive, and we will say so.

## 5. Variables

**Thickness.** Mean thickness of the 68 regions of the Desikan-Killiany atlas from FreeSurfer 7 (`recon-all`). Every scan is processed alone, with the same version on the same computer, and we report the exact version. We don't use FreeSurfer's longitudinal stream, since it shares information between a person's scans.

**A limit: T1-weighted scans only.** The study has no T2-weighted or FLAIR scans, which FreeSurfer can use to place the outer surface of the cortex. Whether they help is unsettled. In 54 older adults, 82% of images were rated good or better with FLAIR added, against 55% without, and more regions showed thinning with age [13]. In 266 older adults, T1-weighted scans alone were rated best [14]. Adding FLAIR made the cortex look thicker in both. The first study didn't rescan anyone, and the abstract of the second, all we could read, reports no rescans. So our answer applies to thickness from T1-weighted scans alone, and flags might hold up more or less often with FLAIR added.

**Score.** For each region, the average differences between scanners are estimated by least squares from the between-visit differences of the people scanned on two scanners, and subtracted. We then fit one linear model to all scans, with age, age squared and sex. The score is what the model leaves over. So H2 describes centers that have each corrected for the average of their own scanner, but not for differences in spread. If scanners differ in spread, flags hold up less often between them, and that counts in H2.

**Red flag.** Each person is compared with everyone else. For each region, the limits are the 2.5% and 97.5% quantiles of the scores of all other people, both visits together. With $M$ scores from other people, put in order, each limit sits at position $0.025 (M + 1)$ from its end, interpolated linearly. A score strictly beyond a limit is a red flag. About 5% of scores are flagged by construction. The share that holds up is not.

**Holds up.** A flag holds up if the same person has the same region flagged on the same side at the other visit. Each visit takes a turn as the first scan.

## 6. Analysis

**Main result.** For each group (same scanner, another scanner), over all regions, both sides and both visits:

$$
p = \frac{\text{red flags also present at the other visit}}{\text{all red flags}} = \frac{\sum_{i=1}^{n} m_i}{\sum_{i=1}^{n} d_i}
$$

Here $p$ is the share that holds up and $n$ is the number of people in the group. For person $i$, $d_i$ is the number of red flags over both visits, and $m_i$ is the number of those that hold up.

**How the 68 regions come together.** Each region is flagged by itself, against its own limits, and we then count the flags of all regions and people in one total. Say that a person has three thin regions at the first visit and two at the second, and only one region is thin at both. That person has five red flags ($d_i = 5$), and two of them hold up ($m_i = 2$), because the region counts once at each visit. No region is averaged with another.

**Interval.** One person can have many red flags, so people are the sampling unit. The standard error of $p$ is

$$
\text{SE}(p) = \frac{1}{\sum_{i=1}^{n} d_i} \sqrt{\frac{n}{n - 1} \sum_{i=1}^{n} (m_i - p d_i)^2}
$$

The 95% interval is computed on the logit scale, where $\text{logit}(p) = \log(p / (1 - p))$, and its two ends are turned back into shares:

$$
\text{logit}(p) \pm t_{0.975, n-1} \frac{\text{SE}(p)}{p (1 - p)}
$$

Here $t_{0.975, n-1}$ is the 97.5% quantile of a *t* distribution with $n - 1$ degrees of freedom. If $p$ is 0 or 1, we report it without an interval.

**Verdict,** for H1 and H2 separately:

- **Supported** if the whole interval is below $2/3$.
- **Contradicted** if the whole interval is above $2/3$.
- **Inconclusive** otherwise.

Both are reported whichever way they come out, with no correction across the two. No part of the main analysis uses random numbers.

**Reported as estimates, without a test:**

1. **What measurement error alone predicts.** The share expected if scores are normal with each region's own scan-rescan correlation. The gap to the observed share shows whether flags do worse than reliability says they should.
2. **Same scanner against another.** The difference in shares, with an interval from the two standard errors combined, and the share for each of the five pairings of scanners. The groups are different people, and the difference will be imprecise (about 20 points wide).
3. **A shared reference.** H2 again without removing the differences between scanners, as when a chart ignores the scanner.
4. **How far outside the interval.** The share that holds up for scores of 1.96 to 2.5, 2.5 to 3 and above 3 standard deviations.
5. **Too thin against too thick.**
6. **People.** The share of people with any flag, and the share of those who have at least one of the same flags again.
7. **Other measures.** Surface area of the 68 regions, and volumes of seven subcortical structures on each side and the lateral ventricles, with head size in the model.
8. **Reliability.** The intraclass correlation for absolute agreement of each region's score.
9. **Two examples by name.** Thickness of the entorhinal cortex and volume of the hippocampus, left and right, with the number of red flags and the share that holds up. We expect about 8 flags per region in the same-scanner group and 13 in the other. That is too few to judge a single region, so we give no interval or verdict.

**The published 2022 brain charts, beside the main test.** The main reference is not a brain chart, and readers will use one. So we repeat H1 and H2 with the published lifespan charts [6]. This is an estimate next to the main answer. It has no verdict and doesn't change the main one.

- **Charts.** The thickness charts of the authors' release of February 2025 (github.com/brainchart/Lifespan, commit `4a6faa1`, files `RefittedModels/FIT_CT_*.rds`). We read them where they are and share no copy, since their license is CC BY-NC-ND 4.0.
- **Measures.** There are 34 charts, one for each region averaged over the left and right hemispheres. So this analysis covers all 68 regions, but as 34 averages. The value is the plain mean of left and right in mm, divided by 10,000 as in the chart files. If either side is missing, the average is missing for that person. For comparison we also run the main method on the same 34 averages.
- **Scores.** A chart gives the whole distribution $F(y \mid x)$ of thickness $y$ for a person's age and sex $x$, as a generalized gamma distribution. New scanners need an adjustment, so each scanner gets a shift $a$ in log average and $b$ in log spread for each region. The score is $z = \Phi^{-1}(F(y \mid x, a, b))$, where $\Phi$ is the standard normal distribution function.
- **Adjustment.** We estimate $a$ and $b$ by shrinkage, as in [P-0008](../P-0008-calibrate-brain-chart/PREREGISTRATION.md). The prior is the standard deviation of the charts' own study effects (`mu$sigma` and `sigma$sigma` in the files). Both $a$ and $b$ come from the scans of **all other people** on that scanner, both visits together, so no one sets their own limits. Only people kept in section 4 count, and age is the one in the main model. Both visits on a scanner share one adjustment, and two scans of one person are treated as separate, which makes the cutoff slightly too low.
- **Red flag.** A region is flagged if $\left\lvert z \right\rvert > c$. The cutoff $c$ is the one from P-0008 that gives a new healthy person a 5% chance of a flag, allowing for how uncertain $a$ and $b$ are. It is computed at the median chart average, spread and shape of the people on that scanner. With about 45 other people on the smallest scanner, it is about 2.05. The rule for holding up, the share and its interval are those of the main test. We also report how many scores are flagged, since that is no longer 5% by construction.
- **FreeSurfer version.** The charts mix several versions and have a term for them, which we leave at its average. All our scans use one version, so a constant difference in average or spread goes into $a$ and $b$. A difference that changes with age would remain.

**Does it work?** Our reader gives the same average, spread and shape as the authors' own code for all 149 of their files, on made-up people (largest difference 3 in 10 trillion). The *gamlss* package could not be installed, so the check used stand-ins for its functions, and the distribution was checked by numerical integration. The reader must match again before the real run. We then ran 80 made-up studies per row, in which scanners differ as much as the studies behind the charts do (`code/simulated/charts2022.py`):

| Typical scan-rescan correlation of a region | Share if the right limits were known | With the 2022 charts | With the main method |
|:---------------------|--------------:|-------------:|-------------:|
| **Same scanner:** 0.83 | 48% | 49% | 51% |
| 0.93 | 65% | 66% | 67% |
| 0.97 | 76% | 77% | 77% |
| **Another scanner:** 0.78 | 41% | 39% | 30% |
| 0.90 | 58% | 55% | 40% |
| 0.97 | 77% | 70% | 48% |

The charts flagged 5.1% to 5.2% of scores. On the same scanner, both methods come close to the right answer. Between scanners, the charts run low by 2 to 8 points.

**What this means for H2.** Between scanners that differ this much in spread, the main method finds far fewer flags that hold up, because it corrects the average only. H2 can then be supported even when scans agree very well (48% at a correlation of 0.97). The table in section 4 assumes equal spread. The four scanners here are one brand and strength and probably differ less, but we can't know that yet. If the main method's share on the 34 averages is at least 10 points below the share with the charts, we will call differences in spread a likely reason, next to the verdict on H2. We report the estimated $b$ of each scanner either way.

Anything else is exploratory and labeled so.

## 7. Sensitivity analyses and deviations

Three, for H1 and H2:

1. Keeping the scans with poor image quality.
2. Using $\left\lvert z \right\rvert > 1.96$ in place of the quantiles, where $z$ is the score divided by the region's standard deviation over all scans.
3. Counting every person equally, so that a few people with many flags can't drive the answer.

For the third, we take each person's own share and average it over the $k$ people with at least one red flag:

$$
p_{\text{person}} = \frac{1}{k} \sum_{i: d_i > 0} q_i, \qquad q_i = \frac{m_i}{d_i}
$$

Its standard error is the standard deviation of the $q_i$ divided by $\sqrt{k}$. The 95% interval is computed on the logit scale as in section 6, with $k - 1$ degrees of freedom.

This share answers another question, and it runs lower. People with one or two flags count as much as people with many, and their flags hold up less often. In our simulations, a main share of 65% on the same scanner went with a per-person share of 48%. So we report it beside the main result and don't compare it with two in three. Its interval covered the truth in 93% to 96% of simulated studies.

The analysis code, apart from the simulations and the chart code named above, is written after this plan locks and tested on made-up people first. A second agent, who hasn't seen the code or the results, computes the main numbers again from this plan. Any change goes in a dated `AMENDMENT-YYYY-MM-DD.md` beside this file before the affected analysis is run.

## 8. What had been seen before registration

**This plan was written after an earlier look at the same question in other people.** That is why the answer has to come from new data. None of the results below will be combined with the new ones.

**NKI-Rockland rescans, already used.** The data are open: 208 children and adolescents, rescanned on the same scanner within weeks. The first analysis was planned in writing before any thickness value was read. The rest came after.

| When | What was analyzed | What it showed |
|:---------------|:-----------------------------------|:-----------------------------------------------|
| 15 to 16 December 2026 | Thickness and surface area in 68 regions, in the 121 people whose two scans both passed quality control, and in 178 when scans with artifacts were added | 39% of regions in the lowest 2.5% were flagged again (158 of 408). With artifact scans added, 25% (134 of 544). Median intraclass correlation 0.83 |
| 18 December | Thickness, area and volume in the same people, for how regions vary together | Median intraclass correlation of a region 0.83 |
| 21 December | Person-level thickness scores in the same people | A count of thin regions had an intraclass correlation of 0.65. With each person's overall thickness removed, 41% of regions in the lowest 2.5% were flagged again |
| 21 December | More analyses of the 121 people for a draft paper, now shelved | 52% of regions in the highest 2.5% were flagged again. With fixed limits, 40% below $-1.96$ and 64% above 1.96 (57% together), and 58% for surface area below $-1.96$. Beyond 3 standard deviations, 55% of thin and 95% of thick |
| 22 December | Functional connectivity from the same visits | Not used here |

Of the 208, 193 had FreeSurfer results for both scans. The other 15 of those, with a scan that failed quality control, were never analyzed. Neither were subcortical volumes from the rescans.

**Adults scanned twice in one session, already used.** An earlier analysis used data whose terms don't allow results to be shared here. It pointed the same way as the NKI result.

**The study in this plan, ds008792.** We read its README, change log, list of data issues, participant table (age, sex and scanner at each visit), file names, and the settings stored with each T1-weighted scan. We haven't downloaded an image or computed or read a brain measure. A web search found no published result on thickness from it. Since 21 December the study has been on our list for automatic FreeSurfer processing, in 28th place, behind about 8,500 people from other studies. We don't expect that any of it has been processed, and no output has been opened.

**The 2022 charts.** We have read the chart files, which hold fitted curves and no one's data. The study here is newer than the charts, so we don't expect its people to be in them.

**How this shaped the plan.** We knew the NKI rates when we drew the line at two in three, and nearly all are below it. The highest, 64% for thick regions with a fixed limit, comes close. We chose the line for what it means to a reader and checked in simulations that the study could contradict it. The choice of both sides, the reference and the interval was made afresh, but by a contributor and agents who knew the earlier results. A first version of this plan ranked scores at each visit separately. A second agent found in simulations that this made "supported" too likely, and the rule was changed before any data were opened. Another agent checked the part on the 2022 charts by writing its flags again from scratch, and they matched on made-up people.

## Sources

1. Marquand AF et al. (2016). Understanding heterogeneity in clinical cohorts using normative models: beyond case-control studies. *Biological Psychiatry*, doi 10.1016/j.biopsych.2015.12.023.
2. Verdi S et al. (2023). Revealing individual neuroanatomical heterogeneity in Alzheimer disease using neuroanatomical normative modeling. *Neurology*, doi 10.1212/WNL.0000000000207298.
3. Worker A et al. (2023). Extreme deviations from the normative model reveal cortical heterogeneity and associations with negative symptom severity in first-episode psychosis from the OPTiMiSE and GAP studies. *Translational Psychiatry*, doi 10.1038/s41398-023-02661-6.
4. Iscan Z et al. (2015). Test-retest reliability of FreeSurfer measurements within and between sites: effects of visual approval process. *Human Brain Mapping*, doi 10.1002/hbm.22856.
5. Hedges EP et al. (2022). Reliability of structural MRI measurements: the effects of scan session, head tilt, inter-scan interval, acquisition sequence, FreeSurfer version and processing stream. *NeuroImage*, doi 10.1016/j.neuroimage.2021.118751.
6. Bethlehem RAI et al. (2022). Brain charts for the human lifespan. *Nature*, doi 10.1038/s41586-022-04554-y.
7. Ma Z et al. (2022). Outlier detection in multimodal MRI identifies rare individual phenotypes among more than 15,000 brains. *Human Brain Mapping*, doi 10.1002/hbm.25756.
8. Romascano D et al. (2024). Cortical thickness and grey-matter volume anomaly detection in individual MRI scans: comparison of two methods. *NeuroImage: Clinical*, doi 10.1016/j.nicl.2024.103624.
9. Ji W et al. (2026). Longitudinal reliability of cross-sectional normative models under measurement error. *MICCAI 2026*, paper 3319.
10. Cao T et al. (2026). The cross-site reproducibility of MRI morphometric phenotypes in psychiatric disorders. *Nature Neuroscience*, doi 10.1038/s41593-026-02359-0.
11. Mikl M et al. (2026). OpenNeuro ds008792, doi 10.18112/openneuro.ds008792.v1.0.1.
12. Rosen AFG et al. (2018). Quantitative assessment of structural image quality. *NeuroImage*, doi 10.1016/j.neuroimage.2017.12.059.
13. Lindroth H et al. (2019). Examining the identification of age-related atrophy between T1 and T1 + T2-FLAIR cortical thickness measurements. *Scientific Reports*, doi 10.1038/s41598-019-47294-2.
14. Wiskoski HE et al. (2026). Contrast input and manual interventions significantly affect FreeSurfer morphometry and clinical correlations. *NeuroImage*, doi 10.1016/j.neuroimage.2026.121831. Abstract only.
