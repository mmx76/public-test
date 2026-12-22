# Results: How far do effects move between studies, and how much old evidence does that leave?

Question: [P-0011](../../../priorities/P-0011.md), "How should existing studies be incorporated into the design of future studies?"

Written by: AI (Claude). No person has checked these results yet. This is a summary of results, not a manuscript.

The plan is [`PREREGISTRATION.md`](PREREGISTRATION.md), locked on 2026-12-22 at 16:25 UTC. The data were downloaded after that, at 16:31 UTC, and the registered code was run unchanged. Nothing differed from the plan, except that this page takes the place of the README it promised.

**In short:** in NHANES, most of the earlier evidence still counts when only the years change (82%) or only the adjustment does (64%). When the group changes, the answer is unclear. Change builds up with time, so older surveys count for less.

## Registered results

**Kept** is the average share of the earlier evidence still there after the change, with sampling noise taken out. At least 50% counts as worth carrying. Intervals are 95%.

| | Hypothesis | Pairs | Kept | Verdict |
|---|---|---|---|---|
| H1 | Only the years change: at least half is kept | 39 | 82% (71% to 88%) | **Supported** |
| H2 | Younger to older adults: less than half is kept | 39 | 57% (39% to 72%) | **Inconclusive** |
| H3 | Only the adjustment changes: less than half is kept | 43 | 64% (58% to 69%) | **Contradicted** |
| | Men to women (no hypothesis) | 39 | 52% (40% to 61%) | |

**H4, change builds up over time: supported.** The mean squared shift, relative to the effect, was 0.018 between cycles 1 to 4 steps apart (2 to 8 years) and 0.044 between cycles 5 to 9 steps apart (10 to 18 years). The difference is 0.025 (0.013 to 0.041). That is a typical shift of about 13% and 21% of the effect. Far was 2.4 times near, close to the 2.7 of a steady random drift (difference −0.005, −0.029 to 0.017).

The condition under which earlier evidence shouldn't be carried at all, less than 25% kept for every change, was not met.

**The allowance that would have been enough for 9 in 10 pairs,** as a share of the old effect: 35% for time (10% to 58%), 58% for adjustment (43% to 83%), 105% for age group (58% to 210%) and 128% for men to women (48% to 230%). These are uncertain, and the last two mean that a safe allowance often leaves nothing.

## Registered secondary results

| Kept | Time | Age group | Men to women | Adjustment |
|---|---|---|---|---|
| Body mass index | 74% (56% to 90%) | 41% (22% to 60%) | 49% (30% to 69%) | 81% (73% to 88%) |
| Smoking | 87% (66% to 95%) | 70% (46% to 86%) | 53% (31% to 71%) | 79% (65% to 91%) |
| Income | 82% (57% to 95%) | 63% (34% to 87%) | 49% (27% to 72%) | **34% (23% to 47%)** |
| The other way round | 85% (78% to 91%) | 58% (42% to 71%) | 50% (40% to 61%) | 66% (59% to 74%) |
| Every pair, clear or not | 81% (69% to 88%) | 56% (39% to 70%) | 47% (35% to 57%) | 59% (52% to 66%) |
| Noise ignored | 68% | 50% | 49% | 64% |

So the average for adjustment hides a split. Changing the adjustment cost little for body mass index and smoking, and about two thirds of the evidence for income.

**Worked example.** A team in 2009-2010 asking whether each effect is zero now reaches the threshold of 20 for 60% of pairs with its own cycle alone. Adding the five earlier cycles gives 81% with no allowance, 75% with an allowance of 25% of the earlier effect, 65% with 50%, and 40% with 100%. Too large an allowance is worse than ignoring the past.

## Checks

- The registered file reader agreed with pandas on every variable of all 77 files.
- A second program (`code/verify.py`), written apart from the registered code and using a jackknife for the standard errors, gave the same coefficients to within 0.0002 standard errors. Its standard errors were within 3%. The four averages differed by at most 0.1 points. Its first run counted zero diastolic readings as real, which was its own mistake.

## Exploratory, not registered

- Leaving out any one outcome moves the averages to 80% to 84% (time), 52% to 59% (age group), 49% to 55% (men to women) and 63% to 65% (adjustment).
- The direction of an effect sometimes reversed between groups, with both estimates clear: body mass index with total cholesterol and with diastolic pressure (younger to older), and smoking with red cell count and body mass index with hemoglobin (men to women). It never did for time or adjustment.
- By steps apart, the mean squared shift was 0.008, 0.012, 0.023, 0.036, 0.040, 0.039, 0.044, 0.061 and 0.045. It may level off after about eight years.

## How to read this

- These are associations in one survey, not trials and not causal effects. One team measured everything the same way, so separate studies would probably differ more.
- Laboratory equipment changed between some cycles. H4 can't tell that from a real change in people.
- "Kept" assumes that the allowance is exactly as large as the real shift. A real team has to choose it without knowing.
- The 50% line is a convention.

**How much difference between studies is acceptable?** By the formula in the plan, half the evidence is left if the effect moved by 29% of its size, whichever way. If shifts vary at random around zero, the same average is reached when their standard deviation is about 43% of the effect. This is arithmetic, not a finding, and it is about size relative to the effect, not about I². Whether trials stay within it is a question these data can't answer.

## Files

- `results/shifts.tsv`: old and new coefficient, variances and covariance for each pair and change.
- `results/cycles.tsv`: coefficients by cycle. `results/summary.json`: everything `run.py` prints.
- Data: NHANES 1999-2000 to 2017-2018, public files from the CDC's National Center for Health Statistics. `code/nhanes.py` lists the files and their address. No data are stored here.
