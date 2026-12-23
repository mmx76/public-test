"""Planning numbers: when the decision rules can succeed, and where the chart alone should win. No brain data are read.
Usage: python3 planning.py"""
import numpy as np
from scipy import stats
from theory import show, pc, ns, people, p_value

LINE = .075
rng = np.random.default_rng(20261224)
SITES = [("BHRC", 155), ("BHRC", 387), ("CCNP", 177), ("HBN", 400), ("HBN", 251), ("HBN", 400), ("NKI", 400), ("PNC", 400), ("CNP", 125), ("DLBS", 400), ("IDEAS", 100)]
COHORTS = sorted({c for c, _ in SITES})


def rules(assoc, typical, eff, reps=2000, measures=20):
    """typical: root mean square correlation of the leftover score with age. Cohorts differ (SD 0.4 on a log scale). Rule: 95% t interval over cohorts against the 7.5% line.
    A site's people are fixed, so each measure's rate is conditional on them: the chance part of its correlation with age (variance 1/n) moves the
    centre, and the grouping's own spread is smaller by the same amount. With a perfect chart the average is exactly 5%.
    20 independent measures stand in for the 101 correlated ones. eff: how much of a regular test's signal a rank test keeps with normal scores
    (Wilcoxon sqrt(3/pi) = 0.977, Spearman 3/pi = 0.955)."""
    out, means = np.zeros(3), []
    for _ in range(reps):
        got = {}
        for c in COHORTS:
            size = typical * np.exp(.4 * rng.standard_normal() - .08); got[c] = []
            for n in (m for k, m in SITES if k == c):
                l = np.sqrt(n) * assoc * (eff * size * rng.standard_normal(measures) + rng.standard_normal(measures) / np.sqrt(n)); s = np.sqrt(1 - assoc ** 2)
                got[c].append((stats.norm.sf((1.96 - l) / s) + stats.norm.cdf((-1.96 - l) / s)).mean())
        x = np.array([np.mean(v) for v in got.values()]); h = stats.t.ppf(.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x)); lo, hi = x.mean() - h, x.mean() + h
        out += [lo > LINE, hi <= LINE, not (lo > LINE or hi <= LINE)]; means.append(x.mean())
    return np.mean(means), out / reps


def table_rules():
    rows = []
    for t in (0, .05, .10, .15, .20, .30):
        row = [f"{100 * t * t:.1f}%"]
        for assoc, eff in ((.5 / np.sqrt(4.25), np.sqrt(3 / np.pi)), (.5, 3 / np.pi)):
            m, o = rules(assoc, t, eff); row += [pc(m), f"{100 * o[0]:.0f} / {100 * o[2]:.0f} / {100 * o[1]:.0f}"]
        rows.append(row)
    show("5. Chance of each verdict (supported / inconclusive / contradicted, %)", ["typical leftover age", "H1 average rate", "H1 verdicts", "H2 average rate", "H2 verdicts"], rows)


def table_mismatch(reps=4000):
    """Error of the estimated case effect, in SDs, for 15 cases and 35 controls (the size of the practical guide's own example), by age gap and by how wrong the chart's age slope is."""
    rows = []
    for gap in (0, .5, 1, 2):
        for wrong in (0, .1, .2, .3):
            e = np.zeros((reps, 4))
            for k in range(reps):
                g = np.r_[np.zeros(35), np.ones(15)]; u = rng.standard_normal(50) * np.sqrt(1 - .21 * min(gap, 2) ** 2 / 4) + gap * (g - .3)
                z = wrong * u + rng.standard_normal(50); y = z - .35 * u - .1 * u ** 2          # z: the chart's own score; y: raw value, with a curved age trend
                b = lambda v, Z: np.linalg.lstsq(np.column_stack([np.ones(50), g] + ([] if Z is None else [Z])), v, rcond=None)[0][1]
                e[k] = b(z, None), b(y, u[:, None]), b(y, ns(u)), b(z, u[:, None])
            rows.append([gap, wrong] + [f"{np.sqrt((e[:, j] ** 2).mean()):.2f}" for j in range(4)])
    show("6. Typical error of the estimated case effect, in SDs (35 controls, 15 cases)", ["age gap (SD)", "chart's slope error (SD per SD of age)", "chart score, no age terms", "raw + straight age", "raw + spline age", "offset + straight age"], rows)


def table_spread(reps=3000, n=100):
    """100 per group, half an SD apart in age. The spread changes with age in truth, in the chart, or in both."""
    rows = []; d = 2.9 * np.sqrt(2 / n); mk = lambda k, a: (lambda s: s / np.sqrt((s ** 2).mean()))(np.exp(k * (a - 50) / 13.4))
    for kt, kc in ((0, 0), (.15, .15), (.30, .30), (0, .15), (0, .30), (.15, 0), (.30, 0)):
        hit = np.zeros((2, 6))
        for _ in range(reps):
            a, g = people(n, .5); s, sc = mk(kt, a), mk(kc, a); e = rng.standard_normal(2 * n) * s; Z = ns(a); Z = (Z - Z.mean(0)) / Z.std(0)
            for j, y in enumerate((e, e - d * g * s)):
                X = np.column_stack([np.ones(2 * n), g, Z]) / sc[:, None]; b = np.linalg.lstsq(X, y / sc, rcond=None)[0]; r = y / sc - X @ b; df = 2 * n - X.shape[1]
                t = b[1] / np.sqrt(r @ r / df * np.linalg.inv(X.T @ X)[1, 1]); c = stats.norm.cdf(y / sc)
                hit[j] += [p_value(y, g, Z) < .05, p_value(y, g, Z, robust=True) < .05, 2 * stats.t.sf(abs(t), df) < .05, p_value(y / sc, g, Z) < .05, p_value(stats.rankdata(c), g, Z) < .05, p_value(c, g, Z) < .05]
        rows.append([f"{100 * kt:.0f}%", f"{100 * kc:.0f}%"] + [f"{pc(hit[0, i] / reps)} / {pc(hit[1, i] / reps)}" for i in range(6)])
    show("7. False positives / real effects found when spread changes with age (% per SD of age)", ["in truth", "in the chart", "offset", "offset, robust SE", "offset, chart's spread as weights", "z-score, same terms", "centile ranks, same terms", "raw centile, same terms"], rows)


if __name__ == "__main__":
    import sys
    for t in sys.argv[1:] or ("rules", "mismatch", "spread"): globals()[f"table_{t}"]()
