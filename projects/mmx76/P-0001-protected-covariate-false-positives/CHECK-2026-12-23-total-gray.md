# Check, 2026-12-23: total gray matter volume was wrong at one site

Written by: AI.

This check was made after the results were known. It is exploratory. The registered results and verdicts stay as they were.

**In short.** One of the 20 brain measures, total gray matter volume, was about 22% too high for everyone at one of the nine sites. Leaving it out, or fixing it, changes no hypothesis verdict. The rates in real brain measures move by at most 0.2 points.

## What is wrong

RBC gives a few summary volumes for each scan besides the volume of each structure. For 487 of our 3,831 people, the summaries that count voxels are almost twice as large as the sum of the structures they are made of.

| People | How many | Size of a voxel | Subcortical gray volume, against the sum of its parts | Total gray matter volume, against the sum of its parts |
|---|---|---|---|---|
| HBN's RU site, everyone | 471 | 0.51 mm³ | 1.98 times | 1.22 times |
| Two other HBN sites, some people | 16 | 0.51 mm³ | 1.97 times | 1.22 times |
| Everyone else | 3,344 | 1.00 mm³ | 1.02 times | 1.00 times |

These are medians. Every scan with small voxels has the problem, and no other scan does. The summaries seem to count each voxel as 1 mm³, whatever its real size. Total gray matter is only partly affected, because the cortex is measured from surfaces and not by counting voxels.

The other 19 measures don't show the problem: the volumes of single structures use the right voxel size, and cortical thickness, surface area and estimated total intracranial volume aren't voxel counts. In ABIDE, total gray matter volume matches its parts, to within 5% in ABIDE I and 1% in ABIDE II.

## What we did

We ran the RBC analyses again in two ways, with the same code and settings.

- **Left out:** the other 19 measures only.
- **Rebuilt:** total gray matter volume is the sum of its parts for everyone, which are the cortex, eight structures on each side and the cerebellar cortex.

The simulation was run again too, since it takes its site differences from RBC.

## What changed

The share of tests that were false alarms at the strongest imbalance. It should be 5%.

| | As registered | Left out | Rebuilt |
|---|---|---|---|
| Real measures, protected diagnosis | 14.7% | 14.8% | 14.8% |
| Real measures, controls only | 19.0% | 18.9% | 18.9% |
| Real measures, protected score | 30.5% | 30.4% | 30.3% |
| Simulated measures, protected diagnosis | 14.1% | 14.5% | 14.4% |
| Simulated measures, controls only | 18.1% | 18.2% | 18.3% |
| Simulated measures, protected score | 31.6% | 32.0% | 31.5% |

- **Hypotheses:** H1 to H6 and Q7 get the same verdict in all three versions.
- **Site kept in the test:** every rate stays between 3.6% and 5.6%.
- **Simulation:** rates move by at most 1.0 point. Three settings that sit next to the 10% line move across it or off it, in both directions. All three are protected ComBat at 66% and 9% patients, and none decides a hypothesis.
- **The formula and the search for true effects:** the formula that predicts the false alarm rate stays within 1.5 points for a diagnosis and 4.0 for a score, against 1.6 and 3.8 before. With site kept in the test, a true difference is still found in at least 97% of tests.
- **Why so little changes:** the made-up diagnosis is drawn at random, so an error in a brain measure can't create a link with it. The error only makes one site look more different from the others in one measure, and the false alarm rate hardly depends on that.

## Files

- [`results/total_gray_check.tsv`](results/total_gray_check.tsv) has every rate in the three versions, and [`results/total_gray_sites.tsv`](results/total_gray_sites.tsv) the first table above.
- [`code/total_gray_check.py`](code/total_gray_check.py) makes both, with the steps at the top.
