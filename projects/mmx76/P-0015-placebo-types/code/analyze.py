"""Compare kinds of placebo within the same condition and measure. Usage: python analyze.py rows.csv outdir
Improvement is the average change of the placebo group divided by its SD, positive when people get better."""
import json, os, sys
import numpy as np, pandas as pd
from scipy import stats

ADJUST = ['year', 'log_weeks', 'chance', 'log_n', 'severe', 'model']    # known before any result is read
LOW = 0.1                       # a difference below this many SDs is too small to matter
WIDE = 0.3                      # a kind with a wider interval than this either way is not ranked
MIN = {'needle': 3, 'device': 2, 'cream': 3}
KNOWN = ['osteoarthritis', 'migraine']                              # conditions where the answer is partly known from other studies
HABITS = ['type 2 diabetes', 'obesity', 'high blood pressure']     # measures that a person can change by eating or moving differently


def prepare(d, limit=3.0):
    d = d.copy()
    n = d.n.astype(float)
    j = 1 - 3 / (4 * (n - 1) - 1)
    d['y'] = j * d.better_change / d.sd
    d['v'] = j ** 2 * (1 / n + (d.better_change / d.sd) ** 2 / (2 * (n - 1)))
    d['log_weeks'], d['log_n'] = np.log(d.weeks), np.log(n)
    d['chance'] = 1 - 1 / d.groups
    d['year'] = d.year.astype(float)
    d['model'] = (d.param == 'LEAST_SQUARES_MEAN').astype(float)
    d['left_out'] = d.y.abs() > limit
    return d


def moment(f, df):
    """The variance at which the weighted squares f(t) equal their expected value df (Paule and Mandel)."""
    if f(0.0) <= df:
        return 0.0
    lo, hi = 0.0, 1.0
    while f(hi) > df:
        hi *= 2
    for _ in range(30):
        t = (lo + hi) / 2
        lo, hi = (t, hi) if f(t) > df else (lo, t)
    return t


def fit(d, other, adjust=ADJUST, need=None):
    """One regression over all conditions: a level for each condition, a gap between `other` and pills in each condition, and shared slopes.
    Returns the gaps, their covariance and the number of trials of each kind."""
    need = need or MIN[other]
    d = d[d.kind.isin(['pill', other])]
    c = d.groupby(['condition', 'kind']).size().unstack(fill_value=0).reindex(columns=['pill', other], fill_value=0)
    c = c[(c['pill'] >= need) & (c[other] >= need)]
    d = d[d.condition.isin(c.index)]
    if not len(c):
        return None
    lev = pd.get_dummies(pd.Categorical(d.condition, categories=c.index)).to_numpy(float)
    gap = lev * (d.kind == other).to_numpy(float)[:, None]
    x = d[adjust].to_numpy(float) if adjust else np.empty((len(d), 0))
    if adjust:
        x = x - lev @ (lev.T @ x / lev.sum(0)[:, None])
        s = x.std(0); x = x[:, s > 1e-9] / s[s > 1e-9]
    X, y, v = np.hstack([gap, lev, x]), d.y.to_numpy(), d.v.to_numpy()

    def solve(t):
        w = 1 / (v + t)
        A = np.linalg.pinv(X.T @ (X * w[:, None]))
        b = A @ (X.T @ (w * y))
        return b, A, float(w @ (y - X @ b) ** 2)
    df = len(y) - np.linalg.matrix_rank(X)
    t = moment(lambda t: solve(t)[2], df)
    b, A, _ = solve(t)
    k = len(c)
    return dict(conditions=list(c.index), b=b[:k], V=A[:k, :k], pills=b[k:2 * k], tau=np.sqrt(t), pill=c['pill'].tolist(), other=c[other].tolist())


def average(f):
    """Average gap over conditions. Conditions may truly differ, so the interval is Hartung-Knapp and never narrower than the usual one."""
    b, V, k = f['b'], f['V'], len(f['b'])
    one = np.ones(k)

    def solve(t):
        W = np.linalg.inv(V + t * np.eye(k))
        m = one @ W @ b / (one @ W @ one)
        r = b - m
        return m, 1 / (one @ W @ one), float(r @ W @ r)
    t = moment(lambda t: solve(t)[2], k - 1) if k > 1 else 0.0
    m, var, q = solve(t)
    se = np.sqrt(var * max(1.0, q / max(k - 1, 1)))
    c = stats.t.ppf(.975, k - 1) if k > 1 else np.nan
    return dict(est=m, se=se, lo=m - c * se, hi=m + c * se, df=k - 1, conditions=k, trials=int(sum(f['pill']) + sum(f['other'])), spread_between_conditions=np.sqrt(t))


def verdict(r):
    if r is None or r['conditions'] < 3:
        return 'too few trials'
    return 'supported' if r['lo'] > 0 else 'contradicted' if r['hi'] < LOW else 'unclear'       # in this order: 0.01 to 0.09 is supported, though too small to matter


def difference(a, b):
    if a is None or b is None:
        return None
    se = np.hypot(a['se'], b['se'])
    df = se ** 4 / (a['se'] ** 4 / max(a['df'], 1) + b['se'] ** 4 / max(b['df'], 1))
    c = stats.t.ppf(.975, df)
    m = a['est'] - b['est']
    return dict(est=m, se=se, lo=m - c * se, hi=m + c * se, df=df, conditions=min(a['conditions'], b['conditions']), trials=a['trials'] + b['trials'])


def gap(d, level, other, **k):
    f = fit(d[d.level == level], other, **k)
    return None if f is None else dict(average(f), improvement_on_pills=float(np.mean(f['pills'])))


def reading(h1, h2, lab):
    """The sentence of section 5 that goes with the two verdicts."""
    if h1['verdict'] != 'supported':
        return {'contradicted': 'pills do about as well', 'unclear': 'too uncertain to rank', 'too few trials': 'too few trials'}[h1['verdict']]
    if h2['verdict'] == 'supported':
        return 'more relief, mostly in what people feel' if lab['hi'] >= 0 else 'more relief, but needle trials look worse on measured outcomes'
    if h2['verdict'] == 'contradicted' and lab['lo'] > 0:
        return 'needle trials look better on everything'
    return 'more relief, and we cannot tell why'


def tests(d, **k):
    felt, lab = gap(d, 'felt', 'needle', **k), gap(d, 'measured', 'needle', **k)
    for r in (felt, lab):
        if r:                                       # the gap as a share of the improvement seen on pills
            r['share_of_pills'] = r['est'] / r['improvement_on_pills'] if r['improvement_on_pills'] >= LOW else None
    out = dict(H1=felt, H2=difference(felt, lab))
    out = {h: dict(r or {}, verdict=verdict(r)) for h, r in out.items()}
    return out | {'needle v pill, measured': lab, 'reading': reading(out['H1'], out['H2'], lab)}


def same_people(d, **k):
    """Trials that report both: felt minus measured improvement of the same placebo group."""
    a = d[d.level == 'felt'].merge(d[d.level == 'measured'][['nct', 'y', 'v']], on='nct', suffixes=('', '_m'))
    a = a.assign(y=a.y - a.y_m, v=a.v + a.v_m)          # treats the two as unrelated, which makes the interval too wide rather than too narrow
    f = fit(a, 'needle', **k)
    return None if f is None else dict(average(f), pill=f['pill'], needle=f['other'], names=f['conditions'])


def league(d):
    """Every kind against pills, for each level."""
    rows = []
    for level in ('felt', 'rated', 'measured'):
        for kind in sorted(set(d.kind) - {'pill'}):
            r = gap(d, level, kind, need=2)
            if r and r['conditions'] >= 2:
                rows.append(dict(level=level, kind=kind, enough_to_rank=(r['hi'] - r['lo']) / 2 <= WIDE, **r))
    return pd.DataFrame(rows)


def main(src, out):
    os.makedirs(out, exist_ok=True)
    full = prepare(pd.read_csv(src))
    d = full[~full.left_out]
    res = {'main': tests(d), 'not adjusted': tests(d, adjust=[]), 'large values kept': tests(full), 'primary outcomes only': tests(d[d.type == 'PRIMARY']),
           'plain averages with an SD only': tests(d[(d.param == 'MEAN') & (d.spread == 'Standard Deviation')]), 'started 2010 or later': tests(d[d.year >= 2010]),
           'without arthritis of the joints and migraine': tests(d[~d.condition.isin(KNOWN)]), 'up to 26 weeks': tests(d[d.weeks <= 26.5]), 'measures that habits hardly change': tests(d[~((d.level == 'measured') & d.condition.isin(HABITS))]), 'same people': same_people(d), 'left out for an improvement beyond 3 SDs': int(full.left_out.sum())}
    drop = {}
    for c in sorted(d.condition.unique()):
        r = tests(d[d.condition != c])
        drop[c] = {h: r[h].get('est') for h in ('H1', 'H2')}
    res['one condition left out'] = drop
    json.dump(res, open(os.path.join(out, 'tests.json'), 'w'), indent=1, default=float)
    league(d).to_csv(os.path.join(out, 'kinds.csv'), index=False)
    rows = []
    for level, other in (('felt', 'needle'), ('rated', 'needle'), ('measured', 'needle'), ('felt', 'device'), ('rated', 'device'), ('felt', 'cream'), ('rated', 'cream')):
        f = fit(d[d.level == level], other)
        if f:
            rows += [dict(level=level, kind=other, condition=c, pill_trials=p, other_trials=o, gap=b, se=s) for c, p, o, b, s in
                     zip(f['conditions'], f['pill'], f['other'], f['b'], np.sqrt(np.diag(f['V'])))]
    pd.DataFrame(rows).to_csv(os.path.join(out, 'conditions.csv'), index=False)
    print(res['main']['reading'])
    for h in ('H1', 'H2'):
        print(h, {k: round(float(v), 3) if isinstance(v, (int, float)) else v for k, v in res['main'][h].items()})


if __name__ == '__main__':
    main(*sys.argv[1:])
