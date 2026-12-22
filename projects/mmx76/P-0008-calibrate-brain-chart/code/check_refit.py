"""The compiled refits and the faster cutoff against the versions tested before the plan was locked, on made-up samples."""
import time
import numpy as np
import refit, refit_ref, ebayes, ebayes_ref
from refit import quant
g = np.random.default_rng(8)
for fam in ("GG", "BCT"):
    for n in (5, 10, 50):
        for nu in (1.5, -.8):
            B = 300; mu, sg = g.uniform(.8, 1.2, (B, n)), g.uniform(.06, .16, (B, n)); par = (mu, sg, np.full((B, n), nu)) + ((np.full((B, n), 9.),) if fam == "BCT" else ()); o = np.zeros((B, 1, 4)); o[:, 0, 0] = g.normal(0, .05, B); o[:, 0, 1] = g.normal(0, .1, B)
            y = quant(g.random((B, n)), par, o, fam); T = [0, 0]; r = []
            for npar in range(1, 5 if fam == "BCT" else 4):
                v = []
                for i, m in enumerate((refit_ref, refit)): t = time.time(); v.append(m.refit(y, par, fam, npar)); T[i] += time.time() - t
                f = [refit_ref.ll(y, par, x, fam) for x in v]; r.append((float(abs(v[0] - v[1]).max()), int((abs(v[0] - v[1]).max(1) > 1e-5).sum()), float((f[1] - f[0]).min())))
            mid = tuple(np.median(p) for p in par); E = [];
            for i, m in enumerate((ebayes_ref, ebayes)): t = time.time(); a = m.eb_fit(y, par, fam, (.05, .1)); E.append((a[0], m.eb_cut(*a, mid, fam), m.eb_cut(*a, mid, fam, .01))); T[i] += time.time() - t
            print(fam, n, nu, "offsets: max gap, draws off by >1e-5, worst likelihood change", [f"{a:.0e}/{b}/{c:.0e}" for a, b, c in r], "| EB gaps", *(f"{abs(E[0][k] - E[1][k]).max():.0e}" for k in range(3)), "| s", np.round(T, 1), flush=True)
