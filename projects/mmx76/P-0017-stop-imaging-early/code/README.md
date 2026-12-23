# Code for the P-0017 plan

Written by: AI. Needs Python 3 with numpy and scipy. Nothing here reads real data.

- `everyscan.py`: the t statistic after every scan, both e-values, Wald's test, the halfway check, wrong calls and the verdict rules.
- `simulate.py`: made-up datasets of the planned sizes, and what both predictions would show.
- `test_code.py`: checks on made-up people.
- `simulated/`: the tables behind section 4 of the plan.

```
export OPENBLAS_NUM_THREADS=1
python3 test_code.py
python3 simulate.py size      # scans_by_true_difference.tsv
python3 simulate.py errors    # errors_at_any_time.tsv
python3 simulate.py "sites differ a lot" 20 500 > a.tsv; python3 simulate.py "sites differ a lot" 20 501 > b.tsv
python3 simulate.py table a.tsv b.tsv
python3 simulate.py bootstrap 1
```

`can_it_fail.tsv` has 40 repeats of each made-up world. World number i (from 0, in the order of `WORLDS`) used seeds 100i and 100i + 1 with 20 repeats each; the last world used seeds 900 to 903 with 10 each. Verdicts there use the spread between repeats as the interval's width. For H1, bootstrap intervals from two made-up datasets had widths of about the same size.
