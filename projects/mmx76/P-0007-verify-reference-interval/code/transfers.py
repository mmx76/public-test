"""Intervals, transferred rates, classes and hypothesis tests (sections 5 to 7 of the plan)."""
import numpy as np
import pandas as pd
from scipy.stats import beta, t as tdist, wilcoxon

import verify_bounds as vb


def weighted_quantile(x, w, q):
    """Smallest value at which the cumulative weight share reaches q."""
    o = np.argsort(x, kind="stable")
    c = np.cumsum(w[o]) / w.sum()
    return x[o][min(np.searchsorted(c, q - 1e-12), x.size - 1)]


def interval(x, w):
    return weighted_quantile(x, w, .025), weighted_quantile(x, w, .975)


def clopper_pearson(k, n, level=.95):
    a = (1 - level) / 2
    return (0.0 if k <= 0 else beta.ppf(a, k, n - k + 1)), (1.0 if k >= n else beta.ppf(1 - a, k + 1, n - k))


def korn_graubard(out, w, stratum, psu, level=.95):
    """Survey-weighted proportion with a Korn-Graubard interval (Clopper-Pearson at the effective size)."""
    out = np.asarray(out, float)
    n, p = out.size, np.average(out, weights=w)
    z = pd.DataFrame(dict(h=stratum, i=psu, u=w * (out - p) / w.sum())).groupby(["h", "i"]).u.sum()
    df = len(z) - z.index.get_level_values(0).nunique()
    v = 0.0
    for _, g in z.groupby(level=0):
        if len(g) > 1:
            v += len(g) / (len(g) - 1) * ((g - g.mean()) ** 2).sum()
    if p in (0.0, 1.0) or v == 0:
        ne = n
    else:
        ne = p * (1 - p) / v * (tdist.ppf(1 - (1 - level) / 2, n - 1) / tdist.ppf(1 - (1 - level) / 2, df)) ** 2
        ne = min(n, ne)
    return p, *clopper_pearson(ne * p, ne, level), ne


def classify(p, lo, hi):
    if p >= .10 and lo > .05:
        return "doubled"
    if p <= .025 and hi < .05:
        return "halved"
    return "close enough" if hi < .10 else "undecided"


def checks(p, nmax=3000, _bounds={}):
    """What each check does when the true total is p."""
    if nmax not in _bounds:
        _bounds[nmax] = vb.any_rate_bounds(nmax)
    low5, high5, low10 = _bounds[nmax]
    run = vb.summary(*vb.walk(p, low10, high5, nmax))
    r = dict(one_step=vb.clsi(p, 1)[0], two_step=vb.clsi(p, 2)[0], any_rate_mean=run["mean"], any_rate_p80=run["p80"],
             any_rate_not5=run["p_high"], any_rate_verified=run["p_low"], any_rate_open=run["p_open"])
    r["best_fixed_n"] = vb.first_n(lambda n: vb.np_power(n, p), .8) if abs(p - .05) > 1e-3 else None
    return r


def transfer(src, tgt, col, min_n=400, limits=None, weighted=True):
    """Move one interval from src to tgt; returns None if either sample is too small."""
    s, g = (d[d[col].notna() & (d.w > 0)] for d in (src, tgt))
    if min(len(s), len(g)) < min_n:
        return None
    ws, wg = (d.w.to_numpy() if weighted else np.ones(len(d)) for d in (s, g))
    L, U = interval(s[col].to_numpy(), ws) if limits is None else limits
    f = lambda d: d[col].to_numpy()
    p, lo, hi, ne = korn_graubard((f(g) < L) | (f(g) > U), wg, g.stratum.to_numpy(), g.psu.to_numpy())
    b = korn_graubard(f(g) < L, wg, g.stratum.to_numpy(), g.psu.to_numpy())
    a = korn_graubard(f(g) > U, wg, g.stratum.to_numpy(), g.psu.to_numpy())
    return dict(n_source=len(s), n_target=len(g), n_effective=ne, lower=L, upper=U,
                source_total=np.average((f(s) < L) | (f(s) > U), weights=ws), total=p, total_lo=lo, total_hi=hi,
                below=b[0], below_lo=b[1], above=a[0], above_lo=a[1], cls=classify(p, lo, hi),
                tail_doubled=(b[0] >= .05 and b[1] > .025) or (a[0] >= .05 and a[1] > .025))


def median_need(t, unit, B=10000, seed=20261222, need=40, min_units=5):
    """H1 and H3: median best fixed n among doubled transfers, bootstrapping units (analytes or sites)."""
    d = t[t.cls == "doubled"]
    if d[unit].nunique() < min_units:
        return dict(result="can't be tested", units=int(d[unit].nunique()))
    # resample every unit, as the plan says, so that how many are doubled varies too
    groups = [g.best_fixed_n.to_numpy(float)[(g.cls == "doubled").to_numpy()] for _, g in t.groupby(unit)]
    rng, boot = np.random.default_rng(seed), []
    for _ in range(B):
        x = np.concatenate([groups[i] for i in rng.integers(len(groups), size=len(groups))])
        if x.size:
            boot.append(np.median(x))
    lo, hi = np.percentile(boot, [2.5, 97.5])
    res = "supported" if lo > need else "contradicted" if hi <= need else "inconclusive"
    return dict(result=res, median=float(d.best_fixed_n.median()), lo=lo, hi=hi, units=int(d[unit].nunique()))


def analyzer_change(t):
    """H2: distance from 5% is larger in T2 than in T1, paired by analyte."""
    d = t.assign(gap=(t.total - .05).abs()).groupby(["analyte", "transfer"]).gap.mean().unstack()
    d = d.dropna(subset=["T1", "T2"])
    w = wilcoxon(d.T2, d.T1, alternative="greater")
    return dict(analytes=len(d), median_T1=d.T1.median(), median_T2=d.T2.median(), p=float(w.pvalue),
                result="supported" if w.pvalue < .05 else "not supported")
