"""Uncalibrated and calibrated false positive rates for one site and one measure.
Input: y and the chart's parameters for each person (site effects at zero). Nothing here reads OpenBHB."""
import zlib
import numpy as np
from scipy.stats import beta, norm, t as T
from refit_ref import refit, quant
from betabin import fit
from ebayes_ref import eb_fit, eb_cut

ARMS = {"GG": [("loc", 1, 0), ("plain", 2, 0), ("adjusted", 2, 1), ("three", 3, 0)]}
ARMS["BCT"] = ARMS["GG"] + [("four", 4, 0)]
ZERO = np.zeros(4)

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

def site_measure(y, par, fam, ns, draws=1000, alpha=.05, min_test=20, seed=0, key="", prior=None, pools=None):
    """prior: SDs of the chart's site offsets (log location, log scale), for the empirical Bayes refit.
    pools: (calibration, test) index arrays; calibration people come from the first, and all of the second are tested.
    Rows: n, arm, mean total rate, lower, upper, Beta parameters for the band (see summarise.band), width ratio, shift of each bound."""
    N = len(y); lo0, hi0, *_ = unadjusted(y, par, fam, alpha); w0 = hi0 - lo0; rows = []
    # one order per site, shared by all measures, methods and sizes (key = site)
    order = np.argsort(np.random.default_rng([seed, zlib.crc32(key.encode())]).random((draws, N)), axis=1)
    for n in ns:
        if pools is None:
            if N - n < min_test: continue
            c, te = order[:, :n], order[:, n:]
        else:
            a, b = pools; c = a[np.argsort(order[:, a], 1)[:, :n]]; te = np.broadcast_to(b, (draws, len(b)))
        m = te.shape[1]; yt = y[te]
        def add(arm, lo, hi):
            b, a = yt < lo, yt > hi; w = w0[te]
            rows.append((n, arm, (b | a).mean(), b.mean(), a.mean(), *band((b | a).sum(1), m),
                         ((hi - lo) / w).mean(), ((lo0[te] - lo) / w).mean(), ((hi - hi0[te]) / w).mean()))
        pc = tuple(p[c] for p in par); pt = tuple(p[te] for p in par); fits = {}
        for arm, npar, adj in ARMS[fam]:
            if npar not in fits: fits[npar] = refit(y[c], pc, fam, npar)[:, None, :]
            q = norm.cdf(cutoff(n, alpha, adj))
            add(arm, quant(1 - q, pt, fits[npar], fam), quant(q, pt, fits[npar], fam))
        if prior is not None:
            o, nodes, w = eb_fit(y[c], pc, fam, prior); mid = tuple(np.median(p) for p in par)
            for arm, cc in (("eb", eb_cut(o, nodes, w, mid, fam, alpha)), ("ebplain", np.full(draws, cutoff(n, alpha, 0)))):
                q = norm.cdf(cc)[:, None]; add(arm, quant(1 - q, pt, o[:, None], fam), quant(q, pt, o[:, None], fam))
        k = k_reform(n, alpha)
        cl = np.sort(lo0[c] - y[c], 1)[:, k - 1:k]; cu = np.sort(y[c] - hi0[c], 1)[:, k - 1:k]
        add("reform", lo0[te] - cl, hi0[te] + cu)
    return rows
