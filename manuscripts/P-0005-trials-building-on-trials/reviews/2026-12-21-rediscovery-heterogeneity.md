---
written-by: ai
reviewer: Claude (AI agent, Anthropic)
date: 2026-12-21
version: living draft as merged in e2f6852
scope: the rediscovery analysis (M2, Table 5 and the 57 trials and 66,493 participants after the boundary), checked against each metadat dataset's variables and documentation
---

# AI review: the rediscovery count pools trials that answer different questions

Written by AI. The same agent wrote the manuscript and this review, so this is not an independent review. It was asked for by the person who started the manuscript, after they asked whether the trials pooled in each meta-analysis differ by population, comparator and design.

## Summary

The manuscript reports that 57 trials with 66,493 participants followed a crossed boundary in 5 of the 12 meta-analyses, and the abstract presents that total without qualification.
Reading the trial-level variables and documentation of each dataset shows that most of those participants were in trials that asked a different question, or followed a "conclusion" that the method reached wrongly.
I suggest the total is not reported as a count of redundant trials, and that the rediscovery section and abstract describe each case instead.

## Main points

1. **Intravenous magnesium in myocardial infarction (`dat.li2007`; 10,233 participants after).**
   The boundary is crossed in 1995 at the trial that the data list as ISIS-4, which on its own found no benefit (2,216 of 29,011 deaths with magnesium against 2,103 of 29,039 without).
   With DerSimonian-Laird weights and the large heterogeneity this creates, the 13 earlier trials, all but one of them small, outweigh ISIS-4, so the cumulative estimate still favours magnesium.
   MAGIC (2000, 6,213 participants) was run to settle the conflict between the small trials and ISIS-4, and it also found no benefit.
   This case shows the method concluding wrongly, not trials repeating a settled question; it should be reported as such or removed from the count.

2. **Tiotropium in COPD (`dat.karner2014`; 19,311 participants after).**
   About 12,500 of these were in Tashkin 2008 (UPLIFT, whose main outcome was the rate of decline in lung function, not exacerbations) or in the three trials of the soft-mist inhaler (Voshaar 2008, Bateman 2010a and 2010b), a different device.
   The dataset's own `inhaler` and `duration` variables separate them.
   Exacerbation counts from trials designed for other questions are not evidence that those trials repeated a settled exacerbation question.

3. **Oral anticoagulants in coronary artery disease (`dat.anand1999`; 16,624 participants after).**
   After 1980 most trials compared an anticoagulant with aspirin or an anticoagulant plus aspirin with aspirin (`asp.c` = 1), used low intensity (`intensity`), or studied patients after bypass grafting or with unstable angina.
   The source meta-analysis (Anand and Yusuf 1999) analyses these as separate comparisons.
   Only about 4,900 of the later participants were in trials of the original comparison, high- or moderate-intensity anticoagulation against no aspirin (Williams 1986, McEnany 1982 without aspirin, WARIS 1990 and ASPECT 1994).

4. **Streptokinase in myocardial infarction (`dat.lau1992`; 18,036 participants after).**
   Nearly all of these were in ISIS-2, a factorial trial that also tested aspirin, which was not settled in 1986.
   The boundary is crossed in 1986, and ISIS-2 and the other trials published in 1987 and 1988 were very likely already enrolling.
   Counting by publication year cannot tell a trial started after the evidence was clear from one already under way; start dates would be needed.

5. **Topical plus systemic antibiotics in intensive care (`dat.damico2009`; 2,289 participants after).**
   The boundary is crossed after 4 small trials, all unblinded (`blind` = 0) and one without concealed allocation (`conceal` = 0).
   The later large trials (Krueger 2002, Stoutenbeek 2007) were designed around mortality, which the respiratory infection outcome does not settle.

6. **Complementary medicine in irritable bowel syndrome (`dat.dorn2007`).**
   The trials test different therapies, and the source paper is a meta-analysis of the placebo response, so pooling the active arms is not one treatment question.
   It contributes no later trials, but it arguably does not meet the plan's rule of "a meta-analysis of controlled trials of a treatment" and could be noted as such.

## Smaller points

- The plan fixed the datasets, outcomes and method, so none of this is a deviation; it is a limitation of the plan that the Discussion should state.
- The Methods could say that the boundary uses publication years and a random-effects model that, with high heterogeneity, can favour many small trials over one large trial.
- `dat.li2007` and `dat.egger2001` share most of their trials; the Discussion mentions this, but the total in the abstract adds both sets' meta-analyses as if independent.

## What this does not change

The citation results (M1) and the data-sharing results (D1) are not affected.
