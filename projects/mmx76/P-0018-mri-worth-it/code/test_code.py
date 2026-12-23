"""Checks of breakeven.py on made-up people. Run: python3 test_code.py"""
import mpmath as mp
import numpy as np
from breakeven import *

rng = np.random.default_rng(20261223)


def fisher_cdf(r2, rho2, n, q):
    """The same distribution from Fisher's 1928 density, by numerical integration."""
    c = mp.gamma((n - 1) / 2) / (mp.gamma(q / 2) * mp.gamma((n - q - 1) / 2)) * (1 - rho2) ** ((n - 1) / 2)
    d = lambda x: c * x ** (q / 2 - 1) * (1 - x) ** ((n - q - 1) / 2 - 1) * mp.hyp2f1((n - 1) / 2, (n - 1) / 2, q / 2, rho2 * x)
    return float(mp.quad(d, [0, r2 / 4, r2 / 2, r2]))


# 1. Expected R2 in new people against brute force
for n, p, rho2 in [(129, 16, 0.3), (222, 12, 0.27), (129, 4, 0.4), (60, 16, 0.3)]:
    b = np.zeros(p + 1); b[1:] = np.sqrt(rho2 / p)
    got = []
    for _ in range(6000):
        x = np.c_[np.ones(n), rng.normal(size=(n, p))]
        e = np.linalg.lstsq(x, x @ b + rng.normal(size=n) * np.sqrt(1 - rho2), rcond=None)[0] - b
        got.append(1 - (1 - rho2) - e @ e)
    print(f"n={n} p={p}: formula {expected_r2(rho2, n, p):.4f}, simulated {np.mean(got):.4f}")
    assert abs(np.mean(got) - expected_r2(rho2, n, p)) < 0.004

# 2. Distribution of R2 against Fisher's density
for r2, rho2, n, q in [(0.03, 0.02, 912, 4), (0.05, 0.03, 208, 4), (0.12, 0.1, 617, 1), (0.01, 0.005, 912, 4)]:
    a, b = r2_cdf(r2, rho2, n, q), fisher_cdf(r2, rho2, n, q)
    print(f"cdf({r2}, {rho2}, {n}, {q}): {a:.4f}, Fisher {b:.4f}")
    assert abs(a - b) < 0.002

# 3. The break-even share is where the two designs tie
for budget in (SMALL, LARGE):
    s = break_even(budget, 12, 4); rho0 = 0.25; rho1 = 1 - (1 - rho0) * (1 - s)
    a = expected_r2(rho0, people(budget), 12); b = expected_r2(rho1, people(budget, scan=SCAN), 16)
    assert abs(a - b) < 1e-12
    assert abs(break_even_budget(s, 12, 4) / budget - 1) < 0.02
assert abs(SMALL - people(SMALL) * PERSON) < PERSON
print("all passed")
