"""Reference chart and verification tests used by the simulation.

Contents
- SHASH (sinh-arcsinh) distributional regression chart with B-spline mu and log-sigma ("GAMLSS-like").
- Batch tests: conformal-PIT Anderson-Darling (T1), naive PIT AD (T2), z-moment test (T3),
  classifier two-sample test (T4), CLSI EP28 rule (T5) and its size-0.05 binomial version (T5b).
- Sequential conformal e-process (T6) and repeated batch testing (T7).

All randomness flows through numpy Generators passed in by the caller.
"""
from __future__ import annotations

import numpy as np
from scipy import optimize, stats
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import SplineTransformer

ALPHA = 0.05
_EPS = 1e-12

# ----------------------------------------------------------------------------
# SHASH distribution: Y = mu + sigma * sinh((asinh(Z) + nu) / tau), Z ~ N(0,1)
# so F(y) = Phi(sinh(tau * asinh(r) - nu)), r = (y - mu) / sigma.
# ----------------------------------------------------------------------------

def shash_cdf(y, mu, sigma, nu, tau):
    r = (y - mu) / sigma
    return stats.norm.cdf(np.sinh(tau * np.arcsinh(r) - nu))


def shash_logpdf(y, mu, sigma, nu, tau):
    r = (y - mu) / sigma
    a = tau * np.arcsinh(r) - nu
    s = np.sinh(a)
    return (np.log(tau) + np.log(np.cosh(a)) - 0.5 * np.log1p(r * r)
            - 0.5 * np.log(2 * np.pi) - 0.5 * s * s - np.log(sigma))


def shash_ppf(p, mu, sigma, nu, tau):
    z = stats.norm.ppf(p)
    return mu + sigma * np.sinh((np.arcsinh(z) + nu) / tau)


def shash_rvs(rng, size, nu, tau):
    z = rng.standard_normal(size)
    return np.sinh((np.arcsinh(z) + nu) / tau)


def shash_moments(nu, tau, n=2_000_000, seed=1):
    """Mean and SD of the unit SHASH(nu, tau) by Monte Carlo (used to standardize errors)."""
    x = shash_rvs(np.random.default_rng(seed), n, nu, tau)
    return float(x.mean()), float(x.std())


# ----------------------------------------------------------------------------
# Brain chart: SHASH (family="shash") or Normal (family="normal") with
# B-spline(age) + sex in mu and log sigma; nu and log tau constant.
# ----------------------------------------------------------------------------

class Chart:
    def __init__(self, family: str = "shash", n_knots: int = 5):
        assert family in ("shash", "normal")
        self.family = family
        self.n_knots = n_knots

    def _design(self, age, male):
        B = self.spl.transform(np.asarray(age, float).reshape(-1, 1))[:, 1:]
        return np.column_stack([np.ones(len(B)), B, np.asarray(male, float)])

    def fit(self, age, male, y):
        y = np.asarray(y, float)
        self.ym, self.ys = y.mean(), y.std()
        ys = (y - self.ym) / self.ys
        self.spl = SplineTransformer(n_knots=self.n_knots, degree=3, extrapolation="linear")
        self.spl.fit(np.asarray(age, float).reshape(-1, 1))
        D = self._design(age, male)
        k = D.shape[1]
        # OLS start for mu, constant log sigma
        bm, *_ = np.linalg.lstsq(D, ys, rcond=None)
        res = ys - D @ bm
        bs, *_ = np.linalg.lstsq(D, 0.5 * np.log(res ** 2 + 1e-6) + 0.635, rcond=None)
        self.k = k

        def unpack(th):
            mu = D @ th[:k]
            sig = np.exp(np.clip(D @ th[k:2 * k], -20, 20))
            if self.family == "shash":
                return mu, sig, th[2 * k], np.exp(np.clip(th[2 * k + 1], -3, 3))
            return mu, sig, 0.0, 1.0

        def nll(th):
            mu, sig, nu, tau = unpack(th)
            v = -shash_logpdf(ys, mu, sig, nu, tau).sum()
            return v if np.isfinite(v) else 1e300

        th0 = np.concatenate([bm, bs] + ([np.array([0.0, 0.0])] if self.family == "shash" else []))
        # Normal model: closed-form-ish start is good; SHASH: optimize from Normal fit
        r = optimize.minimize(nll, th0, method="L-BFGS-B", options={"maxiter": 3000})
        r = optimize.minimize(nll, r.x, method="BFGS", options={"maxiter": 2000, "gtol": 1e-6})
        self.theta = r.x
        self.converged = bool(r.success) or abs(r.fun) < 1e299
        return self

    def params(self, age, male):
        D = self._design(age, male)
        k = self.k
        th = self.theta
        mu = D @ th[:k]
        sig = np.exp(np.clip(D @ th[k:2 * k], -20, 20))
        if self.family == "shash":
            return mu, sig, th[2 * k], np.exp(np.clip(th[2 * k + 1], -3, 3))
        return mu, sig, 0.0, 1.0

    def pit(self, age, male, y):
        mu, sig, nu, tau = self.params(age, male)
        ys = (np.asarray(y, float) - self.ym) / self.ys
        return np.clip(shash_cdf(ys, mu, sig, nu, tau), _EPS, 1 - _EPS)


# ----------------------------------------------------------------------------
# Anderson-Darling against U(0,1)
# ----------------------------------------------------------------------------

def ad_stat(p):
    """One-sample AD statistic vs U(0,1); p has shape (..., n)."""
    p = np.clip(np.sort(p, axis=-1), _EPS, 1 - _EPS)
    n = p.shape[-1]
    i = np.arange(1, n + 1)
    return -n - np.sum((2 * i - 1) * (np.log(p) + np.log(1 - p[..., ::-1])), axis=-1) / n


def conformal_pvalues(u_new, cal_sorted, rng):
    """Smoothed conformal p-values of new scores against a sorted calibration set (no ties a.s.)."""
    m = len(cal_sorted)
    lo = np.searchsorted(cal_sorted, u_new, side="left")
    hi = np.searchsorted(cal_sorted, u_new, side="right")
    v = rng.random(np.shape(u_new))
    return (lo + v * (hi - lo + 1)) / (m + 1)


def conformal_null_exact(n, m, n_draws, rng):
    """Exact null of the T1 statistic: under exchangeability of the m calibration and n new scores,
    the set of order positions occupied by new points is a uniformly random n-subset of m+n."""
    out = np.empty(n_draws)
    chunk = max(1, min(n_draws, 2_000_000 // (m + n)))
    for s in range(0, n_draws, chunk):
        c = min(chunk, n_draws - s)
        pos = np.sort(np.argsort(rng.random((c, m + n)), axis=1)[:, :n], axis=1)
        k = pos - np.arange(n)[None, :]  # calibration points below each new point
        p = (k + rng.random((c, n))) / (m + 1)
        out[s:s + c] = ad_stat(p)
    return np.sort(out)


class NullTable:
    """Cached Monte Carlo null distributions of the AD statistic.

    kind="conformal": exact null of T1 for (m, n); kind="iid": null of T2 (n iid U(0,1)).
    """

    def __init__(self, n_draws: int = 100_000, seed: int = 7):
        self.n_draws, self.seed, self.cache = n_draws, seed, {}

    def get(self, kind, n, m=None):
        key = (kind, n, m)
        if key not in self.cache:
            rng = np.random.default_rng([self.seed, n, m or 0, int(kind == "conformal")])
            if kind == "conformal":
                self.cache[key] = conformal_null_exact(n, m, self.n_draws, rng)
            else:
                self.cache[key] = np.sort(ad_stat(rng.random((self.n_draws, n))))
        return self.cache[key]

    def pvalue(self, stat, kind, n, m=None):
        null = self.get(kind, n, m)
        ge = len(null) - np.searchsorted(null, stat, side="left")
        return (1 + ge) / (1 + len(null))


# ----------------------------------------------------------------------------
# Batch tests. Each returns a p-value (T5 returns a 0/1 decision).
# ----------------------------------------------------------------------------

def t1_conformal_ad(u_new, cal_sorted, null: NullTable, rng):
    p = conformal_pvalues(u_new, cal_sorted, rng)
    return null.pvalue(ad_stat(p), "conformal", len(u_new), len(cal_sorted))


def t2_naive_ad(u_new, null: NullTable):
    return null.pvalue(ad_stat(u_new), "iid", len(u_new))


def t3_zmoment(u_new):
    z = stats.norm.ppf(u_new)
    n = len(z)
    pt = stats.ttest_1samp(z, 0.0).pvalue
    q = (n - 1) * z.var(ddof=1)
    c = stats.chi2.cdf(q, n - 1)
    pv = 2 * min(c, 1 - c)
    return min(1.0, 2 * min(pt, pv))


def match_reference(age_new, male_new, age_cal, male_cal, k, rng):
    """Greedy k-nearest-neighbour matching on age within sex, without replacement."""
    used = np.zeros(len(age_cal), bool)
    out = []
    for i in rng.permutation(len(age_new)):
        cand = np.nonzero((male_cal == male_new[i]) & ~used)[0]
        if len(cand) < k:
            cand = np.nonzero(~used)[0]
        d = np.abs(age_cal[cand] - age_new[i])
        pick = cand[np.argsort(d)[:k]]
        used[pick] = True
        out.append(pick)
    return np.concatenate(out)


def t4_c2st(z_new, age_new, male_new, z_ref, age_ref, male_ref, rng):
    def feats(z, a, s):
        a = (a - 50.0) / 20.0
        return np.column_stack([z, z * z, a, s, z * a])
    X = np.vstack([feats(z_new, age_new, male_new), feats(z_ref, age_ref, male_ref)])
    y = np.r_[np.ones(len(z_new)), np.zeros(len(z_ref))]
    # stratified random half split
    tr = np.zeros(len(y), bool)
    for cls in (0, 1):
        idx = np.nonzero(y == cls)[0]
        tr[rng.permutation(idx)[: len(idx) // 2]] = True
    te = ~tr
    clf = LogisticRegression(max_iter=500).fit(X[tr], y[tr])
    s = clf.decision_function(X[te])
    a, b = s[y[te] == 1], s[y[te] == 0]
    return stats.mannwhitneyu(a, b, alternative="greater").pvalue


def _gauss_ll(r):
    s2 = np.mean(r ** 2)
    return -0.5 * len(r) * (np.log(2 * np.pi * s2) + 1)


def t8_lrt(z, age, male, transport=False):
    """Likelihood-ratio test on z. transport=False: intercept-only vs + age + sex (chi2_2).
    transport=True: chart as is, z ~ N(0,1), vs z ~ N(a + b age + c male, s^2) (chi2_4)."""
    a = (np.asarray(age, float) - 50.0) / 20.0
    X1 = np.column_stack([np.ones(len(z)), a, male])
    b1, *_ = np.linalg.lstsq(X1, z, rcond=None)
    ll1 = _gauss_ll(z - X1 @ b1)
    if transport:
        ll0 = np.sum(stats.norm.logpdf(z))
        df = 4
    else:
        ll0 = _gauss_ll(z - z.mean())
        df = 2
    if np.unique(male).size < 2:  # sex term not estimable
        df -= 1
    return stats.chi2.sf(max(0.0, 2 * (ll1 - ll0)), df)


def harm_ucb(u, level=0.95):
    """Distribution-free upper bound on max one-sided 2.5%-tail exceedance (Clopper-Pearson, Bonferroni)."""
    n = len(u)
    a = (1 - level) / 2
    out = []
    for k in (np.sum(u < 0.025), np.sum(u > 0.975)):
        out.append(1.0 if k == n else stats.beta.ppf(1 - a, k + 1, n - k))
    return max(out)


def outside_count(u):
    return int(np.sum((u < 0.025) | (u > 0.975)))


def t5_clsi20(u_new):
    """CLSI EP28-A3c single-stage rule: reject transfer if >= 3 of 20 fall outside the central 95% RI."""
    assert len(u_new) == 20
    return int(outside_count(u_new) >= 3)


def binom_crit(n, alpha=ALPHA, p0=0.05):
    for c in range(n + 2):
        if stats.binom.sf(c - 1, n, p0) <= alpha:
            return c
    return n + 1


def t5b_binomial(u_new):
    n = len(u_new)
    return int(outside_count(u_new) >= binom_crit(n))


# ----------------------------------------------------------------------------
# Sequential conformal e-process (T6)
# ----------------------------------------------------------------------------
BINS = np.array([0.0, 0.025, 0.1, 0.5, 0.9, 0.975, 1.0])
LAMBDAS = np.array([0.2, 0.4, 0.6, 0.8, 1.0])
PRIOR_TOTAL = 6.0


def sequential_conformal_p(u_seq, cal_sorted, rng):
    """Smoothed conformal p-values of a sequence against bag = calibration + earlier new points.

    u_seq: (R, T) array of PITs for R independent sequences sharing one calibration set.
    Returns (R, T) p-values; under exchangeability of (cal, new) they are iid U(0,1) (Vovk et al. 2005).
    """
    R, T = u_seq.shape
    m = len(cal_sorted)
    below_cal = np.searchsorted(cal_sorted, u_seq, side="left")
    # earlier new points strictly below u_t
    below_new = np.zeros((R, T), int)
    for t in range(1, T):
        below_new[:, t] = np.sum(u_seq[:, :t] < u_seq[:, [t]], axis=1)
    v = rng.random((R, T))
    # bag size before adding u_t is m + t; with u_t itself, m + t + 1 elements; no ties a.s.
    return (below_cal + below_new + v) / (m + np.arange(T)[None, :] + 1)


def eprocess(pseq):
    """Betting martingale on sequential conformal p-values. Returns (R, T) log-wealth.

    Bet at time t: f_t(p) = (1 - lam) + lam * h_{t-1}(p), h = histogram density of p_1..p_{t-1}
    on BINS with Dirichlet prior PRIOR_TOTAL * width; average over LAMBDAS. f_t integrates to 1 and is
    predictable, so each wealth process is a test martingale under H0; an average of test martingales
    is a test martingale.
    """
    R, T = pseq.shape
    w = np.diff(BINS)
    b = np.clip(np.searchsorted(BINS, pseq, side="right") - 1, 0, len(w) - 1)
    onehot = np.zeros((R, T, len(w)))
    onehot[np.arange(R)[:, None], np.arange(T)[None, :], b] = 1
    prev = np.cumsum(onehot, axis=1) - onehot  # counts strictly before t
    prior = PRIOR_TOTAL * w
    dens = (prev + prior) / (np.arange(T)[None, :, None] + PRIOR_TOTAL) / w  # density per bin
    h = np.take_along_axis(dens, b[..., None], axis=2)[..., 0]  # h_{t-1}(p_t)
    logw = np.zeros((len(LAMBDAS), R, T))
    for j, lam in enumerate(LAMBDAS):
        logw[j] = np.cumsum(np.log((1 - lam) + lam * h), axis=1)
    mx = logw.max(axis=0)
    return mx + np.log(np.mean(np.exp(logw - mx), axis=0))


def eprocess_reject_time(logM, alpha=ALPHA):
    """First t (1-based) with M_t >= 1/alpha; np.inf if never."""
    hit = logM >= np.log(1 / alpha)
    first = np.where(hit.any(axis=1), hit.argmax(axis=1) + 1, np.inf)
    return first


# ----------------------------------------------------------------------------
# Oracle (Neyman-Pearson) ceiling for harm-doubling alternatives
# ----------------------------------------------------------------------------

def oracle_power_location(n, delta, alpha=ALPHA):
    return stats.norm.cdf(np.sqrt(n) * delta - stats.norm.ppf(1 - alpha))


def oracle_power_scale(n, s, alpha=ALPHA):
    """UMP test of sigma=1 vs sigma=s>1 with known mean: reject if sum z^2 > chi2_{n,1-alpha}."""
    return stats.chi2.sf(stats.chi2.ppf(1 - alpha, n) / s ** 2, n)


def harm_doubling_alternatives(tail=0.025, harm=0.05):
    delta = stats.norm.ppf(1 - tail) - stats.norm.ppf(1 - harm)
    s = stats.norm.ppf(1 - tail) / stats.norm.ppf(1 - harm)
    return delta, s


def n_star(power=0.8, alpha=ALPHA):
    d, s = harm_doubling_alternatives()
    nl = next(n for n in range(1, 10_000) if oracle_power_location(n, d, alpha) >= power)
    ns = next(n for n in range(1, 10_000) if oracle_power_scale(n, s, alpha) >= power)
    return {"delta_star": d, "scale_star": s, "n_location": nl, "n_scale": ns, "N_star": max(nl, ns)}
