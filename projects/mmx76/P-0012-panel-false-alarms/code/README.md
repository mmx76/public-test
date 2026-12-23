# Code for P-0012: false alarms across a panel of tests

Written by: AI (Claude). Written and tested on made-up data before the plan was locked. No data are kept here.

| File | What it does |
|---|---|
| `panel.py` | Bonferroni, BH, conformal, the effective number of tests, the two middle options, and the site adjustment for made-up panels |
| `site_bct.py` | The same site adjustment for real charts (BCT and GG), with P-0008's refits |
| `panels.py` | Runs every method on one site, healthy and with one test pushed. Picks related and unrelated panels. The measures for H2 and H3 |
| `decide.py` | The three decision rules, and the rule for which method to use |
| `simulate.py` | Which method catches more, from unrelated to tightly related tests. Its table is in `simulated/` |
| `simulate_h2.py` | Whether hypothesis 2 can fail, at the real numbers of people |
| `simulate_middle.py` | The two middle options against borrowing and conformal, with the full site adjustment and 19, 39, 59 or 79 local people |
| `test_code.py` | Tests on made-up numbers |
| `charts.R` | Fits the charts for both datasets with gamlss2, on P-0008's code |
| `real.py` | Reads the real files and scores the people of one site |
| `study.py` | Runs every method on the real data |
| `report.py` | The three verdicts and the summary tables |
| `recheck.R`, `same_people.py` | The main numbers again by a second route in R, on the same people |
| `more_draws.py`, `rounding.py` | Two checks added after seeing results: more sets of local people for H2, and the rounding rule in H1 |
| `made_up.py` | Writes made-up people in the form of the real tables, to try the whole run |

```
export OMP_NUM_THREADS=1
python3 test_code.py
python3 simulate.py 4000 simulated/which_method_wins.tsv
python3 simulate_h2.py 40 simulated/can_h2_fail.tsv
python3 simulate_middle.py blood 1000 simulated/middle_options_blood.tsv
python3 simulate_middle.py brain 120 simulated/middle_options_brain.tsv
```

The tests take about a minute and the simulations about 25 minutes on four cores. Needs Python 3 with numpy and scipy, and gcc for P-0008's refits.

In `which_method_wins.tsv`, `alarm_` columns give the share of healthy people with any flag, `catch_` columns the share of pushed tests that were flagged, and `share` the effective number of tests divided by the real one. `shared` is Bonferroni with the effective number of tests.

`charts.R`, `real.py`, `study.py`, `report.py` and `made_up.py` were added after the plan was locked, and tried on made-up people first.

## Running it on the real data

`D` is a private folder outside the repository. It needs `brain_people.csv` (P-0008's `load_openbhb.py` writes it as `people.csv`) and `m204.txt` (the names of the 204 measures).

```
export OMP_NUM_THREADS=1 NHANES_DIR=...
python3 study.py people $D
Rscript charts.R blood $D/blood_people.csv $D/blood_tests.txt $D/charts_blood
Rscript charts.R brain $D/brain_people.csv $D/m204.txt $D/charts_brain
for k in blood brain; do python3 study.py prepare $D BCT $k; python3 study.py run $D BCT $k 39; done
python3 study.py everyone $D BCT 39
python3 report.py verdicts $D 39
python3 report.py tables $D ../results
```

Charts take about 45 minutes and each number of local people about an hour on four cores. The other sizes (19, 59, 79) and GG charts run the same way. R packages: gamlss2 at commit f34c742, gamlss.dist 6.1-11, gamlss 5.5-5, mgcv 1.9-1, survey 4.2-1, mvtnorm.
