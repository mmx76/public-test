"""Can the plan give either answer? Made-up trials with the real numbers of trials per drug and people per trial.
Usage: python power.py repeats [first seed] > out.csv, then: python power.py table out*.csv"""
import os, sys
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from multiprocessing import Pool
import numpy as np, pandas as pd
import analyze as A

# Counted from the registry without looking at results: {trials per drug: number of drugs}, and trial sizes at the 5th, 15th ... 95th percentile
COUNTS = {6: 58, 7: 37, 8: 33, 9: 23, 10: 9, 11: 10, 12: 13, 13: 7, 14: 12, 15: 4, 16: 5, 18: 6, 19: 6, 20: 3, 21: 5, 22: 1, 23: 1, 24: 1,
          25: 2, 27: 3, 28: 2, 29: 3, 30: 1, 32: 2, 33: 1, 34: 1, 38: 2, 39: 1, 41: 1, 42: 1, 47: 1, 64: 1}
SIZES = [27, 42, 60, 84, 118, 168, 245, 356, 556, 1069]
# In every world a drug moves its average by 0 to 20%, the same amount in each of its trials.
# world: (SD across drugs of log spread ratio, share of drugs with a pattern, between-trial SD, extra kurtosis, largest percentage cut)
WORLDS = {'no differences at all': (0, 1, 0, 0, 0), 'messy trials, no pattern by drug': (0, 1, .15, 6, 0),
          'typical drug differs by 5%': (.05, 1, .15, 0, 0), 'typical drug differs by 10%': (.10, 1, .15, 0, 0),
          'typical drug differs by 10%, messy': (.10, 1, .15, 6, 0), 'one drug in ten differs by 30%': (.30, .1, .15, 0, 0),
          'same percentage cut for everyone': (0, 1, .10, 0, .3), 'half the drugs a percentage, half points': (0, 1, .10, 0, .3), 'a floor on rating scales only': (0, 1, .15, 0, 0)}


def world(name, usable, rng):
    sd, share, tau, kurt, cut = WORLDS[name]
    rows, i = [], 0
    for k0, m in COUNTS.items():
        for _ in range(m):
            k = rng.binomial(k0, usable); i += 1
            if k < A.MIN_TRIALS:
                continue
            if share < 1:
                theta = sd * rng.choice([-1, 1]) if rng.random() < share else 0
            else:
                theta = rng.normal(0, sd)
            c = rng.uniform(0, cut) if 'half' not in name or rng.random() < .5 else 0
            shift = 0 if c else -60 * rng.uniform(0, .2)
            theta += np.log(1 - c)
            floor = rng.uniform(-.3, 0) if 'floor' in name else 0      # squeezes the drug group, on rating scales only
            physical = rng.random() < .5                    # some drugs are mostly judged on lab or physical measures, others on scales
            for j in range(k):
                n = max(24, int(np.exp(np.interp(rng.random(), np.linspace(.05, .95, 10), np.log(SIZES)))))
                n1 = n // 2 if rng.random() < .6 else int(n * .67); n0 = n - n1
                kind = 'physical' if rng.random() < (.8 if physical else .1) else 'scale'
                lsd = lambda n: .5 * np.log(rng.chisquare(n - 1) / (n - 1)) + rng.normal(0, np.sqrt(kurt / 4 / n))
                s0, s1 = 10 * np.exp(lsd(n0)), 10 * np.exp(theta + floor * (kind == 'scale') + rng.normal(0, tau) + lsd(n1))
                rows.append(dict(nct=f'{i}-{j}', posted=f'{j:03d}', drug=f'd{i:03d}', type='PRIMARY', theta=theta,
                                 kind=kind, change=int(rng.random() < .5), log=0, area='a', n_sets=1,
                                 n1=n1, m1=(60 + shift) * (1 - c) + rng.normal(0, s1 / np.sqrt(n1)), s1=s1, df1=n1 - 1,
                                 n0=n0, m0=60 + rng.normal(0, s0 / np.sqrt(n0)), s0=s0, size_lo=1, size_hi=1, digits=3, done1=1, done0=1))
    return pd.DataFrame(rows)


def one(job):
    name, usable, seed = job
    d, _ = A.clean_rows(world(name, usable, np.random.default_rng([seed, list(WORLDS).index(name)])))
    h = A.tests(d, n_perm=500)
    t = A.table(d); true = d.groupby('drug').theta.first().reindex(t.drug).values
    s = t.shown.values
    out = dict(world=name, usable=usable)
    for k, x in h.items():
        out.update({k + '_drugs': x['drugs'], k + '_yes': x['verdict'].startswith('supported'), k + '_no': x['verdict'] == 'contradicted'})
    return dict(out, r=h['H1']['r'], shown=s.sum(), wrong=np.sum(s & ((true == 0) | (np.sign(true) != np.sign(t.est)))), any=s.any(),
                percent=np.sum(t.reading.str.contains('fits')), checkable=np.sum(s & (t.k_pct >= 3)))


if __name__ == '__main__':
    if sys.argv[1] == 'table':
        r = pd.concat(map(pd.read_csv, sys.argv[2:]))
        n = len(r) // r.groupby(['usable', 'world']).ngroups
        print(f'{n} repeats per row. "usable" is the share of registered trials whose record gives a usable result.')
        print(r.groupby(['usable', 'world'], sort=False).mean().round(2).to_string())
    else:
        reps, first = int(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 0
        jobs = [(w, u, s) for s in range(first, first + reps) for w in WORLDS for u in (.5, .8)]
        with Pool() as p:
            pd.DataFrame(p.map(one, jobs, chunksize=2)).to_csv(sys.stdout, index=False)
