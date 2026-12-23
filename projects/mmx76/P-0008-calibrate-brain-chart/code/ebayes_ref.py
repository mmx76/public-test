"""Empirical Bayes OOS refit. Site offsets in log location and log scale get the chart's own random-effect
distribution, N(0, sd^2), as prior. The predictive cutoff averages over what is still unknown about them."""
import numpy as np
from scipy.stats import norm
from refit_ref import refit, ll, cdf, quant
X, W = np.polynomial.hermite_e.hermegauss(7); W = W / W.sum()
G = np.array([(a, b) for a in X for b in X]); GW = np.array([a * b for a in W for b in W])

def eb_fit(y, par, fam, sd):
    """Posterior mode, and a small weighted set of plausible offsets (adaptive Gauss-Hermite quadrature)."""
    sd = np.maximum(np.asarray(sd, float), 1e-4); B = len(y)
    o = refit(y, par, fam, 2, prior=sd); h = np.minimum(1e-3, sd / 5); E = np.eye(4)[:2] * h[:, None]
    F = lambda d: ll(y, par, o + d, fam, sd); f0 = F(0); H = np.zeros((B, 2, 2))
    for i in range(2): H[:, i, i] = -(F(E[i]) + F(-E[i]) - 2 * f0) / h[i] ** 2
    H[:, 0, 1] = H[:, 1, 0] = -(F(E[0] + E[1]) - F(E[0] - E[1]) - F(E[1] - E[0]) + F(-E[0] - E[1])) / (4 * h[0] * h[1])
    L = np.linalg.cholesky(np.linalg.inv(H)); nodes = np.repeat(o[:, None, :], len(G), 1)
    nodes[:, :, :2] += np.einsum("bij,kj->bki", L, G)
    lp = np.stack([ll(y, par, nodes[:, k], fam, sd) for k in range(len(G))], 1)
    w = np.log(GW) + .5 * (G ** 2).sum(1) + lp - f0[:, None]; w = np.exp(w - w.max(1, keepdims=True))
    return o, nodes, w / w.sum(1, keepdims=True)

def eb_cut(o, nodes, w, mid, fam, alpha=.05):
    """c such that a new person has |z| > c with probability alpha, averaged over the plausible offsets.
    mid: chart parameters of a typical person at the site."""
    lo, hi = np.full(len(o), .5), np.full(len(o), 12.)
    for _ in range(30):
        c = (lo + hi) / 2; q = norm.cdf(c)[:, None]
        r = cdf(quant(1 - q, mid, o[:, None], fam), mid, nodes, fam) + 1 - cdf(quant(q, mid, o[:, None], fam), mid, nodes, fam)
        big = (w * r).sum(1) > alpha; lo, hi = np.where(big, c, lo), np.where(big, hi, c)
    return (lo + hi) / 2
