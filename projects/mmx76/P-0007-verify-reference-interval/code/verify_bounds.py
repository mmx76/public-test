"""Exact sample-size bounds and operating characteristics for verifying a reference interval.

Every number here comes from the binomial distribution; no data are read.
X = 1 when a healthy person falls outside the interval. p0 = 0.05 is a correct transfer.
"""
import numpy as np
from scipy.special import betaln
from scipy.stats import binom

P0, ALPHA = 0.05, 0.05


def kl(p, q):
    """Kullback-Leibler divergence between Bernoulli(p) and Bernoulli(q)."""
    p = float(p)
    a = 0.0 if p == 0 else p * np.log(p / q)
    b = 0.0 if p == 1 else (1 - p) * np.log((1 - p) / (1 - q))
    return a + b


# ---------------------------------------------------------------- fixed sample size
def np_power(n, p1, p0=P0, alpha=ALPHA):
    """Power of the most powerful (randomized) level-alpha test of p0 against p1."""
    k = np.arange(n + 1)
    if p1 > p0:
        c = k[binom.sf(k, n, p0) <= alpha][0]           # reject for X > c
        size, power = binom.sf(c, n, p0), binom.sf(c, n, p1)
    else:
        c = k[binom.cdf(k, n, p0) > alpha][0]           # reject for X < c
        size, power = binom.cdf(c - 1, n, p0), binom.cdf(c - 1, n, p1)
    return power + (alpha - size) / binom.pmf(c, n, p0) * binom.pmf(c, n, p1)


def exact_power(n, p1, p0=P0, alpha=ALPHA):
    """The same test without randomization (what a laboratory would run)."""
    k = np.arange(n + 1)
    if p1 > p0:
        return binom.sf(k[binom.sf(k, n, p0) <= alpha][0], n, p1)
    c = k[binom.cdf(k, n, p0) > alpha][0]
    return binom.cdf(c - 1, n, p1) if c > 0 else 0.0


def umpu(n, p0=P0, alpha=ALPHA):
    """Uniformly most powerful unbiased two-sided test: (c1, c2, g1, g2)."""
    k = np.arange(n + 1)
    f = binom.pmf(k, n, p0)
    F, M = np.cumsum(f), np.cumsum(k * f)
    m = n * p0
    c1s = k[F <= alpha + f]                             # candidate lower cut-offs
    for c1 in c1s:
        lo, mlo = (F[c1 - 1], M[c1 - 1]) if c1 > 0 else (0.0, 0.0)
        for c2 in range(max(c1 + 1, int(m)), n + 1):
            hi, mhi = 1 - F[c2], m - M[c2]
            if lo + hi > alpha + 1e-12:
                continue
            A = np.array([[f[c1], f[c2]], [c1 * f[c1], c2 * f[c2]]])
            g = np.linalg.solve(A, [alpha - lo - hi, alpha * m - mlo - mhi])
            if (g > -1e-9).all() and (g < 1 + 1e-9).all():
                return int(c1), int(c2), float(g[0]), float(g[1])
            if hi < 1e-9:
                break
    raise ValueError(f"no UMPU test found for n={n}")


def umpu_power(n, p1, p0=P0, alpha=ALPHA):
    c1, c2, g1, g2 = umpu(n, p0, alpha)
    return (binom.cdf(c1 - 1, n, p1) + binom.sf(c2, n, p1)
            + g1 * binom.pmf(c1, n, p1) + g2 * binom.pmf(c2, n, p1))


def first_n(power, target, start=1, stop=20000):
    """Smallest n with power(n) >= target; power must be nondecreasing in n."""
    lo, hi = start, start
    while power(hi) < target:
        lo, hi = hi, hi * 2
        if hi > stop:
            return None
    while hi - lo > 1:
        mid = (lo + hi) // 2
        lo, hi = (lo, mid) if power(mid) >= target else (mid, hi)
    return lo if power(lo) >= target else hi


def exact_range(p1, target, p0=P0, alpha=ALPHA, look=1.6):
    """First n at which the non-randomized test reaches target, and the n from which it stays there."""
    n0 = first_n(lambda n: np_power(n, p1, p0, alpha), target)
    ns = np.arange(n0, int(n0 * look) + 60)
    ok = np.array([exact_power(n, p1, p0, alpha) >= target for n in ns])
    return int(ns[ok][0]), int(ns[np.where(~ok)[0][-1] + 1]) if (~ok).any() else int(ns[0])


# ---------------------------------------------------------------- sequential floors
def bin_kl(a, b):
    return kl(a, b)


def wald_floor(p1, beta, p0=P0, alpha=ALPHA):
    """Lower bounds on E[N] at p1 and at p0 for any test with these two error rates."""
    return bin_kl(1 - beta, alpha) / kl(p1, p0), bin_kl(alpha, 1 - beta) / kl(p0, p1)


def power_one_floor(p1, p0=P0, alpha=ALPHA):
    """Lower bound on E[N] at p1 for any level-alpha test that is certain to reject at p1."""
    return np.log(1 / alpha) / kl(p1, p0)


# ---------------------------------------------------------------- exact sequential calculation
def walk(p, low, high, nmax):
    """Exact law of a sequential count rule.

    low[n], high[n]: stop 'low' if S_n <= low[n], 'high' if S_n >= high[n], n = 1..nmax.
    Returns P(stop high at n), P(stop low at n) as arrays indexed by n (0..nmax).
    """
    hi_n, lo_n = np.zeros(nmax + 1), np.zeros(nmax + 1)
    smax = int(max(high[1:].max(), 1)) + 1
    f = np.zeros(smax + 2)
    f[0] = 1.0
    for n in range(1, nmax + 1):
        g = f * (1 - p)
        g[1:] += f[:-1] * p
        h, l = int(high[n]), int(low[n])
        if h < g.size:
            hi_n[n] = g[h:].sum()
            g[h:] = 0
        if l >= 0:
            lo_n[n] = g[:l + 1].sum()
            g[:l + 1] = 0
        f = g
    return hi_n, lo_n


def summary(hi_n, lo_n):
    n = np.arange(hi_n.size)
    left = 1 - hi_n.sum() - lo_n.sum()
    stop = hi_n + lo_n
    cdf = np.cumsum(stop)
    q = lambda u: int(n[cdf >= u][0]) if cdf[-1] >= u else None
    return dict(p_high=hi_n.sum(), p_low=lo_n.sum(), p_open=left,
                mean=(n * stop).sum() + left * n[-1], median=q(.5), p80=q(.8))


def sprt_bounds(p1, beta, nmax, p0=P0, alpha=ALPHA):
    """Wald's sequential probability ratio test, with his approximate limits."""
    A, B = np.log((1 - beta) / alpha), np.log(beta / (1 - alpha))
    u, d = np.log(p1 / p0), np.log((1 - p1) / (1 - p0))
    n = np.arange(nmax + 1)
    if p1 > p0:
        high = np.ceil((A - n * d) / (u - d) - 1e-12)
        low = np.floor((B - n * d) / (u - d) + 1e-12)
        return low, high, "high"
    low = np.floor((A - n * d) / (u - d) + 1e-12)       # few outside: evidence for p1 < p0
    high = np.ceil((B - n * d) / (u - d) - 1e-12)
    return low, high, "low"


def log_e(s, n, p0, a, b):
    """Log e-value against Bernoulli(p0): average likelihood ratio over a Beta(a, b) alternative."""
    return betaln(a + s, b + n - s) - betaln(a, b) - s * np.log(p0) - (n - s) * np.log(1 - p0)


def mixture_bounds(nmax, a, b, p0=P0, alpha=ALPHA):
    """Counts at which the beta-mixture e-value reaches 1/alpha."""
    low, high = np.full(nmax + 1, -1.0), np.full(nmax + 1, np.inf)
    thr = np.log(1 / alpha)
    for n in range(1, nmax + 1):
        s = np.arange(n + 1)
        ok = log_e(s, n, p0, a, b) >= thr
        h, l = s[ok & (s > n * p0)], s[ok & (s < n * p0)]
        if h.size:
            high[n] = h[0]
        if l.size:
            low[n] = l[-1]
    high[np.isinf(high)] = nmax + 5
    return low, high


# ---------------------------------------------------------------- the 20-person rule
def clsi(p, steps=2):
    """Rejection probability and average number of people, as Ozarda et al. (2019) describe the rule."""
    d = binom(20, p)
    if steps == 1:
        return d.sf(2), 20.0
    again = d.pmf(3) + d.pmf(4)
    return d.sf(4) + again * d.sf(2), 20 + 20 * again


def sprt_exact(p1, beta, p0=P0, alpha=ALPHA, grid=12):
    """Sequential probability ratio test whose exact error rates are at most alpha and beta.

    Searches limits near Wald's and keeps the pair with the smallest E[N at p0] + E[N at p1].
    """
    nmax = int(12 * max(wald_floor(p1, beta, p0, alpha))) + 100
    n = np.arange(nmax + 1)
    u, d = np.log(p1 / p0), np.log((1 - p1) / (1 - p0))
    A0, B0 = np.log((1 - beta) / alpha), np.log(beta / (1 - alpha))
    best = None
    for A in np.linspace(A0 - .5, np.log(1 / alpha), grid):
        for B in np.linspace(B0 - .1, B0 + .5, grid):
            if p1 > p0:
                low, high = np.floor((B - n * d) / (u - d) + 1e-12), np.ceil((A - n * d) / (u - d) - 1e-12)
            else:
                low, high = np.floor((A - n * d) / (u - d) + 1e-12), np.ceil((B - n * d) / (u - d) - 1e-12)
            r0, r1 = summary(*walk(p0, low, high, nmax)), summary(*walk(p1, low, high, nmax))
            key = "p_high" if p1 > p0 else "p_low"
            if r0[key] <= alpha and r1[key] >= 1 - beta:
                if best is None or r0["mean"] + r1["mean"] < best[0]:
                    best = (r0["mean"] + r1["mean"], r1["mean"], r0["mean"], r0[key], r1[key])
    return best[1:]


def any_rate_bounds(nmax, a=1, b=19, p0=P0, limit=0.10, alpha=ALPHA):
    """The any-rate procedure: stop when the rate is shown to differ from p0, or to be below limit."""
    low5, high5 = mixture_bounds(nmax, a, b, p0, alpha)
    lowL, _ = mixture_bounds(nmax, a, b, limit, alpha)
    return low5, high5, lowL
