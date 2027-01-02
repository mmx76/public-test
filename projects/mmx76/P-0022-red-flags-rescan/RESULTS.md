# Results: Do MRI-based red flags hold up on rescans?

Question: [P-0022](../../../priorities/P-0022.md), "Do MRI-based red flags hold up on rescans?"

Plan: [PREREGISTRATION.md](PREREGISTRATION.md) and [AMENDMENT-2026-12-29.md](AMENDMENT-2026-12-29.md), both merged before any thickness, area or volume from this study was read.

## In short

**The question.** A brain scan is compared with a reference, and a region is flagged as unusually thin or thick. If the same person is scanned again a few weeks later, is the flag still there?

**What a red flag is.** Here it means that a region's thickness is outside the range of 95% of people of that age and sex. It is a statistical flag, not a radiologist's finding. It holds up if the same region is flagged in the same direction on the person's other scan.

**How it was tested.** We used 199 adults aged 20 to 60 who were scanned twice, 3 to 5 weeks apart. Of these, 78 went back to the same scanner and 121 went to another one. We predicted that fewer than two in three red flags would hold up.

**What we found.**

- **On the same scanner, 57% of red flags were still there.** The prediction is supported, though not by much.
- **On another scanner, 44% were still there.** The prediction is clearly supported.
- **Flags far outside the usual range were steadier.** About 8 in 10 held up on the same scanner, and 7 in 10 on another.
- **For a typical person, flags were less steady.** When every person counts equally, 45% held up on the same scanner and 35% on another.
- **Ordinary measurement error could explain it.** Flags come and go about as often as we'd expect from how reliable these measures are.

**What to do.** Treat a red flag from one scan as a reason to look again, and not as a finding.

![Two grids of 100 dots. On the same scanner, 57 of 100 red flags are still there at the other scan. On another scanner, 44 are.](results/figure-1.svg)

**Figure 1.** What happens to 100 red flags when the person is scanned again. Each dot is one red flag on one scan. We count the flags of both scans, so one that holds up counts once at each. If flags were pure chance, only 2 or 3 of the 100 would come back.

**An example.** Say that software compares a scan with a reference and lists four red flags. Scan the person again on the same scanner, and we expect two of the four to be there. On a different scanner, we expect one or two. The second scan will also have about as many flags as the first, so the ones that vanish are replaced by new ones.

## The two predictions

| | Prediction | Needed | Found (95% interval) | Verdict |
|---|---|---|---|---|
| **H1** | Same scanner: fewer than two in three hold up | whole interval below 66.7% | 57.0% (48.8% to 64.9%) | **Supported, narrowly** |
| **H2** | Another scanner: fewer than two in three hold up | whole interval below 66.7% | 44.3% (39.2% to 49.4%) | **Supported** |

That is 348 of 610 red flags on the same scanner, and 344 of 777 on another. We chose two in three because, at that rate, flags that come back outnumber those that vanish by two to one.

**We expected this.** An earlier look at children, scanned twice on one scanner, had given rates below two in three. Section 8 of the plan lists everything we had seen.

**H1 is close to the line.** Its interval ends 1.8 points below two in three. The plan asked us to say so when that happens. In the plan's simulations, the same-scanner test leaned slightly against this prediction, so the lean doesn't explain the result. But its intervals can be a little too narrow.

**H2 doesn't depend on the Vida.** The amendment noted that this scanner may be noisier, which alone could support H2. With Prisma B and Vida, 37% of flags held up (28% to 47%), the lowest of all pairings. Without them, it is 49% (43% to 55%), still below the line. This last check is exploratory.

![Shares of red flags that hold up, with 95% intervals. Same scanner 57%: Prisma B twice 44%, Cima.X twice 66%. Another scanner 44%: Prisma A and Prisma B 47%, Prisma A and Cima.X 52%, Prisma B and Vida 37%. A dashed line marks two in three.](results/figure-2.svg)

**Figure 2.** The share of red flags that hold up, for the two tests (bold) and for each pairing of scanners. Lines are 95% intervals. Only the two tests have a verdict.

## Does changing scanner make it worse?

**We can't tell from this study.** The same scanner came out 13 points higher (3 to 22), of which about 2 come from the method itself. But the two groups are different people on different machines, and the whole gap comes from one scanner. People scanned twice on the Cima.X kept 66% of their flags. People scanned twice on Prisma B kept 44%, no more than those who changed scanner. The Cima.X group also had twice as many flags per scan, partly because a few people had very many. Without the tenth of people with the most, its share is 58% (48% to 67%, exploratory). So we can't say whether the machine or the people explain this.

**Correcting for the scanner matters.** When everyone was compared with one shared reference that ignored the scanner, only 33% of flags held up on another scanner (27% to 39%), against 44% with the correction. On the same scanner it was 52% (43% to 61%), against 57%.

## Which flags to trust more

**Flags further from normal are steadier.** A flag just outside the limits is close to a coin toss or worse. A flag more than 3 standard deviations (SD) out usually comes back.

![Share of red flags that hold up by how far outside the usual range they are. Just outside: 50% on the same scanner and 37% on another. Further out: 63% and 58%. Far out: 83% and 70%.](results/figure-3.svg)

**Figure 3.** The share of red flags that hold up, by distance from the average. Lines are 95% intervals. Most flags, 943 of 1,387, are in the first group, and 147 are in the last.

**Thin and thick.** On the same scanner, 51% of thin flags and 63% of thick ones held up, and the intervals overlap. On another scanner, it was 45% and 44%.

## Nearly everyone has a red flag

**Between 92% and 94% of people had at least one red flag** over their two scans. That is expected. With 68 regions and a 95% range, there are more than three per scan on average. Half of all scans had two or fewer (exploratory), and a few had many. Of the people with a flag, 72% had at least one of the same flags again on the same scanner, and 64% on another.

**A few people have many of the flags.** The tenth of people with the most had 40% of them on the same scanner and 33% on another (exploratory), and their flags tend to be steadier. When every person counts equally, 45% of flags held up on the same scanner (37% to 53%) and 35% on another (30% to 41%). So for a typical person, flags are less steady than the main numbers say. The plan gave this check no verdict, because it answers another question.

## Why flags disappear

**The measure is reliable by the usual standard, and that isn't enough.** The median region had a scan-rescan reliability (intraclass correlation) of 0.85 on the same scanner (regions ranged from 0.53 to 0.95) and 0.80 on another (0.40 to 0.92). Both are usually called good. But two in three flags hold up only when it is about 0.93.

**Measurement error alone predicts almost what we saw:** 51% on the same scanner (we found 57%) and 43% on another (we found 44%). So we see no sign that flags are less steady than the measure itself. A small error is enough to push a person near a limit across it. This is a calculation and not a test, and it counts any real change over the few weeks as error.

## Other brain measures

| Measure | Same scanner | Another scanner |
|---|---|---|
| Thickness (the main test) | 57% (49% to 65%) | 44% (39% to 49%) |
| Surface area | 68% (63% to 73%) | 54% (49% to 60%) |
| Volumes of deep structures and ventricles | 55% (44% to 66%) | 49% (39% to 60%) |

**The numbers for area and volume on another scanner are probably too low.** The plan adjusts both for head size. On the Vida, FreeSurfer's head size came out about 25% smaller than in the same person on Prisma B, and it differed by more than 10% in 48 of 49 people. Heads don't shrink in a month, so this is an error in the estimate. Without the Vida, 65% held up for area and 55% for volume, close to the same scanner. We noticed this after seeing the results, so it is exploratory. Thickness isn't adjusted for head size, so the main test isn't affected.

**Two regions by name.** For the entorhinal cortex, 8 of 20 flags held up on the same scanner and 8 of 21 on another. For the hippocampus, it was 10 of 15 and 16 of 27, and the second has the same problem with head size. These are too few to judge a single region.

## How far to trust this

- **A second AI agent computed every number in the plan again,** apart from the published charts. It worked from the plan alone, without seeing the code or the results. All 52 rows of results agree to four decimals (`results/second-calculation.tsv`).
- **The plan's other ways of counting give the same verdicts.**

| | Same scanner | Another scanner |
|---|---|---|
| Main test | 57% (49% to 65%) | 44% (39% to 49%) |
| Poor-quality scans kept | 54% (44% to 63%) | 43% (38% to 48%) |
| A fixed limit of 1.96 SD | 58% (51% to 66%) | 42% (37% to 48%) |
| Only each scanner's average corrected | 54% (46% to 63%) | 47% (41% to 52%) |

- **No single person decides the verdicts** (exploratory). Leaving out one person at a time gives 54% to 58% on the same scanner and 43% to 45% on another.
- **The correction for spread changed little.** The plan expected a lower share without it between scanners, and it was slightly higher. The scanners had similar spreads: for a typical region, each was within 6% of the average of the four. They did differ in average thickness, and the Vida gave the lowest.

**What this doesn't cover.**

- **Patients and older people.** These people were 20 to 60 years old, and the study's files mention no diagnosis. A large change from a disease may hold up better than small differences between people.
- **Which scan is right.** A flag that disappears may have been real, and one that stays may be an error that both scans share.
- **Published brain charts.** The reference here is a simple model of age and sex, built from these same people.
- **Other scans.** All results are from T1-weighted scans alone, on 3T Siemens scanners, with FreeSurfer 7.4.1.

## What this means for someone using red flags

1. **Don't act on one flag from one scan.** If it matters, scan again. We can't say from this study how much it helps to use the same scanner.
2. **Give weight to distance.** A region just past the limit often isn't flagged again, and one more than 3 SD out usually is.
3. **Say how steady the flags are.** A report that lists red flags should also say how often they come back.

## Who was left out

Of 210 people with two scans, 11 were left out because a scan was of poor quality. FreeSurfer finished on every scan, and no region was missing. The [amendment](AMENDMENT-2026-12-29.md) has the counts for each pairing.

## What differed from the plan

- **The published charts aren't here yet,** as the amendment said might happen. Their software can't be installed on our system so far. We will add them once it runs and has been compared with our stand-in.
- **Each scanner's spread** was left out of the analysis code that was posted before the results. `code/extra.py` adds it, as the plan describes.
- **Everything marked exploratory** was chosen after the main results were seen. It is in `code/extra.py` too.

Nothing else changed.

## Code and tables

| File | What it holds |
|---|---|
| `results/main.tsv` | Every planned number, from `code/analysis.py` |
| `results/extra.tsv` | Each scanner's average and spread, and the exploratory checks, from `code/extra.py` |
| `results/second-calculation.tsv` | The two calculations side by side. The second agent's code is in `code/second/` |
| `results/figure-1.svg` to `figure-3.svg` | The figures, from `code/figures.py` |

To run it, use `code/read_stats.py`, then `analysis.py`, `extra.py` and `figures.py`. No table has a row for a person.

**Data.** OpenNeuro [ds008792](https://doi.org/10.18112/openneuro.ds008792.v1.0.1), version 1.0.1, CC0, by Mikl M and colleagues.

## Who did what

**Human contributor:** chose the question, approved the plan's main choices and submitted it. They haven't checked these results yet.

**AI:** found the data, designed and ran the analysis, computed the main numbers twice, and wrote the code and this page.

Written by: AI (Claude, for the account that opens the pull request).

Contributor: mmx76
