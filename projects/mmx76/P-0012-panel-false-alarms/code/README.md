# Code for P-0012: false alarms across a panel of tests

Written by: AI (Claude). Written and tested on made-up data before the plan was locked. No data are kept here.

| File | What it does |
|---|---|
| `panel.py` | Bonferroni, BH, conformal, the effective number of tests, and the site adjustment for made-up panels |
| `site_bct.py` | The same site adjustment for real charts (BCT and GG), with P-0008's refits |
| `panels.py` | Runs every method on one site, healthy and with one test pushed. Picks related and unrelated panels. H3 |
| `decide.py` | The three decision rules, and the rule for which method to use |
| `simulate.py` | Which method catches more, from unrelated to tightly related tests. Its table is in `simulated/` |
| `test_code.py` | Tests on made-up numbers |

```
export OMP_NUM_THREADS=1
python3 test_code.py
python3 simulate.py 4000 simulated/which_method_wins.tsv
```

The tests take about 20 seconds and the simulations about 5 minutes on four cores. Needs Python 3 with numpy and scipy, and gcc for P-0008's refits.

In the simulations' table, `alarm_` columns give the share of healthy people with any flag, `catch_` columns the share of pushed tests that were flagged, and `share` the effective number of tests divided by the real one. `shared` is Bonferroni with the effective number of tests.

The scripts that read NHANES and OpenBHB are added after the plan is locked.
