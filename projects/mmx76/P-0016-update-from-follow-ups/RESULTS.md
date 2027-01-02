# Results: Updating transferred reference limits from confirmed cases

Question: [P-0016](../../../priorities/P-0016.md), "Should we continually update lab limits as samples come in?" This is the second study of that question. [The first](../P-0016-update-lab-limits/RESULTS.md) is separate.

Pre-registration: [PREREGISTRATION.md](PREREGISTRATION.md), merged before any data file was opened.

Contributor: mmx76

Written by: AI (Claude). No person has checked these numbers yet.

## In short

**A clinic that updates a borrowed lab limit should learn from its follow-up tests. It keeps nearly all the sick people that a correct limit would flag, using tests it already does.**

- **Learning from everyone hides disease.** It lost a third of the people with undiagnosed diabetes that a correct limit would flag, and half of the women with iron deficiency.
- **Learning from follow-ups won most of it back:** 85% of that loss in diabetes, and all of it in iron deficiency.
- **Updating isn't always needed.** The borrowed limits still worked fairly well here. Left alone, they flagged slightly more sick people than updating from follow-ups did, and more healthy people too.

## The question

A lab limit marks unusual results, and most labs borrow theirs. A clinic can adjust the limit with its own patients, but some of those patients are sick. If the limit learns from them, it starts to call sickness normal.

Flagged people often get a second test. So we tried a simple rule: **leave out only the people whose second test confirms disease, and learn from everyone else.**

## How we tested it

NHANES is a US health survey in which everyone in our sample got both tests, flagged or not. So we can play a clinic that sees only its own follow-ups, and still know who was really sick.

- **Diabetes:** an HbA1c blood test first, then fasting glucose. A sugar drink test also counts for the truth, so the follow-up test misses almost half of the sick people.
- **Iron deficiency in women aged 20 to 49:** hemoglobin first, then ferritin.

We borrowed each limit from 2005-2006. Then we let 1,000 people from 2007-2010 arrive in random order, updated the limit after every 10, and repeated this 2,000 times. Each limit is meant to flag 2.5% of healthy people.

## What we found

**An example.** Picture 1,000 adults who were never told they have diabetes. About 62 have it. A correct limit flags 28 of them. After learning from everyone, the limit flags only 18. After learning from follow-ups it flags 26, and wrongly flags 17 healthy people. That took 42 follow-up tests along the way.

![Bars for five ways of updating. Learning from follow-ups comes close to the correct limit for both diseases.](results/figure1.svg)

**Figure 1. Out of 1,000 people, who gets flagged?** Each limit is the one reached after 1,000 people have arrived. The dashed lines show the correct limit, which learns from healthy people only. An ideal rule matches the dashed line on both sides.

- **Learning from everyone** makes the limit too loose. It flags few healthy people, but misses many sick ones.
- **Leaving out everyone flagged** makes the limit too tight. It flags more sick people, but about four times as many healthy people as it should.
- **Learning from follow-ups** comes closest to the correct limit among the rules that a clinic could use to update. In diabetes it stays slightly loose, because the follow-up test misses some sick people.

## The two predictions

The **loss** is the share of the flagged sick people that is lost by learning from everyone. In the example, about 10 of 28 are lost. The **recovery** is how much of that loss follow-ups win back, which is about 8 of the 10.

![Both predictions pass their lines.](results/figure2.svg)

**Figure 2. Both predictions held.** Dots are estimates and bars are 95% intervals. A prediction is supported if its whole bar is to the right of its dashed line.

| | Prediction | Found | Verdict |
|---|---|---|---|
| **H1** | Learning from everyone loses more than 20%, in both diseases | Diabetes 34% (24% to 44%), iron 51% (41% to 60%) | **Supported** |
| **H2** | Follow-ups win back more than 50% of the loss in diabetes | 85% (76% to 93%) | **Supported** |

The recovery doesn't come from a limit that is too tight. Learning from follow-ups flagged 1.8% of healthy people in diabetes and 2.5% in iron deficiency, against a target of 2.5%.

## Does a clinic need to update at all?

**Not always.** Compared with learning from follow-ups, the untouched borrowed limit flagged 3.7 percentage points more of the sick people in diabetes (1.2 to 10.8), and 4.3 more in iron deficiency (0.1 to 12.5). The price was more false alarms, at 3.1% and 4.2% of healthy people.

The borrowed limits had drifted only a little, and toward flagging more people. So updating mostly removed false alarms here. In iron deficiency it brought them from 4.2% to 2.0% within the first 100 people. Had the limits drifted the other way, leaving them alone would have missed more disease instead. We made this comparison after seeing the results.

## Also reported, without a test

- **Testing a random few who weren't flagged didn't help.** It changed the sick people flagged by less than 0.1 percentage points, and cost about five more tests per 100 people.
- **People who don't come back did limited harm.** When 30% of flagged people never got the second test, the limit became somewhat tighter. Healthy people flagged rose from 1.8% to 2.6% in diabetes, and from 2.5% to 3.3% in iron deficiency.
- **Later years look similar.** In diabetes the loss was 25% (19% to 33%) and the recovery 82% (68% to 91%) in 2011-2016. This loss is smaller, and its interval reaches just below the 20% line. In iron deficiency the loss was 64% (48% to 74%) in 2015-2016.
- **Other definitions of disease gave the same picture.** [All estimates are here](results/README.md).

## What to do with this

1. **Check the borrowed limit first.** If it still works, there may be nothing to fix.
2. **If you update, learn from follow-ups.** Put the false alarms back, and leave out only the confirmed cases.
3. **Don't learn from everyone, and don't leave out everyone flagged.**

The same reasoning may apply to the cutoff of an AI model that flags disease, but we only tested lab limits.

## What to keep in mind

- **The sick people here are those a survey finds.** Patients in a clinic are sicker, which would likely make learning from everyone worse.
- **H1 is partly arithmetic.** A limit that learns from everyone flags about 2.5% of all people. So the loss has to pass 20% once the sick people who should be flagged make up more than 3.1% of everyone. They were 4.5% in iron deficiency, where the result was forced, and 2.8% in diabetes, where it wasn't.
- **In iron deficiency, the follow-up test is also the truth.** So its full recovery was expected.
- **HbA1c and glucose both measure blood sugar.** A person with high HbA1c and normal glucose counts as healthy here.
- **The order of people is made up,** because the survey gives no dates.

## What differed from the plan

- **Nothing in the analysis.** The locked code ran unchanged.
- **One comparison was added** after seeing the results: never updating against learning from follow-ups.
- **Two details the plan didn't settle.** People who answered "don't know" about diabetes stayed in. And the plan says that pregnancy is released only up to age 44, but the 2005-2006 files go further.

**A second calculation agrees.** Another AI session wrote its own code from the plan, without seeing ours or our results. It got the same three verdicts, with a loss of 33% and 51% and a recovery of 84%. [Side by side](results/README.md#the-second-calculation).

## Who decided what

- **A person** asked how limits can be updated once they are used to classify people, tied it to monitoring of AI models, asked for an extension that uses confirmed cases, and posted the plan.
- **AI** worked out the rule, the diseases and tests, the predictions and their lines. It wrote and ran the code, repeated the main numbers, and wrote these pages.
