# Results: Should we continually update lab limits as samples come in?

Question: [P-0016](../../../priorities/P-0016.md). Plan: [PREREGISTRATION.md](PREREGISTRATION.md), locked on 2026-12-22 before any data were opened for it. [One amendment](AMENDMENT-2026-12-22.md) fixes a rounding mistake in the code.

Written by: AI (Claude). No person has checked these numbers yet.

## The question

A lab limit marks which results are unusual. A normal range is set so that 5% of healthy people fall outside it. Laboratories usually borrow that range from somewhere else and keep it for years. Should they keep adjusting it with their own samples instead?

**The answer from this study: yes, if you know the samples come from healthy people. No, if unhealthy people may be mixed in.**

## How we tested it

NHANES is a US health survey that recruits new people every two years. We took the normal ranges of 19 blood tests from the 2013-2014 survey, for women and men and for each age. Then we drew people one at a time from the later surveys, as if they were walking into a laboratory.

In 2017-2018 the survey moved to a new laboratory with a different make of analyzer, and in 2021-2023 it got a newer model. So the later samples include two real changes of equipment.

One copy of each range was never changed. The other was adjusted after every new person, and started afresh when a built-in monitor saw signs of a change. We called it a problem when more than 10% of healthy people fell outside, twice the intended 5%.

**An example.** ALT is a blood test for the liver. In 2015-2016 the borrowed range still worked, with 5% of healthy people outside. After the move to the new laboratory, 16% were outside, and 18% after the second change. The range that kept updating was back under 10% after 21 healthy samples and at about 5% after 100. We picked this example because it shows the problem clearly. For 9 of the 19 blood tests, updating made no difference on this measure.

## What we found

- **After a change of equipment, updating fixes the range quickly.** The borrowed range flagged too many healthy people for 34% of the samples after the change, averaged over the 19 tests. With updating it was 0.5%.
- **While nothing changes, updating does little harm.** Any one laboratory can be unlucky with its samples. Typically, updating put a laboratory's range over 10% for 1.7 percentage points more of the samples than leaving it alone did.
- **When unhealthy people are mixed in, updating hides disease.** With one unhealthy person in five samples, the updated range flagged 6.4% of unhealthy people and the borrowed one 7.8%. The gap is small partly because these tests flag few unhealthy people at all. Even a perfectly correct range flags 7.9% of them.
- **Never leave out the people your own range flags.** It sounds like an easy way to keep unhealthy people out, but each round makes the range narrower. After 500 healthy samples it flagged 21% to 39% of healthy people.

## Our predictions, one by one

The brackets are 95% intervals, from resampling the blood tests. The typical test is the median of the 19.

| | What we predicted | What we found | The line | Verdict |
|---|---|---|---|---|
| **H1** | After an equipment change, updating keeps the share of healthy people outside under 10% more of the time | Over 10% for 34 percentage points fewer of the samples (17 to 52), and 23 points in the typical test (0 to 49). p = 0.003 | p < 0.04 | **Supported** |
| **H2** | While nothing changes, updating puts a single laboratory over 10% in at most 5 points more of the samples | 1.7 points more in the typical test (1.4 to 1.7). On average, 1.0 point fewer (6.1 fewer to 1.6 more). p < 0.001 | 5 points, p < 0.04 | **Supported** |
| **H3** | With unhealthy people mixed in, updating flags fewer of them | 1.4 points fewer (0.8 to 2.0), and 1.0 point in the typical test (0.5 to 1.4). p < 0.001 | p < 0.01 | **Supported** |

H1 could be tested because the borrowed range went over 10% for 7 of the 19 blood tests. The plan needed at least 5. No test did worse with updating after the change, and 9 were the same.

For H3, only part of the gap comes from the unhealthy people. The rest is the borrowed range being off to begin with: updating on healthy people alone flags 7.3%.

## How to update

These are estimates from the same data, not tests of a prediction.

- **Adjust the borrowed range, don't build a new one, until you have about 200 samples.** Moving the borrowed range was good enough from 20 samples, which is as early as it starts. Building a new range for each age from local samples alone took 60. From about 210 samples the new range fits each age group better.
- **Keep every sample, and start afresh when a monitor sees a change.** This is the rule that the plan recommends if three conditions hold, and all three did. But in the blood tests, simply keeping every sample did almost as well: over 10% for 1.1% of the samples after the change, against 0.5%.
- **The monitor matters more the longer you have been collecting.** In made-up data where a change puts 20% of healthy people outside, it was back under 10% after 12 samples. Keeping every sample took 43 if there were 200 from before the change, and 110 if there were 500.
- **Adjust for age.** Updated ranges that depend on age were off by 1.2 percentage points in a typical age group, and ranges for women and men only by 1.6.

## What to keep in mind

- **The order inside each survey is made up.** NHANES doesn't say on which day a person came, so only the order of the surveys is real.
- **"Unhealthy" is broad.** It means a diagnosis such as diabetes, heart disease or cancer, or poor self-rated health. Many of these people have normal blood tests. In a hospital, where results are further from normal, more disease could be hidden. In made-up data with a larger effect of disease, the updated range flagged 12% of unhealthy people, where the right range flags 52%.
- **You have to know who is healthy.** That is easy in a study with a health questionnaire and hard with routine samples.
- **The brain scans agree, but are a small sample.** In 493 healthy people scanned at two London hospitals, the starting range put 13% of measurements outside at the second hospital. With updating it was 6%.

## What differed from the plan

- **A rounding mistake.** The first run counted some people whose value was exactly on a limit as outside it. It mattered most for bilirubin in women. A second program, written separately to check the main numbers, exposed it. We fixed it and ran everything again. All three verdicts were the same before and after. The second program now agrees with the main one within 0.2 percentage points for every blood test.
- **A faster solver** was used for part of the made-up data, and one choice about the brain scan sample had to be made that the plan didn't cover. Both are in the [full results](results/README.md).

## Who decided what

- **A person** asked the question and chose its wording. They proposed adjusting the borrowed range by conformal prediction, picked the three settings (healthy only, unhealthy people mixed in, a change of equipment), asked for ranges that depend on age, set the problem line at double the target, and cut the plan to three predictions.
- **AI** worked out the rest of the plan, including the monitor, the tests and the 5-point line in H2. It wrote and ran the code, checked it, and wrote these pages.

## More

- [Full results](results/README.md): each blood test, how to update, made-up data, brain scans and checks.
- [Tables](results/) and [code](code/README.md).
