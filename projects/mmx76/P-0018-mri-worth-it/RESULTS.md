# Results: Is an MRI worth it on a fixed budget?

Question: [P-0018](../../../priorities/P-0018.md), "For a given budget and fixed outcome, what data should be collected to maximally explain the outcome?"

Plan: [PREREGISTRATION.md](PREREGISTRATION.md), merged before any measure was related to an outcome.

Written by: AI (Claude). A human contributor chose the question and approved the plan. No person has checked these results yet.

Contributor: mmx76

## In short

**The question.** A brain scan adds information about each person, but the same money could pay for more people or for cheaper tests. Which explains more of the outcome?

**How it was tested.** We measured how much four simple scan measures add to cheap ones when explaining intelligence scores in 917 healthy young adults. We compared that with the break-even share, which is the least a scan must add to be worth its price.

**What we found.**

- **Questionnaires come first.** Six questionnaire scores, at $25 a person, explained more than a $325 scan at both budgets.
- **With $100,000, it's too close to call.** The best estimate falls below the break-even share, so it leans toward skipping the scan. The interval is too wide to be sure.
- **With $1,000,000, the scan was worth it** in this dataset, on top of the questionnaires.
- **That gain didn't show up in two smaller groups of people,** so the second answer needs another large sample before anyone relies on it.
- **The method can say yes.** After a stroke, a scan was worth it even at $100,000, as expected.

## The two predictions

Beyond the cheap measures, the scan explained **4.6%** of the variation that was left in intelligence scores (95% interval 2.3% to 7.7%).

| | Prediction | Needed | Found | Verdict |
|---|---|---|---|---|
| **H1** | A $100,000 study should skip the scan | whole interval below 5.8% | 2.3% to 7.7% | **Unclear** |
| **H2** | A $1,000,000 study should scan | whole interval above 0.7% | 2.3% to 7.7% | **Supported** |
| **Check** | The scan is worth it after a stroke, at $100,000 | whole interval above 2.1% | 8.6% to 18.5% | **Passed** |

H1 is unclear because the interval reaches past 5.8%. It stops just short of 7.9%, the line above which a scan would be worth it.

The budget where a scan starts to pay is about **$167,000** for intelligence ($102,000 to $326,000) and **$18,000** after a stroke ($14,000 to $27,000). These use the main prices, $450 for a person and $325 for a scan. For intelligence, the best estimate runs from $104,000 to $401,000 over the whole range of prices.

## What the plan reported without a test

**Questionnaires or a scan?** We start with what a person can state in a minute (age, sex, education, parents' background and body mass index), at $425 a person. Then we add either five personality scores and an anxiety score, or the scan. The table shows the share of the outcome that each study would explain in new people.

| Study | $100,000 | $1,000,000 |
|---|---|---|
| Basics only | 24.7% | 26.8% |
| Basics and questionnaires | **29.4%** | **33.1%** |
| Basics and scan | 23.3% | 29.1% |

The questionnaires explained 9.0% of what the basics left over (5.7% to 12.9%), and the scan explained 3.7% (1.7% to 6.6%). With $100,000, buying the scan was worse than buying nothing extra.

**Small studies drawn from the real data.** We drew small studies 1,000 times, and tested each on the people who weren't drawn.

| Study for $100,000 | People | Method | Explained in new people | Draws where the scan won |
|---|---|---|---|---|
| Cheap measures | 222 | ordinary | 28.9% | |
| | | ridge | 29.1% | |
| Cheap measures and 4 scan measures | 129 | ordinary | 26.1% | 30% |
| | | ridge | 28.0% | 38% |
| Cheap measures and 143 regional measures | 129 | ridge | 15.8% | 0.1% |

- **On average, the study without a scan did better.** The gap was 2.8 points with ordinary regression and 1.1 points with ridge.
- **More detail from the scan made it worse.** 143 regional measures are too many for 129 people.
- **The formulas held up.** They were at most 0.8 points too optimistic, and these draws put the ordinary line at 8.2% instead of 7.9%.

**Other people.** In AOMIC's two smaller studies, the scan added nothing that we could detect to scores on Raven's matrices.

| | People | Share the scan explained (95% interval) |
|---|---|---|
| PIOP1 | 208 | below 0% (0% to 3.4%) |
| PIOP2 | 224 | below 0% (0% to 4.9%) |

An adjusted share can fall below 0% when a measure adds less than chance would. In both groups, $100,000 should skip the scan and $1,000,000 is unclear.

**Stroke, weighted for who has a Rankin score.** The share was 11.9% (7.0% to 17.5%), against 13.1% without weights. The check still passes.

## How far to trust this

These checks were not in the plan and are exploratory.

- **The two smaller groups disagree with the large one.** Together, their share is 0.0% (0% to 2.7%, 432 people). If the true share were 4.6%, a result this low would come up about 0.2% of the time, and at 2.3%, about 4% of the time. Different cheap measures don't explain it, because the large group gives 5.3% with the smaller groups' list. The test and the people also differ, and we can't tell which one matters.
- **No single person drives the result.** Leaving out one person at a time gives 4.4% to 4.8%.
- **The interval is about the right width.** A bootstrap gives 2.5% to 8.1%, with the same verdicts.
- **The scan measures work together.** Surface area adds the most alone (2.6%), then subcortical volume (1.9%). Thickness and white matter add 0.3% and 0.5%.

## What this means for a study

- **Buy cheap measures before a scan.** Here they gave more for much less money.
- **At $100,000 or less,** our best estimate favors spending on people, though not for sure. An outcome where the scan is known to matter, such as disability after a stroke, is different.
- **Over about $330,000,** a scan can be the better buy for a cognitive score, if the gain in this dataset holds elsewhere. The smaller groups give a reason to doubt it.

This is about explaining an outcome from simple measures of one kind of scan, in healthy Dutch adults aged 19 to 26. It says nothing about fMRI, about aging, or about scans done to learn where or how something happens.

## What differed from the plan

Nothing in the analysis. The plan left a few details open, and we set them in the code before opening the real data:

- The 129 scanned and 222 unscanned people are drawn separately.
- Shares explained in new people are measured against the average of those people.
- The weighted stroke interval comes from 2,000 bootstrap samples, with the weights estimated again in each.

## Code and tables

- **The analysis:** `code/get_data.py` fetches the open files and `code/analyze.py` makes every table in `results/`. It was tested first on made-up people with known answers (`code/made_up_data.py`, `code/test_models.py`).
- **The second calculation:** `code/recheck.py`, by a second AI agent that worked from the plan alone. Every number that doesn't depend on random draws matches (`results/recheck.tsv`). Its random draws differ, and give the same picture: the scan won 23% of draws with ordinary regression and 34% with ridge.
- **Data:** OpenNeuro ds003097, ds002785, ds002790 and ds004889, all CC0. No data are shared here.
