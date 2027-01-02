"""Run the whole analysis on made-up rows with 40 drugs, since `make_trials.py` has only five. Usage: python test_many.py"""
import json, os, sys, tempfile
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import analyze as A, psychiatry as P

rng, rows = np.random.default_rng(7), []
for d in range(40):
    shift = rng.normal(0, .25)                                       # each drug changes the spread by its own amount
    for t in range(10):
        n, s0 = 80, 10 * np.sqrt(rng.chisquare(79) / 79)
        rows.append(dict(role='main', nct=f'NCT{d * 100 + t:08d}', posted=f'20{10 + t}-01-01', area=['A', 'B', 'C'][d % 3], conditions=['Insomnia', 'Pain'][d % 2],
                         drug=f'drug{d}', type='PRIMARY', kind=['physical', 'scale'][t % 2], change=int(d % 5 == 0), log=0, n_sets=1, n1=n, m1=50, s1=10 * np.exp(shift) * np.sqrt(rng.chisquare(79) / 79),
                         df1=n - 1, n0=n, m0=50, s0=s0, size_lo=1, size_hi=1, digits=3, done1=1.0, done0=.95))
with tempfile.TemporaryDirectory() as out:
    pd.DataFrame(rows).to_csv(f'{out}/rows.csv', index=False)
    sys.stdout, keep = open(os.devnull, 'w'), sys.stdout
    A.main(f'{out}/rows.csv', out); P.main(f'{out}/rows.csv', out)
    sys.stdout = keep
    s = json.load(open(f'{out}/summary.json'))
assert all(s[h]['verdict'].startswith('supported') for h in ('H1', 'H2', 'H3', 'H1_within_kind_and_area'))
assert s['other_choices']['few people left early']['drugs'] == 40           # a gap of exactly 5 points is allowed
assert not P.scale_limits(A.add_effects(pd.DataFrame(rows).query("kind == 'physical'"))).fy.notna().any()      # that check is for scores only
print('all checks pass')
