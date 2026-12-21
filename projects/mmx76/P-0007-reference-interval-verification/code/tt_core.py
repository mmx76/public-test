"""Core methods for the brain-chart transportability verification thread (thread 3).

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
    """Andrew's compatibility LRT on z. transport=False: intercept-only vs + age + sex (chi2_2).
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


# ----------------------------------------------------------------------------
# EXPLORATORY (added after outcomes were computed; see EXPLORATORY_T8c.md)
# Andrew's R30 age/sex PIT LRT: probit-PIT mean and log-variance on (1, age, sex, age x sex).
# ----------------------------------------------------------------------------

def _hetero_ll(z, X):
    k = X.shape[1]

    def nll(th):
        mu = X @ th[:k]
        ls = np.clip(X @ th[k:], -10, 10)
        return np.sum(ls + 0.5 * ((z - mu) / np.exp(ls)) ** 2)

    b0, *_ = np.linalg.lstsq(X, z, rcond=None)
    s0 = np.log(np.std(z - X @ b0) + 1e-6)
    th0 = np.r_[b0, s0, np.zeros(k - 1)]
    r = optimize.minimize(nll, th0, method="BFGS")
    return -r.fun - 0.5 * len(z) * np.log(2 * np.pi)


def t8c_lrt_r30(z, age, male, transport=False):
    """transport=False: intercept-only mean/log-sd vs (1, age, sex, age x sex) in both (chi2_6), as in R30.
    transport=True: z ~ N(0,1) vs the full model (chi2_8)."""
    a = (np.asarray(age, float) - 50.0) / 20.0
    m = np.asarray(male, float)
    X = np.column_stack([np.ones(len(z)), a, m, a * m])
    if np.unique(m).size < 2:
        X = X[:, :2]
    k = X.shape[1]
    ll1 = _hetero_ll(z, X)
    if transport:
        ll0, df = np.sum(stats.norm.logpdf(z)), 2 * k
    else:
        ll0, df = _gauss_ll(z - z.mean()), 2 * (k - 1)
    return stats.chi2.sf(max(0.0, 2 * (ll1 - ll0)), df)


# ----------------------------------------------------------------------------
# REVISION R1 additions (post hoc, labelled exploratory / robustness in the report)
# ----------------------------------------------------------------------------

def _design_as(age, male):
    a = (np.asarray(age, float) - 50.0) / 20.0
    m = np.asarray(male, float)
    X = np.column_stack([np.ones(len(a)), a, m])
    return X if np.unique(m).size > 1 else X[:, :2]


def t8_exact_f(z, age, male):
    """T8 with its exact reference: F-test of intercept-only vs + age + sex in a Gaussian linear model on z."""
    X = _design_as(age, male)
    n, p = X.shape
    b, *_ = np.linalg.lstsq(X, z, rcond=None)
    rss1 = np.sum((z - X @ b) ** 2)
    rss0 = np.sum((z - z.mean()) ** 2)
    q = p - 1
    F = ((rss0 - rss1) / q) / (rss1 / (n - p))
    return stats.f.sf(F, q, n - p)


def _t8b_stat(Z, X):
    """Vectorized LRT statistic of z ~ N(0,1) vs z ~ N(X b, s^2). Z: (B, n)."""
    n = X.shape[0]
    H = X @ np.linalg.pinv(X)
    R = Z - Z @ H.T
    rss = np.sum(R ** 2, axis=-1)
    ll1 = -0.5 * n * (np.log(2 * np.pi * rss / n) + 1)
    ll0 = -0.5 * n * np.log(2 * np.pi) - 0.5 * np.sum(Z ** 2, axis=-1)
    return 2 * (ll1 - ll0)


def t8b_mc(z, age, male, rng, B=999):
    """T8b with a Monte Carlo reference under z ~ N(0,1) given the observed covariates (exact if the chart is correct)."""
    X = _design_as(age, male)
    obs = _t8b_stat(z[None, :], X)[0]
    null = _t8b_stat(rng.standard_normal((B, len(z))), X)
    return (1 + np.sum(null >= obs)) / (B + 1)


def _t3_p_vec(Z):
    n = Z.shape[-1]
    m = Z.mean(-1)
    v = Z.var(-1, ddof=1)
    t = m / np.sqrt(v / n)
    pt = 2 * stats.t.sf(np.abs(t), n - 1)
    c = stats.chi2.cdf((n - 1) * v, n - 1)
    pv = 2 * np.minimum(c, 1 - c)
    return np.minimum(1.0, 2 * np.minimum(pt, pv))


class ZNull:
    """Exact null of the conformalized z-moment statistic (T1z) for (m, n)."""

    def __init__(self, n_draws=100_000, seed=11):
        self.n_draws, self.seed, self.cache = n_draws, seed, {}

    def get(self, n, m):
        if (n, m) not in self.cache:
            rng = np.random.default_rng([self.seed, n, m])
            out = np.empty(self.n_draws)
            chunk = max(1, min(self.n_draws, 2_000_000 // (m + n)))
            for s in range(0, self.n_draws, chunk):
                c = min(chunk, self.n_draws - s)
                pos = np.sort(np.argsort(rng.random((c, m + n)), axis=1)[:, :n], axis=1)
                k = pos - np.arange(n)[None, :]
                p = (k + rng.random((c, n))) / (m + 1)
                out[s:s + c] = _t3_p_vec(stats.norm.ppf(p))
            self.cache[(n, m)] = np.sort(out)
        return self.cache[(n, m)]


def t1z_conformal_zmoment(u_new, cal_sorted, znull: ZNull, rng):
    """T3's statistic applied to probit conformal p-values; exact under exchangeability (Theorem 1)."""
    p = conformal_pvalues(u_new, cal_sorted, rng)
    obs = _t3_p_vec(stats.norm.ppf(p)[None, :])[0]
    null = znull.get(len(u_new), len(cal_sorted))
    return (1 + np.searchsorted(null, obs, side="right")) / (1 + len(null))


class GroupChart(Chart):
    """REVISION R1 (neuroimaging M1 / statistician M5): SHASH chart with unit random intercepts in mu and log sigma
    (BrainChart-style). Random effects are estimated by penalized likelihood (Gaussian prior, MAP) with the prior
    variances updated from the estimated effects (a few EM-like rounds). The deployed chart for a new site sets the
    random effects to zero, so its width is the within-site width.
    """

    def __init__(self, n_knots: int = 5, rounds: int = 4):
        super().__init__("shash", n_knots)
        self.rounds = rounds

    def fit(self, age, male, y, group):
        y = np.asarray(y, float)
        self.ym, self.ys = y.mean(), y.std()
        ys = (y - self.ym) / self.ys
        self.spl = SplineTransformer(n_knots=self.n_knots, degree=3, extrapolation="linear")
        self.spl.fit(np.asarray(age, float).reshape(-1, 1))
        D = self._design(age, male)
        k = D.shape[1]
        self.k = k
        levels, gi = np.unique(np.asarray(group), return_inverse=True)
        G = len(levels)
        self.levels = levels

        def unpack(th):
            bm, bs = th[:k], th[k:2 * k]
            um, us = th[2 * k:2 * k + G], th[2 * k + G:2 * k + 2 * G]
            nu, ltau = th[-2], th[-1]
            return bm, bs, um, us, nu, ltau

        def f(th, lam_m, lam_s):
            bm, bs, um, us, nu, ltau = unpack(th)
            mu = D @ bm + um[gi]
            ls = np.clip(D @ bs + us[gi], -20, 20)
            sig = np.exp(ls)
            tau = np.exp(np.clip(ltau, -3, 3))
            r = (ys - mu) / sig
            ash = np.arcsinh(r)
            a = tau * ash - nu
            s = np.sinh(a)
            ll = np.log(tau) + np.log(np.cosh(a)) - 0.5 * np.log1p(r * r) - 0.5 * np.log(2 * np.pi) - 0.5 * s * s - ls
            pen = 0.5 * lam_m * np.sum(um ** 2) + 0.5 * lam_s * np.sum(us ** 2)
            dla = np.tanh(a) - s * np.cosh(a)
            gr = dla * tau / np.sqrt(1 + r * r) - r / (1 + r * r)
            g_mu = gr / sig            # d(-ll)/d mu = g_r / sigma
            g_ls = gr * r + 1          # d(-ll)/d log sigma
            g = np.concatenate([D.T @ g_mu, D.T @ g_ls,
                                np.bincount(gi, g_mu, G) + lam_m * um,
                                np.bincount(gi, g_ls, G) + lam_s * us,
                                [np.sum(dla)], [-np.sum(dla * tau * ash + 1)]])
            return -ll.sum() + pen, g

        base = Chart("shash", self.n_knots).fit(age, male, y)
        th = np.concatenate([base.theta[:k], base.theta[k:2 * k], np.zeros(2 * G), base.theta[-2:]])
        lam_m = lam_s = 10.0
        for _ in range(self.rounds):
            r = optimize.minimize(f, th, args=(lam_m, lam_s), jac=True, method="L-BFGS-B",
                                  options={"maxiter": 5000})
            th = r.x
            _, _, um, us, _, _ = unpack(th)
            lam_m = 1.0 / max(np.mean(um ** 2), 1e-4)
            lam_s = 1.0 / max(np.mean(us ** 2), 1e-4)
        self.converged = bool(r.success)
        self.re_sd_mu, self.re_sd_logsig = 1 / np.sqrt(lam_m), 1 / np.sqrt(lam_s)
        bm, bs, um, us, nu, ltau = unpack(th)
        self.unit_effects = dict(zip(levels, zip(um, us)))
        self.theta = np.concatenate([bm, bs, [nu, ltau]])
        return self
