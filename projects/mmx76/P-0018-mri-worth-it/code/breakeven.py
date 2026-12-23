"""How much must a measure explain to be worth its price? Formulas only, no data.

expected_r2    average R2 in new people of a regression fitted on n people
break_even     smallest share of the leftover variation a scan must explain to beat more people
partial_r2     adjusted estimate and 95% interval for that share
"""
import numpy as np
from scipy import stats
from scipy.optimize import brentq

PERSON, SCAN = 450, 325          # dollars; ranges are in the plan
SMALL, LARGE = 100_000, 1_000_000
SKIP_LINE = 0.058                # small study, both designs using ridge (simulated/shrinkage_line.py)


def inflation(n, p):
    """Expected squared error in new people over the error of the true model.

    Exact for least squares with an intercept and p normally distributed predictors.
    """
    if n <= p + 2:
        return np.inf
    return (n + 1) * (n - 2) / (n * (n - p - 2))


def expected_r2(rho2, n, p):
    return 1 - (1 - rho2) * inflation(n, p)


def people(budget, person=PERSON, scan=0):
    return int(budget // (person + scan))


def break_even(budget, p, q, person=PERSON, scan=SCAN):
    """p cheap terms, q scan terms. Above this share, scanning beats recruiting more people."""
    without, with_scan = people(budget, person), people(budget, person, scan)
    if with_scan <= p + q + 2:
        return 1.0
    return 1 - inflation(without, p) / inflation(with_scan, p + q)


def break_even_budget(share, p, q, person=PERSON, scan=SCAN, top=1e8):
    """Budget at which the scan starts to pay, ignoring the rounding to whole people."""
    def gap(log_b):
        b = np.exp(log_b)
        n0, n1 = b / person, b / (person + scan)
        return 1 - inflation(n0, p) / inflation(n1, p + q) - share
    low = np.log((person + scan) * (p + q + 3))
    if share <= 0 or gap(np.log(top)) > 0:
        return np.inf
    if gap(low) < 0:
        return np.exp(low)
    return float(np.exp(brentq(gap, low, np.log(top))))


_NODES = (np.arange(400) + 0.5) / 400


def r2_cdf(r2, rho2, n, q):
    """P(sample R2 <= r2) for q random normal predictors and n people."""
    w = stats.chi2.ppf(_NODES, n - 1)
    f = r2 / (1 - r2) * (n - q - 1) / q
    return float(np.mean(stats.ncf.cdf(f, q, n - q - 1, np.maximum(w * rho2 / (1 - rho2), 1e-12))))


def interval(r2, n, q, level=0.95):
    a = (1 - level) / 2

    def solve(target):
        if r2_cdf(r2, 0.0, n, q) < target:
            return 0.0
        return brentq(lambda x: r2_cdf(r2, x, n, q) - target, 0.0, 0.99, xtol=1e-6)
    return solve(1 - a), solve(a)


def raw_partial_r2(y, cheap, scan):
    """Share of the variation left over by `cheap` that `scan` explains: in-sample, and adjusted."""
    y, cheap, scan = (np.asarray(a, float) for a in (y, cheap, scan))
    n, p, q = len(y), cheap.shape[1], scan.shape[1]
    one = np.ones((n, 1))

    def sse(x):
        return np.sum((y - x @ np.linalg.lstsq(x, y, rcond=None)[0]) ** 2)
    s0 = sse(np.hstack([one, cheap]))
    s1 = sse(np.hstack([one, cheap, scan]))
    return 1 - s1 / s0, 1 - (s1 / (n - p - q - 1)) / (s0 / (n - p - 1))


def partial_r2(y, cheap, scan, level=0.95):
    """Adjusted share with its 95% interval."""
    r2, adjusted = raw_partial_r2(y, cheap, scan)
    n, p, q = len(y), np.shape(cheap)[1], np.shape(scan)[1]
    return (adjusted, *interval(r2, n - p, q, level))


def verdict(low, high, line, skip_line=None):
    """Worth it above `line`; skip below `skip_line`, or below `line` if no other is given."""
    return "worth it" if low > line else "skip" if high < (skip_line or line) else "unclear"
