"""The bet on a promised error rate, worked out exactly. p0 is the promise, p1 is clearly worse. Calls: "short" or "close"."""
import numpy as np
from scipy.stats import beta, binom

WIN = 20                                                   # money that ends the bet: 1 / 5%
MISSED, FLAGGED = (.10, .20), (.20, .30)                   # bad scans missed; good scans flagged


def money(k, n, p0, p1):
    "the money after n scans with k errors: an e-value against the promise"
    return (p1 / p0) ** k * ((1 - p1) / (1 - p0)) ** (n - k)


def call(m):
    return "short" if m >= WIN * (1 - 1e-9) else "close" if m <= (1 + 1e-9) / WIN else "unclear"


def interval(k, n, level=.95):
    a = (1 - level) / 2
    return float(beta.ppf(a, k, n - k + 1)) if k else 0., float(beta.isf(a, k + 1, n - k)) if k < n else 1.


def end_points(errors, p0, p1):
    "errors: one row per order, 1 is an error. Returns the call in each order and the scan that ended the bet (0 if none did)"
    e = np.atleast_2d(errors); k = e.cumsum(1); n = np.arange(1, e.shape[1] + 1)
    log = k * np.log(p1 / p0) + (n - k) * np.log((1 - p1) / (1 - p0))
    hit = abs(log) >= np.log(WIN) - 1e-9; end = np.where(hit.any(1), hit.argmax(1) + 1, 0)
    side = np.sign(log[np.arange(len(e)), np.maximum(end, 1) - 1]) * (end > 0)
    return np.where(side > 0, "short", np.where(side < 0, "close", "unclear")), end


def law(p, n, p0, p1):
    "exact chance of each call at scan 1, 2, ..., n when the true rate is p, looking after every scan"
    up, down = np.log(p1 / p0), np.log((1 - p1) / (1 - p0)); k = np.arange(n + 2); f = np.zeros(n + 2); f[0] = 1
    short, close = np.zeros(n + 1), np.zeros(n + 1)
    for i in range(1, n + 1):
        f[1:] = f[1:] * (1 - p) + f[:-1] * p; f[0] *= 1 - p
        m = k * up + (i - k) * down; hi, lo = m >= np.log(WIN) - 1e-9, m <= -np.log(WIN) + 1e-9
        short[i], close[i] = f[hi].sum(), f[lo].sum(); f[hi | lo] = 0
    return short, close


def whole(p, n, p0, p1):
    "chance of each call from the money after all n scans, which doesn't depend on their order"
    c = np.array([call(money(k, n, p0, p1)) for k in range(n + 1)]); f = binom.pmf(np.arange(n + 1), n, p)
    return {x: float(f[c == x].sum()) for x in ("close", "unclear", "short")}


def lines(n, p0, p1):
    "most errors that still mean close enough, and fewest that mean short"
    c = [call(money(k, n, p0, p1)) for k in range(n + 1)]
    return max(k for k in range(n + 1) if c[k] == "close"), c.index("short")
