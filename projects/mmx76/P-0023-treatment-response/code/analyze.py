"""Compare how spread out people are on each drug and on placebo. Usage: python analyze.py rows.csv outdir"""
import json, sys
import numpy as np, pandas as pd
from scipy import stats

MIN_TRIALS, MIN_CHECK, MIN_DRUGS, SEED = 6, 4, 10, 20261223    # trials per drug overall, and for H2 and H3; drugs needed for a verdict


def add_effects(d):
    d = d.copy()
    d['y'] = np.log(d.s1 / d.s0) + 1 / (2 * d.df1) - 1 / (2 * (d.n0 - 1))
    d['v'] = 1 / (2 * d.df1) + 1 / (2 * (d.n0 - 1))
    ok = (d.kind == 'physical') & (d.change == 0) & (d.log == 0) & (d.m1 > 0) & (d.m0 > 0)     # a true zero, so a percentage makes sense
    with np.errstate(all='ignore'):
        d['cy'] = np.where(ok, d.y - np.log(d.m1 / d.m0), np.nan)
        d['cv'] = np.where(ok, d.v + d.s1 ** 2 / (d.n1 * d.m1 ** 2) + d.s0 ** 2 / (d.n0 * d.m0 ** 2), np.nan)
    return d


def pool(y, v):
    """Random-effects average (Paule-Mandel) with a Hartung-Knapp interval that is never narrower than the usual one."""
    y, v = np.asarray(y, float), np.asarray(v, float)
    k = len(y)

    def q(t):
        w = 1 / (v + t)
        m = w @ y / w.sum()
        return w @ (y - m) ** 2 - (k - 1)
    t = 0.0
    if k > 1 and q(0) > 0:
        lo, hi = 0.0, 1.0
        while q(hi) > 0:
            hi *= 2
        for _ in range(25):
            t = (lo + hi) / 2
            lo, hi = (t, hi) if q(t) > 0 else (lo, t)
    w = 1 / (v + t)
    m = np.sum(w * y) / np.sum(w)
    se = np.sqrt(max(1.0, np.sum(w * (y - m) ** 2) / max(k - 1, 1)) / np.sum(w))
    c = stats.t.ppf(.975, k - 1) if k > 1 else np.nan
    return dict(k=k, est=m, se=se, lo=m - c * se, hi=m + c * se, p=2 * stats.t.sf(abs(m / se), k - 1) if k > 1 else np.nan, tau=np.sqrt(t))


def halves(g):
    """Earlier and later half by posting date, ties by trial number. With an odd count the later half gets the extra trial."""
    g = g.sort_values(['posted', 'nct'])
    h = len(g) // 2
    return g.iloc[:h], g.iloc[h:]


def bh(p):
    p = np.asarray(p, float); o = np.argsort(p); q = p[o] * len(p) / np.arange(1, len(p) + 1)
    out = np.empty(len(p)); out[o] = np.minimum.accumulate(q[::-1])[::-1]
    return np.minimum(out, 1)


def few_left(d):
    """At least 90% finished in each group, and the groups differ by at most 5 points (with room for rounding in the computer)."""
    return (d.done1 >= .9 - 1e-9) & (d.done0 >= .9 - 1e-9) & ((d.done1 - d.done0).abs() <= .05 + 1e-9)


def leftover(g):
    """Equal points for everyone leave the SD ratio at 1. An equal percentage leaves the ratio of SD to average at 1.
    Whichever of the two is nearer to 1 is what neither explains, on the log scale. It is 0 if they point in opposite directions."""
    a, b = pool(g.y, g.v)['est'], pool(g.cy, g.cv)['est']
    return 0.0 if a * b <= 0 else min(a, b, key=abs)


def repeatability(d, min_trials=MIN_TRIALS, n_perm=10000, beyond=False, within=()):
    """Do drugs that differ from placebo in earlier trials differ the same way in later ones? Spearman r, one-sided shuffle test.
    With `beyond`, a drug's average is the part that neither equal points nor an equal percentage explains (see `leftover`).
    With `within`, averages for each kind of outcome and disease area are taken out first."""
    a, b, group, used = [], [], [], 0
    f = leftover if beyond else (lambda g: pool(g.y, g.v)['est'])
    for _, g in (d.dropna(subset=['cy']) if beyond else d).groupby('drug'):
        if len(g) >= min_trials:
            e, l = halves(g)
            a.append(f(e)); b.append(f(l))
            group.append(tuple(g[c].mode().iloc[0] for c in within))
    if len(a) < MIN_DRUGS:
        return dict(drugs=len(a), r=stats.spearmanr(a, b)[0] if len(a) > 2 else np.nan, p=np.nan, verdict='too few drugs')
    a, b = pd.Series(stats.rankdata(a)), pd.Series(stats.rankdata(b))
    if within:
        X = pd.get_dummies(pd.DataFrame(group, columns=list(within)).astype(str), drop_first=True).astype(float)
        X = np.column_stack([np.ones(len(a)), X])
        a, b = (x - X @ np.linalg.lstsq(X, x, rcond=None)[0] for x in (a, b))
        used = np.linalg.matrix_rank(X) - 1
    za, zb = np.array((a - a.mean()) / a.std(ddof=0)), np.array((b - b.mean()) / b.std(ddof=0))
    n = len(za); r = za @ zb / n
    rng = np.random.default_rng(SEED)
    null = np.array([za @ rng.permutation(zb) for _ in range(n_perm)]) / n
    half = 1.96 * 1.03 / np.sqrt(max(n - 3 - used, 1))                       # Fisher interval for a rank correlation
    lo, hi = np.tanh(np.arctanh(r) - half), np.tanh(np.arctanh(r) + half)
    p = (1 + np.sum(null >= r - 1e-12)) / (1 + n_perm)
    verdict = ('supported' if lo >= .2 else 'supported, possibly weak') if p < .05 else 'contradicted' if hi < .2 else 'unclear'
    return dict(drugs=n, r=r, lo=lo, hi=hi, p=p, verdict=verdict)


def table(d, min_trials=MIN_TRIALS):
    rows = []
    for drug, g in d.groupby('drug'):
        if len(g) < min_trials:
            continue
        r = dict(drug=drug, people=int((g.n1 + g.n0).sum()), **pool(g.y, g.v))
        e, l = halves(g)
        r['early'], r['late'] = pool(e.y, e.v)['est'], pool(l.y, l.v)['est']
        c = g.dropna(subset=['cy'])
        r['k_pct'] = len(c)
        r.update(dict.fromkeys(['pct_est', 'pct_lo', 'pct_hi', 'same_trials_est'], np.nan))
        if len(c) >= 3:
            cp = pool(c.cy, c.cv)
            r['pct_est'], r['pct_lo'], r['pct_hi'], r['same_trials_est'] = cp['est'], cp['lo'], cp['hi'], pool(c.y, c.v)['est']
        h = g[g.kind == 'physical']
        r['k_physical'] = len(h)
        r['physical_est'] = pool(h.y, h.v)['est'] if len(h) >= 3 else np.nan
        r['ratio'], r['ratio_lo'], r['ratio_hi'] = np.exp([r['est'], r['lo'], r['hi']])
        r['least_sd'] = abs(r['ratio'] - 1)                       # least SD of personal effects, in placebo SDs, and its cautious end
        r['least_sd_low_end'] = 0.0 if r['lo'] <= 0 <= r['hi'] else min(abs(r['ratio_lo'] - 1), abs(r['ratio_hi'] - 1))
        w = 1 / g.v
        r['effect_size'] = np.sum(w * (g.m1 - g.m0).abs() / g.s0) / w.sum()      # average size of the effect in either direction, in placebo SDs
        rows.append(r)
    t = pd.DataFrame(rows)
    if len(t):
        t['q'] = bh(t.p)
        t['shown'] = (t.q < .05) & (np.sign(t.early) == np.sign(t.est)) & (np.sign(t.late) == np.sign(t.est))
        t['reading'] = np.where(~t.shown, 'not shown', np.where(t.est > 0, 'more spread on the drug', 'less spread on the drug'))
        fits = (t.k_pct >= 3) & (t.pct_lo <= 0) & (t.pct_hi >= 0) & (t.pct_est.abs() < t.same_trials_est.abs() / 2)
        t.loc[t.shown & fits, 'reading'] += '; fits an equal percentage for everyone'
        t.loc[t.shown & (t.k_pct < 3), 'reading'] += '; percentage not checkable'
        t.loc[t.shown & ~(np.sign(t.physical_est) == np.sign(t.est)), 'reading'] += '; not confirmed on physical measures'
    return t


def clean_rows(d):
    d = add_effects(d)
    bad = d.y.abs() > np.log(4)              # one group four times as spread out as the other: a reporting error
    return d[~bad], int(bad.sum())


def tests(d, n_perm=10000):
    p = d[d.kind == 'physical']
    return dict(H1=repeatability(d, n_perm=n_perm), H2=repeatability(p, MIN_CHECK, n_perm),
                H3=repeatability(p, MIN_CHECK, n_perm, beyond=True))


def main(src, out):
    raw = pd.read_csv(src)
    raw = raw[raw.role == 'main']            # the weight rows are for psychiatry.py
    d, bad = clean_rows(raw)
    t = table(d)
    res = dict(rows=len(raw), reporting_errors=bad, trials=int(d.nct.nunique()), **tests(d),
               H1_within_kind_and_area=repeatability(d, within=('kind', 'area')), all_drugs=pool(d.y, d.v),
               drugs=len(t), shown=int(t.shown.sum()) if len(t) else 0, trials_with_dropout_known=int(d.done1.notna().sum()))
    near_zero = (d.change == 0) & (np.minimum(d.m1.abs() / d.s1, d.m0.abs() / d.s0) < 1.5)
    sens = {'fourfold differences kept': add_effects(raw), 'primary outcomes only': d[d.type == 'PRIMARY'], 'one set of values': d[d.n_sets == 1],
            'groups of similar size': d[(d.size_lo >= .8) & (d.size_hi <= 1.25)], 'two digits or more': d[d.digits >= 2],
            'few people left early': d[few_left(d)],
            'averages away from zero': d[~near_zero], 'final values only': d[d.change == 0], 'rating scales only': d[d.kind == 'scale'],
            '40 people or more': d[d.n1 + d.n0 >= 40], 'one drug per trial': d.sort_values(['nct', 'drug']).drop_duplicates('nct')}
    res['other_choices'] = {k: dict(repeatability(x, n_perm=2000), shown=int(table(x).shown.sum()) if len(table(x)) else 0) for k, x in sens.items()}
    t.to_csv(f'{out}/drugs.csv', index=False)
    json.dump(res, open(f'{out}/summary.json', 'w'), indent=1, default=float)
    print(json.dumps(res, indent=1, default=float))


if __name__ == '__main__':
    main(*sys.argv[1:3])
