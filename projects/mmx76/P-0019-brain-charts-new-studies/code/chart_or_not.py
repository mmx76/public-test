"""Hypothesis 3: is a small study better off with a chart alone, or with no chart and its own age and sex terms? Can the plan's rule tell the answers apart?
People are made up. Their brain measures follow the 2022 charts' curves (101 measures), so the age patterns are realistic. No data about people are read.
Usage: python3 chart_or_not.py CURVES_CSV [repeats, default 1000]     (CURVES_CSV comes from export_curves.R and stays outside the repository)"""
import csv, sys
from multiprocessing import Pool
import numpy as np
from scipy import stats
from theory import ns, show, pc

# rough age ranges of the eight cohorts: lowest, highest, and where most people are (0 = young end, 1 = old end)
COHORTS = {"BHRC": (6, 15, .5), "CCNP": (6, 18, .5), "HBN": (5, 21, .35), "NKI": (6, 85, .5), "PNC": (8, 22, .5), "CNP": (21, 50, .4), "DLBS": (21, 89, .5), "IDEAS": (18, 65, .5)}
SIZES = (15, 25, 50)                                  # people per group
rng = np.random.default_rng(20261225)


def load(path, keep=None):
    rows = list(csv.DictReader(open(path))); names = list(dict.fromkeys(r["measure"] for r in rows)); rows = [r for r in rows if r["measure"] in names[:keep]]; names = names[:keep]; grid = np.array(sorted({float(r["age"]) for r in rows}))
    get = lambda k: np.array([float(r[k]) for r in rows]).reshape(len(names), 2, len(grid))
    return grid, get("logmu"), get("sigma"), get("nu")[:, 0, 0]


def at(grid, tab, age, male):
    """Curve values, people by measures."""
    i = np.clip((age - grid[0]) / (grid[1] - grid[0]), 0, len(grid) - 1.001); k = i.astype(int); w = i - k; m = male.astype(int)
    return ((1 - w) * tab[:, m, k] + w * tab[:, m, k + 1]).T


def study(c, n, curves, bend=1.0, slip=0.0):
    """One made-up study. bend: how much steeper than the 2022 charts age changes are, in truth and in the chart. slip: how wrong the chart's age pattern
    is at this site, in SDs of the measure (each measure gets its own mix of a wrong slope and a wrong curve, fixed for the site)."""
    grid, lm, sg, nu = curves; lo, hi, mid = COHORTS[c]; sd = .2236; f = lambda m, k: rng.beta(*(np.array([m, 1 - m]) * (m * (1 - m) / sd ** 2 - 1)), k)
    w = np.r_[f(mid - .25 * sd, n), f(mid + .25 * sd, n)]; age = lo + (hi - lo) * w; g = np.r_[np.zeros(n), np.ones(n)]; male = np.zeros(2 * n)
    while male.std() == 0: male = (rng.random(2 * n) < .5).astype(float)
    M, S = at(grid, lm, age, male), at(grid, sg, age, male); M = M.mean(0) + bend * (M - M.mean(0)); th = 1 / (S * nu) ** 2
    y = M + np.log(rng.gamma(th) / th) / nu; s = S.mean(0); u = (w - mid) / sd; k = np.random.default_rng(list(COHORTS).index(c)).standard_normal((2, len(s)))
    return age, male, g, y, M + slip * s * (np.outer(u, k[0] * np.sqrt(.8)) + np.outer((u ** 2 - 1) / np.sqrt(2), k[1] * np.sqrt(.2))), s


ARMS = ("no chart, spline", "chart with non-linear local adjustments", "no chart, straight line", "chart with linear local adjustments", "chart alone")


def fit(Y, x, Z):
    """Group difference and its p-value for every measure at once, given the terms Z (None: Welch's t-test)."""
    if Z is None: a, b = Y[x == 0], Y[x == 1]; return b.mean(0) - a.mean(0), stats.ttest_ind(a, b, equal_var=False).pvalue
    n = len(x); Q, _ = np.linalg.qr(np.column_stack([np.ones(n), (Z - Z.mean(0)) / Z.std(0)])); ry, rx = Y - Q @ (Q.T @ Y), x - Q @ (Q.T @ x)
    df = n - Q.shape[1] - 1; b = rx @ ry / (rx @ rx); e = ry - np.outer(rx, b)
    return b, 2 * stats.t.sf(np.abs(b) / np.sqrt((e ** 2).sum(0) / df / (rx @ rx)), df)


def run(curves, reps, **kw):
    """Per cohort, size and arm: mean squared error of the group difference (SDs squared), false positives, and real effects found
    (everyone shifted a little, half the time down and half the time up, so that a biased chart gets no credit)."""
    out = np.zeros((3, len(COHORTS), len(SIZES), len(ARMS)))
    for i, c in enumerate(COHORTS):
        for j, n in enumerate(SIZES):
            for r in range(reps):
                age, male, g, y, chart, s = study(c, n, curves, **kw); Zs, Zl = np.column_stack([ns(age), male]), np.column_stack([age, male])
                add = np.outer(g, s) * 2.9 * np.sqrt(2 / n) * (1 if r % 2 else -1)
                for a, (off, Z) in enumerate(((0, Zs), (1, Zs), (0, Zl), (1, Zl), (1, None))):
                    b, p = fit(y - off * chart, g, Z); out[:2, i, j, a] += ((b / s) ** 2).mean(), (p < .05).mean()
                    out[2, i, j, a] += (fit(y - off * chart + add, g, Z)[1] < .05).mean()
    return out / reps


def interval(d):
    h = stats.t.ppf(.975, d.shape[-1] - 1) * d.std(-1, ddof=1) / np.sqrt(d.shape[-1]); return d.mean(-1) - h, d.mean(-1) + h


def verdicts(own, slip, reps=20000, measures=20):
    """Chance of each verdict. own: mean squared error without a chart, by rival (straight line, spline) and size. The chart's is 2/n plus the square of its slope
    error times the age gap. Cohorts differ in how wrong the chart is (SD 0.4 on a log scale); 20 independent measures stand in for the 101 related ones."""
    size = slip * np.exp(.4 * rng.standard_normal((reps, len(COHORTS))) - .08); b2 = (.25 * .8 * size[..., None] ** 2 * rng.standard_normal((reps, len(COHORTS), measures)) ** 2).mean(-1)
    lh = [interval(np.mean([np.log((2 / n + b2) / o[j]) for j, n in enumerate(SIZES)], 0)) for o in own]
    win, lose = np.all([h < 0 for _, h in lh], 0), np.all([l > 0 for l, _ in lh], 0)
    return f"{100 * win.mean():.0f} / {100 * (~win & ~lose).mean():.0f} / {100 * lose.mean():.0f}"


def job(a):
    global rng
    rng = np.random.default_rng([20261225, a[3]]); return run(load(a[0], 101), a[1], **a[2])


if __name__ == "__main__":
    reps = int(sys.argv[2]) if sys.argv[2:] else 1000; bends, slips = (1, 3, 6), (0, .1, .15, .2, .3, .4)
    with Pool() as pool: res = pool.map(job, [(sys.argv[1], reps, kw, k) for k, kw in enumerate([dict(bend=b) for b in bends] + [dict(slip=x) for x in slips])], chunksize=1)
    R8, R9 = [], []
    for b, m in zip(bends, res):
        f, p = m.mean((1, 2))[1:]; R8.append([f"{b} times"] + [f"{pc(f[a])} / {pc(p[a])}" for a in range(5)])
    show("8. False positives / real effects found when the chart is exactly right, by how steep age changes are compared with the 2022 charts", ["age changes"] + list(ARMS), R8)
    own = [res[0][0, :, :, a].mean(0) for a in (2, 0)]
    for x, m in zip(slips, res[len(bends):]):
        d = [np.log(m[0, :, :, 4] / m[0, :, :, a]) for a in (2, 0)]
        R9.append([f"{100 * x ** 2:.1f}%"] + [f"{np.exp(d[0][:, j].mean()):.2f}" for j in range(len(SIZES))] + [f"{np.exp(k.mean()):.2f}" for k in d] + [verdicts(own, x)] + [pc(m[1, :, :, a].mean()) for a in (4, 2, 0)] + [pc(m[2, :, :, a].mean()) for a in (4, 2, 0)])
    show("9. Chart alone against no chart: ratio of squared errors (below 1: the chart is better)", ["typical leftover age"] + [f"{n} per group, against the line" for n in SIZES]
         + ["all sizes, against the line", "all sizes, against the spline", "chart better / inconclusive / no chart better (%)"] + [f"{k}, {a}" for k in ("false positives", "effects found") for a in ("chart alone", "line", "spline")], R9)
