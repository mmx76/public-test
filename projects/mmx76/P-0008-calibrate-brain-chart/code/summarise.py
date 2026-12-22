"""Site averages, group bootstrap, the answer for each method, distance from the target."""
import numpy as np

def boot(site_vals, groups, B=10000, seed=1):
    """site_vals: (sites, ...). Resample groups, keeping their sites together."""
    g = np.random.default_rng(seed); u = np.unique(groups); idx = [np.where(groups == x)[0] for x in u]
    sums = np.array([site_vals[i].sum(0) for i in idx]); cnt = np.array([len(i) for i in idx])
    W = g.multinomial(len(u), np.ones(len(u)) / len(u), size=B)
    s = np.tensordot(W, sums, 1) / (W @ cnt).reshape((-1,) + (1,) * (site_vals.ndim - 1))
    return site_vals.mean(0), np.percentile(s, 2.5, axis=0), np.percentile(s, 97.5, axis=0)

def band(a, b, probs=(.05, .95)):
    """Percentiles of the pool of fitted Beta(a, b) distributions, arrays (sites, measures), equal weight per site."""
    from scipy.stats import beta
    x = np.linspace(0, 1, 2001)[:, None, None]; F = np.nanmean(np.nanmean(beta.cdf(x, a, b), 2), 1)
    return tuple(np.interp(probs, F, x[:, 0, 0]))

def distance(a, b, target=.05):
    """Mean |p - target| when p is Beta(a, b); elementwise, nan where no band was fitted."""
    from scipy.stats import beta
    mu = a / (a + b); return 2 * (target * beta.cdf(target, a, b) - mu * beta.cdf(target, a + 1, b)) + mu - target

def answer(ns, rate, limit=.10):
    """Smallest n where the average rate is at most the limit there and at every larger n; None if not reached."""
    bad = np.where(np.asarray(rate) > limit)[0]; i = 0 if not len(bad) else bad[-1] + 1
    return ns[i] if i < len(ns) else None
