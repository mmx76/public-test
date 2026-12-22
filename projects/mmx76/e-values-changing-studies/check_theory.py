"""Checks the claims and makes every number in NOTE.md. Theory and made-up data only.

Run: python3 check_theory.py   (needs numpy and scipy; about a minute)
"""
import numpy as np
from scipy.optimize import minimize_scalar
from scipy.stats import norm

rng = np.random.default_rng(20261222)
LIMIT = 20.0        # reject when the e-value reaches 1/0.05
N = 400_000


def curve(x, t, s=1.0, tau=3.0):
    """E(t): normal-mixture e-value for "the effect is t", from an estimate x with standard error s."""
    v = s * s + tau * tau
    return s / np.sqrt(v) * np.exp(tau**2 * (x - t) ** 2 / (2 * s * s * v))


def worst(x, d, **k):
    """Smallest E(t) over |t| <= d. The curve is lowest at t = x, so the nearest allowed t to x."""
    return curve(x, np.clip(x, -d, d), **k)


def se(p, n=N):
    return np.sqrt(p * (1 - p) / n)


def wrong_carry():
    print("\n1. Study 2's own null is true. Study 1's effect is a (in standard errors).")
    print("   a    multiply as is   allowance d=a")
    for a in (0, 1, 2, 3.24, 5):
        x1, x2 = a + rng.standard_normal(N), rng.standard_normal(N)
        naive = curve(x1, 0) * curve(x2, 0)
        safe = worst(x1, a) * curve(x2, 0)
        p, q = np.mean(naive >= LIMIT), np.mean(safe >= LIMIT)
        print(f"  {a:4}   {p:8.1%}        {q:8.2%}")
        assert q <= 0.05 + 4 * se(0.05)


def wrong_bound():
    print("\n2. The allowance is too small: true shift 3.24, allowance d")
    x1, x2 = 3.24 + rng.standard_normal(N), rng.standard_normal(N)
    for d in (0, 1, 2, 3, 3.24):
        print(f"  d={d:<5} wrongly rejects {np.mean(worst(x1, d) * curve(x2, 0) >= LIMIT):.2%}")


def breakdown():
    print("\n3. Largest allowance that still rejects, reported after the fact. How often it covers the true shift")
    grid = np.linspace(0, 12, 1201)
    for a in (0.5, 2, 5):
        n = 100_000
        x1, x2 = a + rng.standard_normal(n), rng.standard_normal(n)
        e2 = curve(x2, 0)
        # E falls as d grows, so the largest rejecting d is at least a exactly when d=a rejects.
        wrong = np.mean(worst(x1, a) * e2 >= LIMIT)
        dhat = np.full(n, -1.0)
        for d in grid:
            dhat[worst(x1, d) * e2 >= LIMIT] = d
        print(f"  shift {a}: P(d_hat >= shift) = {np.mean(dhat >= a):.2%} (same as testing at the true shift: {wrong:.2%})")
        assert np.mean(dhat >= a) <= 0.05 + 4 * se(0.05, n)


def moving_question():
    print("\n4. Twelve studies. The effect fades from 3 to 0 and stays there, moving at most 0.5 per study.")
    print("   Each study's size depends on earlier results. After every study, ask: is the effect zero NOW?")
    print("   Chance of ever wrongly saying it isn't, over all the studies where it is zero:")
    n, K, step = 100_000, 12, 0.5
    theta = np.maximum(3 - step * np.arange(K), 0)
    xs, sds = [], []
    sd = np.ones(n)
    wrong_naive = np.zeros(n, bool)
    wrong_safe = np.zeros(n, bool)
    log_naive = np.zeros(n)
    for k in range(K):
        x = theta[k] + sd * rng.standard_normal(n)
        xs.append(x)
        sds.append(sd)
        log_naive += np.log(curve(x, 0, s=sd))
        if theta[k] == 0:
            # Each earlier study gets its own allowance, by how long ago it was.
            total = sum(np.log(worst(xs[j], (k - j) * step, s=sds[j])) for j in range(k + 1))
            wrong_naive |= log_naive >= np.log(LIMIT)
            wrong_safe |= total >= np.log(LIMIT)
        sd = np.where(np.abs(x) > 2 * sd, 0.7, 1.3)
    print(f"  multiply as is: {wrong_naive.mean():.1%}   allowance: {wrong_safe.mean():.2%}")
    assert wrong_safe.mean() <= 0.05 + 4 * se(0.05, n)


def price():
    print("\n5. Most the carried study can add to expected log evidence: (a-d)^2/2, a and d in standard errors.")
    print("   As a share of what it adds with no shift allowed:")
    for r in (0, 0.1, 0.25, 0.5, 0.75, 1):
        print(f"  d/a={r:<5} {(1 - r) ** 2:.0%}")
    # The bound is reached by the likelihood ratio against d, which is valid for every effect up to d.
    a, d = 4.0, 1.5
    for t in (-1.5, 0, 1.0, 1.5):
        x = t + rng.standard_normal(N)
        m = np.exp((a - d) * x - (a * a - d * d) / 2).mean()
        exact = np.exp((a - d) * (t - d))
        assert abs(m - exact) < 0.25 and exact <= 1
    x = a + rng.standard_normal(N)
    g = ((a - d) * x - (a * a - d * d) / 2).mean()
    print(f"  check: a=4, d=1.5, reached {g:.3f}, bound {(a - d) ** 2 / 2:.3f}")
    assert abs(g - (a - d) ** 2 / 2) < 0.03


def memory():
    print("\n6. Drift of up to b per study: studies a/b or more back add nothing. Total worth, in studies like the latest:")
    for r in (0.05, 0.1, 0.2, 0.5):
        lags = np.arange(1, 10_000)
        w = np.clip(1 - lags * r, 0, None) ** 2
        print(f"  b/a={r:<5} last useful study is {int(np.sum(w > 0))} back; all earlier studies together are worth {w.sum():.2f}")


def adjustment():
    print("\n7. New adjustment. Study 2 measures both the old and the new coefficient, correlation r. Study 1 is huge.")
    print("   Study 2's evidence on the new coefficient is multiplied by 1/(1-r^2), with no allowance:")
    for r in (0.5, 0.8, 0.9, 0.95):
        print(f"  r={r:<5} x{1 / (1 - r * r):.1f}")
    # Check with a finite study 1: minimise over the unknown old coefficient u.
    r, s1, au, aa = 0.9, 0.05, 1.0, 2.0
    S = np.linalg.inv(np.array([[1, r], [r, 1]]))
    f = lambda u: (au - u) ** 2 / (2 * s1**2) + 0.5 * np.array([au - u, aa]) @ S @ np.array([au - u, aa])
    print(f"  check: r=0.9, small s1: {minimize_scalar(f).fun:.2f}; limit {aa**2 / 2 / (1 - r * r):.2f}; study 2 alone {aa**2 / 2:.2f}")


def missing():
    print("\n8. Unshared studies.")
    print("  Average over however many studies were done, stopping after a good one: E is 0 or 2, stop at 2, else do one more")
    print(f"    expected value {0.5 * 2 + 0.5 * (0.5 * (0 + 2) / 2 + 0.5 * 0):.2f} (must be at most 1)")
    v = 10.0                                    # variance of an estimate under the bet (1 + 3^2)
    per = 2 * norm.sf(1.96 / np.sqrt(v)) + 0.95
    print("  All nulls true, only p<0.05 shared. Multiplying the shared ones: expected value and how often it reaches 20")
    n = 40_000
    for K in (1, 8, 20, 50):
        x = rng.standard_normal((n, K))
        e, shared = curve(x, 0), np.abs(x) > 1.96
        shown = np.where(shared, np.log(e), 0).sum(1)
        hedged = np.log(0.5 + 0.5 * np.where(shared, e, 0)).sum(1)
        print(f"    {K:>2} studies: expected {per ** K:.3g}, reaches 20 {np.mean(shown >= np.log(LIMIT)):.1%}; "
              f"hedged by half {np.mean(hedged >= np.log(LIMIT)):.2%}")
        assert np.mean(hedged >= np.log(LIMIT)) <= 0.05 + 4 * se(0.05, n)
    x = 3.24 + rng.standard_normal((n, 8))
    e, shared = curve(x, 0), np.abs(x) > 1.96
    full, hedged = np.log10(e).sum(1), np.log10(0.5 + 0.5 * np.where(shared, e, 0)).sum(1)
    print(f"  Eight studies of real effects with 90% power, median evidence as a power of ten: all shared {np.median(full):.1f}, "
          f"hedged by half with only significant ones shared {np.median(hedged):.1f}")


def rival():
    print("\n9. One planned next study, one earlier study, both with effect a, known allowance d. One-sided 5%.")
    print("   Power: study 2 alone (z test) | study 2 alone (e-value) | e-value with allowance | bias-aware z test")
    n = 200_000
    z = norm.ppf(0.95)
    for a in (2.0, 2.5):
        for r in (0, 0.25, 0.5):
            d = a * r
            x1, x2 = a + rng.standard_normal(n), a + rng.standard_normal(n)
            # Likelihood ratio aimed at the true effect: the best case for the e-value.
            e2 = np.exp(a * x2 - a * a / 2)
            e1 = np.exp((a - d) * x1 - (a * a - d * d) / 2)
            w = np.linspace(0, 0.99, 100)
            power = norm.sf(z - (a - w * d) / np.sqrt(w**2 + (1 - w) ** 2))
            print(f"  a={a} d={d:<6} {norm.sf(z - a):.0%} | {np.mean(e2 >= LIMIT):.0%} | {np.mean(e1 * e2 >= LIMIT):.0%} | {power.max():.0%}")


if __name__ == "__main__":
    for f in (wrong_carry, wrong_bound, breakdown, moving_question, price, memory, adjustment, missing, rival):
        f()
    print("\nAll checks passed.")
