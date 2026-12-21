"""Chart, truth and calibration functions for ../PREREGISTRATION.md (Bozek et al. 2023 question). numpy only, no data.
Written 2026-12-17 before the plan was frozen, and validated then by its section 6 checks and an independent
implementation (agreement to 2e-11 in y, 2e-13 in FPR). Unchanged since, apart from this docstring and the file name.
Usage: python3 -I charts.py validate      (the kill test is killtest.py)"""
import sys, math
import numpy as np

AGES = np.arange(45, 81)                     # 36 integer ages, window centres and evaluation grid
SIG_SMOOTH = 2.12                            # Gaussian smoothing sigma in years (FWHM 5), paper's README
P_LIST = (0.01, 0.05, 0.10)
NGRID = (50, 100, 200, 500, 1000, 2000, 5000, 50000)
erf = np.vectorize(math.erf)


def Phi(z):
    return 0.5 * (1 + erf(np.asarray(z) / math.sqrt(2)))


def zq(p):                                   # standard normal quantile by bisection on erf (no scipy)
    lo, hi = -10.0, 10.0
    for _ in range(200):
        m = (lo + hi) / 2
        if 0.5 * (1 + math.erf(m / math.sqrt(2))) < p:
            lo = m
        else:
            hi = m
    return (lo + hi) / 2


def sig(u):
    return 1 / (1 + np.exp(-u))


def truth(x, kind):
    x = np.asarray(x, float)
    if kind == "i":
        return 5000 - 7 * x, np.full_like(x, 300.0)
    u = x - 65
    return -70 * u * sig(u / 10) + 20 * u + 6000, 5 * u * sig(u / 10) + u + 200


def age_weights(design="P"):
    if design == "U":
        w = np.ones(len(AGES))
    else:
        b = (AGES - 45) / 35.0
        w = np.where((b > 0) & (b < 1), b ** 1.6 * (1 - b) ** 1.0, 0.0)
        w[0] = w[-1] = 0.0
        w = np.maximum(w, 1e-12)
    return w / w.sum()


def draw_ages(rng, n, design="P"):
    if design == "U":
        return rng.uniform(45, 80, n)
    return 45 + 35 * rng.beta(2.6, 2.0, n)


def smooth(vals):
    ok = np.isfinite(vals)
    out = np.full(len(AGES), np.nan)
    for i, c in enumerate(AGES):
        k = np.exp(-0.5 * ((AGES - c) / SIG_SMOOTH) ** 2) * ok
        if k.sum() > 0:
            out[i] = np.nansum(k * np.where(ok, vals, 0)) / k.sum()
    return out


def sliwin_sorted(x, y, p):
    o = np.argsort(x); xs, ys = x[o], y[o]
    vals = np.full(len(AGES), np.nan)
    for i, c in enumerate(AGES):
        a, b = np.searchsorted(xs, c - 2.5, "left"), np.searchsorted(xs, c + 2.5, "right")
        if b - a >= 2:
            vals[i] = np.quantile(ys[a:b], p, method="linear")
    return smooth(vals)


def sliwin_mask(x, y, p):
    vals = np.full(len(AGES), np.nan)
    for i, c in enumerate(AGES):
        m = np.abs(x - c) <= 2.5
        if m.sum() >= 2:
            vals[i] = np.quantile(y[m], p, method="linear")
    return smooth(vals)


def lin(x, y, p):
    X = np.column_stack([np.ones_like(x), x])
    b, *_ = np.linalg.lstsq(X, y, rcond=None)
    s = np.sqrt(np.sum((y - X @ b) ** 2) / (len(x) - 2))
    return b[0] + b[1] * AGES + zq(p) * s


def e2(curve, kind, p):
    mu, sd = truth(AGES, kind)
    return Phi((curve - mu) / sd) - p


def conformal_fpr(curve, kind, p, ncal, rng, a=0.0, b=0.0, design="P"):
    """Exact realized FPR at a site with offsets (a, b), after split-conformal calibration on ncal local controls."""
    mu, sd = truth(AGES, kind); w = age_weights(design)
    k = int(math.floor(p * (ncal + 1)))
    if k < 1:
        return 0.0, False
    xc = draw_ages(rng, ncal, design)
    m, s = truth(xc, kind)
    yc = rng.normal(m + a * s, np.exp(b) * s)
    d = np.sort(yc - np.interp(xc, AGES, curve))
    shift = d[k - 1]
    return float(np.sum(w * Phi((curve + shift - mu - a * sd) / (np.exp(b) * sd)))), True


def validate():
    rng = np.random.default_rng(155)  # fixed seed of the original validation
    print("Section 6 validation (synthetic only).")
    worst = 0.0
    for _ in range(50):
        n = int(rng.integers(30, 3000)); x = draw_ages(rng, n); m, s = truth(x, "ii"); y = rng.normal(m, s)
        for p in P_LIST:
            a, b = sliwin_sorted(x, y, p), sliwin_mask(x, y, p)
            both = np.isfinite(a) & np.isfinite(b)
            assert np.array_equal(np.isfinite(a), np.isfinite(b))
            worst = max(worst, float(np.max(np.abs(a[both] - b[both]))) if both.any() else 0.0)
    print(f"1. two SliWin5 implementations, 50 samples x 3 centiles: max abs difference {worst:.2e} (<= 1e-12): {'PASS' if worst <= 1e-12 else 'FAIL'}")
    x = draw_ages(rng, 50000); m, s = truth(x, "i"); mid = (AGES >= 55) & (AGES <= 75)
    maes = []
    for _ in range(20):
        y = rng.normal(m, s)
        maes.append(np.abs(e2(sliwin_sorted(x, y, 0.05), "i", 0.05))[mid].mean())
    mae = float(np.mean(maes)) * 100
    print(f"2. SliWin5 at N 50,000, truth i, p 5%, ages 55-75: MAE {mae:.3f} pp (<= 0.2): {'PASS' if mae <= 0.2 else 'FAIL'}")
    lm = []
    for n in (500, 5000, 50000):
        x = draw_ages(rng, n); m, s = truth(x, "i")
        lm.append(np.mean([np.abs(e2(lin(x, rng.normal(m, s), 0.05), "i", 0.05)).mean() for _ in range(100)]))
    slope = float(np.polyfit(np.log([500, 5000, 50000]), np.log(lm), 1)[0])
    print(f"3. Lin MAE slope on log N (500-50,000): {slope:.3f} (in [-0.6, -0.4]): {'PASS' if -0.6 <= slope <= -0.4 else 'FAIL'}")
    p, n = 0.01, 300; k = int(math.floor(p * (n + 1)))
    mu, sd = truth(AGES, "ii"); true_curve = mu + zq(p) * sd
    f = np.sort([conformal_fpr(true_curve, "ii", p, n, rng)[0] for _ in range(20000)])
    # Beta(k, n+1-k) CDF for integer parameters via the binomial identity
    def beta_cdf(t):
        return sum(math.comb(n, j) * t ** j * (1 - t) ** (n - j) for j in range(k, n + 1))
    grid = np.linspace(0, 0.05, 501)
    emp = np.searchsorted(f, grid, "right") / len(f)
    ks = float(np.max(np.abs(emp - np.array([beta_cdf(t) for t in grid]))))
    print(f"4. conformal FPR at n_cal 300, p 1%, correct chart: Kolmogorov distance to Beta({k},{n + 1 - k}) {ks:.4f} (<= 0.02): {'PASS' if ks <= 0.02 else 'FAIL'}")
    sp = [truth(AGES, "ii")[1].min()]
    print(f"0. truth ii sigma > 0 on 45-80: min {sp[0]:.1f}: {'PASS' if sp[0] > 0 else 'FAIL'}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["validate"]:
        validate()
    else:
        sys.exit("usage: python3 -I charts.py validate; the kill test is killtest.py")
