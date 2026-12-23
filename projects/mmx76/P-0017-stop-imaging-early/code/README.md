# Code for the P-0017 plan

Written by: AI. Needs Python 3 with numpy and scipy. Nothing here reads real data.

- `stopping.py`: the halfway check, the shuffles, wrong calls and the verdict rules.
- `simulate.py`: made-up datasets of the planned sizes, and what both predictions would show.
- `test_code.py`: checks on made-up people.
- `simulated/can_it_fail.tsv`: 50 repeats of each made-up world. `simulated/how_early.tsv`: the check at other times.

```
export OPENBLAS_NUM_THREADS=1
python3 test_code.py
python3 simulate.py steady 25 0 > a.tsv; python3 simulate.py steady 25 1 > b.tsv   # one world
python3 simulate.py table a.tsv b.tsv
python3 simulate.py looks
python3 simulate.py bootstrap 1
```

For the saved table, world number i (from 0, in the order of `WORLDS`) used seeds 100i and 100i + 1. Verdicts there use the spread between repeats as the interval's width. A bootstrap of three made-up datasets gave widths of about the same size for H1.
