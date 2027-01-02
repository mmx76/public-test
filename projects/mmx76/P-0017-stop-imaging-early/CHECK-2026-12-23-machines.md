# Does the type of machine matter?

Written by: AI on 2026-12-23, after the plan and its amendment were locked, and before any volume was opened or joined to a group. About 4% of the scans had been measured. This check was added after the plan was locked, and is reported so.

## Why

Six cloud machines share the measuring. Two have 2.6 GHz processors (shares 0 and 3), and four have 2.3 GHz processors (shares 1, 2, 4 and 5). We measured ten scans on one of each, and had set a limit beforehand: no volume may differ by more than 0.1%. **One scan of the ten missed it.** Its largest difference, over 101 volumes, was 0.14%. The other nine were at 0.03% or less. A repeat on the same machine gave the same numbers, so the difference isn't random. The processor type is the likely cause, but that is inferred. Measuring went on.

## How the scans are spread

The scans were shuffled before they were dealt to the machines, without looking at groups. We compared the two processor types by counts only (chi-squared tests).

- **Datasets** are spread evenly (p = 0.95). So are the sites (0.84), the two age groups (0.68), men and women (0.44) and the quarters of the study (0.98) in the Precision Aging Network.
- **In the small studies, the groups are less even by chance.** The largest gaps are in ds004837, where 16 of 34 patients and 5 of 26 healthy people fell to the 2.6 GHz machines (p = 0.05), and ds003653 (8 of 39 and 19 of 47, p = 0.08).

## The check

1. **Scans on both types.** The ten above, and every scan among places 11 to 40 of the shuffled list that a 2.3 GHz machine measured, measured again on a 2.6 GHz machine. That is about 30 pairs.
2. **What is compared.** For each of the ten measures of the plan and head size, the difference between the two types, divided by the standard deviation between people of the same dataset and site. No group is used.
3. **It passes** if, for every measure, the average difference is below 0.02 standard deviations and the standard deviation of the differences is below 0.1. The smallest difference that matters in the plan is 0.5.
4. **If it fails,** every scan measured on a 2.6 GHz machine is measured again on a 2.3 GHz machine before any analysis.
5. **Either way,** both predictions are run once more with the processor type in the model, and the results are given beside the main ones. ABIDE isn't affected, since its measures come from FreeSurfer.

## Result, 2026-12-23

**It passes.** Over 30 pairs, the largest average difference in any measure was 0.0001 standard deviations, the largest standard deviation of the differences was 0.0007, and the largest single difference was 0.004. Nothing was measured again. The spread between people came from the 206 scans finished by then. `code/machines.py` prints only these differences.

## Two more things to check, written 2026-12-24

Written after 1,726 of 1,747 scans had been measured, and before any volume was compared or joined to a group.

- **A third processor type.** After a restart, one machine came back with a 2.1 GHz processor and measured 15 scans on it (share 3). The check above didn't cover that type.
- **Batches.** The first scans were measured in batches of six, with one start of SynthSeg for each batch. Batches ran the memory full, so the script was changed to one start for each scan. Up to 37 scans ran the first way: the 17 that finished before 2:36 PM ET on December 23 anywhere, and the first 25 of share 3, five of which are among the 17.

**The check.** All 15 and all 37 are measured again, one start for each scan, on a 2.3 or 2.6 GHz machine. The comparison and the rule are the ones above: for every measure, the average difference must be below 0.02 standard deviations and the standard deviation of the differences below 0.1. If either set fails, its new measurements replace the old ones before any analysis. If it passes, the first measurements stay. The run with the processor type in the model gets a term for each of the three types.

## Result, 2026-12-24

**Both sets pass.** The 15 scans from the 2.1 GHz processor gave the same numbers on a 2.3 GHz machine, to four decimals of a standard deviation. Over the 37 scans of the batch set, the largest average difference was 0.0001 standard deviations, the largest standard deviation of the differences was 0.0006, and the largest single difference was 0.003. The first measurements stay. All of these scans were measured again on 2.3 GHz machines, before any brain measure was joined to a group.
