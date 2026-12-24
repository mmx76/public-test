"""Check the random-effects average against an exact root finder and statsmodels. Usage: python test_pool.py"""
import numpy as np
from scipy.optimize import brentq
from scipy.stats import false_discovery_control
from statsmodels.stats.meta_analysis import combine_effects
from analyze import bh, pool

rng, exact, sm, skipped = np.random.default_rng(5), 0, 0, 0
for _ in range(300):
    k = rng.integers(2, 30); v = rng.uniform(.005, .2, k); y = rng.normal(.1, np.sqrt(v + rng.choice([0, .02, .1])))
    a = pool(y, v)
    q = lambda t: np.sum((y - np.sum(y / (v + t)) / np.sum(1 / (v + t))) ** 2 / (v + t)) - (k - 1)
    t = brentq(q, 0, 100, xtol=1e-14) if q(0) > 0 else 0
    w = 1 / (v + t); m = np.sum(w * y) / w.sum(); se = np.sqrt(max(1, np.sum(w * (y - m) ** 2) / (k - 1)) / w.sum())
    exact = max(exact, abs(a['est'] - m), abs(a['se'] - se))
    r = combine_effects(y, v, method_re='iterated', atol=1e-12, maxiter=500)
    if q(0) > 0 and r.tau2 == 0:             # statsmodels stopped at zero although the equation has a root above it
        skipped += 1
    else:
        sm = max(sm, abs(a['est'] - r.summary_frame().loc['random effect', 'eff']))
p = rng.uniform(size=50)
assert exact < 1e-6 and sm < 1e-6 and np.allclose(bh(p), false_discovery_control(p))
print(f'largest gap: {exact:.1e} against the exact root, {sm:.1e} against statsmodels ({skipped} of 300 skipped, where statsmodels did not converge)')
