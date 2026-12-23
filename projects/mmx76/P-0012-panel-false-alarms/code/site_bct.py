"""Adjusts a real chart (BCT or GG) to a site by empirical Bayes, for panels.py. Written by AI (Claude).
See ../PREREGISTRATION.md, section 3. Uses the tested refits of P-0008: put its code folder on the path first."""
import numpy as np
from scipy.special import ndtr, ndtri
from ebayes import eb_fit                       # P-0008
from refit import cdf, quant, refit             # P-0008

TINY = 1e-15


class Chart:
    """One site. y: (people, tests). par: one tuple per test with the chart's parameters for each person.
    sd: (tests, 2), the chart's spread between sites in log location and log scale. half: half the recording step."""
    def __init__(self, y, par, sd, fam, half=0.):
        self.x, self.par, self.sd, self.fam = np.asarray(y, float), par, np.maximum(np.asarray(sd, float), 1e-4), fam
        self.half = np.broadcast_to(half, self.x.shape[1])
        self.whole = np.array([refit(self.x[:, j][None], self._par(j, slice(None), 1), fam, 2, prior=self.sd[j])[0]
                               for j in range(self.x.shape[1])])

    def _par(self, j, rows, copies):
        return tuple(np.broadcast_to(np.asarray(q, float)[rows], (copies, len(np.asarray(q)[rows]))) for q in self.par[j])

    def pushed(self, new, s):
        """Every test moved by s SDs on the chart's z-scale, the chart being adjusted to everyone at the site."""
        out = np.empty((len(new), self.x.shape[1]))
        for j in range(out.shape[1]):
            q = tuple(np.asarray(a, float)[new] for a in self.par[j]); o = self.whole[j][None]
            z = ndtri(np.clip(cdf(self.x[new, j], q, o, self.fam), TINY, 1 - TINY)) + s
            out[:, j] = quant(np.clip(ndtr(z), TINY, 1 - TINY), q, o, self.fam)
        return out

    def p(self, y, new, local):
        """Twice the smaller of P(a value as high or higher) and P(as low or lower), averaged over what is unknown about
        the site. A recorded value stands for half a step either side of it."""
        out = np.empty(y.shape)
        for j in range(y.shape[1]):
            _, nodes, w = eb_fit(self.x[local, j][None], self._par(j, local, 1), self.fam, self.sd[j])
            q = tuple(np.asarray(a, float)[new][:, None] for a in self.par[j])
            up = 1 - cdf(np.maximum(y[:, [j]] - self.half[j], 1e-9), q, nodes[0][None], self.fam)
            lo = cdf(y[:, [j]] + self.half[j], q, nodes[0][None], self.fam)
            out[:, j] = 2 * np.minimum((w[0] * up).sum(1), (w[0] * lo).sum(1))
        return np.clip(out, 0, 1)

    def local_z(self, local):
        """Signed z-score of each local person when the chart is adjusted with the others. (n, tests)"""
        n, m = len(local), self.x.shape[1]; out = np.empty((n, m))
        rest = np.array([np.delete(np.arange(n), i) for i in range(n)])
        for j in range(m):
            v = self.x[local, j]; q = tuple(np.asarray(a, float)[local] for a in self.par[j])
            _, nodes, w = eb_fit(v[rest], tuple(a[rest] for a in q), self.fam, self.sd[j])
            up = (w * (1 - cdf(np.maximum(v[:, None] - self.half[j], 1e-9), tuple(a[:, None] for a in q), nodes, self.fam))).sum(1)
            lo = (w * cdf(v[:, None] + self.half[j], tuple(a[:, None] for a in q), nodes, self.fam)).sum(1)
            out[:, j] = -ndtri(np.clip(np.minimum(np.minimum(up, lo), .5), TINY, .5)) * np.where(up < lo, 1, -1)
        return out

    def z(self, y, new, local):
        """Full conformal: each new person joins the local people before the chart is adjusted."""
        P, n, m = len(new), len(local), y.shape[1]
        zn, zl = np.empty((P, m)), np.empty((P, n, m))
        for j in range(m):
            v = np.concatenate([np.repeat(self.x[local, j][None], P, 0), y[:, [j]]], 1)
            q = tuple(np.stack([np.append(np.asarray(a, float)[local], np.asarray(a, float)[i]) for i in new]) for a in self.par[j])
            o = refit(v, q, self.fam, 2, prior=self.sd[j])
            r = np.abs(ndtri(np.clip(cdf(v, q, o[:, None], self.fam), TINY, 1 - TINY)))
            zn[:, j], zl[:, :, j] = r[:, -1], r[:, :-1]
        return zn, zl
