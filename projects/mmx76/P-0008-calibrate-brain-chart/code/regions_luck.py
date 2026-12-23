"""How far above the average the worst region sits by luck alone (amendment of 23 December 2026).
Made-up people replace the real ones at each site, with the correlation between regions observed within sites and a chart that is right everywhere.
Works on the z-score scale: with nu = 0 the GG chart is a log-normal, so each method becomes a rule about the mean and SD of the controls' z-scores.
Usage: python3 regions_luck.py charts_dir people.csv luck.csv [repeats] [workers] [draws]"""
import glob, os, sys, zlib
import numpy as np, pandas as pd
from functools import lru_cache
from multiprocessing import Pool
from scipy.ndimage import map_coordinates
from scipy.special import ndtr
from scipy.stats import norm
from calibrate import cutoff, k_reform
from regions import ARMS, STATS, stats
from run import MAIN
from report import GLOBAL
Z0 = norm.ppf(.975); X, W = np.polynomial.hermite_e.hermegauss(7); W = W / W.sum(); G = np.array([(a, b) for a in X for b in X]); GW = np.array([a * b for a in W for b in W])
TA, TB = np.geomspace(.03, 3, 9), np.geomspace(.01, .8, 9)       # prior SDs: location in units of the spread between people, and log scale
M, S = np.linspace(-5, 5, 41), np.linspace(-4.5, 2, 40)          # mean and log SD of the controls' z-scores

def eb_bounds(m, ls, n, ta, tb):
    """Posterior mode, and the bounds with the prediction cutoff, for normal z-scores and N(0, ta^2), N(0, tb^2) priors (as ebayes.py)."""
    m, ls, ta, tb = (x.ravel() for x in np.broadcast_arrays(m, ls, ta, tb)); s2 = np.exp(2 * ls)
    A = lambda b: m * ta ** 2 / (ta ** 2 + np.exp(2 * b) / n)     # best location for a given scale
    F = lambda b: -n + n * (s2 + (m - A(b)) ** 2) * np.exp(-2 * b) - b / tb ** 2
    lo, hi = np.full(len(m), -8.), np.full(len(m), 8.)
    for _ in range(60): mid = (lo + hi) / 2; up = F(mid) > 0; lo, hi = np.where(up, mid, lo), np.where(up, hi, mid)
    b = (lo + hi) / 2; a = A(b); v = np.exp(-2 * b); d = m - a
    H = np.empty((len(m), 2, 2)); H[:, 0, 0] = n * v + ta ** -2; H[:, 1, 1] = 2 * n * v * (s2 + d * d) + tb ** -2; H[:, 0, 1] = H[:, 1, 0] = 2 * n * v * d
    L = np.linalg.cholesky(np.linalg.inv(H)); da, db = np.einsum("bij,kj->ibk", L, G); aa, bb = a[:, None] + da, b[:, None] + db
    lp = lambda a, b: -n * b - n * (s2[:, None] + (m[:, None] - a) ** 2) * np.exp(-2 * b) / 2 - a * a / (2 * ta[:, None] ** 2) - b * b / (2 * tb[:, None] ** 2)
    w = np.log(GW) + (G ** 2).sum(1) / 2 + lp(aa, bb); w = np.exp(w - w.max(1, keepdims=True)); w /= w.sum(1, keepdims=True)
    lo, hi = np.full(len(m), .5), np.full(len(m), 12.); e = np.exp(b)[:, None]
    for _ in range(30):
        c = (lo + hi)[:, None] / 2; r = (w * (ndtr((a[:, None] - c * e - aa) * np.exp(-bb)) + ndtr(-(a[:, None] + c * e - aa) * np.exp(-bb)))).sum(1); up = r > .05; lo, hi = np.where(up, c[:, 0], lo), np.where(up, hi, c[:, 0])
    return a, b, (lo + hi) / 2

@lru_cache(None)
def table(n):
    return np.stack([x.reshape(len(TA), len(TB), len(M), len(S)) for x in eb_bounds(*np.meshgrid(M, S, indexing="ij"), n, TA[:, None, None, None], TB[None, :, None, None])])

def eb(m, ls, n, ta, tb):
    """Interpolated a, b and c. m, ls: draws x regions; ta, tb: per region."""
    pos = lambda x, g: np.clip((x - g[0]) / (g[1] - g[0]), 0, len(g) - 1)
    q = np.stack(np.broadcast_arrays(pos(np.log(ta), np.log(TA)), pos(np.log(tb), np.log(TB)), pos(m, M), pos(ls, S)))
    return [map_coordinates(x, q, order=1, mode="nearest") for x in table(n)]

def site_rates(z, order, ta, tb, ns=MAIN, min_test=20):
    """Average FPR over calibration samples, methods x sizes x regions, for one site's z-scores (people x regions)."""
    N, J = z.shape; D = len(order); zs = np.sort(z, 0); out = np.full((len(ARMS), len(ns), J), np.nan)
    for i, n in enumerate(ns):
        if N - n < min_test: continue
        c = z[order[:, :n]]; m = c.mean(1); sd = np.maximum(c.std(1), 1e-9); o = np.sort(c, 1); k = k_reform(n, .05); a, b, cc = eb(m, np.log(sd), n, ta, tb); e = np.exp(b); t = cutoff(n, .05, 1)
        # ReForm's correction: the k-th smallest residual of each end
        rl = np.sort(-Z0 - o, 1)[:, k - 1]; ru = np.sort(o - Z0, 1)[:, k - 1]
        for x, (lo, hi) in enumerate([(m - Z0, m + Z0), (m - Z0 * sd, m + Z0 * sd), (m - t * sd, m + t * sd), (a - Z0 * e, a + Z0 * e), (a - cc * e, a + cc * e), (-Z0 - rl, Z0 + ru)]):
            f = np.array([np.searchsorted(zs[:, j], lo[:, j], "left").sum() + (N - np.searchsorted(zs[:, j], hi[:, j], "right")).sum() for j in range(J)])
            f = f - ((o < lo[:, None]).sum((0, 1)) + (o > hi[:, None]).sum((0, 1))); out[x, i] = f / (D * (N - n))
    return out

def draws_for(site, N, D): return np.argsort(np.random.default_rng([0, zlib.crc32(site.encode())]).random((D, N)), axis=1)   # the draws of run.py

def one(a):
    seed, sizes, L, ta, tb, D = a; g = np.random.default_rng([20261223, seed]); R = []
    for i, (s, N) in enumerate(sizes): R.append(site_rates(g.standard_normal((N, len(L))) @ L.T, draws_for(s, N, D), ta[i], tb[i]))
    R = np.array(R); m = R.mean(0); avg = m.mean(-1)                 # sites x methods x sizes x regions
    return np.concatenate([stats(m) - avg[..., None], (R.max(-1).mean(0) - avg)[..., None], (R.max((0, -1)) - avg)[..., None], avg[..., None]], -1)

def simulate(sizes, C, ta, tb, reps=200, workers=4, D=1000):
    """sizes: list of (site, people); C: correlation between regions; ta, tb: sites x regions. Gaps above the average region."""
    w, V = np.linalg.eigh(C); L = V * np.sqrt(np.maximum(w, 0)); [table(n) for n in MAIN]
    with Pool(workers) as p: r = np.array(p.map(one, [(k, sizes, L, ta, tb, D) for k in range(reps)], chunksize=1))
    rows = []
    for i, arm in enumerate(ARMS):
        for j, n in enumerate(MAIN):
            d = dict(method=arm, controls=n)
            for k, s in enumerate(STATS + ["worst_at_a_site", "highest_pair"]): v = r[:, i, j, k]; d[s] = v.mean(); d[f"{s}_low"], d[f"{s}_high"] = np.percentile(v, [5, 95])
            d["average"] = r[:, i, j, -1].mean(); rows.append(d)
    return pd.DataFrame(rows)

def from_charts(charts, people):
    """Per family: site sizes, prior SDs, and the correlation between regions of the z-scores once each site's own offsets are taken out."""
    from refit import refit, cdf
    from run import params
    who = pd.read_csv(people, usecols=["id", "site"], dtype={"site": str}); Z = {}; P = {}
    for f in sorted(glob.glob(f"{charts}/*.csv")):
        measure, fam, _ = os.path.basename(f)[:-4].rsplit(".", 2)
        if measure in GLOBAL: continue
        for s, d in pd.read_csv(f).merge(who, on="id").groupby("site"):
            if len(d) < 70: continue
            d = d.sort_values("id"); par = params(d, fam); o = refit(d.y.to_numpy()[None], tuple(p[None] for p in par), fam, 2)
            Z.setdefault(fam, {}).setdefault(s, {})[measure] = norm.ppf(np.clip(cdf(d.y.to_numpy(), par, o[0], fam), 1e-9, 1 - 1e-9)); P[fam, s, measure] = (d.sd_mu.iloc[0] / np.median(par[1]), d.sd_sigma.iloc[0])
    for fam, q in Z.items():
        ss = sorted(q); ms = sorted(q[ss[0]]); z = [np.column_stack([q[s][m] for m in ms]) for s in ss]; z = [(x - x.mean(0)) / x.std(0) for x in z]
        T = np.array([[P[fam, s, m] for m in ms] for s in ss]); yield fam, [(s, len(x)) for s, x in zip(ss, z)], np.corrcoef(np.vstack(z).T), T[..., 0].clip(TA[0], TA[-1]), T[..., 1].clip(TB[0], TB[-1])

if __name__ == "__main__":
    charts, people, dst = sys.argv[1:4]; reps, workers, D = (int(sys.argv[i]) if len(sys.argv) > i else d for i, d in ((4, 200), (5, os.cpu_count()), (6, 1000)))
    t = pd.concat([simulate(sizes, C, ta, tb, reps, workers, D).assign(family=fam) for fam, sizes, C, ta, tb in from_charts(charts, people)]); t.round(6).to_csv(dst, index=False)
    print(t[t.controls.isin([5, 10, 20, 50])].round(4).to_string(index=False))
