# P-0022 amendment, 29 December 2026: the people kept, and details the plan left open

Amends: [PREREGISTRATION.md](PREREGISTRATION.md). The hypotheses, the line at two in three, the main analysis and the rules for a verdict are unchanged.

Written after FreeSurfer had finished all scans, and **before any thickness, area or volume from this study was read**.

## In short

- **199 of 210 people are kept:** 78 rescanned on the same scanner and 121 on another.
- **All 420 scans were processed,** and the machines that did it agree.
- **Nine details** that the plan left open are settled below.
- **The published charts come later.** Their software can't be installed on our system yet, and the main results won't wait for it.

## What had been looked at

For each scan, we read two numbers from FreeSurfer's results: the surface defects of the left and right hemisphere, which the rule on image quality needs. We also read the participant table (age, sex and scanner at each visit) and checked that every results file was complete. The analysis code had been written and tested on made-up people by then.

## The people kept

FreeSurfer 7.4.1 finished on all 420 scans, and none needed the retry. The person with a scan at only one visit was never processed. The rule in section 4 of the plan marks 12 scans as poor, in 11 people.

| Scanners at the two visits | People with both scans | Left out for image quality | Kept |
|:----------------------------------------|---------:|---------:|---------:|
| **Same scanner** | **84** | **6** | **78** |
| Prisma B twice | 48 | 3 | 45 |
| Cima.X twice | 36 | 3 | 33 |
| **Another scanner** | **126** | **5** | **121** |
| Prisma A and Prisma B | 41 | 3 | 38 |
| Prisma A and Cima.X | 36 | 2 | 34 |
| Prisma B and Vida | 49 | 0 | 49 |

Here $Q$ is the plan's image quality number, and a lower value is worse:

| Scanner | Scans | Median $Q$ | A scan is poor below | Poor scans |
|:-----------|-------:|---------:|------------:|--------:|
| Prisma A | 77 | -15 | -37.2 | 4 |
| Prisma B | 186 | -15 | -41.7 | 4 |
| Cima.X | 108 | -16 | -38.2 | 4 |
| Vida | 49 | -31 | -66.6 | 0 |

**The Vida's scans have more defects than the others,** and none was left out, because each scanner is compared with itself. If the Vida is also noisier, fewer flags hold up on it, and that could support H2 (section 5 of the plan). So we will give the share for Prisma B and Vida next to the verdict on H2, not only in the list of pairings.

**Is it still enough?** The plan assumed 82 and 122 people. We ran its simulation again with the numbers above. The average width of the intervals and the chances of each verdict changed by at most 2 points.

## Do the machines agree?

Six cloud machines each processed 35 people, both scans of a person on the same one. Each also processed the same sample scan, which comes with FreeSurfer. Every thickness, area and volume from that scan was identical on all six.

## Details the plan left open

1. **A missing region.** FreeSurfer writes 0 when it finds no region. We treat that as missing.
2. **Head size** (section 6, estimate 7) is FreeSurfer's estimated total intracranial volume of each scan. It enters the model of age and sex in step 2, for surface areas and volumes.
3. **The structures** in estimate 7 are the thalamus, caudate, putamen, pallidum, hippocampus, amygdala, accumbens and lateral ventricle, left and right.
4. **Measurement error alone** (estimate 1). For each region we take the Pearson correlation between the scores at the two visits, within the group. We compute the share that would hold up if both scores were normal with that correlation and 2.5% were flagged on each side, and average it over the regions.
5. **The difference between groups** (estimate 2) has the interval of the difference plus and minus 1.96 standard errors.
6. **How far outside** (estimate 4). The flags are those of the main analysis. Each is sorted by its own $z$, as defined for the second sensitivity analysis. A $z$ of exactly 2.5 or 3 belongs to the middle group.
7. **Reliability** (estimate 8) is the intraclass correlation of single measurements for absolute agreement, from a two-way analysis of variance. We report the median, the lowest and the highest region.
8. **Keeping poor scans** (first sensitivity analysis). The people put back also count in the corrections and limits of everyone else.
9. **Published charts.** Their software comes from sites that our system can't reach, so it isn't installed yet. We will report the main results first. The published charts follow once the software runs and has been compared with our stand-in on made-up people, as the plan says. We won't report the stand-in's results in their place. If the software can't be installed at all, we will say so in the results.

## Code

The code goes in with this amendment, before it has seen any thickness:

- `code/who_is_kept.py` gives the counts above. A second script, written separately, gave the same counts.
- `code/read_stats.py` turns FreeSurfer's files into tables.
- `code/analysis.py` is the main analysis, the estimates and the sensitivity analyses.
- `code/test_analysis.py` checks them on made-up people. The scores and flags match a slow version that follows the plan's text one person at a time, and all 17 checks pass.

A second agent still computes the main numbers again from the plan, without seeing this code or the results.

## Who did what

**Human contributor:** chose the question and submitted the plan. They haven't checked the counts or the code.

**AI:** processed the scans, counted who is kept, settled the details above, and wrote the code and this text.

Written by: AI (Claude, for the account that opens the pull request).
