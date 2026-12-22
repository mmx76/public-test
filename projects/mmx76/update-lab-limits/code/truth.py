"""Known distributions, and the exact share of people outside an interval. Written by AI (Claude)."""
import numpy as np
from scipy.optimize import brentq
from scipy.special import gammainc, gammaincinv
from scipy.stats import norm

Z = norm.ppf(0.975)


class Normal:
    """Healthy people are normal with this shift and spread. The borrowed interval is right at shift 0, spread 1."""
    start = (-Z, Z)
    step_sd = 1.0                  # width of the borrowed interval / 3.92

    def draw(self, rng, n, shift=0.0, spread=1.0):
        y = shift + spread * rng.standard_normal(n)
        return y, y, y

    def outside(self, c, shift=0.0, spread=1.0):
        c = np.asarray(c)
        return norm.cdf((c[..., 0] - shift) / spread), norm.sf((c[..., 1] - shift) / spread)


class Weighted:
    """A survey cycle's weighted sample, taken as the whole population. Outside means strictly outside."""
    def __init__(self, y, w):
        o = np.argsort(y, kind="stable")
        self.y, self.w = np.asarray(y, float)[o], np.asarray(w, float)[o] / np.sum(w)
        self.cum = np.concatenate([[0.0], np.cumsum(self.w)])

    def quantile(self, p):
        """Smallest measured value at which the cumulative weight reaches p."""
        return self.y[min(np.searchsorted(self.cum[1:], p - 1e-12), len(self.y) - 1)]

    def draw(self, rng, n):
        y = rng.choice(self.y, n, p=self.w)
        return y, y, y

    def outside(self, c):
        c = np.asarray(c)
        return self.cum[np.searchsorted(self.y, c[..., 0], "left")], \
            1 - self.cum[np.searchsorted(self.y, c[..., 1], "right")]


# ---- made-up healthy people with age and sex -------------------------------------------------------
class NormalNoise:
    cdf, ppf = staticmethod(norm.cdf), staticmethod(norm.ppf)


class SkewedNoise:
    """Gamma with shape 4, moved and scaled to mean 0 and SD 1. Its skewness is 1."""
    @staticmethod
    def cdf(e):
        return gammainc(4.0, np.maximum(4.0 + 2.0 * np.asarray(e), 0.0))

    @staticmethod
    def ppf(p):
        return (gammaincinv(4.0, p) - 4.0) / 2.0


NOISE = {"normal": NormalNoise, "skewed": SkewedNoise}


class AgeSex:
    """Mean and SD are straight lines in age, so every percentile is too, and quantile regression has the right form.
    The borrowed limits are the exact 2.5% and 97.5% lines: what a very large source sample would give."""
    ages = np.linspace(20, 80, 61)
    start = (0.0, 0.0)

    def __init__(self, noise, slope=0.2):
        self.noise, self.site_slope = NOISE[noise], slope
        self.q = self.noise.ppf(np.array([0.025, 0.975]))
        w = np.ones(len(self.ages)); w[[0, -1]] = 0.5
        self.gx = np.tile(self.ages, 2); self.gs = np.repeat([0.0, 1.0], len(self.ages))
        self.gw = np.tile(w, 2) / (2 * w.sum())
        lo, hi = self.borrowed(self.gx, self.gs)
        self.step_sd = float(self.gw @ (hi - lo)) / (2 * Z)

    @staticmethod
    def mean(age, sex, slope=0.2):
        return 100 + slope * (np.asarray(age) - 50) + 3 * np.asarray(sex)

    @staticmethod
    def sd(age):
        return 10 + 0.05 * (np.asarray(age) - 50)

    def borrowed(self, age, sex):
        m, s = self.mean(age, sex), self.sd(age)
        return m + s * self.q[0], m + s * self.q[1]

    def draw(self, rng, n, shift=0.0, spread=1.0, unwell=0.0, full=False):
        """shift is the same amount for everyone. unwell moves a person up by that many SD for their age."""
        age, sex = rng.uniform(20, 80, n), rng.integers(0, 2, n)
        e = self.noise.ppf(rng.random(n))
        y = self.mean(age, sex, self.site_slope) + shift + self.sd(age) * (unwell + spread * e)
        L, U = self.borrowed(age, sex)
        out = (y - L, y - U, (y - L) / (U - L))
        return out + (age, sex, y) if full else out

    def outside_xy(self, low, high, shift=0.0, spread=1.0, unwell=0.0, where=None):
        """Exact shares below and above limits given on the age and sex grid (last axis)."""
        m, s = self.mean(self.gx, self.gs, self.site_slope) + shift, self.sd(self.gx)
        w = self.gw if where is None else np.where(where, self.gw, 0) / self.gw[where].sum()
        p = [self.noise.cdf(((x - m) / s - unwell) / spread) for x in (low, high)]
        # where fitted limits cross, everyone is outside, and nobody is counted twice
        return p[0] @ w, np.minimum(1 - p[1], 1 - p[0]) @ w

    def table(self, shift=0.0, spread=1.0, unwell=0.0, reach=100.0, size=4001):
        """The shares as functions of the two corrections, for fast lookup."""
        c = np.linspace(-reach, reach, size)
        L, U = self.borrowed(self.gx, self.gs)
        lo, hi = self.outside_xy(c[:, None] + L, c[:, None] + U, shift, spread, unwell)
        return lambda x: (np.interp(np.asarray(x)[..., 0], c, lo), np.interp(np.asarray(x)[..., 1], c, hi))


def size_of_change(rate, kind, truth):
    """Shift or spread that takes the correct interval from 5% to this total rate."""
    if isinstance(truth, Normal):
        f = lambda s: sum(truth.outside(truth.start, **{kind: s}))
        top = 5.0
    else:
        f = lambda s: sum(truth.outside_xy(*truth.borrowed(truth.gx, truth.gs), **{kind: s}))
        top = 60.0 if kind == "shift" else 5.0
    return brentq(lambda s: f(s) - rate, 0.0 if kind == "shift" else 1.0, top)
