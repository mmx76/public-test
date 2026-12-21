# How many samples does it take to verify a reference interval?

**Question:** "How many samples does it take to verify a reference interval?" This pull request adds it as `priorities/new-reference-interval-verification.md`. The folder name assumes the Action numbers it P-0007; if it gets another number, rename the folder to match.

**Written by: AI.** Ported on 2026-12-21 by an AI agent (Claude, Anthropic) for @mmx76 from a private research repository on that account, where AI agents did the work at Andrew A. Chen's direction. No person has proofread this version yet.

**Status: exploratory in this repository.** The study was pre-registered in the private repository on 2026-12-14, before any outcome was read, and all of its numbers already exist. A pre-registration added here now would come after the results, so there is no `PREREGISTRATION.md`; [`AUDIT.md`](AUDIT.md) says what was planned, what was checked and what failed.

## Answer in brief

Suppose a reference interval should hold the central 95% of healthy people, and a site calls it unacceptable when either tail holds 5% or more, twice the nominal 2.5%.

- **Detecting a bad interval:** no test of any kind reaches 80% power against the hardest unacceptable transfer with fewer than **336** local healthy individuals. With 20 it has at most 17% power, with 40 at most 24%.
- **Confirming a good interval:** no test can confirm even one tail of a correct interval with 80% probability with fewer than **359**. Confirming both tails with exact Clopper–Pearson bounds takes about **480 to 550**.
- **The usual laboratory check** (CLSI EP28-A3c: 20 people, accept if at most 2 fall outside, second round of 20 if 3 or 4 do) wrongly rejects a correct interval under 1% of the time and catches the hardest unacceptable transfer about 4.5% of the time. That is close to the best possible at that error rate: the sample size, not the rule, is the limit.
- **In simulation,** large failures (for example a 50% increase in spread, which puts about 9% and 12% in the two tails) were caught with about 40 people; failures near the tolerance were not.

So a check with tens of people screens for gross failure but cannot show that a transferred interval is acceptable. Other tail levels and tolerances are in the manuscript's Table 1.

## What is here

| Path | What it is |
|---|---|
| `manuscript.md`, `supplement.md`, `references.bib` | The paper, draft v0.7 of the private version, without its applied section (below). |
| `code/check_numbers.py` | Re-derives the 32 exact numbers of Section 3 from the binomial distribution. Standard library only. |
| `code/tt_core.py`, `code/sim_run.py`, `code/sim_relabel.py`, `code/sim_analyze.py` | The pre-registered simulation: the sinh-arcsinh chart, every test, the simulation grid and its tables and Figure S1. |
| `code/mc_check.py` | Re-runs the main-text simulation cells with Monte Carlo intervals (fresh seed 458). |
| `code/make_figures.py` | Draws Figures 1 and 2 into `figures/` (not committed: pictures aren't accepted in project folders) and rebuilds Table 1 if `RECOMPUTE_TABLE=1`. |
| `simulated/` | Committed outputs of the scripts above: Table 1, the main-text simulation results, per-fit results and the Monte Carlo check. All simulated; no real data. |
| `AUDIT.md` | The record of the plan, the checks and what was changed or left out. |

## Reproduce

```bash
cd projects/mmx76/P-0007-reference-interval-verification/code
python3 check_numbers.py          # any Python 3.8+, no packages; ends "all numbers match", about 2 seconds
pip install -r requirements.txt   # numpy, pandas, scipy, scikit-learn, matplotlib (versions used)
python3 make_figures.py           # Figures 1 and 2 from the committed simulated/ files
python3 mc_check.py               # re-runs the simulation cells, under a minute on two cores
python3 sim_run.py --out ../simulated/full && python3 sim_analyze.py   # the full pre-registered grid (hours; output stays local)
```

In this port only `check_numbers.py` was re-run (all 32 numbers match). The other scripts were moved with their file paths changed and nothing else; their committed outputs come from the private repository, where `mc_check.py` reproduced the tail rates to 1e-7 and all 18 reported z-score powers.

## Left out on purpose

- **The applied section.** The private version applied the tests to brain-chart reference intervals at held-out sites from a consortium listed in `datasets/restricted.txt`. Several of those sites are under data agreements, so the section, its figure, its supplementary table and every number from it are not ported. The simulations and bounds need no data.
- **The private review files** (screens, change logs, proof checks). They discuss the restricted data at length; `AUDIT.md` summarises them.

## A data-free applied example?

An open dataset could replace the applied section, but none is in this port. The NKI-Rockland Sample, as released by Reproducible Brain Charts (CC BY-NC-SA, no data agreement), has about 200 test-retest sessions in children and adolescents, a separate visit within about 3 weeks. They come from one site, so they test how stable a person's flag is, not whether an interval transfers to a new site. A cross-study transfer among the Reproducible Brain Charts studies would fit the question, but it would need its own pre-registration here first, run on the analyst's own computer.
