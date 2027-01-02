"""Three ways to check a borrowed cut-off, worked out exactly: one patient at a time, a few scheduled looks, a fixed number.

p0 is the promised rate and p1 the rate that is clearly short of it (misses among people with TB, or flags among people without).
Every check ends in one of two calls: "short" (the promise is broken) or "close" (the rate is shown to be under p1).
"""
from functools import lru_cache

import numpy as np
from scipy.stats import binom

WIN = 20  # money that wins the bet: 1 / 5%


def steps(p0, p1):
    "log of what the clinic's money is multiplied by after a miss, and after a catch"
    return np.log(p1 / p0), np.log((1 - p1) / (1 - p0))


def one_by_one(p, p0, p1, win=WIN, nmax=3000):
    "exact law of the bet when the true rate is p: chance of each call and the number of patients used"
    up, down = steps(p0, p1)
    k = np.arange(nmax + 2)
    law = np.zeros(nmax + 2); law[0] = 1
    short, close = np.zeros(nmax + 1), np.zeros(nmax + 1)
    for n in range(1, nmax + 1):
        law[1:] = law[1:] * (1 - p) + law[:-1] * p; law[0] *= 1 - p
        money = k * up + (n - k) * down
        hi, lo = money >= np.log(win) - 1e-9, money <= -np.log(win) + 1e-9
        short[n], close[n] = law[hi].sum(), law[lo].sum()
        law[hi | lo] = 0
    return short, close


def summary(short, close):
    stop, n = short + close, np.arange(len(short))
    cdf = stop.cumsum()
    q = lambda a: int(np.argmax(cdf >= a)) if cdf[-1] >= a else None
    return dict(short=short.sum(), close=close.sum(), mean=(n * stop).sum() / stop.sum(), median=q(.5), p90=q(.9))


@lru_cache
def fixed(p0, p1, err=.05):
    "smallest n, and the number of misses that means short, with both error rates at most err"
    n = np.arange(1, 1500)
    c = binom.isf(err, n, p0).astype(int) + 1        # short when misses >= c
    ok = (binom.sf(c - 1, n, p0) <= err) & (binom.cdf(c - 1, n, p1) <= err)
    i = np.argmax(ok)
    return int(n[i]), int(c[i])


def looks_law(p, bounds, sizes):
    "chance of each call at each look; bounds are (short when misses >= hi, close when misses <= lo)"
    law, prev, out = np.array([1.]), 0, []
    for (hi, lo), n in zip(bounds, sizes):
        law = np.convolve(law, binom.pmf(np.arange(n - prev + 1), n - prev, p)); prev = n
        k = np.arange(len(law)); a, b = k >= hi, k <= lo
        out.append((law[a].sum(), law[b].sum())); law = np.where(a | b, 0, law)
    return np.array(out)


@lru_cache
def looks(p0, p1, k=4, err=.05):
    "k equally spaced looks, the same nominal level at each: the design with the smallest average size and both error rates at most err"
    best = None
    n = fixed(p0, p1, err)[0]
    for top in range(n - n % k, 2 * n, k):
        sizes = [top * (j + 1) // k for j in range(k)]
        for level in np.arange(.04, .015, -.0005):
            b = [(int(binom.isf(level, n, p0)) + 1, int(binom.ppf(level, n, p1)) - 1) for n in sizes]
            mid = (b[-1][0] + b[-1][1] + 1) // 2 if b[-1][0] - b[-1][1] > 1 else b[-1][0]
            b[-1] = (mid, mid - 1)                   # the last look always makes a call
            if any(h <= l for h, l in b): continue
            L0, L1 = looks_law(p0, b, sizes), looks_law(p1, b, sizes)
            if L0[:, 0].sum() <= err and L1[:, 1].sum() <= err:
                m = ((L0 + L1).sum(1) * np.array(sizes)).sum() / 2
                if best is None or m < best[0]: best = (m, sizes, b, level)
    return best[1:]


if __name__ == "__main__":
    for name, p0, p1 in (("misses: 10% promised, 20% clearly short", .10, .20), ("false alarms: 30% promised, 40% clearly short", .30, .40)):
        n, c = fixed(p0, p1); sizes, b, level = looks(p0, p1)
        print(name); print(f"  fixed: {n} patients, short at {c} or more"); print(f"  looks at {sizes}, short at {[x[0] for x in b]} or more, close at {[x[1] for x in b]} or fewer")
        for p in sorted({p0 / 2, p0, (p0 + p1) / 2, p1, 1.5 * p1 if p1 < .3 else .5}):
            s = summary(*one_by_one(p, p0, p1)); L = looks_law(p, b, sizes); m = (L.sum(1) * np.array(sizes)).sum()
            print(f"  true {p:.2f} | one by one: short {s['short']:.3f} close {s['close']:.3f} mean {s['mean']:.0f} median {s['median']} p90 {s['p90']}"
                  f" | looks: short {L[:, 0].sum():.3f} mean {m:.0f} | fixed: short {binom.sf(c - 1, n, p):.3f}")
