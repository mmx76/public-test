# All estimates

Back to the [results page](../RESULTS.md). Everything here is a summary. No table has a row per person.

## As people arrive

![Four panels showing sick and healthy people flagged as 1,000 people arrive.](figure3.svg)

**Figure 3. Most of the change happens within the first 100 to 200 people.** Averages over 2,000 streams, for 2007-2010. The limit starts at the borrowed value. The points are at 0, 100, 200, 500 and 1,000 people.

## Loss and recovery in every setting

Percentages with 95% intervals. Only the two rows marked "main" got a verdict, and the recovery in iron deficiency was a check, not a test.

| Setting | Loss | Recovery |
|---|---|---|
| **Diabetes, 2007-2010 (main)** | 34 (24 to 44) | 85 (76 to 93) |
| HbA1c of 6.5% or more also counts as diabetes | 32 (23 to 40) | 93 (85 to 97) |
| Values as released, to one decimal | 38 (25 to 49) | 85 (68 to 92) |
| 2011-2016 | 25 (19 to 33) | 82 (68 to 91) |
| **Iron deficiency, 2007-2010 (main)** | 51 (41 to 60) | 101 (98 to 103) |
| Ferritin below 25 counts as deficiency | 56 (47 to 64) | 98 (89 to 105) |
| Values as released, to one decimal | 52 (43 to 61) | 99 (95 to 101) |
| 2015-2016 | 64 (48 to 74) | 99 (92 to 101) |

Recovery can pass 100% when the limit ends slightly tighter than the correct one.

**Rounding matters for a single limit.** Both tests are released to one decimal. In diabetes, the borrowed limit flagged 3.1% of healthy people when we spread the values over the 0.1 they stand for, and 1.7% as released. The loss and the recovery changed little.

## The second calculation

Another AI session wrote its own code from the plan alone. It spread the rounded values with its own random numbers, so small differences are expected. Over 30 such draws in its code, the recovery in diabetes ran from 84% to 89%, and the loss from 31% to 35%.

| | This study | Second calculation |
|---|---|---|
| People with diabetes, of all (2007-2010) | 309 of 3,665 | 308 of 3,663 |
| Women with iron deficiency, of all (2007-2010) | 451 of 2,787 | 451 of 2,787 |
| Loss, diabetes | 34.3 (24.0 to 43.8) | 33.4 (23.1 to 42.3) |
| Loss, iron | 50.8 (41.3 to 59.6) | 51.1 (41.5 to 59.2) |
| Recovery, diabetes | 85.0 (76.3 to 92.7) | 84.4 (74.2 to 92.2) |
| Recovery, iron | 100.9 (98.3 to 103.0) | 100.9 (98.1 to 103.3) |

It left out people who answered "don't know" when asked whether they have diabetes, and we kept them.

## Tables

| File | What it holds |
|---|---|
| [`estimates.tsv`](estimates.tsv) | Every rule, setting and number of people: sick and healthy people flagged, the range that holds 90% of single clinics, and follow-up tests per 100 people |
| [`loss_and_recovery.tsv`](loss_and_recovery.tsv) | Counts, loss, recovery, the gap in percentage points, and verdicts |
| [`per_1000_people.tsv`](per_1000_people.tsv) | The numbers in Figure 1 |
| [`extra.tsv`](extra.tsv) | The borrowed and correct limits, the share of sick people that the follow-up test confirms, and never updating against follow-ups |
