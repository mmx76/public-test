"""Run after the results. Not in the plan, except for the blind reading.
  python after_results.py differences rows.csv out.csv                     how large could differences between drugs be?
  python after_results.py reading rows.csv verdicts.csv out.csv     each named result with all choices, and without the wrong ones
verdicts.csv has one row per choice that was read: nct, drug, wrong (yes, no or borderline), which (letters a to e)."""
import sys
import numpy as np, pandas as pd
from scipy import stats
import analyze as A, psychiatry as P

NAMED = ['deoxycholic acid', 'dexmedetomidine', 'exenatide', 'lubiprostone', 'metformin', 'mometasone', 'semaglutide']       # interval clear of 1 before correction
DRAWN = ['botulinum toxin type a', 'canakinumab', 'cyclosporine', 'gabapentin', 'liraglutide', 'mirogabalin', 'nebivolol', 'pregabalin', 'tadalafil', 'tapentadol']


def solve(f, hi):
    """Where a falling function crosses zero, or 0 if it starts below."""
    lo = 0.0
    if f(lo) <= 0:
        return 0.0
    for _ in range(50):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if f(m) > 0 else (lo, m)
    return lo


def differences(src, out, studies=1000):
    """Made-up studies with the real trials and people per drug. Drugs differ by a given SD, and trials of one drug disagree as much as the real ones do."""
    d, _ = A.clean_rows(pd.read_csv(src)); d = d[d.role == 'main']
    g = [x.sort_values(['posted', 'nct']) for _, x in d.groupby('drug') if len(x) >= A.MIN_TRIALS]
    y, v = [x.y.values for x in g], [x.v.values for x in g]

    def scatter(t2):
        return sum((1 / (b + t2)) @ (a - np.average(a, weights=1 / (b + t2))) ** 2 for a, b in zip(y, v)) - sum(len(a) - 1 for a in y)
    tau2 = solve(scatter, 4.0)                          # disagreement between trials of the same drug

    def half(a, b):
        h, w = len(a) // 2, 1 / (b + tau2)
        return np.average(a[:h], weights=w[:h]), np.average(a[h:], weights=w[h:])
    rho = lambda y: stats.spearmanr(*np.array([half(a, b) for a, b in zip(y, v)]).T)[0]
    seen, n, rng, rows = rho(y), len(g), np.random.default_rng(1), []
    print(f'{n} drugs; trials of one drug disagree by an SD of {tau2 ** .5:.3f}; correlation {seen:.3f} with this shortcut, {A.repeatability(d, n_perm=10)["r"]:.3f} in the plan\'s analysis')
    for sd in (0, .03, .05, .07, .10):
        r = np.array([rho([rng.normal(0, sd) + rng.normal(0, np.sqrt(b + tau2)) for b in v]) for _ in range(studies)])
        upper = np.tanh(np.arctanh(r) + 1.96 * 1.03 / np.sqrt(n - 3))
        yes = r > 1.645 / np.sqrt(n - 1)
        rows.append(dict(typical_difference_between_drugs=sd, average_correlation=r.mean(), share_supported=yes.mean(), share_contradicted=(~yes & (upper < .2)).mean(),
                         share_as_low_as_seen=(r <= seen).mean()))
    t = pd.DataFrame(rows).round(3); t.to_csv(out, index=False); print(t.to_string(index=False))


def reading(src, verdicts, out):
    d, _ = A.clean_rows(pd.read_csv(src)); d, _, _ = P.tag(d); d = d[d.role == 'main']
    z = pd.read_csv(verdicts)
    yes = set(map(tuple, z[z.wrong == 'yes'][['nct', 'drug']].values))
    timing = set(map(tuple, z[(z.wrong == 'yes') & z.which.fillna('').str.contains('[abcd]')][['nct', 'drug']].values))
    unsure = set(map(tuple, z[z.wrong != 'no'][['nct', 'drug']].values))
    once = lambda g: g.sort_values(['nct', 'drug']).drop_duplicates('nct')
    sets = [(n, 'named on the page', d[d.drug == n]) for n in NAMED] + [('Autism', 'named on the page', once(d[d['Autism']])),
            ('Antipsychotics, symptoms', 'named on the page', once(d[d['Antipsychotics'] & (d.kind == 'scale')]))] + [(n, 'drawn at random', d[d.drug == n]) for n in DRAWN]
    rows = []
    for name, why, g in sets:
        r = dict(name=name, why=why)
        keys = list(zip(g.nct, g.drug))
        for label, s in (('all', set()), ('without_wrong', yes), ('without_wrong_or_unsure', unsure)):
            h = g[[k not in s for k in keys]]
            r['trials_' + label] = len(h)
            if len(h) >= 3:
                x = A.pool(h.y, h.v); r.update({f'{c}_{label}': np.exp(x[e]) for c, e in (('ratio', 'est'), ('lo', 'lo'), ('hi', 'hi'))})
        r['wrong_group_or_time'] = sum(k in timing for k in keys); r['wrong_kind_only'] = sum(k in yes - timing for k in keys)
        r['rests_on_wrong_choices'] = bool((r['lo_all'] > 1 or r['hi_all'] < 1) and r['lo_without_wrong'] <= 1 <= r['hi_without_wrong'])
        rows.append(r)
    t = pd.DataFrame(rows).round(3); t.to_csv(out, index=False); print(t.to_string())
    print(z.wrong.value_counts().to_dict(), 'of', len(z), '; wrong group or time', len(timing))
    h = d[[k not in yes for k in zip(d.nct, d.drug)]]
    print('without the wrong choices that were found, drugs shown:', int(A.table(h).shown.sum()))
    rows = [dict(check=n, **A.repeatability(x)) for n, x in (('H1 without the wrong choices found', h), ('H1, final values only, without the wrong choices found', h[h.change == 0]))]
    t = pd.DataFrame(rows).round(4); t.to_csv(out.replace('.csv', '_correlations.csv'), index=False); print(t.to_string(index=False))


if __name__ == '__main__':
    {'differences': differences, 'reading': reading}[sys.argv[1]](*sys.argv[2:])
