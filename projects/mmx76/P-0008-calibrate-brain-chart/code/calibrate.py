"""Uncalibrated and calibrated false positive rates for one site and one measure.
Input: y and the chart's parameters for each person (site effects at zero). Nothing here reads OpenBHB."""
import zlib
import numpy as np
from scipy.stats import beta, norm, t as T
from refit import refit, quant
from betabin import fit
from ebayes import eb_fit, eb_cut

ARMS = {"GG": [("loc", 1, 0), ("plain", 2, 0), ("adjusted", 2, 1), ("three", 3, 0)]}
ARMS["BCT"] = ARMS["GG"] + [("four", 4, 0)]
ZERO = np.zeros(4)

NODES = np.cos(np.pi * (np.arange(9) + .5) / 9)                 # Chebyshev points

def site_quant(q, par, off, fam):
    """Bounds for every person (columns) under every draw's offsets (rows). Within a site only mu and sigma differ between people, and
    log(bound / mu) is a smooth function of log sigma, so it is computed exactly at 9 points and interpolated (error below 1e-8)."""
    ls = np.log(par[1]); mid, h = (ls.max() + ls.min()) / 2, max((ls.max() - ls.min()) / 2, 1e-6)
    v = np.log(quant(q, (1., np.exp(mid + h * NODES)) + tuple(p[0] for p in par[2:]), off, fam))
    T1, T2 = (np.cos(np.arange(9)[:, None] * np.arccos(np.clip(x, -1, 1))) for x in (NODES, (ls - mid) / h))
    co = v @ T1.T * 2 / 9; co[:, 0] /= 2
    return par[0] * np.exp(co @ T2)

def cutoff(n, alpha, adjust):
    return T.ppf(1 - alpha / 2, n - 1) * np.sqrt((n + 1) / (n - 1)) if adjust else norm.ppf(1 - alpha / 2)

def k_reform(n, alpha):
    inv = round(2 / alpha)                       # exact integer form of ceil((1 - alpha/2)(n + 1))
    return min(n + 1 - (n + 1) // inv, n)

def band(x, m, min_test=60):
    """Beta parameters of the underlying rate over single calibration samples; not given when few people are left to test."""
    if m < min_test: return np.nan, np.nan
    mu, k = fit(x, m); return mu * k, (1 - mu) * k

def unadjusted(y, par, fam, alpha=.05):
    lo, hi = quant(alpha / 2, par, ZERO, fam), quant(1 - alpha / 2, par, ZERO, fam)
    return lo, hi, (y < lo).mean(), (y > hi).mean()

def site_measure(y, par, fam, ns, draws=1000, alpha=.05, min_test=20, seed=0, key="", prior=None, pools=None, arms=None, fits=None):
    """prior: SDs of the chart's site offsets (log location, log scale), for the empirical Bayes refit.
    arms: names of the methods to run (default all). fits: a dict that keeps the refits, so other intervals (alpha) can reuse them.
    pools: (calibration, test) index arrays; calibration people come from the first, and all of the second are tested.
    Rows: n, arm, mean total rate, lower, upper, Beta parameters for the band (see summarise.band), width ratio, shift of each bound."""
    want = lambda a: arms is None or a in arms; keep = {} if fits is None else fits
    N = len(y); lo0, hi0, *_ = unadjusted(y, par, fam, alpha); w0 = hi0 - lo0; rows = []
    # one order per site, shared by all measures, methods and sizes (key = site)
    order = np.argsort(np.random.default_rng([seed, zlib.crc32(key.encode())]).random((draws, N)), axis=1)
    for n in ns:
        if pools is None:
            if N - n < min_test: continue
            c, te = order[:, :n], order[:, n:]
        else:
            a, b = pools; c = a[np.argsort(order[:, a], 1)[:, :n]]; te = np.broadcast_to(b, (draws, len(b)))
        m = te.shape[1]; use = np.zeros((draws, N), bool); np.put_along_axis(use, te, True, 1); tot = draws * m
        def add(arm, lo, hi):                                    # lo, hi: draws x people of the whole site
            b, a = (y < lo) & use, (y > hi) & use; k = (b | a).sum(1)
            rows.append((n, arm, k.sum() / tot, b.sum() / tot, a.sum() / tot, *band(k, m), (((hi - lo) / w0) * use).sum() / tot,
                         (((lo0 - lo) / w0) * use).sum() / tot, (((hi - hi0) / w0) * use).sum() / tot))
        pc = tuple(p[c] for p in par)
        for arm, npar, adj in ARMS[fam]:
            if not want(arm): continue
            if (n, npar) not in keep: keep[n, npar] = refit(y[c], pc, fam, npar)[:, None, :]
            off = keep[n, npar]
            q = norm.cdf(cutoff(n, alpha, adj))
            add(arm, site_quant(1 - q, par, off, fam), site_quant(q, par, off, fam))
        if prior is not None and want("eb"):
            if (n, "eb") not in keep: keep[n, "eb"] = eb_fit(y[c], pc, fam, prior)
            o, nodes, w = keep[n, "eb"]; mid = tuple(np.median(p) for p in par)
            for arm, cc in (("eb", eb_cut(o, nodes, w, mid, fam, alpha)), ("ebplain", np.full(draws, cutoff(n, alpha, 0)))):
                q = norm.cdf(cc)[:, None]; add(arm, site_quant(1 - q, par, o[:, None], fam), site_quant(q, par, o[:, None], fam))
        if not want("reform"): continue
        k = k_reform(n, alpha)
        cl = np.sort(lo0[c] - y[c], 1)[:, k - 1:k]; cu = np.sort(y[c] - hi0[c], 1)[:, k - 1:k]
        add("reform", lo0 - cl, hi0 + cu)
    return rows
