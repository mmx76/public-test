"""Compare the spread on drug and placebo for classes of psychiatric drugs and for psychiatric conditions.
Section 6 of the plan. Usage: python psychiatry.py rows.csv outdir"""
import json, os, re, sys
import numpy as np, pandas as pd
import analyze as A

HERE = os.path.dirname(os.path.abspath(__file__))
MIN_TRIALS, MIN_ESTIMATE = 6, 4          # for a test, and for the estimates on antipsychotics


def lists():
    k, c = (pd.read_csv(os.path.join(HERE, f)).fillna('') for f in ('classes.csv', 'conditions.csv'))
    return k, c


def tag(d):
    """Add one yes/no column per condition and per class, for trials with a psychiatric condition."""
    k, c = lists()
    d = d.copy()
    text = d.conditions.fillna('').str.lower()
    for _, r in c.iterrows():
        d[r.condition] = text.map(lambda x: any(re.search(r.words, i) and not (r['not'] and re.search(r['not'], i)) for i in x.split('; ')))
    d['psychiatric'] = d[list(c.condition)].any(axis=1)
    for _, r in k.iterrows():
        d[r['class']] = d.psychiatric & d.drug.map(lambda x: bool(re.search(r.words, x)) and ' + ' not in x)
    d.loc[d['Bipolar disorder'], list(k['class'][k.studied == 'no'])] = False      # drugs in bipolar disorder were already studied
    return d, k, c


def holm(p):
    p = np.asarray(p, float); o = np.argsort(p); n = len(p)
    out = np.empty(n); out[o] = np.minimum(np.maximum.accumulate(p[o] * (n - np.arange(n))), 1)
    return out


def scale_limits(d):
    """The ratio of SD to average, for final values above zero on any scale. Near a floor both shrink together."""
    d = d.copy()
    ok = (d.change == 0) & (d.log == 0) & (d.m1 > 0) & (d.m0 > 0)
    with np.errstate(all='ignore'):
        d['fy'] = np.where(ok, d.y - np.log(d.m1 / d.m0), np.nan)
        d['fv'] = np.where(ok, d.v + d.s1 ** 2 / (d.n1 * d.m1 ** 2) + d.s0 ** 2 / (d.n0 * d.m0 ** 2), np.nan)
    return d


def table(d, names, studied):
    rows = []
    for name, s in zip(names, studied):
        g = d[d[name]].sort_values(['nct', 'drug']).drop_duplicates('nct')       # each trial counts once, with its first drug by name
        r = dict(name=name, studied=s, trials=len(g), people=int((g.n1 + g.n0).sum()))
        if len(g) >= MIN_TRIALS:
            x = A.pool(g.y, g.v)
            e, l = A.halves(g)
            f = g.dropna(subset=['fy'])
            r.update(ratio=np.exp(x['est']), lo=np.exp(x['lo']), hi=np.exp(x['hi']), p=x['p'], tau=x['tau'],
                     early=np.exp(A.pool(e.y, e.v)['est']), late=np.exp(A.pool(l.y, l.v)['est']), k_final=len(f), limit='not checkable')
            if len(f) >= 3:
                c = A.pool(f.fy, f.fv)
                same = c['lo'] > 0 if x['est'] > 0 else c['hi'] < 0
                ceiling = x['est'] < 0 and A.pool(np.log(f.m1 / f.m0), f.fv - f.v)['est'] > 0     # scores went up and got closer together
                r['limit'] = 'does not explain it' if same and not ceiling else 'could explain it'
            for label, h in (('scales', g[g.kind == 'scale']), ('few_left', g[(g.done1 >= .9) & (g.done0 >= .9) & ((g.done1 - g.done0).abs() <= .05)])):
                r['k_' + label], r['ratio_' + label] = len(h), np.exp(A.pool(h.y, h.v)['est']) if len(h) >= 3 else np.nan
        rows.append(r)
    t = pd.DataFrame(rows).reindex(columns=['name', 'studied', 'trials', 'people', 'ratio', 'lo', 'hi', 'p', 'tau', 'early', 'late', 'k_final',
                                            'limit', 'k_scales', 'ratio_scales', 'k_few_left', 'ratio_few_left'])
    new = (t.studied == 'no') & t.p.notna()
    t['p_holm'] = np.nan
    if new.any():
        t.loc[new, 'p_holm'] = holm(t.loc[new, 'p'])
    t['shown'] = (t.p_holm < .05) & ((t.early > 1) == (t.ratio > 1)) & ((t.late > 1) == (t.ratio > 1))
    return t


def verdict(t):
    s = t[t.shown]
    if t.p_holm.notna().sum() == 0:
        return 'too few trials'
    if s.empty:
        return 'not shown'
    return 'supported' if (s.limit == 'does not explain it').any() else 'supported, but the limits of the scale could explain it'


def antipsychotics(d):
    """Estimates only: the ratio for symptom scores and for body weight, in all trials and in those with few people leaving early."""
    out = {}
    for name, g in (('symptoms', d[(d.role == 'main') & (d.kind == 'scale')]), ('weight', d[d.role == 'weight'])):
        g = g[g['Antipsychotics']].sort_values(['nct', 'drug']).drop_duplicates('nct')
        few = g[(g.done1 >= .9) & (g.done0 >= .9) & ((g.done1 - g.done0).abs() <= .05)]
        for label, h in ((name, g), (name + ', few people left early', few)):
            r = dict(trials=len(h), people=int((h.n1 + h.n0).sum()))
            if len(h) >= MIN_ESTIMATE:
                x = A.pool(h.y, h.v)
                r.update(ratio=np.exp(x['est']), lo=np.exp(x['lo']), hi=np.exp(x['hi']), least_sd=abs(np.exp(x['est']) - 1), tau=x['tau'],
                         reading='more spread' if x['lo'] > 0 else 'less spread' if x['hi'] < 0 else 'unclear')
            out[label] = r
    return out


def main(src, out):
    d, bad = A.clean_rows(pd.read_csv(src))
    full, k, c = tag(scale_limits(d))
    d = full[full.role == 'main']
    a, b = table(d, k['class'], k.studied), table(d, c.condition, c.studied)
    s = d[d.kind == 'scale']
    res = dict(psychiatric_trials=int(d[d.psychiatric].nct.nunique()), H4=verdict(a), H5=verdict(b), antipsychotics=antipsychotics(full),
               scales_psychiatric=A.pool(s[s.psychiatric].y, s[s.psychiatric].v), scales_other=A.pool(s[~s.psychiatric].y, s[~s.psychiatric].v))
    a.to_csv(f'{out}/classes_out.csv', index=False); b.to_csv(f'{out}/conditions_out.csv', index=False)
    json.dump(res, open(f'{out}/psychiatry.json', 'w'), indent=1, default=float)
    print(json.dumps(res, indent=1, default=float)); print(a.round(3).to_string()); print(b.round(3).to_string())


if __name__ == '__main__':
    main(*sys.argv[1:3])
