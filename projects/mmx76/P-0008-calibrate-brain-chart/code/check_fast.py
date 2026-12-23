"""The faster calibration (calibrate.py) against the version tested before the plan was locked (calibrate_ref.py), on made-up sites."""
import time
import numpy as np
import calibrate, calibrate_ref
from refit import quant
g = np.random.default_rng(5); T = [0, 0]; G = {}
for fam in ("GG", "BCT"):
    for N, lo, hi in ((90, 8, 31), (150, 20, 72), (400, 19, 35)):
        for nu in (1.5, -.8, .4):
            age = g.uniform(lo, hi, N); par = (np.exp(.05 * (g.random(N) < .5) - .004 * age), np.exp(-2.4 + .008 * age + .03 * (g.random(N) < .5)), np.full(N, nu)) + ((np.full(N, 9.),) if fam == "BCT" else ())
            y = quant(g.random(N), par, np.array([.06, .12, 0, 0]), fam); kw = dict(draws=60, key="s", prior=(.05, .1)); r = []
            for i, f in enumerate((calibrate_ref, calibrate)): t = time.time(); r.append(f.site_measure(y, par, fam, [5, 12, 50], **kw)); T[i] += time.time() - t
            assert [x[:2] for x in r[0]] == [x[:2] for x in r[1]]
            a, b = (np.array([x[2:] for x in v], float) for v in r); assert (np.isnan(a) == np.isnan(b)).all()
            for x, u, v in zip(r[0], a, b):
                k = "three or four parameters" if x[1] in ("three", "four") else "main methods"; G[k] = np.maximum(G.get(k, 0), [abs(u[:3] - v[:3]).max(), np.nanmax(abs(u[5:] - v[5:]))])
for k, v in G.items(): print(f"{k}: largest gap in any rate {v[0]:.1e}, in any width or shift {v[1]:.1e}")
assert G["main methods"][0] == 0, "rates differ"
print("seconds before and after", np.round(T, 1))
