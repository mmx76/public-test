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
- **The reference** in the main test is not a brain chart. It is a simple model of age and sex, fitted to this study's own people, with each scanner's average and spread corrected. Published brain charts are used beside it (section 6).
- **The line** is two in three. We predict that fewer than two in three red flags hold up, on the same scanner (H1) and on another one (H2).

## What came from the human contributor

- **The question,** including its wording. It replaced their own earlier version, "Do imaging abnormalities replicate on subsequent scans of the same person?"
- **The fresh start.** They shelved a paper on data that had already been looked at, and asked for the whole study to be redone on data that hadn't.
- **The disclosure.** They asked for a pre-registration that says in full what had been seen before.
- **The two kinds of rescan.** They asked for a second dataset, either another scan and rescan or a change of scanner.
- **The limit of T1-weighted scans.** They asked whether thickness from these scans alone is good enough, or whether adding FLAIR helps (section 5).
- **Several flags in one person, and single regions.** They asked how several red flags in one person are handled, how the 68 regions are analyzed together, and whether to narrow the study to single regions. The additions and the example in sections 6 and 7 answer this.
- **Published brain charts.** They asked how the chart was fitted, approved adding published charts, and suggested the BrainChart software for them.
- **Each scanner's spread.** They approved correcting it in the main test.
- **Other plans here.** They suggested learning from them and citing them, which sections 4 to 6 do.
- **These two sections.**

## What came from AI

- **The data.** The search, the comparison of datasets and the choice of this study (section 3).
- **The design.** What counts as a red flag, the brain measure, the reference, and testing the same scanner and another scanner apart (sections 1 and 5).
- **The predictions,** the line at two in three, and what counts as supported or contradicted (sections 2 and 6).
- **The sample and analysis.** Who is left out, the interval, the estimates and the sensitivity analyses (sections 4, 6 and 7).
- **Two late additions,** proposed after the contributor's questions and approved by them before any data were opened: the check in which every person counts equally (section 7), and the entorhinal cortex and hippocampus as named examples (section 6).
- **How published charts are used** beside the main test (section 6).
- **The correction for spread.** AI found in simulations that an earlier version of this plan corrected only each scanner's average, and that this could make H2 look supported when scans agree well. It proposed the fix and how it is done (sections 4 and 5).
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
| **Reference** | A linear model of age and sex, fitted to the study's own participants. **This is not a brain chart** | An outside chart would add differences in population and software to the answer. This one isolates the rescan. Published charts are used as a second reference, without a verdict |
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

A region that FreeSurfer doesn't return for one of a person's scans is left out for that person only. We report how many people each step removes. The number kept in each pairing of scanners is posted in a dated amendment before any thickness is read, as in the amendment to [P-0008](../P-0008-calibrate-brain-chart/AMENDMENT-2026-12-22.md).

**Is it enough?** We simulated 1,000 studies for each row below, with the plan's pairings of scanners and its analysis (`code/simulated/precision.py`, made-up people only). We assumed that 2 people on the same scanner and 4 on another are left out. Scanners differed in average, and in spread by a typical 18%, as the studies behind the published charts do (section 6). The true share comes from a very large made-up population. The last two columns show what happens if only the averages are corrected.

| Typical scan-rescan correlation of a region | True share that holds up | Average estimate | Average width of the 95% interval | "Supported" | "Contradicted" | Estimate if only averages are corrected | "Supported" if only averages are corrected |
|:------------------|--------:|--------:|---------:|----------:|-----------:|----------:|----------:|
| **Same scanner:** 0.83 | 47% | 49% | 15 points | 98% | 0% | 50% | 98% |
| 0.90 | 59% | 60% | 14 points | 48% | 0% | 61% | 44% |
| 0.936 | 67% | 68% | 13 points | 2% | 4% | 68% | 1% |
| 0.97 | 77% | 78% | 10 points | 0% | 97% | 78% | 0% |
| **Another scanner:** 0.78 | 41% | 40% | 13 points | 100% | 0% | 33% | 100% |
| 0.90 | 59% | 58% | 12 points | 81% | 0% | 45% | 100% |
| 0.936 | 67% | 66% | 11 points | 6% | 1% | 50% | 100% |
| 0.945 | 69% | 68% | 10 points | 1% | 5% | 51% | 99% |
| 0.97 | 77% | 76% | 9 points | 0% | 97% | 55% | 95% |

- **The estimates** were within 2 points of the truth, slightly high on the same scanner and slightly low on another. In simulations where 5% of scans were badly off, they were within 3 points.
- **The intervals** covered the truth in 90% to 95% of studies, so they can be a little too narrow.
- **H2 leans a little toward "supported",** which is what we predict. When the true share is right at two in three (0.936), H2 is supported in 6% of studies and contradicted in 1%, where 2.5% each would be ideal. H1 leans the other way. We don't adjust for this, but we will say so beside any verdict whose interval ends within 2 points of the line.
- **When scanners have the same spread,** the estimates are the same to within 1 point.
- **About 5% of scores were flagged** on every scanner (4.9% to 5.3%).
- **Correcting only the averages** fails between scanners. At a correlation of 0.97, 77% of flags truly hold up, but that method finds 55%, and it wrongly supports H2 in 95% of studies. That is why the main test corrects the spread too.

Either answer is possible. But "contradicted" is likely only at correlations near 0.97, well above the 0.8 usually reported, so we expect "supported". If the true share is close to two in three, the answer will be inconclusive, and we will say so.

## 5. Variables

**Thickness.** Mean thickness of the 68 regions of the Desikan-Killiany atlas from FreeSurfer 7.4.1 (`recon-all`, default settings). Every scan is processed alone. The scans are split across several cloud machines with the same build, and both scans of a person go to the same machine. Each machine also processes one and the same scan from outside the study, and we report whether the results agree. We don't use FreeSurfer's longitudinal stream, since it shares information between a person's scans.

**A limit: T1-weighted scans only.** The study has no T2-weighted or FLAIR scans, which FreeSurfer can use to place the outer surface of the cortex. Whether they help is unsettled. In 54 older adults, 82% of images were rated good or better with FLAIR added, against 55% without, and more regions showed thinning with age [13]. In 266 older adults, T1-weighted scans alone were rated best [14]. Adding FLAIR made the cortex look thicker in both. The first study didn't rescan anyone, and the abstract of the second, all we could read, reports no rescans. So our answer applies to thickness from T1-weighted scans alone, and flags might hold up more or less often with FLAIR added.

**Score.** Scanners can differ in the average thickness they give and in how much people spread around it. We correct both, one region at a time. For each person we do the three steps below on **everyone else's scans only**, from both groups and both visits, and then apply them to that person. So no one's score rests on a correction that they helped to set:

1. **Averages.** The differences between scanners are estimated from the people scanned on two scanners, by least squares on the change between their visits, and subtracted. No effect of the visit itself is fitted.
2. **Age and sex.** One linear model is fitted to all scans, with age, age squared and sex. Age is the one in the participant table. What the model leaves over is the residual $e$.
3. **Spread.** The same people were scanned on both scanners of a pair, so if one gives a wider spread of residuals, that comes from the scanner, apart from chance. For scanners $s$ and $t$, over the people scanned on both:

$$
\widehat{\log \frac{\sigma_s}{\sigma_t}} = \frac{1}{2} \log \frac{\sum_i e_{is}^2}{\sum_i e_{it}^2}
$$

The residuals are not centered within the pair. The three pairs of scanners (A and B, A and Cima.X, B and Vida) form a chain that links all four, so each ratio is used as it is, with no weights. The four values of $\log \sigma$ are set to average zero, each scanner counting once. The score is the residual divided by $\sigma$. If a pair loses so many people that a scanner is no longer linked, we say so in an amendment before any thickness is read.

This is a shift and a scale for each scanner and region, the same kind of adjustment that published charts get at a new site. So H2 describes centers that have each adjusted their reference to their own scanner. It doesn't remove a difference in noise. If one scanner is much noisier than the others, fewer flags hold up on it, and that alone can support H2. So we show each pairing apart (section 6).

**Red flag.** Each person is compared with everyone else. For each region, the limits are the 2.5% and 97.5% quantiles of the scores of all other people, in both groups and at both visits. With $M$ scores from other people, put in order, each limit sits at position $0.025 (M + 1)$ from its end, interpolated linearly. A score strictly beyond a limit is a red flag. Scores and limits are rounded to nine decimals first, so rounding error can't make a flag. That problem came up in [P-0016](../P-0016-update-lab-limits/AMENDMENT-2026-12-22.md). Because every score was made without the person's own scans, the limits already allow for how uncertain the corrections are. About 5% of scores are flagged by construction. The share that holds up is not.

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
2. **Same scanner against another.** The difference in shares, with an interval from the two standard errors combined, and the share for each of the five pairings of scanners. The groups are different people, and the difference will be imprecise (about 20 points wide). In our simulations the same scanner came out about 2 points higher even when the true shares were equal, because errors in the corrections are shared by two scans on one scanner and not by scans on two.
3. **A shared reference.** H2 again without correcting averages or spreads, as when a chart ignores the scanner. We also report each scanner's estimated spread.
4. **How far outside the interval.** The share of red flags that hold up when the flagged score is under 2.5, 2.5 to 3 and above 3 standard deviations (as $z$ in section 7) from zero.
5. **Too thin against too thick.**
6. **People.** The share of people with any flag, and the share of those who have at least one of the same flags again.
7. **Other measures.** Surface area of the 68 regions, and volumes of seven subcortical structures on each side and the lateral ventricles, with head size in the model.
8. **Reliability.** The intraclass correlation for absolute agreement of each region's score.
9. **Two examples by name.** Thickness of the entorhinal cortex and volume of the hippocampus, left and right, with the number of red flags and the share that holds up. We expect about 8 flags per region in the same-scanner group and 12 in the other. That is too few to judge a single region, so we give no interval or verdict.

**Published brain charts, beside the main test.** The main reference is not a brain chart, and readers will use one. So we repeat H1 and H2 with published charts, scored by the software that their authors released. This is an estimate next to the main answer. It has no verdict and doesn't change the main one.

- **Software.** BrainChart (github.com/brainchart/brainchart-oos, commit `32576eb`, December 2026), with the versions of *gamlss2*, *gamlss2charts* and *gamlssTools* that it names. It scores new scanners against a chart. Its check of these versions matters, since a later *gamlss2* can count an adjustment twice, as an amendment to [P-0007](../P-0007-verify-reference-interval/AMENDMENT-2026-12-22.md) also notes.
- **Charts.** The software's own models, the 2026 update of the lifespan charts [15] (github.com/BGDlab/sex_mod_braincharts, commit `cf68a51`, without correction for brain size). We had planned to use the 2022 charts [6]. Their files hold curves only, and the software reads fitted models. The newer ones also cover each of the 68 regions on its own side and have a setting for FreeSurfer 7 with T1-weighted scans. We found none of this study's sites among those named in the models. The license is CC BY-NC-ND 4.0, so we share no copy.
- **Scores.** Each region has two models, one from each half of the authors' data, and the software averages their z-scores. Two regions, the right fusiform and right lateral occipital, have only one. For a new scanner, the software estimates a shift in log average and in log spread by maximum likelihood, from reference scans on that scanner.
- **Who sets the adjustment.** For each person, the reference scans are those of **all other people** on that scanner. So its scoring functions are run once per person, not through its web page. The software asks for at least 100 reference scans on a scanner. Prisma A and the Vida have about 75 and 46, so we lower its minimum to 40.
- **Red flag.** With so few reference scans, the usual $\left\lvert z \right\rvert > 1.96$ would flag too many people, as [P-0008](../P-0008-calibrate-brain-chart/PREREGISTRATION.md) explains. We use the 95% prediction limit for a new person, given the $m$ other people on the scanner:

$$
c = t_{0.975, m-1} \sqrt{1 + \frac{1}{m}}
$$

This is 1.99 to 2.04 here. The rule for holding up, the share and its interval are those of the main test. We also report how many scores are flagged, since that is no longer 5% by construction.

**Does it work?** We couldn't install the software where this plan was written. So we wrote a stand-in for its scoring from its source code and its models, and **we haven't seen the two agree yet**. The real run uses the software itself, and we first compare the stand-in with it on made-up people. If any score differs by more than 0.01, we find out why before any real scan is scored. With the stand-in we ran 150 made-up studies per row, in which scanners differ as much as the studies behind these charts (`code/simulated/charts.py`):

| Typical scan-rescan correlation of a region | Share if the right limits were known | With the published charts | With the main method |
|:---------------------|--------------:|-------------:|-------------:|
| **Same scanner:** 0.83 | 48% | 48% | 50% |
| 0.93 | 65% | 66% | 66% |
| 0.97 | 77% | 77% | 78% |
| **Another scanner:** 0.78 | 41% | 39% | 40% |
| 0.90 | 59% | 55% | 57% |
| 0.97 | 77% | 70% | 76% |

The charts flagged 5.1% of scores. On the same scanner both methods come close to the right answer. Between scanners, the charts run low by 2 to 7 points, probably because each scanner's adjustment rests on different people. The main method learns it from people scanned on both. So a gap of up to about 7 points between the two is expected, and only a larger one needs another explanation.

Anything else is exploratory and labeled so.

## 7. Sensitivity analyses and deviations

Four, for H1 and H2:

1. Keeping the scans with poor image quality.
2. Using $\left\lvert z \right\rvert > 1.96$ in place of the quantiles, where $z$ is the score divided by the standard deviation of the region's scores over all scans of everyone else.
3. Counting every person equally, so that a few people with many flags can't drive the answer.
4. Correcting only each scanner's average, not its spread. It should agree with the main result on the same scanner, and run lower between scanners that differ in spread. The table in section 4 shows by how much.

For the third, we take each person's own share and average it over the $k$ people with at least one red flag:

$$
p_{\text{person}} = \frac{1}{k} \sum_{i: d_i > 0} q_i, \qquad q_i = \frac{m_i}{d_i}
$$

Its standard error is the standard deviation of the $q_i$ divided by $\sqrt{k}$. The 95% interval is computed on the logit scale as in section 6, with $k - 1$ degrees of freedom.

This share answers another question, and it runs lower. People with one or two flags count as much as people with many, and their flags hold up less often. In our simulations, a main share of 66% on the same scanner went with a per-person share of 50%. So we report it beside the main result and don't compare it with two in three. Its interval covered the truth in 88% to 97% of simulated studies.

The analysis code, apart from the simulations, is written after this plan locks and tested on made-up people first. A second agent, who hasn't seen the code or the results, computes the main numbers again from this plan. Any change goes in a dated `AMENDMENT-YYYY-MM-DD.md` beside this file before the affected analysis is run.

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

**The published charts.** We have read the files of the 2022 and 2026 charts, which hold fitted models and no one's data.

**How this shaped the plan.** We knew the NKI rates when we drew the line at two in three. All the overall rates are below it, and the highest is 64%, for thick regions with a fixed limit. Only thick regions beyond 3 standard deviations were above it (95%). We chose the line for what it means to a reader and checked in simulations that the study could contradict it. The choice of both sides, the reference and the interval was made afresh, but by a contributor and agents who knew the earlier results. A first version of this plan ranked scores at each visit separately. A second agent found in simulations that this made "supported" too likely, and the rule was changed before any data were opened. A later version corrected only each scanner's average, and we found that this could make H2 look supported between scanners that differ in spread. The spread correction was then added, also before any data were opened. A third agent scored made-up people from the text of this plan with its own code. In the main test, all of its 7,344 flags matched ours. It also found places where the text was unclear or wrong, and the lean near two in three that section 4 describes, and we corrected the text.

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
15. Gardner M et al. (2026). Brain charts for neuroanatomical sex differences across the human lifespan. *bioRxiv*, doi 10.64898/2026.05.09.724029.
