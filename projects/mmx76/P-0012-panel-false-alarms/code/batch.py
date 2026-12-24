"""site_bct.Chart for many draws of local people at once. Written by AI (Claude). Same steps and the same P-0008 refits, done test by test
over all draws, so a panel of 204 is feasible. test_real.py checks it against Chart. One-sided p-values and signed z-scores are kept."""
import numpy as np
from scipy.special import ndtr, ndtri
from ebayes import eb_fit                       # P-0008
from refit import cdf, quant, refit             # P-0008
from site_bct import Chart, TINY



def picks(N, n, draws, new=20, seed=0, weight=None):
    """The rows panels.run_site draws: n local people and up to `new` others, `draws` times."""
    g, out = np.random.default_rng(seed), []
    for _ in range(draws):
        i = g.permutation(N)[:n + new] if weight is None else g.choice(N, n + new, p=weight / weight.sum())
        out.append(i)
    i = np.array(out); return i[:, :n], i[:, n:]


class Draws:
    """Everything one_draw needs, for several draws. local, new: (draws, n) and (draws, people), row numbers. pushes: sizes in SDs."""
    def __init__(self, chart, local, new, pushes=(3.,), leave_out=True):
        self.c, self.local, self.new, c = chart, local, new, chart
        D, n = local.shape; k, m = new.shape[1], c.x.shape[1]; self.kinds = [0.] + [t for s in pushes for t in (-s, s)]
        shape = (len(self.kinds), D, k, m)
        self.y, self.up, self.lo, self.zn = np.empty(shape), np.empty(shape), np.empty(shape), np.empty(shape)
        self.zl = np.empty((len(self.kinds), D, k, n, m)); self.left = np.empty((D, n, m)) if leave_out else None
        rest = np.array([np.delete(np.arange(n), i) for i in range(n)])
        for j in range(m):
            par = [np.asarray(a, float) for a in c.par[j]]; x = c.x[:, j]; half = c.half[j]; o = c.whole[j][None]
            pn, pl = tuple(a[new] for a in par), tuple(a[local] for a in par)
            z = ndtri(np.clip(cdf(x[new], pn, o, c.fam), TINY, 1 - TINY))
            for i, s in enumerate(self.kinds):
                self.y[i, :, :, j] = x[new] if s == 0 else quant(np.clip(ndtr(z + s), TINY, 1 - TINY), pn, o, c.fam)
            _, nodes, w = eb_fit(x[local], pl, c.fam, c.sd[j]); w = w[:, None]; no = nodes[:, None]; q = tuple(a[:, :, None] for a in pn)
            both = tuple(np.concatenate([np.repeat(b[:, None], k, 1), a[:, :, None]], 2).reshape(D * k, n + 1) for a, b in zip(pn, pl))
            for i in range(len(self.kinds)):
                y = self.y[i, :, :, j]
                self.up[i, :, :, j] = (w * (1 - cdf(np.maximum(y - half, 1e-9)[:, :, None], q, no, c.fam))).sum(-1)
                self.lo[i, :, :, j] = (w * cdf((y + half)[:, :, None], q, no, c.fam)).sum(-1)
                v = np.concatenate([np.repeat(x[local][:, None], k, 1), y[:, :, None]], 2).reshape(D * k, n + 1)
                off = refit(v, both, c.fam, 2, prior=c.sd[j])
                r = ndtri(np.clip(cdf(v, both, off[:, None], c.fam), TINY, 1 - TINY)).reshape(D, k, n + 1)
                self.zn[i, :, :, j], self.zl[i, :, :, :, j] = r[:, :, -1], r[:, :, :-1]
            if leave_out:
                v = x[local]; f = lambda a: a[:, rest].reshape(D * n, n - 1)
                _, nodes, w = eb_fit(f(v), tuple(f(a) for a in pl), c.fam, c.sd[j]); q = tuple(a.reshape(-1, 1) for a in pl); v = v.reshape(-1, 1)
                up = (w * (1 - cdf(np.maximum(v - half, 1e-9), q, nodes, c.fam))).sum(1); lo = (w * cdf(v + half, q, nodes, c.fam)).sum(1)
                self.left[:, :, j] = (-ndtri(np.clip(np.minimum(np.minimum(up, lo), .5), TINY, .5)) * np.where(up < lo, 1, -1)).reshape(D, n)


    def one(self, d, side=0):
        """Draw d as an adjustment for panels.one_draw. side: 0 two-sided, 1 high side only, -1 low side only (pushes then go that way)."""
        return One(self, d, side)

    def mixed(self, d, kind):
        """Two-sided p-values and |z| when test j of new person i was pushed as kind[i, j] says (0 none, else a row of kinds).
        Tests are adjusted one by one, so each keeps the value it has when it is pushed alone."""
        i, j = np.indices(kind.shape); t = lambda a: a[kind, d, i, j]
        return np.clip(2 * np.minimum(t(self.up), t(self.lo)), 0, 1), np.abs(t(self.zn)), np.abs(self.zl[kind[:, None], d, i[:, None], np.arange(self.zl.shape[3])[None, :, None], j[:, None]])


class One:
    def __init__(self, D, d, side):
        self.D, self.d, self.side, self.x = D, d, side, D.c.x

    def _kind(self, y):
        k = getattr(y, "kind", None); return 0 if k is None else k

    def pushed(self, new, s):
        i = self.D.kinds.index(float(abs(s) * self.side if self.side else s)); y = self.D.y[i, self.d].view(Tagged); y.kind = i; return y

    def p(self, y, new, local):
        i = self._kind(y); u, l = self.D.up[i, self.d], self.D.lo[i, self.d]
        return np.clip(u if self.side > 0 else l if self.side < 0 else 2 * np.minimum(u, l), 0, 1)

    def local_z(self, local):
        return self.D.left[self.d]

    def z(self, y, new, local):
        i = self._kind(y); f = np.abs if self.side == 0 else lambda a: a * self.side
        return f(self.D.zn[i, self.d]), f(self.D.zl[i, self.d])


class Tagged(np.ndarray):
    kind = None


def unadjusted(chart):
    """Two-sided p-values of everyone at a site with the chart as it comes, and z-scores after adjusting it to everyone there."""
    c, zero = chart, np.zeros((1, 4)); P, Z = np.empty(c.x.shape), np.empty(c.x.shape)
    for j in range(c.x.shape[1]):
        q = c.par[j]
        P[:, j] = 2 * np.minimum(1 - cdf(np.maximum(c.x[:, j] - c.half[j], 1e-9), q, zero, c.fam), cdf(c.x[:, j] + c.half[j], q, zero, c.fam))
        Z[:, j] = ndtri(np.clip(cdf(c.x[:, j], q, c.whole[j][None], c.fam), TINY, 1 - TINY))
    return np.clip(P, 0, 1), Z
