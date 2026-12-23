"""One real stream in order of scan date (section 6.2). Written by AI (Claude).

Takes arrays that are already built: each person's hospital, scan date, id, age and sex, and the measures (people
by measures). The starting interval comes from the first half of Guy's people by scan date. Reads no file by itself.
"""
import numpy as np
import learn

SEED, BLOCK = 20261223, 20


def scan_order(hospital, date, person, first="Guys", second="HH"):
    """Everyone at the first hospital by date, then the second. Equal dates go by id."""
    o = np.lexsort((person, date))
    return np.concatenate([o[hospital[o] == first], o[hospital[o] == second]])


def starting_interval(y, age, sex, order, n_guys):
    """Fit the 2.5% and 97.5% limits to the first half of Guy's people. Returns y - L, y - U and the position within
    the limits for everyone (people by measures), and the order of the people who are left to form the stream."""
    half = n_guys // 2
    src, rest = order[:half], order[half:]
    X = learn.design(age, sex)
    fit = [np.column_stack([X @ learn.quantile_regression(X[src], y[src, j], t) for j in range(y.shape[1])])
           for t in (.025, .975)]
    lo, hi = y - fit[0], y - fit[1]
    return lo, hi, lo / (fit[1] - fit[0]), rest


def flagged(lo, hi, score, order, seed=SEED, **kw):
    """People by measures: is each person outside the interval in use just before they are added?"""
    rng = np.random.default_rng(seed)
    out = np.empty((len(order), lo.shape[1]), bool)
    for j in range(lo.shape[1]):
        a, b = lo[order, j], hi[order, j]
        c, _, _ = learn.run_stream(a, b, score[order, j], rng.random(len(order)), start=(0.0, 0.0), **kw)
        out[:, j] = (a < c[:-1, 0]) | (b > c[:-1, 1])
    return out


def in_blocks(flags, size=BLOCK):
    """Share flagged, averaged over measures, in blocks of people. The last block may be short."""
    return np.array([flags[i:i + size].mean() for i in range(0, len(flags), size)])


def order_test(lo, hi, score, order, n_orders=1000, burn=39, seed=SEED):
    """Share flagged from the 40th person on, in the real order and in random ones. Pass the Guy's part of the stream."""
    rng = np.random.default_rng(seed)
    f = lambda o: flagged(lo, hi, score, o, rule="all")[burn:].mean()
    real = f(order)
    rand = np.array([f(rng.permutation(order)) for _ in range(n_orders)])
    return real, float(np.mean(rand < real)), rand
