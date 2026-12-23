"""Which age terms should go with a chart? Made-up people whose brains follow the 2022 charts' curves. No data about people are read.
Usage: python3 chart_terms.py CURVES_CSV [repeats, default 2000]     (CURVES_CSV comes from export_curves.R and stays outside the repository)"""
import sys, itertools
from multiprocessing import Pool
import numpy as np
from chart_or_not import load, at, fit
from scipy import stats
from theory import ns, show

AGES = {"8 to 22": (8, 22), "21 to 50": (21, 50), "21 to 89": (21, 89), "6 to 85": (6, 85)}
SIZES = (15, 25, 50); SD = .2236
MIX = ("older", "older, less spread", "older, more men")     # how patients differ from controls; the last also gives men and women different age slopes
CHARTS = {"right": (0, 0), "slope wrong 0.2": (.2, 0), "slope wrong 0.4": (.4, 0), "shape wrong 0.2": (0, .2), "shape wrong 0.4": (0, .4)}
ARMS = ["none+line", "none+bend", "none+spline"] + [f"{a}|{c}" for c in CHARTS for a in ("replace", "offset+line", "offset+spline")]


def beta(rng, m, sd, k): v = m * (1 - m) / sd ** 2 - 1; return rng.beta(m * v, (1 - m) * v, k)


def cell(a):
    (ages, n, mix), path, reps = a; curves = grid, lm, sg, nu = load(path); lo, hi = AGES[ages]; rng = np.random.default_rng([n, MIX.index(mix), list(AGES).index(ages), 7])
    k = np.random.default_rng(5).choice([-1., 1.], (3, len(nu))); out = np.zeros((3, len(ARMS), len(nu)))
    for r in range(reps):
        w = np.r_[beta(rng, .5 - .25 * SD, SD, n), beta(rng, .5 + .25 * SD, SD * (.5 if mix == MIX[1] else 1), n)]; age = lo + (hi - lo) * w; g = np.r_[np.zeros(n), np.ones(n)]
        male = np.zeros(2 * n); pm = np.where(g == 1, .65, .35) if mix == MIX[2] else .5
        while male.std() == 0: male = (rng.random(2 * n) < pm).astype(float)
        M, S = at(grid, lm, age, male), at(grid, sg, age, male); s = S.mean(0); u = (w - .5) / SD; q = (u ** 2 - 1) / np.sqrt(2)
        if mix == MIX[2]: M = M + .3 * s * np.outer((male - .5) * u, k[2])
        th = 1 / (S * nu) ** 2; y = M + np.log(rng.gamma(th) / th) / nu; add = np.outer(g, s) * 2.9 * np.sqrt(2 / n) * (1 if r % 2 else -1)
        L, Q, Z = np.column_stack([age, male]), np.column_stack([age, (age - age.mean()) ** 2, male]), np.column_stack([ns(age), male])
        jobs = [(y, L), (y, Q), (y, Z)]
        for sl, sh in CHARTS.values():
            o = y - M - s * (sl * np.outer(u, k[0]) + sh * np.outer(q, k[1])); jobs += [(o, None), (o, L), (o, Z)]
        for i, (Y, T) in enumerate(jobs):
            b, p = fit(Y, g, T); out[0, i] += (b / s) ** 2; out[1, i] += p < .05; out[2, i] += fit(Y + add, g, T)[1] < .05
    return out / reps


def table_terms(z):
    """z: ages, sizes, mix, metric, arm, measure. Squared error over that of no chart with a straight line, averaged over ages and sizes."""
    I = {a: i for i, a in enumerate(ARMS)}
    for m, mix in enumerate(MIX):
        rows = []
        for lab, sl in (("101 cortical measures", slice(0, 101)), ("subcortical gray matter", slice(102, 103)), ("ventricles", slice(104, 105))):
            mse = z[:, :, m, 0][..., sl].mean(-1); q = lambda a: f"{np.exp(np.log(mse[..., I[a]] / mse[..., I['none+line']]).mean()):.2f} ({100 * z[:, :, m, 1, I[a], sl].mean():.0f}%)"
            for c in CHARTS: rows.append([lab, c] + [q(f"{a}|{c}") for a in ("replace", "offset+line", "offset+spline")] + [q("none+spline")])
        show(f"10. Squared error against no chart with a straight line (false positives). Patients: {mix}", ["measure", "chart"] + ["chart alone", "linear local adjustments", "non-linear local adjustments", "no chart, spline"], rows)


def table_wide(path):
    """False positives with no chart when patients are older and half as spread out in age: does a straight line miss the 2022 curves?"""
    grid, lm, sg, nu = load(path, 101); rng = np.random.default_rng(3); rows = []; n = 20000
    for a, (lo, hi) in AGES.items():
        w = np.r_[beta(rng, .5 - .25 * SD, SD, n), beta(rng, .5 + .25 * SD, SD * .5, n)]; age = lo + (hi - lo) * w; g = np.r_[np.zeros(n), np.ones(n)]; o = np.zeros(2 * n)
        M = at(grid, lm, age, o); s = at(grid, sg, age, o).mean(0); row = [a]
        for Z in (age[:, None], ns(age)):
            X = np.column_stack([np.ones(2 * n), (Z - Z.mean(0)) / Z.std(0)]); b = np.linalg.lstsq(np.column_stack([X, g]), M, rcond=None)[0][-1] / s; v = (g - X @ np.linalg.lstsq(X, g, rcond=None)[0]).var()
            for m in (50, 200): f = stats.norm.sf(1.96 - np.abs(b) * np.sqrt(2 * m * v)) + stats.norm.cdf(-1.96 - np.abs(b) * np.sqrt(2 * m * v)); row.append(f"{100 * np.median(f):.0f}% / {100 * f.max():.0f}%")
        rows.append(row)
    show("11. False positives with no chart, typical / worst of the 101 measures", ["ages", "line, 50 per group", "line, 200", "spline, 50", "spline, 200"], rows)


if __name__ == "__main__":
    path = sys.argv[1]; reps = int(sys.argv[2]) if sys.argv[2:] else 2000; cells = list(itertools.product(AGES, SIZES, MIX))
    table_wide(path)
    with Pool() as p: res = p.map(cell, [(c, path, reps) for c in cells], chunksize=1)
    table_terms(np.array(res).reshape(len(AGES), len(SIZES), len(MIX), 3, len(ARMS), -1))
