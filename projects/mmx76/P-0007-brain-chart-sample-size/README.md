# Do brain charts really need thousands of samples?

Written by AI at the direction of [@mmx76](https://github.com/mmx76). Simulation only, no data. No person has checked this work yet.

**Short answer: yes for the 1st centile of a flexible chart, which needed about 4,000 people for the average participant and 10,000 if every age counts equally. Calibrating on 300 local controls corrects the average false-positive rate at a new site, but a 500-person chart stays unreliable at the ends of the age range.**

**Status: exploratory.** The design in [`PLAN.md`](PLAN.md) was fixed in a private repository on 2026-12-18, after small trial runs that already showed the direction of both main results. The results existed before the study came here, so this is not a pre-registration.

## Background

Bozek et al. (2023) used simulations to show that several thousand people are needed to estimate the outer centiles of a brain chart accurately across the age range ([doi:10.1016/j.neuroimage.2023.119864](https://doi.org/10.1016/j.neuroimage.2023.119864)). However, their analysis weights every age equally, while most participants are in the middle of the age range. It also evaluates a chart in the population it was built from, while charts are often recalibrated to local controls at a new site (for example, [Chen et al., 2026](https://doi.org/10.1162/IMAG.a.1290)).

Here, we asked two questions using the simulation design of Bozek et al. (hippocampal volume, ages 45 to 80):

1. Does the answer change when accuracy is averaged over participants instead of ages?
2. Once a chart is calibrated on 300 local controls, how much does the size of its reference sample still matter?

We used a chart with no distributional model, a sliding window with smoothing. The sample size needed is the smallest at which the 1st centile is accurate to within 0.25 percentage points on average, after removing the bias that remains at 50,000 people.

## Results

**1. Averaging over participants lowers the sample size, but it stays in the thousands.** The chart needed 10,035 people when ages count equally and 3,837 when participants do. The difference comes from the few people at the ends of the age range. Leaving out ages 45 and 80 gave 6,944 and 3,622, and leaving out two years at each end gave 5,043 and 3,324.

The 5th centile needed 1,901 and 800 people, and the 10th needed 765 and 374.

Without removing the bias, as in the original paper, the requirement for the 1st centile was above 50,000 people for ages and 17,736 for participants.

**2. Calibration corrects the average false-positive rate, but not the rate at the ends of the age range.** Averaged over all ages and sites, calibration brings the false-positive rate to its target for any chart, by construction. Within the youngest and oldest thirds, a 500-person reference stayed clearly worse than a 50,000-person one. A 5,000-person reference was nearly as good.

**Table 1. False-positive rate of a 1% flag at a new site after calibration on 300 local controls.** Values are 95% ranges over 1,000 simulated sites. The width ratio compares each range with that of the 50,000-person reference.

| Reference size | Ages 45 to 56 | Width ratio | Ages 69 to 80 | Width ratio |
|---|---|---|---|---|
| 500 | 0.10% to 5.47% | 1.62 (1.45, 1.78) | 0.21% to 2.92% | 1.37 (1.21, 1.54) |
| 5,000 | 0.20% to 3.85% | 1.10 | 0.26% to 2.31% | 1.04 |
| 50,000 | 0.20% to 3.51% | 1 | 0.27% to 2.24% | 1 |

Without calibration, a 50,000-person reference from 20 other sites gave a 95% range of 0.07% to 3.59% in the youngest third at a new site.

In terms of the plan, the claim that equal weighting by age raises the sample size needed was supported (C1). The claim that a small reference costs little once calibrated was not (C2).

When the truth was linear, a correctly specified linear chart needed only 417 people by age and 359 by participant. Its reference size hardly mattered after calibration. The sample size needed therefore depends on the chart as well as on the criterion.

## What this means

These results agree with Bozek et al. that a flexible chart needs several thousand people. Weighting by participants makes the requirement smaller, not small. For a chart used at a new site, a reference of 5,000 people with local calibration performed almost as well as a much larger one. A reference of 500 was not enough at the ends of the age range.

## Limitations

- The model Bozek et al. recommend (GAMLSS with a SHASH distribution) has not been run here, because it needs R. The numbers above are for the sliding window only.
- One brain measure, a Gaussian truth and one shape of the age distribution were simulated. The 10,035 varies with the ages drawn, from about 9,900 to 11,400 over six other draws.
- The accuracy target of 0.25 percentage points is a judgment.
- The analysis that leaves out ages was added after the results were known.

## Checks

A second program, written from the plan text alone with its own random seed, gave 11,445 and 4,049 people. Its width ratios were 1.60 and 1.50. All were within the bounds set before either run ([`rederive/`](rederive/)), and the six other age draws above come from it.

On 2026-12-21 another AI agent reviewed the work. It rewrote the calculation and agreed; that code is not kept here. It also found that an earlier version of this text presented the results as a rebuttal of Bozek et al., which they do not support. That text is replaced here.

## Files

| Path | What it is |
|---|---|
| `PLAN.md` | The design and decision rules, with three corrections to its description of the paper. |
| `code/charts.py`, `code/simulate.py` | The charts and the main simulation (numpy only, one to three minutes on four cores). |
| `code/trimmed_ages.py` | The post hoc analysis that leaves out the ends of the age range. |
| `results/` | Summary tables. `summary.txt` has the main results, `armA_nstar.csv` the sample sizes under each criterion, and `trimmed_ages.csv` the post hoc analysis. |
| `rederive/` | The independent program, its agreement bounds and its output. |

```bash
cd projects/mmx76/P-0007-brain-chart-sample-size/code
python3 -I simulate.py validate
python3 -I simulate.py run 14045411593314804217 10559243180952191980 1429725618607659796 ../results
python3 trimmed_ages.py
```
