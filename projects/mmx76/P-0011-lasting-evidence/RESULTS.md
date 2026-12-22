# Results: When studies change, how much does the earlier evidence still count?

Question: [P-0011](../../../priorities/P-0011.md), "How should existing studies be incorporated into the design of future studies?"

Written by: AI (Claude). No person has checked these results yet. This is a summary of results, not a manuscript.

## In short

**The question.** A new study rarely repeats an old one exactly. It runs in a later year, in a different group of people, or adjusts for more things, such as education. How much of the old study's evidence can the new one still use?

**How it was tested.** NHANES is a national health survey in the United States that examines new people every two years. From its surveys of 1999 to 2018, we took 48 links between something about a person (body mass index, smoking or income) and something measured in them (such as cholesterol or blood pressure). We estimated each link before and after one change, and measured how far it moved. The further a link moves, the less the old evidence says about the new study.

**What we found.**

- **Later years cost little.** About 82% of the earlier evidence still counted.
- **Adjusting for more things cost about a third.** 64% still counted. For links with income, only 34% did.
- **A different group of people may cost about half,** but the results are too uncertain to say. 57% still counted from younger to older adults, and 52% from men to women.
- **Time adds up.** Links moved more between surveys far apart than between surveys close together.

## The four predictions

Each was written down in the [plan](PREREGISTRATION.md) before any data were opened for it. Each compares an old study with a new one that differs in one way:

- **Later years:** 1999 to 2008, then 2009 to 2018.
- **Group:** ages 20 to 59, then 60 to 79. Also men, then women.
- **Adjustment:** for age and sex, then also for race and ethnicity, education, and the other two of body mass index, smoking and income.

**Evidence kept** is the share of the old study's evidence that still counts after the change. It is 100% if the link didn't move, 25% if it moved by half its size, and 0% if it moved by its whole size or more. The table shows the average, after removing the part of the movement that is only chance. The plan called old evidence worth carrying over if at least half is kept.

A **pair** is one link, such as smoking and cholesterol. Only pairs whose link was clear in the old study are counted, because otherwise there is no evidence to keep.

| | Prediction | Pairs | Evidence kept (95% interval) | Verdict |
|---|---|---|---|---|
| H1 | Only the years change: at least half is kept | 39 | 82% (71% to 88%) | **Supported** |
| H2 | Younger to older adults: less than half is kept | 39 | 57% (39% to 72%) | **Inconclusive** |
| H3 | Only the adjustment changes: less than half is kept | 43 | 64% (58% to 69%) | **Contradicted** |
| | Men to women (no prediction) | 39 | 52% (40% to 61%) | |

H2 is inconclusive because its interval includes 50%. H3 is contradicted because its whole interval is above 50%.

**H4, change builds up over time: supported.** Between surveys 2 to 8 years apart, links typically moved by about 13% of their size. Between surveys 10 to 18 years apart, they moved by about 21%.

In detail: the mean squared shift, relative to the link's size, was 0.018 between surveys 1 to 4 steps apart and 0.044 between surveys 5 to 9 steps apart. The difference is 0.025 (0.013 to 0.041). Far was 2.4 times near, close to the 2.7 of a steady random drift (difference −0.005, −0.029 to 0.017).

The plan also named a result that would mean old evidence shouldn't be carried over at all: less than 25% kept for every change. That did not happen.

## How big an allowance would have been safe?

A new study doesn't know how far a link has moved. To use old evidence safely, it has to set an **allowance** in advance: the largest movement it is prepared for. A larger allowance is safer but keeps less evidence.

This is the allowance that would have covered 9 in 10 pairs, as a share of the old link's size:

| Change | Allowance needed (95% interval) |
|---|---|
| Later years | 35% (10% to 58%) |
| Adjustment | 58% (43% to 83%) |
| Younger to older adults | 105% (58% to 210%) |
| Men to women | 128% (48% to 230%) |

These are uncertain. At 100% or more nothing is kept, so for a different group a safe allowance often leaves no evidence.

**An example.** Suppose a team in 2009-2010 asks whether each link is there now. Its evidence has to reach 20 on the scale used here (an e-value, which reaches 20 at most 5% of the time when there is no link).

| What the team uses | Pairs that reach 20 |
|---|---|
| Its own survey only | 60% |
| Plus the five earlier surveys, no allowance (not safe) | 81% |
| Plus the five earlier surveys, allowance of 25% | 75% |
| The same, allowance of 50% | 65% |
| The same, allowance of 100% | 40% |

So too large an allowance is worse than ignoring the past.

## The same results, broken down

These were planned too, but carry no predictions. Each cell is the evidence kept.

| | Later years | Younger to older | Men to women | Adjustment |
|---|---|---|---|---|
| Links with body mass index | 74% (56% to 90%) | 41% (22% to 60%) | 49% (30% to 69%) | 81% (73% to 88%) |
| Links with smoking | 87% (66% to 95%) | 70% (46% to 86%) | 53% (31% to 71%) | 79% (65% to 91%) |
| Links with income | 82% (57% to 95%) | 63% (34% to 87%) | 49% (27% to 72%) | **34% (23% to 47%)** |
| Old and new swapped | 85% (78% to 91%) | 58% (42% to 71%) | 50% (40% to 61%) | 66% (59% to 74%) |
| Every pair, even if the old link wasn't clear | 81% (69% to 88%) | 56% (39% to 70%) | 47% (35% to 57%) | 59% (52% to 66%) |
| If chance is not removed | 68% | 50% | 49% | 64% |

The average for adjustment hides a split. Adjusting for more cost little for body mass index and smoking, but about two thirds of the evidence for income.

## Checks

- The plan was locked on 2026-12-22 at 16:25 UTC. The data were downloaded after that, at 16:31 UTC, and the planned code was run unchanged. Nothing differed from the plan, except that this page takes the place of the README it promised.
- The planned program read all 77 files exactly as a standard tool (pandas) did.
- A second program (`code/verify.py`), written separately and using another method for the uncertainty (a jackknife), gave the same links to within 0.0002 standard errors. Its standard errors were within 3%. The four averages differed by at most 0.1 points. Its first run counted zero diastolic readings as real, which was its own mistake.

## Looked at afterwards, not planned

- No single blood test or measurement drives the averages. Leaving out any one gives 80% to 84% (later years), 52% to 59% (younger to older), 49% to 55% (men to women) and 63% to 65% (adjustment).
- Some links reversed direction between groups, clearly in both. From younger to older adults: body mass index with total cholesterol, and with diastolic blood pressure. From men to women: smoking with red cell count, and body mass index with hemoglobin. No link did this over time or with the adjustment.
- By how many surveys apart (1 to 9), the mean squared shift was 0.008, 0.012, 0.023, 0.036, 0.040, 0.039, 0.044, 0.061 and 0.045. It may level off after about eight years.

## Limits

- These are links in one survey, not trials, and they don't show what causes what. One team measured everything the same way, so separate studies would probably differ more.
- Laboratory equipment changed between some surveys. H4 can't tell that from a real change in people.
- The evidence kept is a best case. It assumes an allowance exactly as large as the real movement, which no team knows in advance.
- The 50% line is a choice made in the plan, not a law.

**How much difference between studies is acceptable?** By the formula in the plan, half the evidence is left if a link moved by 29% of its size, in either direction. If movements vary at random around zero, half is left on average when their standard deviation is about 43% of the link's size. This is arithmetic, not a finding. It compares the movement with the link itself, not with chance as the usual I² does. Whether trials stay within it is a question these data can't answer.

## Files

- `results/shifts.tsv`: the old and new link (regression coefficients) with their variances and covariance, for each pair and change.
- `results/cycles.tsv`: the links in each two-year survey. `results/summary.json`: everything `run.py` prints.
- Data: NHANES 1999-2000 to 2017-2018, public files from the CDC's National Center for Health Statistics. `code/nhanes.py` lists the files and their address. No data are stored here.
