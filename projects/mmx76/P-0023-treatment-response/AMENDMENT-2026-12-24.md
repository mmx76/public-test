# Amendment: names of drugs, the reading check, and six code fixes

Written on 24 December 2026, after the [plan](PREREGISTRATION.md) merged and before any average or SD was read by the analysis. The records were downloaded that day, and 7,584 trials matched, the same as in the plan. The predictions and the rules for calling them supported stay as they are.

## 1. Names that mean the same drug

`code/joins.csv` lists 289 names and the name that each is joined to, as section 4 of the plan asks. The rule was the active ingredient. So brands, company codes, salts and forms of one drug are joined, such as Sativex with nabiximols, or liposomal bupivacaine with bupivacaine. All forms of botulinum toxin type A are one drug, because the registry often doesn't say which one was used. A code was joined only when we were sure of it.

With the names joined, **3,295 trials** can be used, a little under half. **124 drugs** have six or more of them. The numbers can still drop a little, because groups need at least 10 people.

## 2. The reading check was not passed, and what we do about it

The plan asks for 100 random choices to be read, with new rules and a new draw whenever more than 5 are wrong. We did this six times. An AI agent that hadn't written the rules read draws 2 to 6.

| Draw | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| **Wrong, out of 100** | 12 or more | 12 | 9 | 7 | 9 | 9 |

The first draws showed real problems, and the rules now handle them:

- Some outcomes were measured only at the start of the trial.
- Some were measured long after treatment had ended.
- Some groups got a second drug as well.
- Some physical measures counted as scales, and the other way round.

**What is left is mostly one of a kind,** and new rules no longer help. In the last draw, 6 of the 9 had the wrong time or groups. The other 3 had only the wrong kind of outcome, such as a lab test counted as "other".

**So we stop here, above the limit of 5 that we had set.** The choices of the sixth draw stay as they are. They were made without the numbers, so mistakes can't have been picked to suit a prediction. Most will blur the results. Some could still mislead, such as a second drug in the same group. So we add a check:

- **Every choice behind a drug, class or condition that is shown gets read,** by a reader who sees the words and not the numbers. The choices for ten other drugs, drawn at random, are mixed in, and the reader isn't told which is which.
- **Each of these results is given twice,** with all its choices and without the wrong ones. If it is no longer clear of 1 without them, it is marked "rests on wrong choices".

The verdicts on the five predictions still use all choices, as planned.

## 3. Code fixes

A second version of the analysis was written from the plan alone, by an AI agent that hadn't seen the first. The two were compared on made-up trials. They agreed, apart from these points in the first version:

1. **It stopped with an error when ten or more drugs qualified,** in the check of like with like (section 8). The made-up trials had only five drugs. `code/simulated/test_many.py` now covers this.
2. **The check for the limits of the scale used every final value.** The plan says final scores, so weight and lab values are now left out.
3. **Trials whose groups differ by exactly 5 points in the share of people who finished** were sometimes dropped by rounding. They now stay.
4. **The check that drops averages near zero** also dropped large negative averages. It now looks at the distance from zero.
5. **The check of like with like** now takes out the average for each kind of outcome and each disease area, as the plan says. It took out the average of each combination of the two, and many had a single drug.
6. **The label is "possibly weak",** as in the plan, and a correlation is reported even with fewer than 10 drugs.

## 4. Small points that the plan left open

- **Conditions** are matched one at a time. A trial that lists both depression and bipolar disorder counts for both.
- **Trials with a fourfold difference in SD** are found after the small-sample correction.
- **Antipsychotics and weight gain.** One trial in anorexia said so only in its title, and is now left out. Four trials are left, and one of them is in healthy people. The plan covers trials with a psychiatric condition, so three count. That is below the four we need, so there will probably be no ratio for weight gain.

## 5. What was seen

No average or SD was opened to make these changes, with one exception. The registry's own description of one outcome (NCT01693523, minocycline) quotes an average of the placebo group, and the agent reading draw 5 saw it. Numbers with decimals in those descriptions are now hidden from readers.

## Who did what

**AI:** all of the above.

**Human:** nothing in this amendment has been checked by a person yet.

Written by: AI
