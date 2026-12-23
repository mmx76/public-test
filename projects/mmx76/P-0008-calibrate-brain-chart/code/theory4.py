# Distance from target: average |rate - target| over single calibration samples. Normal scores, chart otherwise right.
import numpy as np
from scipy.stats import t as T, norm, beta
from calibrate import cutoff, k_reform
g = np.random.default_rng(4); B = 200000; NS = (5, 8, 10, 12, 15, 20, 25, 30, 40, 50, 80)
for al in (.05, .10, .01):
    print(f"target {al:.0%}: n, plain, adjusted, ReForm (points)")
    for n in NS:
        z = g.normal(size=B) / np.sqrt(n); s = np.sqrt(g.chisquare(n - 1, B) / n); o = []
        for a in (0, 1):
            c = cutoff(n, al, a); p = norm.sf(z + c * s) + norm.cdf(z - c * s); o.append(abs(p - al).mean())
        l = n + 1 - k_reform(n, al); p = beta.rvs(2 * l, n + 1 - 2 * l, size=B, random_state=g) if n + 1 > 2 * l else np.ones(B); o.append(abs(p - al).mean())
        print(n, *np.round(100 * np.array(o), 2))
