"""How often each prediction is supported or contradicted in made-up studies with the numbers of trials we counted.
Usage: python power.py [studies per row] [share of trials that turn out usable]. Everything here is invented."""
import os, sys
os.environ.setdefault('OMP_NUM_THREADS', '1')
from multiprocessing import Pool
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
from analyze import gap, prepare, tests

COUNTS = pd.read_csv(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'counts.csv'))
# gap between needles and pills for what people feel and for what is measured, and other settings
ROWS = {
    'Kinds do not differ': dict(),
    'Needles feel better by 0.1': dict(felt=.1),
    'Needles feel better by 0.2': dict(felt=.2),
    'Needles feel better by 0.3': dict(felt=.3),
    'Needles look better by 0.2 on everything': dict(felt=.2, lab=.2),
    'Needles: 0.3 felt, 0.1 measured': dict(felt=.3, lab=.1),
    'Needles: 0.2 felt, 0.1 measured': dict(felt=.2, lab=.1),
    'Needles do the same for feelings, and look worse by 0.15 on measured outcomes': dict(lab=-.15),
    'Needles feel better by 0.1, and look worse by 0.1 on measured outcomes': dict(felt=.1, lab=-.1),
    'Needle trials are newer, and improvement grows over time': dict(slope=.02),
    'Needle trials take sicker people, who improve more': dict(sick=.3),
    'Everything improves 30% more in needle trials': dict(times=.3),
    'Kinds do not differ, trials disagree more': dict(tau=.45),
    'Needles feel better by 0.2, trials disagree more': dict(felt=.2, tau=.45)}


def study(rng, usable, felt=0, lab=0, slope=0, sick=0, times=0, tau=.3, omega=.1):
    rows = []
    for r in COUNTS[COUNTS.level != 'rated'].itertuples():
        base = rng.normal(.7, .3) if r.level == 'felt' else rng.normal(.1, .15)
        g = {'pill': 0, 'needle': (felt if r.level == 'felt' else lab) + rng.normal(0, omega)}
        for kind in g:
            for _ in range(rng.binomial(getattr(r, kind), usable)):
                year = int(np.clip(rng.normal(2012 if kind == 'pill' else 2016, 5), 2000, 2025))
                n = max(10, int(np.exp(rng.normal(4.4, .8))))
                severe = rng.random() < (.2 if kind == 'pill' else .45 if sick else .2)
                m = base * (1 + times * (kind == 'needle')) + g[kind] + slope * (year - 2013) + sick * severe + rng.normal(0, tau if r.level == 'felt' else tau * .8)
                sd = rng.uniform(1, 3)
                rows.append((r.level, r.condition, kind, year, rng.choice([4, 8, 12, 16, 24, 52]), rng.choice([2, 2, 3, 3, 4, 5]), severe,
                             rng.choice(['MEAN', 'LEAST_SQUARES_MEAN']), n,
                             sd * (m + rng.normal(0, 1 / np.sqrt(n))), sd * np.sqrt(rng.chisquare(n - 1) / (n - 1))))
    return pd.DataFrame(rows, columns='level condition kind year weeks groups severe param n better_change sd'.split())


def one(a):
    name, seed, usable = a
    d = prepare(study(np.random.default_rng([20261224, list(ROWS).index(name), seed]), usable, **ROWS[name]))
    t = tests(d[~d.left_out])
    return [name] + [t[h]['verdict'] for h in ('H1', 'H2')] + [t[h]['hi'] - t[h]['lo'] for h in ('H1', 'H2')]


def devices(seed):
    """Half the width of the interval for sham devices against pills on what people feel, when they do the same."""
    rng, rows = np.random.default_rng([20261224, 99, seed]), []
    for r in COUNTS[COUNTS.level == 'felt'].itertuples():
        base = rng.normal(.7, .3)
        for kind in ('pill', 'device'):
            for _ in range(getattr(r, kind)):
                n = max(10, int(np.exp(rng.normal(4.4 if kind == 'pill' else 3.6, .8))))
                rows.append((r.level, r.condition, kind, int(rng.integers(2005, 2025)), rng.choice([4, 8, 12, 16, 24]), rng.choice([2, 3, 4]), rng.random() < .2, 'MEAN', n,
                             base + rng.normal(0, .3) + rng.normal(0, 1 / np.sqrt(n)), 1.0))
    d = prepare(pd.DataFrame(rows, columns='level condition kind year weeks groups severe param n better_change sd'.split()))
    g = gap(d, 'felt', 'device', need=2)
    return (g['hi'] - g['lo']) / 2


if __name__ == '__main__':
    if sys.argv[1:] == ['devices']:
        with Pool() as p:
            print('Sham devices against pills, 300 made-up studies: half-width of the interval, 10th, 50th and 90th percentile:', np.percentile(p.map(devices, range(300)), [10, 50, 90]).round(2))
        sys.exit()
    n, usable = int(sys.argv[1]) if len(sys.argv) > 1 else 200, float(sys.argv[2]) if len(sys.argv) > 2 else .8
    with Pool() as p:
        r = pd.DataFrame(p.map(one, [(k, i, usable) for k in ROWS for i in range(n)], chunksize=10), columns='row H1 H2 w1 w2'.split())
    print(f'{n} made-up studies per row, {usable:.0%} of trials usable. Percent supported (contradicted)')
    for k in ROWS:
        x = r[r.row == k]
        print(f'{k:80s}' + '  '.join(f'{h} {100 * (x[h] == "supported").mean():3.0f} ({100 * (x[h] == "contradicted").mean():3.0f})' for h in ('H1', 'H2'))
              + '   half-widths ' + ' '.join(f'{x[w].median() / 2:.2f}' for w in ('w1', 'w2')))
