"""The two ways to learn limits, the monitor, and the rules for which samples to keep.
Written by AI (Claude). See ../PREREGISTRATION.md, sections 3 and 9."""
from bisect import bisect_left, bisect_right, insort
from math import exp, log
import numpy as np
from scipy.optimize import linprog
from scipy.special import ndtri

MIN_N, WINDOW, ALARM = 20, 79, 1000.0
TOO_HIGH = 0.10                  # an FPR is a problem when it doubles: 10% for a target of 5%
STEP = 0.3                       # quantile tracking, in units of the borrowed interval's average width / 3.92
SPREAD = 1.5


def rank_conformal(n):
    """k = min(ceil(0.975 (n + 1)), n), in whole numbers so that rounding can't matter."""
    return min(-(-39 * (n + 1) // 40), n)


def rank_refit(n):
    """Rank of the 97.5% sample quantile, ceil(0.975 n). The lower limit uses the mirror-image rank."""
    return -(-39 * n // 40)


RANK = {"conformal": rank_conformal, "refit": rank_refit}


def limits(lo_sorted, hi_sorted, how="conformal"):
    """Corrections to add to the borrowed limits, from sorted y - L(x) and sorted y - U(x).
    Without age and sex, L = U = 0 and the corrections are the limits themselves."""
    n = len(hi_sorted)
    k = RANK[how](n)
    return lo_sorted[n - k], hi_sorted[k - 1]


# ---- refitted quantiles with age and sex -------------------------------------------------------
def design(age, sex, knots=(20.0, 50.0, 80.0)):
    """Intercept, sex and a natural cubic spline for age with two degrees of freedom."""
    age = np.asarray(age, float)
    a, m, b = knots
    cube = lambda c: np.clip(age - c, 0, None) ** 3
    d = lambda c: (cube(c) - cube(b)) / (b - c)
    return np.column_stack([np.ones_like(age), np.asarray(sex, float), (age - m) / (b - a),
                            (d(a) - d(m)) / (b - a) ** 2])


def design_age(age):
    """The same without sex, for streams of one sex: three coefficients."""
    return design(age, np.zeros(len(age)))[:, [0, 2, 3]]


def quantile_regression(X, y, tau, w=None):
    """Exact (weighted) quantile regression through its dual linear program."""
    n, p = X.shape
    w = np.ones(n) if w is None else np.asarray(w, float) / np.mean(w)
    r = linprog(-y, A_eq=X.T, b_eq=np.zeros(p), bounds=np.column_stack([w * (tau - 1), w * tau]), method="highs")
    if r.status != 0:
        raise RuntimeError(r.message)
    return -r.eqlin.marginals


# ---- the monitor -------------------------------------------------------------------------------
def rank_u(value, kept_sorted, v):
    """Randomised rank of a new value among the kept ones, uniform while nothing changes. v is uniform(0, 1)."""
    a, b = bisect_left(kept_sorted, value), bisect_right(kept_sorted, value)
    u = (a + v * (b - a + 1)) / (len(kept_sorted) + 1)
    return min(max(u, 1e-12), 1 - 1e-12)


def log_bets(u):
    """Log of g(z)/phi(z) for mean +1, mean -1, spread 1.5 and spread 1/1.5."""
    z = float(ndtri(u))
    s = log(SPREAD)
    return (z - 0.5, -z - 0.5, -s + 0.5 * z * z * (1 - 1 / SPREAD ** 2), s + 0.5 * z * z * (1 - SPREAD ** 2))


class Monitor:
    def __init__(self, alarm=ALARM):
        self.alarm = alarm
        self.reset()

    def reset(self):
        self.R = [0.0] * 4
        self.logs = []

    def add(self, u):
        lb = log_bets(u)
        self.logs.append(lb)
        self.R = [(1 + r) * exp(x) for r, x in zip(self.R, lb)]
        return sum(self.R) / 4 >= self.alarm

    def length_since_change(self):
        """Number of latest samples, counted from the start that gives the leading bet its largest product."""
        b = max(range(4), key=lambda i: self.R[i])
        best, run, out = -np.inf, 0.0, 0
        for i, lb in enumerate(reversed(self.logs), 1):
            run += lb[b]
            if run > best:
                best, out = run, i
        return out


# ---- streams -----------------------------------------------------------------------------------
def run_stream(lo, hi, score, v, rule, start, how="conformal", window=WINDOW, alarm=ALARM, known=None,
               drop_flagged=False):
    """Follow one stream. Returns (corrections, alarms, first).

    lo, hi   y - L(x) and y - U(x) for each sample (the value itself, twice, without age and sex)
    score    what the monitor ranks: position within the borrowed limits, (y - L) / (U - L), or the raw value
    v        uniform numbers for breaking ties
    rule     'fixed', 'all', 'window' or 'restart'
    start    borrowed corrections (0, 0 with age and sex; the borrowed limits without)
    known    index of the first sample after a known change: restart there, whatever the rule
    corrections[t] is the pair in use after t samples, for t = 0..n.
    alarms           (index of the sample that raised it, index the change is dated to)
    first[t]         index of the oldest sample kept after t samples
    """
    n = len(lo)
    out = np.empty((n + 1, 2))
    cur = out[0] = tuple(start)
    alarms, first = [], np.zeros(n + 1, int)
    if rule == "fixed":
        out[:] = start
        return out, alarms, first
    kept, L, U, S = [], [], [], []       # kept indices in order, and sorted copies
    mon = Monitor(alarm) if rule == "restart" else None

    def rebuild(idx):
        nonlocal kept, L, U, S
        kept = idx
        L, U, S = (sorted(a[i] for i in idx) for a in (lo, hi, score))

    for t in range(n):
        if known is not None and t == known:
            rebuild([])
            if mon:
                mon.reset()
        if drop_flagged and (lo[t] < cur[0] or hi[t] > cur[1]):
            out[t + 1], first[t + 1] = cur, first[t]   # left out: neither the limits nor the monitor see this person
            continue
        rang = mon.add(rank_u(score[t], S, v[t])) if mon else False
        kept.append(t)
        insort(L, lo[t]); insort(U, hi[t]); insort(S, score[t])
        if rule == "window" and len(kept) > window:
            i = kept.pop(0)
            for a, x in ((L, lo), (U, hi), (S, score)):
                del a[bisect_left(a, x[i])]
        if rang:
            since = mon.length_since_change()
            alarms.append((t, kept[-since]))
            rebuild(kept[-max(since, MIN_N):])
            mon.reset()
        if len(kept) >= MIN_N:
            cur = limits(L, U, how)
        out[t + 1], first[t + 1] = cur, kept[0]
    return out, alarms, first


def track(lo, hi, start, step):
    """Quantile tracking: each limit moves out by 0.975 of a step when passed, in by 0.025 of a step otherwise."""
    out = np.empty((len(lo) + 1, 2))
    a, b = out[0] = start
    for t in range(len(lo)):
        a += -0.975 * step if lo[t] < a else 0.025 * step
        b += 0.975 * step if hi[t] > b else -0.025 * step
        out[t + 1] = a, b
    return out
