"""Empirical Bayes OOS refit. Site offsets in log location and log scale get the chart's own random-effect
distribution, N(0, sd^2), as prior. The predictive cutoff averages over what is still unknown about them."""
import numpy as np
from scipy.stats import norm
from refit import refit, cdf, quant
from fastll import Data
X, W = np.polynomial.hermite_e.hermegauss(7); W = W / W.sum()
G = np.array([(a, b) for a in X for b in X]); GW = np.array([a * b for a in W for b in W])

def eb_fit(y, par, fam, sd):
    """Posterior mode, and a small weighted set of plausible offsets (adaptive Gauss-Hermite quadrature)."""
    sd = np.maximum(np.asarray(sd, float), 1e-4); B = len(y)
    o = refit(y, par, fam, 2, prior=sd); h = np.minimum(1e-3, sd / 5); E = np.eye(4)[:2] * h[:, None]
    dat = Data(y, par, fam); F = lambda d: dat.ll(o + d, sd); f0 = F(0); H = np.zeros((B, 2, 2))
    for i in range(2): H[:, i, i] = -(F(E[i]) + F(-E[i]) - 2 * f0) / h[i] ** 2
    H[:, 0, 1] = H[:, 1, 0] = -(F(E[0] + E[1]) - F(E[0] - E[1]) - F(E[1] - E[0]) + F(-E[0] - E[1])) / (4 * h[0] * h[1])
    L = np.linalg.cholesky(np.linalg.inv(H)); nodes = np.repeat(o[:, None, :], len(G), 1)
    nodes[:, :, :2] += np.einsum("bij,kj->bki", L, G)
    lp = np.stack([dat.ll(nodes[:, k], sd) for k in range(len(G))], 1)
    w = np.log(GW) + .5 * (G ** 2).sum(1) + lp - f0[:, None]; w = np.exp(w - w.max(1, keepdims=True))
    return o, nodes, w / w.sum(1, keepdims=True)

def eb_cut(o, nodes, w, mid, fam, alpha=.05):
    """c such that a new person has |z| > c with probability alpha, averaged over the plausible offsets.
    mid: chart parameters of a typical person at the site."""
    def gap(c, i):
        q = norm.cdf(c)[:, None]; a, b, v = o[i][:, None], nodes[i], w[i]
        r = cdf(quant(1 - q, mid, a, fam), mid, b, fam) + 1 - cdf(quant(q, mid, a, fam), mid, b, fam)
        return np.log(np.maximum((v * r).sum(1), 1e-300) / alpha)   # falls as c grows, close to linear
    B = len(o); lo, hi = np.full(B, .5), np.full(B, 12.); c0 = np.full(B, norm.ppf(1 - alpha / 2)); c = c0 + .1; act = np.arange(B); f0 = gap(c0, act)
    for _ in range(60):                                          # secant steps, halving the bracket when one leaves it
        f = gap(c[act], act); lo[act] = np.where(f > 0, c[act], lo[act]); hi[act] = np.where(f > 0, hi[act], c[act])
        with np.errstate(all="ignore"): new = c[act] - f * (c[act] - c0[act]) / (f - f0[act])
        bad = ~((new > lo[act]) & (new < hi[act])); new = np.where(bad, (lo[act] + hi[act]) / 2, new); done = abs(new - c[act]) < 1e-9
        c0[act], f0[act] = c[act], f; c[act] = new; act = act[~done]
        if not len(act): break
    return c
