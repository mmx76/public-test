# Code

Everything runs in this order. `DATA`, `OUT`, `PART` and `TAB` are folders outside the repository, because the inputs have a row for each person.

| Step | Command |
|---|---|
| 1. Check the code on made-up people | `python3 test_engine.py` |
| 2. RBC's tables | `get_rbc.sh` from P-0001, then `bash get_regions.sh DATA/rbc` |
| 3. The other studies | CNP's FreeSurfer stats from OpenNeuro's ds000030 (release 1.0.5), the first wave's FreeSurfer table from ds004856, and IDEAS's ten tables from Figshare, with the scan files' headers from ds005602 |
| 4. One table of test people | `python3 load_tests.py DATA DATA/tests.csv` |
| 5. The OpenBHB charts | `python3 openbhb_train.py ...`, then `Rscript fit_openbhb.R ...`. This calls the fitting code of P-0008 |
| 6. The 2022 charts | `Rscript grid2022.R path_to_Lifespan DATA/charts/c2022` |
| 7. Units | `python3 check_units.py DATA` |
| 8. All runs | `python3 run.py DATA OUT main,small 4 1000`, then the other stages listed at the top of `run.py` |
| 9. Which part of a chart does the harm | `python3 which_part.py DATA PART 4 300` |
| 10. Real people, and age left in the centiles | `python3 real_people.py DATA TAB`, `python3 leftover_age.py DATA TAB` |
| 11. Tables and figure | `python3 tables.py DATA OUT PART TAB`, `python3 share.py TAB OUT ../results`, `python3 figure.py TAB ../results/figure-1.svg` |

Set `P0008_CODE` to the `code/` folder of P-0008. `made_up_study.py` makes a full set of made-up inputs, to try steps 8 to 11 with no data.

**Checks.** `test_engine.py` compares each test with scipy or an ordinary regression (largest difference about 1e-15), the site adjustment with a direct optimizer (1e-6), and the C code in `ggfit.c` with P-0008's own fit (1.5e-5). `charts2022.R` was compared with the 2022 authors' code, using the real *gamlss* package, for all 149 chart files (largest difference 3e-13).

**`second/`** is the second calculation. Another AI agent wrote it from the plan, without this code.

**Versions** are in `versions-python.txt` and `versions-r.txt`. The *gamlss2* package is at commit `f34c742`.
