# Amendment, 2026-12-23: shifted scan dates in the largest dataset

Written by: AI. A person decided to keep the dataset and amend the plan (part 1). The AI chose the rest.

**No brain measure has been opened.** The measuring program had been run on four scans to test and time it. Nobody has looked at the volumes it gave, or at any image.

## 1. The Precision Aging Network stays in, and results are reported with and without it

**What we found.** Section 2 of the plan leaves out a dataset "if its dates turn out to be shifted person by person". The notes that come with the Precision Aging Network (ds007522) say that each person's dates were moved by a random 1 to 15 days, with a different shift for each person. The scan times agree: they fall evenly on all seven days of the week. The plan missed this. It lists this dataset's order as real and rests both predictions on it.

The other seven OpenNeuro datasets show no sign of such a shift. In each of them, at least one day of the week has no scans, and shifts made person by person would have filled it.

**How much it matters.** The rule is there because shifted dates can scramble the order that prediction 2 is about. Here they barely do, because the study ran for more than four years. We undid the shifts 200 times with random draws of 1 to 15 days. In a study of 127, people moved by 0.2 places on average and by 2 at most. The plan's other uses of this dataset, drawn studies in a shuffled order and one site after another, don't use dates at all.

**The change.**

- **With the dataset** is the main result, for everything the plan uses it for. Its order is described as real to within about two weeks.
- **Without the dataset** is the plan as first written, and is reported beside the main result, with its own verdicts from the same rules. Prediction 1 then rests on autism alone. Prediction 2 rests on the seven small studies for the real order, and on ABIDE for one site after another.
- If the verdicts differ, we say so in the summary of the results.

## 2. Details the plan left open

These fill gaps and change no rule.

- **SynthSeg** is the one in FreeSurfer 7.4.1 (`mri_synthseg --robust --parc`), run without a graphics card. The scans are split over several cloud machines with the same files, checked by checksum. Ten scans are measured on two machines, to check that the machine makes no difference.
- **People.** 1,142 of the 1,143 people in the Precision Aging Network have a T1-weighted scan, as do 137 of 139 in ds007694 and 49 of 51 in ds003568. One person in ds003653 went from healthy to depressed during the study and is in neither group. People recorded as neither a man nor a woman (one in ds004466, one in ds007694) are left out, because sex is in the model.
- **Outliers.** A person with any of the ten measures too far from the site median is left out. For ABIDE, this comes on top of the rule already used in [P-0001](../P-0001-protected-covariate-false-positives/AMENDMENT-2026-12-21-abide.md).
- **Order.** People are ordered by the time of their T1-weighted scan. ds005234 gives times only for its brain recordings (MEG), so those are used. ds004837 gives the date of each MRI in its participant table.
- **"Before the 128 planned scans are done"** means at scan 127 or earlier.
- **Intervals** are the estimate plus and minus 1.96 times the standard deviation over the bootstrap samples or, for the real order, over the shuffles.
- **Bootstrap samples.** Each person appears at most once in a drawn study, as in the plan's own code. For "everyone at 6 sites", that means everyone who was drawn, once each. Copying people as often as they were drawn added 6 to 10 wrong calls per 100 studies on made-up people, where the truth was none. Each sample has 200 drawn studies per comparison for prediction 1, and 30 with 10 shuffles for prediction 2.
- **Head size** is SynthSeg's total intracranial volume. In ABIDE it is FreeSurfer's estimate.

## 3. What had been seen

- The file lists, scan times and participant tables of the eight OpenNeuro datasets. This now includes the group table of ds004837, which the plan had left unopened.
- The ABIDE files were downloaded, and the outlier rule was run on them without using diagnosis.
- No brain measure had been compared between groups. The analysis code had been run on made-up people only, including volumes made up for the real list of scans.
