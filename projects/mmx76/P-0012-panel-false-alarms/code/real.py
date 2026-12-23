"""Reads the two real datasets and the fitted charts, and scores every person of one site quickly. Written by AI (Claude).
See ../PREREGISTRATION.md, sections 2 to 4. Folders are named on the command line of study.py, outside the repository.

`Fast` gives the same numbers as site_bct.Chart (test_code.py checks it), but solves all tests of a draw at once."""
import glob, os
import numpy as np, pandas as pd
from scipy.special import ndtr, ndtri, stdtr
from ebayes import eb_fit                       # P-0008
from fastll import Data                         # P-0008
from dist import bct_z, gg_cdf                  # P-0008
from refit import LIM, shift                    # P-0008
from site_bct import Chart, TINY

ROUNDS = ("2013-2014", "2015-2016", "2017-2018", "2021-2023")


# ---- blood tests: NHANES through P-0007's reader -------------------------------------------------------------------------

def blood_people():
    """Healthy adults with all 19 results and a sampling weight, one row each."""
    import nhanes_data as N                     # P-0007; NHANES_DIR names the folder
    out = []
    for c in ROUNDS:
        s = N.sample(c); d = N.healthy(N.read(c))[["SEQN", "RIDAGEYR"]]
        s = s.merge(d, on="SEQN", validate="1:1").rename(columns={v: k.replace(" ", "_") for k, v in N.ANALYTES.items()} | {"RIDAGEYR": "age", "SEQN": "id"})
        s = s[s.w > 0].dropna(); s["round"] = c; s["Total_bilirubin"] = s.Total_bilirubin.clip(lower=.1); out.append(s)   # amendment, item 2
    return pd.concat(out, ignore_index=True), [k.replace(" ", "_") for k in N.ANALYTES]


def step(v):
    """The recording step: the coarsest of the usual steps that at least 99% of the values are whole numbers of."""
    for s in (10, 5, 1, .5, .1, .05, .01, .005, .001):
        if np.isclose(v / s, np.round(v / s), rtol=0, atol=1e-3).mean() >= .99:
            return s
    return 0.


# ---- the fitted charts ---------------------------------------------------------------------------------------------------

def columns(fam):
    return ["mu", "sigma", "nu"] + (["tau"] if fam == "BCT" else [])


def load_part(folder, tests, fam, part):
    """Held-out people of one part: ids, values, chart parameters per test, and the spread between sites per test."""
    T = [pd.read_csv(f"{folder}/{t}.{fam}.{part}.csv") for t in tests]
    ids = T[0].id.to_numpy(); assert all((t.id.to_numpy() == ids).all() for t in T)
    y = np.stack([t.y.to_numpy() for t in T], 1); unit = np.array([t.unit.iloc[0] for t in T])
    # a tail parameter above a million is a normal tail in all but name, and too large for the likelihood's arithmetic
    par = [tuple(np.minimum(t[c].to_numpy(float), 1e6) for c in columns(fam)) for t in T]
    if "sd_mu" in T[0]:
        sd = np.array([[t.sd_mu.iloc[0], t.sd_sigma.iloc[0]] for t in T])
    else:                                       # blood: one typical difference between rounds, in SDs, shared by all tests
        a, b = np.mean([t.var_mu.iloc[0] for t in T]) ** .5, np.mean([t.var_sigma.iloc[0] for t in T]) ** .5
        sd = np.array([[a * t.sigma.mean(), b] for t in T])
    return ids, y, par, sd, unit


def reference_correlations(folder, tests, fam, part, weight=None):
    """Correlations between tests in the people the chart was built from, given age, sex and their own site.
    weight: a table of sampling weights by id, used within each round as the chart used them."""
    T = [pd.read_csv(f"{folder}/{t}.{fam}.{part}.z.csv") for t in tests]; ids = T[0].id.to_numpy()
    assert all((t.id.to_numpy() == ids).all() for t in T); z = np.stack([t.z.to_numpy() for t in T], 1)
    w = np.ones(len(z)) if weight is None else weight.loc[ids].to_numpy()
    C = np.cov(z.T, aweights=w); s = np.sqrt(np.diag(C))
    return C / s / s[:, None]


def cdf(y, par, off, fam):
    """P-0008's cdf(), with the same result from fewer evaluations of the t distribution."""
    q = shift(par, off)
    if fam == "GG":
        return gg_cdf(y, *q)
    mu, sg, nu, tau = q; b = 1 / (sg * np.maximum(np.abs(nu), 1e-9)); t = stdtr(tau, bct_z(y, mu, sg, nu))
    if stdtr(np.min(tau), -np.min(b)) < 1e-16:                       # the part cut off by values having to be positive is nil
        return t
    low = stdtr(tau, -b)
    return (t - np.where(nu > 0, low, 0)) / (1 - low)


def refit_rows(y, par, fam, prior, it=40):
    """P-0008's refit() for location and spread, when every row has its own prior (tests differ in how much sites differ).
    Damped Newton steps with numerical derivatives, as there. y: (rows, n). prior: (rows, 2)."""
    B = len(y); o = np.zeros((B, 4)); dat = Data(y, par, fam); f = dat.ll(o, prior); h = 1e-3; lam = np.full(B, 1e-3); act = np.ones(B, bool)
    E = np.eye(4) * h
    for _ in range(it):
        i = np.flatnonzero(act)
        if not len(i):
            break
        sub, oo, pr, f0 = dat.take(i), o[i], prior[i], f[i]; F = lambda d: sub.ll(oo + d, pr)
        up, dn = [F(E[a]) for a in (0, 1)], [F(-E[a]) for a in (0, 1)]
        g = np.stack([(up[a] - dn[a]) / (2 * h) for a in (0, 1)], 1); H = np.empty((len(i), 2, 2))
        for a in (0, 1):
            H[:, a, a] = (up[a] + dn[a] - 2 * f0) / h ** 2
        H[:, 0, 1] = H[:, 1, 0] = (F(E[1] + E[0]) - up[1] - up[0] + 2 * f0 - dn[1] - dn[0] + F(-E[1] - E[0])) / (2 * h * h)
        w, V = np.linalg.eigh(-np.nan_to_num(H)); w = np.maximum(np.abs(w), 1e-2) + lam[i][:, None] * np.abs(w).max(1, keepdims=True)
        st = np.clip(np.einsum("nij,nj,nkj,nk->ni", V, 1 / w, V, g), -1, 1)
        new = oo.copy(); new[:, :2] += st; new = np.clip(new, -LIM, LIM); fn = sub.ll(new, pr); ok = fn >= f0 - 1e-10
        o[i[ok]] = new[ok]; f[i[ok]] = fn[ok]; lam[i] = np.where(ok, lam[i] * .2, lam[i] * 8 + 1e-3)
        act[i[(ok & (np.abs(fn - f0) < 1e-7) & (np.abs(st).max(1) < 1e-4)) | (lam[i] > 1e8)]] = False
    return o


# ---- scoring ---------------------------------------------------------------------------------------------------------------

class Fast(Chart):
    """One site. Every method below takes a list of value tables (people, tests), one per push."""
    def offsets(self, locals_):
        """The chart adjusted to each set of local people (draws, n): per draw, plausible offsets (tests, 49, 4) and weights."""
        L = np.asarray(locals_); N, W = [], []
        for j in range(self.x.shape[1]):
            _, n, w = eb_fit(self.x[L, j], tuple(np.asarray(a, float)[L] for a in self.par[j]), self.fam, self.sd[j]); N.append(n); W.append(w)
        N, W = np.stack(N, 1), np.stack(W, 1)
        return [(N[d], W[d]) for d in range(len(L))]

    def left_out(self, locals_):
        """Signed z of each local person when the chart is adjusted with the others: (draws, n, tests)."""
        L = np.asarray(locals_); D, n = L.shape; out = np.empty((D, n, self.x.shape[1]))
        rest = np.stack([np.delete(L, i, 1) for i in range(n)], 1).reshape(D * n, n - 1); own = L.ravel()
        for j in range(self.x.shape[1]):
            q = [np.asarray(a, float) for a in self.par[j]]; v = self.x[own, j][:, None]
            _, o, w = eb_fit(self.x[rest, j], tuple(a[rest] for a in q), self.fam, self.sd[j]); q = tuple(a[own][:, None] for a in q)
            up = (w * (1 - cdf(np.maximum(v - self.half[j], 1e-9), q, o, self.fam))).sum(1); lo = (w * cdf(v + self.half[j], q, o, self.fam)).sum(1)
            out[:, :, j] = (-ndtri(np.clip(np.minimum(np.minimum(up, lo), .5), TINY, .5)) * np.where(up < lo, 1, -1)).reshape(D, n)
        return out

    def tails(self, y, new, off):
        """P(as high or higher) and P(as low or lower) for each value."""
        up, lo = np.empty(y.shape), np.empty(y.shape)
        for j in range(y.shape[1]):
            q = tuple(np.asarray(a, float)[new][:, None] for a in self.par[j]); o, w = off[0][j][None], off[1][j]
            up[:, j] = (1 - cdf(np.maximum(y[:, [j]] - self.half[j], 1e-9), q, o, self.fam)) @ w
            lo[:, j] = cdf(y[:, [j]] + self.half[j], q, o, self.fam) @ w
        return np.clip(up, 0, 1), np.clip(lo, 0, 1)

    def signed(self, Y, new, local, chunk=20_000):
        """Full conformal, signed: z of each new person (push, people, tests) and of the local people (push, people, n, tests)."""
        K, Pn, m, n = len(Y), len(new), self.x.shape[1], len(local)
        A = np.array([np.stack([np.asarray(a, float) for a in p]) for p in self.par])                    # (tests, parameters, people)
        k, i, j = (a.ravel() for a in np.meshgrid(range(K), range(Pn), range(m), indexing="ij")); out = np.empty((len(k), n + 1))
        for a in range(0, len(k), chunk):
            s = slice(a, a + chunk); ii, jj = i[s], j[s]
            v = np.concatenate([self.x[local][:, jj].T, np.stack(Y)[k[s], ii, jj][:, None]], 1)
            who = np.concatenate([np.repeat(np.asarray(local)[None], len(ii), 0), np.asarray(new)[ii][:, None]], 1)
            q = tuple(A[jj[:, None], c, who] for c in range(A.shape[1]))
            o = refit_rows(v, q, self.fam, self.sd[jj]); out[s] = ndtri(np.clip(cdf(v, q, o[:, None], self.fam), TINY, 1 - TINY))
        out = out.reshape(K, Pn, m, n + 1)
        return out[..., -1], np.moveaxis(out[..., :-1], 3, 2)

    def adjusted(self):
        """Everyone's signed z-score when the chart is adjusted to the whole site."""
        out = np.empty(self.x.shape)
        for j in range(out.shape[1]):
            out[:, j] = ndtri(np.clip(cdf(self.x[:, j], self.par[j], self.whole[j][None], self.fam), TINY, 1 - TINY))
        return out

    def unadjusted(self):
        """Two-sided p-values from the chart as borrowed, with no adjustment to the site."""
        out = np.empty(self.x.shape); o = np.zeros((1, 4))
        for j in range(out.shape[1]):
            up = 1 - cdf(np.maximum(self.x[:, j] - self.half[j], 1e-9), self.par[j], o, self.fam)
            out[:, j] = 2 * np.minimum(up, cdf(self.x[:, j] + self.half[j], self.par[j], o, self.fam))
        return np.clip(out, 0, 1)


class Scored:
    """One draw of local and new people with everything scored once, in the form panels.one_draw asks for.
    side: 'both', or 'high' and 'low' for one-sided flags, where every push goes that way."""
    def __init__(self, chart, new, local, off, lz=None, sizes=(3.,)):
        self.x, self.new, self.local, self.side = chart.x, new, local, "both"
        self.push = [0.] + [d * s for s in sizes for d in (-1, 1)]
        self.Y = [chart.x[new]] + [chart.pushed(new, s) for s in self.push[1:]]
        self.tail = [chart.tails(y, new, off) for y in self.Y]
        self.zn, self.zl = chart.signed(self.Y, new, local); self.lz = lz

    def pushed(self, new, s):
        return self.Y[self.push.index(abs(s) if self.side == "high" else -abs(s) if self.side == "low" else s)]

    def _k(self, y):
        return next((k for k, a in enumerate(self.Y) if a is y), 0)

    def p(self, y, new, local):
        up, lo = self.tail[self._k(y)]
        return up if self.side == "high" else lo if self.side == "low" else np.minimum(2 * np.minimum(up, lo), 1)

    def z(self, y, new, local):
        k = self._k(y); a, b = self.zn[k], self.zl[k]
        return (a, b) if self.side == "high" else (-a, -b) if self.side == "low" else (np.abs(a), np.abs(b))

    def local_z(self, local):
        return self.lz
