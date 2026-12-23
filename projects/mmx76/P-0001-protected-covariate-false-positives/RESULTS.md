# Results: Can harmonization cause false positives?

Question: [P-0001](../../../priorities/P-0001.md).

Plan: [PREREGISTRATION.md](PREREGISTRATION.md), locked before any brain measure was analyzed. Two amendments came later: [how the simulation draws site effects](AMENDMENT-2026-12-21.md), before any analysis, and [adding a second dataset](AMENDMENT-2026-12-21-abide.md), after the first results were known.

Written by: AI (Claude). A human contributor chose the question and the designs. No person has checked these numbers yet.

Contributor: mmx76

## In short

**The question.** Studies often pool brain scans from many hospitals. Scanners differ, so a tool called ComBat first removes the differences between sites. Users are told to "protect" the thing they want to study, such as a diagnosis, so that ComBat doesn't remove it too. Can that create differences that aren't real?

**The answer: yes, when patients are spread unevenly across sites.** Nothing goes wrong when every site has the same share of patients.

- **Protecting the diagnosis** gave false positives in 14.7% of tests under strong imbalance. It should be 5%.
- **A common suggestion was worse.** Running ComBat on healthy people only, then applying it to everyone, gave 19.0%.
- **Protecting a score was worst,** such as a symptom score whose average differs between sites. It reached 30.5%.
- **One simple step prevents it.** Keep site in the final test, even after ComBat. Every rate then stayed close to 5%.
- **A second dataset agreed.** Its real imbalance was mild, though, and caused little harm.

## How we tested it

We used 20 brain measures, such as the volume of the hippocampus, from 3,831 people aged 5 to 22 at 9 sites of the Reproducible Brain Charts (RBC). We gave people a made-up diagnosis at random, so it had nothing to do with their brains. Any "difference" between patients and controls is then a false alarm.

We made the sites more and more uneven, and repeated each setting 1,000 times. We did the same with a made-up score, and again with simulated brain measures. We called it a problem when more than 10% of tests were false alarms, twice the 5% that a test allows.

**An example.** At the strongest imbalance, some sites had about 76% patients and others about 6%. Remember that the patients were picked by chance. Even so, after protected ComBat, the left hippocampus "differed" between patients and controls in 12.7% of the studies. After ComBat on controls only, it did in 16.7%. This was the least affected of the 20 measures for both.

**Why it happens.** When most people at a site are patients, the effect of the site and the effect of the disease look alike. ComBat has to guess how much belongs to each. The final test treats that guess as a fact, so it is too sure of itself. With controls only, a site with few controls has its correction set by those few people, and an error there moves all of its patients the same way.

## What we found

The share of tests that were false alarms, in real brain measures with a made-up diagnosis. It should be 5%.

| Patients at the two kinds of site | Site in the test, no ComBat | Protected ComBat | ComBat on controls only | Protected, then site in the test | Controls only, then site in the test |
|---|---|---|---|---|---|
| 30% and 30% | 4.9% | 4.6% | 4.8% | 4.6% | 4.8% |
| 41% and 21% | 5.2% | 5.4% | 5.8% | 4.9% | 5.1% |
| 54% and 14% | 5.2% | 7.0% | 8.5% | 5.1% | 5.4% |
| 66% and 9% | 5.5% | 10.1% | **12.6%** | 5.3% | 5.6% |
| 76% and 6% | 5.2% | **14.7%** | **19.0%** | 5.0% | 5.3% |

The same with a made-up score. The first column says how much of the differences in the score comes from the site.

| Share of the score explained by site | Site in the test, no ComBat | Protected ComBat | Protected, then site in the test |
|---|---|---|---|
| 0% | 4.8% | 4.7% | 4.6% |
| 17% | 5.6% | 7.5% | 5.5% |
| 43% | 4.5% | **13.0%** | 4.3% |
| 63% | 5.3% | **22.7%** | 5.2% |
| 75% | 4.2% | **30.5%** | 4.2% |

Bold marks rates that are reliably over the 10% line.

## Our predictions, one by one

The brackets are 95% intervals. "Balanced" and "strongest" are the first and last rows of the tables above. A prediction counts only if every part of it holds.

| | What we predicted | What we found | Verdict |
|---|---|---|---|
| **H1** | Real measures, protected diagnosis: under 10% when balanced, over 10% at the strongest imbalance | 4.6% (4.1 to 5.1), then 14.7% (13.7 to 15.6) | **Supported** |
| **H2** | Real measures, controls only: under 10% at every imbalance | Up to 19.0% (17.9 to 20.1), and over the line at the two strongest levels | **Not supported** |
| **H3** | Simulated measures, protected diagnosis: same as H1 | 4.5% (4.2 to 4.8), then 14.1% (13.6 to 14.6) | **Supported** |
| **H4** | Simulated measures, controls only: same as H2 | Up to 18.1% (17.6 to 18.7), and over the line at the two strongest levels | **Not supported** |
| **H5** | Real measures, protected score: under 10% when balanced, over 10% at the strongest imbalance | 4.7% (4.1 to 5.2), then 30.5% (29.3 to 31.6) | **Supported** |
| **H6** | Simulated measures, protected score: same as H5 | 5.1% (4.7 to 5.4), then 31.6% (30.9 to 32.3) | **Supported** |
| **Q7** | A real symptom score, shuffled inside each site: no prediction | 6.3% (5.7 to 6.9), against 5.2% without ComBat | **Under 10%** |

By the plan's rules, the answers are: protecting a diagnosis causes false positives under imbalance (H1 and H3), so does protecting a score (H5 and H6), and ComBat on controls only does not solve it (H2 and H4).

### The second dataset

We added 1,276 people aged 6 to 30, 563 of them autistic, at 24 sites of ABIDE I and II. These predictions were written after the first results, so they check whether the findings repeat.

| | What we predicted | What we found | Verdict |
|---|---|---|---|
| **Q8** | With the sites' real shares of autistic people, both kinds of ComBat stay under 10% | Protected 5.5% (4.9 to 6.1), controls only 6.2% (5.6 to 6.9) | **Supported** |
| **H9** | Protected, made-up diagnosis: same as H1 | 5.0% (4.5 to 5.5), then 13.1% (12.2 to 14.0) | **Supported** |
| **H10** | Controls only, made-up diagnosis: over 10% at the strongest imbalance | 17.1% (16.1 to 18.1) | **Supported** |
| **H11** | With site kept in the test, both stay under 10% at every imbalance | At most 5.7%, and no interval above 6.3% | **Supported** |

The sites had 27% to 62% autistic people, which is much more even than our strongest setting.

## Other questions the plan asked

None of these had a prediction attached.

- **When does it start?** Controls-only ComBat went over the line at 66% and 9% patients, one step earlier than protected ComBat. A protected score did once site explained 43% of it.
- **What if ComBat isn't told about the diagnosis?** It then errs the other way. False alarms fell to 1.0% at the strongest imbalance. It also found fewer real differences, 90% against 97% without ComBat, because it removes part of them along with the site.
- **Does a stricter cutoff save you?** Only partly. With a Bonferroni correction for 20 measures, at least one false alarm should turn up in 5% of studies. At the strongest imbalance it was 23% with protected ComBat, 37% with controls only and 71% with a protected score.
- **Do some brain measures escape?** No. At the strongest imbalance, the 20 measures ranged from 12.7% to 16.2% with protected ComBat, from 16.7% to 21.4% with controls only and from 28.5% to 33.0% with a protected score.
- **Does it depend on how different the scanners are, or on study size?** Hardly. In simulations, half or double the usual scanner differences gave 13.0% to 14.1% with protected ComBat, and half as many people gave the same picture. With no scanner differences at all, it was still 8.5%, so ComBat can add false alarms where there was nothing to fix.
- **Does keeping site in the test hide real effects?** Not here. With a true but small difference added, keeping site in the test after ComBat found it in at least 97% of tests, the same as without ComBat. In a study this large almost everything is found, so smaller studies remain untested.

## Exploratory results

The formula was worked out after the first results. The other two were planned as descriptions, with no prediction.

**A rule of thumb.** A short formula predicts the false alarm rate of protected ComBat from one number: how much of the outcome is explained by site.

| Explained by site | Expected false alarms |
|---|---|
| 0% | 5% |
| 4% (autism in ABIDE) | 5.5% |
| 12% (the symptom score in RBC) | 6.6% |
| 25% | 9% |
| 50% | 17% |
| 75% | 33% |

In the real brain measures, the formula was within 1.6 points for a diagnosis and 3.8 points for a score. It is far too high when there are no scanner differences. The [README](README.md#exploratory-a-formula-for-the-inflation) explains it.

**The real autism diagnosis.** Without ComBat, none of the 20 measures differed between autistic people and controls. Each kind of ComBat turned one into a finding, the surface area of the left side of the brain (p = 0.049 protected, p = 0.034 controls only). When we picked subsets of people to make the sites as uneven as in our strongest setting, 4.3% of tests were positive without ComBat, 11.9% with protected ComBat and 20.3% with controls only. We can't know which of these are false, since the diagnosis is real.

**The real symptom score.** Protecting it changed little: 14 of the 20 measures were linked to it with or without ComBat.

## What this means for a study

- **Keep site in the final test after ComBat,** whichever way you ran it.
- **Report how uneven the sites are.** The table above turns that into an expected false alarm rate.
- **Don't run ComBat on controls only as a fix for uneven sites** if you will then compare patients with controls. That's separate from its use on people whose diagnosis isn't known yet, which we didn't test.

## How far to trust this

- **The first predictions weren't blind.** The person behind this study had already seen false positives in a similar analysis of other data, as the plan says. The result for controls only went against what we predicted.
- **The strong imbalance is made up.** It shows what can happen, not how often it does. In ABIDE, real imbalance caused little.
- **We tested one common version of ComBat** on 20 large brain measures in children and young adults. Other versions, or maps with thousands of measures, may behave differently.
- **One measure was wrong at one site.** In RBC, total gray matter volume is about 22% too high for everyone at one of the nine sites and a few people at two others. We found this after the results were known. Leaving the measure out, or fixing it, [changes no verdict](CHECK-2026-12-23-total-gray.md), and moves the rates in real brain measures by at most 0.2 points. The tables on this page still include it.
- **We didn't test the extreme,** such as all patients coming from one site.
- **Earlier checks were more reassuring.** In [a study of 33 schizophrenia sites](https://doi.org/10.1016/j.neuroimage.2020.116956), shuffling the diagnosis inside each site gave no extra false alarms after protected ComBat, and its authors advised leaving site out of the final test. That is what our formula expects if patients were spread fairly evenly, as in ABIDE. It doesn't cover uneven studies.

## What differed from the plan

- **Wrong scan for some people.** The first run used a later scan than the plan asks for in 141 of the 3,831 people. We [fixed it](CORRECTION-2026-12-21.md) and ran everything again. No rate in the main test moved by more than 0.8 points, and no verdict changed.
- **A second dataset** was added, by amendment.
- **One planned comparison wasn't made:** whether measures with larger scanner differences have more false alarms. The rates for each measure are in the tables, but not next to the size of its scanner differences.
- **One check used part of a package.** ComBatFamily couldn't be installed, so we ran its main file directly to check our controls-only code.

## Code and tables

- **Rerun for this page:** on 2026-12-23 we downloaded RBC and ABIDE again and ran the whole analysis from the start. Every table came out the same.
- **Verdicts:** [`results/decisions.md`](results/decisions.md) and [`results/abide_decisions.md`](results/abide_decisions.md) are made by code from the tables.
- **Tables:** [real measures](results/permutation_fpr.tsv), [each measure](results/permutation_fpr_by_feature.tsv), [simulated measures](results/simulation_fpr.tsv), [true effects added](results/simulation_power.tsv), [the formula](results/formula_check.tsv) and [ABIDE](results/abide_fpr.tsv). In them, A0 is no ComBat, A1 protected, A2 controls only and A3 ComBat without the diagnosis. An "s" means that site was kept in the test. B0, B1 and B3 are the same for a score.
- **Total gray matter check:** [every rate in the three versions](results/total_gray_check.tsv).
- **Code:** the [README](README.md) has the steps from download to figures. Our ComBat matches neuroCombat and ComBatFamily.
- **Manuscript:** [manuscripts/P-0001-protected-covariate-false-positives](../../../manuscripts/P-0001-protected-covariate-false-positives/manuscript.md).
- **Data:** RBC and ABIDE I and II are open, under CC BY-NC-SA, and so are these results. No one's individual data are here.
