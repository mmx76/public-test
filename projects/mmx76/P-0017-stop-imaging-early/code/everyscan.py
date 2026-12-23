"""Evidence after every scan for one group difference, with covariates and scanning site.

After each person, the linear model  measure = group + covariates + site + noise  is updated, and the
t statistic of the group difference gives three likelihood ratios. Each depends on the data only
through t, which doesn't change if a measure is shifted, rescaled or adjusted for the covariates.

d is the group difference in SDs of the noise. `g` is the variance factor of the estimate, so
t = (estimate / noise SD) / sqrt(g), and t has a noncentral t distribution with centre d / sqrt(g).
"""
import numpy as np
from scipy.special import gammaln
from scipy.stats import t as tdist

D_MIN = 0.5            # smallest difference that matters, in SDs
ALPHA, BETA = 0.05, 0.20
E_EFFECT = 1 / ALPHA   # stop for an effect at 20
E_NOTHING = 1 / BETA   # stop for nothing at 5, in both directions
TAU = 0.5              # how large effects are expected to be, for the effect e-value only
WALD = ((1 - BETA) / ALPHA, BETA / (1 - ALPHA))
BIG = 1e7

_x, _w = np.polynomial.hermite.hermgauss(10)


def t_path(Y, X):
    """Y: (orders, n, measures), X: (orders, n, columns), first column = group.
    Returns t (orders, n, measures), g (orders, n), df (orders, n). Undefined values are nan."""
    B, n, M = Y.shape
    p = X.shape[-1]
    P = np.broadcast_to(np.eye(p) * BIG, (B, p, p)).copy()
    b, rss, rank = np.zeros((B, p, M)), np.zeros((B, M)), np.zeros(B)
    T, G, D = np.full((B, n, M), np.nan), np.full((B, n), np.nan), np.zeros((B, n))
    for i in range(n):
        x = X[:, i]
        Px = np.einsum("bij,bj->bi", P, x)
        f = 1 + np.einsum("bi,bi->b", x, Px)
        v = Y[:, i] - np.einsum("bi,bim->bm", x, b)
        rank += f > 1e4                       # this person opened a new direction (a new site, say)
        rss += np.where((f > 1e4)[:, None], 0, v * v / f[:, None])
        K = Px / f[:, None]
        b += K[:, :, None] * v[:, None, :]
        P -= K[:, :, None] * Px[:, None, :]
        df = i + 1 - rank
        g = P[:, 0, 0]
        ok = (df >= 3) & (g < 1e3)
        D[:, i] = df
        G[ok, i] = g[ok]
        with np.errstate(divide="ignore", invalid="ignore"):
            T[ok, i] = b[ok, 0] / np.sqrt(rss[ok] / df[ok, None] * g[ok, None])
    return T, G, D


def log_lr(t, g, df, d):
    """log density of t if the true difference is d, minus log density if it is 0."""
    g, df = g[..., None], df[..., None]
    lam = d / np.sqrt(g)
    a = lam * t / np.sqrt(df + t * t)

    def logint(a):                            # log of the integral of y^df exp(-y^2/2 + a y), y > 0
        m = (a + np.sqrt(a * a + 4 * df)) / 2
        s = 1 / np.sqrt(1 + df / m ** 2)
        y = m[..., None] + np.sqrt(2) * s[..., None] * _x
        yp = np.maximum(y, 1e-300)
        h = np.where(y > 0, df[..., None] * np.log(yp) - y * y / 2 + a[..., None] * y + _x ** 2, -np.inf)
        k = h.max(-1, keepdims=True)
        return np.log((_w * np.exp(h - k)).sum(-1)) + k[..., 0] + np.log(s) + .5 * np.log(2)
    return -lam ** 2 / 2 + logint(a) - (df - 1) / 2 * np.log(2) - gammaln((df + 1) / 2)


def log_e_effect(t, g, df, tau=TAU):
    """e-value against 'no difference'. d ~ Normal(0, tau^2) under the alternative (closed form)."""
    g, df = g[..., None], df[..., None]
    k = 1 + tau ** 2 / g
    return -.5 * np.log(k) - (df + 1) / 2 * (np.log1p(t * t / (df * k)) - np.log1p(t * t / df))


def paths(Y, X):
    """Log evidence after every scan. Undefined early values count as no evidence (0)."""
    T, G, D = t_path(Y, X)
    with np.errstate(divide="ignore", invalid="ignore"):
        up, down = log_lr(T, G, D, D_MIN), log_lr(T, G, D, -D_MIN)
        out = dict(effect=log_e_effect(T, G, D), not_up=-up, not_down=-down, wald=np.logaddexp(up, down) - np.log(2))
    return {k: np.nan_to_num(v, nan=0., posinf=700, neginf=-700) for k, v in out.items()}


def first(cross):
    """Index of the first True along the scans, or n if never."""
    return np.where(cross.any(1), cross.argmax(1), cross.shape[1])


def decide(pa):
    """Calls: 1 effect, -1 nothing that matters, 0 no answer by the end. Also scans used."""
    n = pa["effect"].shape[1]
    e = first(pa["effect"] >= np.log(E_EFFECT))
    z = np.maximum(first(pa["not_up"] >= np.log(E_NOTHING)), first(pa["not_down"] >= np.log(E_NOTHING)))
    w1, w0 = first(pa["wald"] >= np.log(WALD[0])), first(pa["wald"] <= np.log(WALD[1]))
    out = {}
    for k, a, b in (("every scan", e, z), ("wald", w1, w0)):
        s = np.minimum(a, b)
        out[k] = (np.where(s == n, 0, np.where(a <= b, 1, -1)), np.minimum(s + 1, n))
    return out


def reaches(pa):
    """Largest log evidence reached at any scan, for checking error rates."""
    return dict(effect=pa["effect"].max(1), nothing=np.minimum(pa["not_up"].max(1), pa["not_down"].max(1)))


def ending(Y, X):
    """The full study: p-value and estimated d for each measure. Y: (..., n, measures)."""
    Xt = np.swapaxes(X, -1, -2)
    G = np.linalg.pinv(Xt @ X, rcond=1e-9, hermitian=True)
    b = G @ (Xt @ Y)
    df = X.shape[-2] - np.linalg.matrix_rank(Xt @ X, tol=1e-6, hermitian=True)
    s = np.sqrt(((Y - X @ b) ** 2).sum(-2) / np.asarray(df)[..., None])
    d = b[..., 0, :] / s
    return 2 * tdist.sf(np.abs(d) / np.sqrt(G[..., 0, 0][..., None]), np.asarray(df)[..., None]), d


def wrong(call, p, d):
    """The check stopped with an answer that the full study contradicts: 'effect' where the full study
    has p >= 0.05, or 'nothing that matters' where it estimates a difference of D_MIN or more."""
    return ((call == 1) & (p >= 0.05)) | ((call == -1) & (np.abs(d) >= D_MIN))


def halfway(Y, X, planned):
    """The simple alternative, on the first `planned` people of each order: one look at half of them,
    stop if p > 0.33, otherwise scan all and test at 0.05. Returns calls and scans used."""
    m = planned // 2
    p1, _ = ending(Y[:, :m], X[:, :m])
    p2, _ = ending(Y[:, :planned], X[:, :planned])
    stop = p1 > 0.33
    return np.where(stop, -1, np.where(p2 < 0.05, 1, 0)), np.where(stop, m, planned)


def design(group, covariates, site):
    """Columns: group, covariates, one column per site (they carry the intercept)."""
    s = np.unique(site)
    return np.column_stack([group.astype(float), covariates, (site[:, None] == s[None, :]).astype(float)])


def shuffles(n, k, rng):
    """k random orders of n people."""
    return np.argsort(rng.random((k, n)), axis=1)


def pick(pool, k, rng, weight=None):
    """k different people from pool; with weights (from a bootstrap), more often the heavier ones."""
    if weight is None:
        return rng.choice(pool, k, replace=False)
    w = weight[pool]
    pool, w = pool[w > 0], w[w > 0]
    return pool[np.argsort(rng.exponential(size=len(pool)) / w)[:k]]


def order_p_value(real, shuffled):
    """Permutation test: does the real order give more wrong calls than shuffled ones?"""
    return (1 + np.sum(np.asarray(shuffled) >= real - 1e-12)) / (1 + len(shuffled))


def verdict_h1(low, high, line=0.50):
    """Interval for the share of doomed studies caught."""
    return "supported" if low > line else "contradicted" if high < line else "inconclusive"


def verdict_h2(real, sites, line=0.05):
    """Intervals (low, high) for the extra wrong calls, in real order and site by site."""
    if real[1] < line and sites[1] < line:
        return "supported"
    return "contradicted" if real[0] > line or sites[0] > line else "inconclusive"
