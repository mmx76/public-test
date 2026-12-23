"""Theory and made-up data for the plan. No brain data are read.
Usage: python3 theory.py [replicates, default 4000] [formula | mistakes | power | helps, default all]
Centiles get rank tests (Wilcoxon for two groups, Spearman for an outcome) and z-scores get the regular ones (Welch, Pearson). A z-score here is the
normal quantile of the centile, also called a quantile residual. Tests with age terms are linear models."""
import sys
import numpy as np
from scipy import stats

R = int(sys.argv[1]) if sys.argv[1:] and sys.argv[1].isdigit() else 4000
rng = np.random.default_rng(20261223)
LO, HI = 20.0, 80.0                                  # ages in the made-up study


def ns(a, df=3):
    """Natural cubic spline basis with df columns (no intercept); knots at quantiles, linear beyond the ends."""
    k = np.quantile(a, np.linspace(0, 1, df + 1))
    c = lambda x: np.clip(x, 0, None) ** 3
    d = lambda j: (c(a - k[j]) - c(a - k[-1])) / (k[-1] - k[j])
    return np.column_stack([a] + [d(j) - d(df - 1) for j in range(df - 1)])


def p_value(y, x, Z=None, robust=False):
    """Two-sided p for x in y ~ 1 + x + Z. Same p whichever of x and y is called the outcome (robust=False)."""
    n = len(y); W = np.ones((n, 1)) if Z is None else np.column_stack([np.ones(n), (Z - Z.mean(0)) / Z.std(0)])
    Q, _ = np.linalg.qr(W); ry, rx = y - Q @ (Q.T @ y), x - Q @ (Q.T @ x)
    df = n - W.shape[1] - 1; b = rx @ ry / (rx @ rx); e = ry - b * rx
    if robust:                                       # HC3
        h = (Q ** 2).sum(1) + rx ** 2 / (rx @ rx); se = np.sqrt(((rx * e / (1 - h)) ** 2).sum()) / (rx @ rx)
    else: se = np.sqrt(e @ e / df / (rx @ rx))
    return 2 * stats.t.sf(abs(b / se), df)


def plain_p(v, x, rank):
    """No age terms. rank: Wilcoxon (x is a 0/1 group) or Spearman. Otherwise Welch's t-test or Pearson."""
    if len(np.unique(x)) == 2:
        a, b = v[x == 0], v[x == 1]
        return stats.mannwhitneyu(a, b, method="asymptotic").pvalue if rank else stats.ttest_ind(a, b, equal_var=False).pvalue
    return p_value(stats.rankdata(v), stats.rankdata(x)) if rank else p_value(v, x)


def quantile_z(c): return stats.norm.ppf(np.clip(c, 1e-15, 1 - 1e-15))


def people(n, gap):
    """n per group; cases are older by `gap` standard deviations of age (ages from a scaled beta, which stays inside the range)."""
    sd = 0.2236; mk = lambda m: rng.beta(*(np.array([m, 1 - m]) * (m * (1 - m) / sd ** 2 - 1)), n)
    a = np.r_[mk(.5 - gap * sd / 2), mk(.5 + gap * sd / 2)]
    return LO + (HI - LO) * a, np.r_[np.zeros(n), np.ones(n)]


def fpr_formula(r, assoc, n, eff=1.0):
    """False positive rate when a share r^2 of the score is leftover age and the grouping (or outcome) has correlation `assoc` with age.
    eff: the share of a regular test's signal that a rank test keeps with normal scores (Wilcoxon sqrt(3/pi), Spearman 3/pi)."""
    l = np.arctanh(eff * r * assoc) * np.sqrt(n - 3); return stats.norm.sf(1.96 - l) + stats.norm.cdf(-1.96 - l)


def show(title, head, rows):
    print("\n" + title); print("| " + " | ".join(head) + " |"); print("|" + "---|" * len(head))
    for r in rows: print("| " + " | ".join(str(x) for x in r) + " |")


pc = lambda x: f"{100 * x:.1f}%"


def table_formula():
    rows = []
    for r2 in (0, .01, .02, .05, .10):
        g = .5; rd = g / np.sqrt(4 + g * g)          # correlation of a 50/50 group with age when means differ by g SD
        rows.append([f"{100 * r2:.0f}%"] + [pc(fpr_formula(np.sqrt(r2), rd, n, np.sqrt(3 / np.pi))) for n in (100, 200, 400)]
                    + [pc(fpr_formula(np.sqrt(r2), .5, n, 3 / np.pi)) for n in (100, 200, 400)])
    show("1. False positive rate of the rank tests by how much of the score's variance is leftover (linear) age", ["leftover age", "groups 100", "200", "400", "outcome 100", "200", "400"], rows)


def draw(n, gap, chart, resid="normal"):
    """True values: a curved age trend. `chart` names the mistake. Returns age, group, value, chart location, chart spread, centile, z."""
    a, g = people(n, gap); u = (a - 50) / 13.4
    e = {"normal": lambda: rng.standard_normal(2 * n), "t5": lambda: rng.standard_t(5, 2 * n) / np.sqrt(5 / 3),
         "skew": lambda: (rng.gamma(4, 1, 2 * n) - 4) / 2}[resid]()
    m = -.35 * u - .10 * u ** 2; s = np.ones(2 * n); y = m + s * e
    m0, s0 = m.copy(), s.copy()
    if chart == "slope": m0 = m - .2 * u             # chart's age slope off by 0.2 SD per SD of age (4% of the variance)
    if chart == "bend": m0 = m - .14 * u ** 2        # wrong in a curved way (about 4% too)
    if chart == "spread": s0 = np.exp(-.25 * u)      # spread changes with age in the chart, not in truth
    z = (y - m0) / s0
    if chart == "shape":                             # truth's skew grows with age, chart says none; mean and variance right
        k = np.exp(-1.0 * u) * 6; q = (rng.gamma(k, 1) - k) / np.sqrt(k); y = m + q; z = q
    c = stats.norm.cdf(z) if resid != "skew" else stats.gamma.cdf(2 * z + 4, 4)
    if resid == "t5": c = stats.t.cdf(z * np.sqrt(5 / 3), 5)
    return a, g, y, m0, s0, c, z


METHODS = {
    "centile, rank test": lambda a, x, y, m0, s0, c, z: plain_p(c, x, True),
    "z-score, regular test": lambda a, x, y, m0, s0, c, z: plain_p(quantile_z(c), x, False),
    "centile, regular test": lambda a, x, y, m0, s0, c, z: plain_p(c, x, False),
    "centile ranks + straight age": lambda a, x, y, m0, s0, c, z: p_value(stats.rankdata(c), x, a[:, None]),
    "z-score + straight age": lambda a, x, y, m0, s0, c, z: p_value(quantile_z(c), x, a[:, None]),
    "z-score + spline age": lambda a, x, y, m0, s0, c, z: p_value(quantile_z(c), x, ns(a)),
    "raw + spline age": lambda a, x, y, m0, s0, c, z: p_value(y, x, ns(a)),
    "offset + straight age": lambda a, x, y, m0, s0, c, z: p_value(y - m0, x, a[:, None]),
    "offset + spline age": lambda a, x, y, m0, s0, c, z: p_value(y - m0, x, ns(a)),
}


def table_mistakes(n=200):
    for kind in ("groups that differ in age by half an SD", "an outcome with a quarter of its variance from age"):
        rows = []
        for name, chart, resid in (("chart right", "right", "normal"), ("age slope wrong", "slope", "normal"), ("age bend wrong", "bend", "normal"),
                                   ("spread wrong, values symmetric", "spread", "normal"), ("spread wrong, values skewed", "spread", "skew"), ("skew wrong", "shape", "normal")):
            hit = np.zeros(len(METHODS))
            for _ in range(R):
                d = draw(n, .5 if kind[0] == "g" else 0, chart, resid); a, x = d[0], d[1]
                if kind[0] == "a": u = (a - 50) / 13.4; x = .5 * u + np.sqrt(.75) * rng.standard_normal(2 * n)
                hit += [f(a, x, *d[2:]) < .05 for f in METHODS.values()]
            rows.append([name] + [pc(h / R) for h in hit])
        show(f"2. False positive rate, {2 * n} people, {kind}", ["mistake"] + list(METHODS), rows)


def table_power(ns_=(50, 100, 200)):
    """Every method has the same spline of age. The chart is right unless the row says otherwise."""
    cols = ["raw centile", "centile ranks", "z-score", "offset", "no chart"]
    rows = []
    for lab, resid, knows in (("normal", "normal", True), ("outliers, chart knows", "t5", True), ("outliers, chart doesn't know", "t5", False)):
        for eff in ("everyone a little", "a fifth of cases a lot"):
            for n in ns_:
                delta = 2.9 * np.sqrt(2 / n); hit = np.zeros(5)
                for _ in range(R):
                    a, g, y, m0, s0, c, z = draw(n, .5, "right", resid)
                    sh = delta * g if eff[0] == "e" else 5 * delta * g * (rng.random(2 * n) < .2)
                    y, z = y - sh, z - sh; c = stats.t.cdf(z * np.sqrt(5 / 3), 5) if resid == "t5" and knows else stats.norm.cdf(z)
                    Z = ns(a); hit += [p_value(v, g, Z) < .05 for v in (c, stats.rankdata(c), quantile_z(c), y - m0, y)]
                rows.append([lab, eff, n] + [pc(h / R) for h in hit])
    show("3. Real effects found with the same spline of age in every method (groups differ in age by half an SD)", ["values", "effect", "per group"] + cols, rows)


def lifespan(a):
    """A made-up curve with a fast early change and a late decline, in SDs."""
    return 1.6 * np.exp(-(a - 6) / 8) - .00045 * np.clip(a - 45, 0, None) ** 2


def table_when_chart_helps():
    rows = []
    for lo, hi, lab in ((6, 88, "6 to 88"), (18, 65, "18 to 65"), (8, 22, "8 to 22")):
        for n in (10, 15, 25, 50, 100):
            hit = np.zeros((2, 4)); delta = 2.9 * np.sqrt(2 / n)
            for _ in range(R):
                w = rng.beta(2, 2, 2 * n); a = lo + (hi - lo) * w; sd = .2236
                g = np.zeros(2 * n); g[np.argsort(w / sd * .56 + rng.standard_normal(2 * n))[n:]] = 1   # about half an SD older
                y = lifespan(a) + rng.standard_normal(2 * n)
                for j, yy in enumerate((y, y - delta * g)):
                    o = yy - lifespan(a); hit[j] += [p_value(yy, g, a[:, None]) < .05, p_value(yy, g, ns(a)) < .05, p_value(o, g, a[:, None]) < .05, p_value(o, g, ns(a)) < .05]
            rows.append([lab, n] + [f"{pc(hit[0, k] / R)} / {pc(hit[1, k] / R)}" for k in range(4)])
    show("4. False positives / real effects found: does the chart add anything to the study's own age terms?", ["ages", "per group", "raw + straight age", "raw + spline age", "offset + straight age", "offset + spline age"], rows)


if __name__ == "__main__":
    pick = [a for a in sys.argv[1:] if not a.isdigit()]
    for name, f in dict(formula=table_formula, mistakes=table_mistakes, power=table_power, helps=table_when_chart_helps).items():
        if not pick or name in pick: f()
