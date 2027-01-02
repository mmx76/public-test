"""Second, separate computation of the main numbers in PREREGISTRATION.md (P-0023), from the row table alone.
  python3 recompute.py rows.csv out.json [folder with classes.csv and conditions.csv]
Written from the plan's words, without reading analyze.py, psychiatry.py or test_pool.py.
Comments marked [open] say where the plan leaves a detail open and which reading was taken."""
import json, math, os, re, sys
import numpy as np
import pandas as pd
from scipy import stats

CODE = os.path.dirname(os.path.abspath(__file__))
SHUFFLES, SEED = 10_000, 918273645
# Readings of the first implementation, switched on by name for comparison only (--as=name,name). Added after both were compared.
#  se103        interval error 1.03/sqrt(n - 3)            item       condition words read on one listed condition at a time
#  four_corr    fourfold judged on the corrected log ratio  anyfinal   scale-limits check takes final values of any kind
#  exact05      5-point gap in finishers without allowance for rounding of decimals
#  noceiling    this script before its one correction: no rule for less spread on a drug that raises the score
AS = set()


# ---------- one trial ----------
def add_effects(d):
    """lnVR and lnCVR (Nakagawa et al. 2015). The dose groups' joint SD has df1 = sum(n - 1) degrees of freedom."""
    df0 = d.n0 - 1
    small = 1 / (2 * d.df1) - 1 / (2 * df0)
    d['vr'] = np.log(d.s1) - np.log(d.s0) + small
    d['vr_v'] = 1 / (2 * d.df1) + 1 / (2 * df0)
    ok = (d.m1 > 0) & (d.m0 > 0)
    a, b = d.m1.where(ok), d.m0.where(ok)
    d['cv'] = d.vr - np.log(a / b)
    d['cv_v'] = d.vr_v + d.s1 ** 2 / (d.n1 * a ** 2) + d.s0 ** 2 / (d.n0 * b ** 2)      # [open] no mean-SD correlation term
    return d


# ---------- random effects ----------
def tau2_pm(y, v):
    """Paule-Mandel: the tau2 at which the weighted sum of squares equals k - 1, or 0. Doubling, then bisection."""
    k = len(y)

    def excess(t):
        w = 1 / (v + t)
        m = (w @ y) / w.sum()
        return w @ (y - m) ** 2 - (k - 1)
    if excess(0.) <= 0:
        return 0.
    lo, hi = 0., 1e-4
    while excess(hi) > 0:
        lo, hi = hi, hi * 2
    for _ in range(200):
        mid = (lo + hi) / 2
        if mid in (lo, hi):
            break
        if excess(mid) > 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def pool(y, v):
    y, v = np.asarray(y, float), np.asarray(v, float)
    k = len(y)
    if k < 2:
        return None
    t2 = tau2_pm(y, v)
    w = 1 / (v + t2)
    m = float((w @ y) / w.sum())
    q = float(w @ (y - m) ** 2 / (k - 1))
    se = math.sqrt(max(1., q) / w.sum())
    h = stats.t.ppf(.975, k - 1) * se
    return dict(k=k, b=m, se=se, tau2=t2, p=float(2 * stats.t.sf(abs(m / se), k - 1)),
                ratio=math.exp(m), lo=math.exp(m - h), hi=math.exp(m + h))


def halves(d):
    d = d.sort_values(['posted', 'nct'], kind='stable')          # [open] same day: by registry number
    c = len(d) // 2
    return d.iloc[:c], d.iloc[c:]


def summary(d, y='vr'):
    return pool(d[y], d[y + '_v'])


def half_means(d, y='vr'):
    e, l = halves(d)
    return summary(e, y)['b'], summary(l, y)['b']


# ---------- H1 to H3 ----------
def spearman(x, y):
    a, b = stats.rankdata(x), stats.rankdata(y)
    a, b = a - a.mean(), b - b.mean()
    s = math.sqrt((a @ a) * (b @ b))
    return (float(a @ b / s), a, b, s) if s > 0 else (math.nan, a, b, s)


def predict(pairs, rng):
    n = len(pairs)
    if n < 10:
        return dict(drugs=n, verdict='no verdict (fewer than 10 drugs)', **({'rho': spearman(*zip(*pairs))[0]} if n > 2 else {}))
    r, a, b, s = spearman(*zip(*pairs))
    hits = sum(a @ rng.permutation(b) / s >= r - 1e-12 for _ in range(SHUFFLES))
    p = float((hits + 1) / (SHUFFLES + 1))
    z = math.atanh(min(max(r, -1 + 1e-12), 1 - 1e-12))
    ci = lambda se: [math.tanh(z - 1.959964 * se), math.tanh(z + 1.959964 * se)]
    lo, hi = ci(1.03 / math.sqrt(n - 3) if 'se103' in AS else math.sqrt((1 + r * r / 2) / (n - 3)))             # [open] Fisher z with Bonett-Wright error for Spearman
    if r > 0 and p < .05:
        v = 'supported, possibly weak' if lo < .2 else 'supported'
    else:
        v = 'contradicted' if hi < .2 else 'unclear'
    return dict(drugs=n, rho=r, p=p, lo=lo, hi=hi, plain_fisher=ci(1 / math.sqrt(n - 3)), verdict=v)


def two_rules(d):
    """H3: one value per half, the ratio nearer to 1 of the plain one and the one divided by averages; 1 if they disagree."""
    out = []
    for h in halves(d):
        a, b = summary(h, 'vr')['b'], summary(h, 'cv')['b']
        out.append(0. if a * b <= 0 else min(a, b, key=abs))
    return tuple(out)


def fits_rule3(d):
    return (d.kind == 'physical') & (d.change == 0) & (d.log == 0) & (d.m1 > 0) & (d.m0 > 0)


def bh(p):
    """Benjamini-Hochberg adjusted p."""
    p = np.asarray(p, float); n = len(p); o = np.argsort(p)
    adj = np.minimum.accumulate((p[o] * n / np.arange(1, n + 1))[::-1])[::-1]
    out = np.empty(n); out[o] = np.minimum(adj, 1)
    return out


def holm(p):
    p = np.asarray(p, float); n = len(p); o = np.argsort(p)
    out = np.empty(n); out[o] = np.minimum(np.maximum.accumulate(p[o] * (n - np.arange(n))), 1)
    return out


def drug_list(d):
    rows = []
    for name, g in d.groupby('drug', sort=True):
        if len(g) < 6:
            continue
        r = dict(drug=name, **summary(g))
        r['early'], r['late'] = half_means(g)
        phys, chk = g[g.kind == 'physical'], g[fits_rule3(g)]
        if len(chk) < 3:
            r['percent'] = 'percentage not checkable'
        else:
            a, c = summary(chk, 'vr'), summary(chk, 'cv')
            r['cv_ratio'], r['cv_lo'], r['cv_hi'], r['cv_vr'] = c['ratio'], c['lo'], c['hi'], a['ratio']
            fits = c['lo'] <= 1 <= c['hi'] and abs(c['b']) < abs(a['b']) / 2          # [open] both ratios on the same trials
            r['percent'] = 'fits an equal percentage for everyone' if fits else ''
        r['n_check'], r['n_phys'] = len(chk), len(phys)
        r['physical'] = '' if len(phys) >= 3 and summary(phys)['b'] * r['b'] > 0 else 'not confirmed on physical measures'
        r['least'] = max(0., r['lo'] - 1, 1 - r['hi'])            # least SD of personal effects, in placebo SDs
        rows.append(r)
    for r, q in zip(rows, bh([r['p'] for r in rows]) if rows else []):
        r['q'] = float(q)
        r['shown'] = bool(q <= .05 and r['early'] * r['b'] > 0 and r['late'] * r['b'] > 0)
    return rows


# ---------- psychiatry ----------
def once(d):
    return d.sort_values(['nct', 'drug'], kind='stable').drop_duplicates('nct')


def few_left(d):
    if 'exact05' in AS:
        return (d.done1 >= .9) & (d.done0 >= .9) & ((d.done1 - d.done0).abs() <= .05)
    return (d.done1 >= .9 - 1e-9) & (d.done0 >= .9 - 1e-9) & ((d.done1 - d.done0).abs() <= .05 + 1e-9)


def opt(d, y='vr', least=2):
    r = summary(d, y) if len(d) >= least else None
    return r or dict(k=len(d))


def group_table(sets, studied):
    rows = []
    for name, g in sets.items():
        r = dict(name=name, tested=False, studied=studied[name], n=len(g))
        if len(g) >= 6:
            r.update(summary(g))
            r['early'], r['late'] = half_means(g)
            fin = g[((g.kind == 'scale') | ('anyfinal' in AS)) & (g.change == 0) & (g.log == 0) & (g.m1 > 0) & (g.m0 > 0)]
            r['n_final'] = len(fin)
            if len(fin) < 3:
                r['mark'] = 'not checkable'
            else:
                c = summary(fin, 'cv')
                r['cv_ratio'], r['cv_lo'], r['cv_hi'] = c['ratio'], c['lo'], c['hi']
                # corrected after the comparison: the plan puts less spread on a drug that raises the score under "could explain it"
                rom = pool(np.log(fin.m1 / fin.m0), fin.cv_v - fin.vr_v)
                r['raises'] = rom['b'] > 0
                if r['b'] < 0 and r['raises'] and 'noceiling' not in AS:
                    c = dict(c, lo=0., hi=math.inf)
                r['mark'] = "limits don't explain it" if c['b'] * r['b'] > 0 and not c['lo'] <= 1 <= c['hi'] else 'limits could explain it'
            r['scales_only'], r['few_leaving'] = opt(g[g.kind == 'scale']), opt(g[few_left(g)])
            r['tested'] = studied[name] == 'no'
        rows.append(r)
    test = [r for r in rows if r['tested']]
    for r, h in zip(test, holm([r['p'] for r in test]) if test else []):
        r['holm'] = float(h)
        r['shown'] = bool(h <= .05 and r['early'] * r['b'] > 0 and r['late'] * r['b'] > 0)
    shown = [r for r in test if r['shown']]
    verdict = ('too few trials' if not test else 'not shown' if not shown else
               'supported' if any(r['mark'] == "limits don't explain it" for r in shown) else
               'supported, but the limits of the scale could explain it')
    return rows, verdict


def psychiatry(main, weight, code):
    cls = pd.read_csv(f'{code}/classes.csv', keep_default_na=False)
    con = pd.read_csv(f'{code}/conditions.csv', keep_default_na=False)

    def has(d, c):
        if 'item' in AS:
            f = lambda i: bool(re.search(c.words, i, re.I)) and not (c['not'] and re.search(c['not'], i, re.I))
            return d.conditions.map(lambda s: any(map(f, s.split('; '))))
                                                  # [open] both word lists read on the trial's whole condition string
        yes = d.conditions.map(lambda s: bool(re.search(c.words, s, re.I)))
        return yes & ~d.conditions.map(lambda s: bool(c['not'] and re.search(c['not'], s, re.I)))
    member = {c.condition: has(main, c) for _, c in con.iterrows()}
    psych = np.logical_or.reduce(list(member.values()))
    single = ~main.drug.str.contains(' + ', regex=False)
    bip = member['Bipolar disorder']
    classes = {}
    for _, c in cls.iterrows():
        m = main.drug.map(lambda s: bool(re.search(c.words, s, re.I)))
        keep = psych & single & m & (~bip if c.studied == 'no' else True)     # [open] bipolar stays in for the classes not tested
        classes[c['class']] = once(main[keep])
    conds = {k: once(main[m]) for k, m in member.items() if k != 'Other psychiatric conditions'}
    out = {}
    out['classes'], out['H4'] = group_table(classes, dict(zip(cls['class'], cls.studied)))
    out['conditions'], out['H5'] = group_table(conds, dict(zip(con.condition, con.studied)))
    ap = classes['Antipsychotics']
    sym = ap[ap.kind == 'scale']
    wp = np.logical_or.reduce([has(weight, c) for _, c in con.iterrows()]) if len(weight) else []
    word = cls.set_index('class').words['Antipsychotics']
    w = weight[wp & weight.drug.map(lambda s: bool(re.search(word, s, re.I))) & ~weight.drug.str.contains(' + ', regex=False)] if len(weight) else weight
    w = once(w)

    def est(d):                                                   # [open] four trials needed for symptoms too, as for weight
        r = opt(d, least=4)
        if 'lo' in r:
            r['reads'] = 'more spread' if r['lo'] > 1 else 'less spread' if r['hi'] < 1 else 'unclear'
        return r
    out['antipsychotics'] = {'symptoms': est(sym), 'symptoms, few leaving': est(sym[few_left(sym)]),
                             'weight': est(w), 'weight, few leaving': est(w[few_left(w)])}
    return out


def run(rows, code=CODE, readings=()):
    AS.clear(); AS.update(readings)
    d = pd.read_csv(rows, keep_default_na=True, dtype={'posted': str, 'conditions': str, 'area': str, 'nct': str, 'drug': str})
    d[['posted', 'conditions']] = d[['posted', 'conditions']].fillna('')
    d = add_effects(d)
    r = np.exp(d.vr) if 'four_corr' in AS else d.s1 / d.s0
    four = (r >= 4) | (r <= .25)                                  # [open] exactly four counts as fourfold; on the SDs as posted
    out = {'rows': int((d.role == 'main').sum()), 'fourfold_main': int((four & (d.role == 'main')).sum()), 'fourfold_weight': int((four & (d.role == 'weight')).sum())}
    d = d[~four]
    main, weight = d[d.role == 'main'].reset_index(drop=True), d[d.role == 'weight'].reset_index(drop=True)
    rng = np.random.default_rng(SEED)
    by = lambda x, k, f: [f(g) for _, g in x.groupby('drug', sort=True) if len(g) >= k]
    out['H1'] = predict(by(main, 6, half_means), rng)
    out['H2'] = predict(by(main[main.kind == 'physical'], 4, half_means), rng)
    out['H3'] = predict(by(main[fits_rule3(main)], 4, two_rules), rng)
    out['drugs'] = drug_list(main)
    out['drugs_tested'], out['drugs_shown'] = len(out['drugs']), sum(r['shown'] for r in out['drugs'])
    out['everything'] = opt(main)
    out['psychiatry'] = psychiatry(main, weight, code)
    return out


if __name__ == '__main__':
    readings = [x for a in sys.argv if a.startswith('--as=') for x in a[5:].split(',')]
    sys.argv = [a for a in sys.argv if not a.startswith('--as=')]
    res = run(sys.argv[1], *(sys.argv[3:4] or [CODE]), readings)
    with open(sys.argv[2], 'w') as f:
        json.dump(res, f, indent=1)
    for h in ('H1', 'H2', 'H3'):
        print(h, res[h])
    print('listed:', [r['drug'] for r in res['drugs'] if r['shown']], '| H4', res['psychiatry']['H4'], '| H5', res['psychiatry']['H5'])
