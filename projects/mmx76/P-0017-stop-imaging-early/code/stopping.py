"""The halfway check and the replays. Works on arrays; knows nothing about any dataset.

A study is a set of people in an order. Its result, for one brain measure, is the p-value of a
group difference from a linear model with covariates and scanning site.
"""
import numpy as np
from scipy.stats import norm, t as tdist

FINAL_P = 0.05      # the full study "finds something" below this
HALF_P = 0.33       # the halfway check says stop above this
MIN_GROUP = 5       # fewer people than this in a group at the look: no check, go on


def rule_from_chance(chance=0.20, share=0.5, final_p=FINAL_P):
    """Two-sided p-value above which the chance of ending significant is under `chance`,
    if the trend so far continued (conditional power under the current trend)."""
    c = norm.ppf(1 - final_p / 2)
    z = (c + norm.ppf(chance) * np.sqrt(1 - share)) * np.sqrt(share)
    return 2 * norm.sf(z)


def design(group, covariates, site):
    """Columns: group, covariates, one column per site (they carry the intercept)."""
    s = np.unique(site)
    return np.column_stack([group.astype(float), covariates, (site[:, None] == s[None, :]).astype(float)])


def p_values(Y, X):
    """Two-sided p for the first column of X. Y: (..., n, measures), X: (..., n, columns).
    Sites with nobody in this part of the study give empty columns, handled by the pseudo-inverse."""
    Xt = np.swapaxes(X, -1, -2)
    G = np.linalg.pinv(Xt @ X, rcond=1e-9, hermitian=True)
    b = G @ (Xt @ Y)
    df = X.shape[-2] - np.linalg.matrix_rank(Xt @ X, tol=1e-6, hermitian=True)
    rss = ((Y - X @ b) ** 2).sum(-2)
    g = G[..., 0, 0]
    ok = (g > 1e-9) & (df > 1)
    with np.errstate(divide="ignore", invalid="ignore"):
        t = b[..., 0, :] / np.sqrt(rss / np.maximum(df, 1)[..., None] * g[..., None])
        p = 2 * tdist.sf(np.abs(t), np.maximum(df, 1)[..., None])
    return np.where(ok[..., None], p, np.nan)


def says_stop(Y, X, share=0.5, half_p=HALF_P):
    """The check on the first `share` of the people in this order."""
    n = X.shape[-2]
    m = int(np.ceil(share * n))
    y, x = Y[..., :m, :], X[..., :m, :]
    few = np.minimum((x[..., 0] > 0).sum(-1), (x[..., 0] <= 0).sum(-1)) < MIN_GROUP
    p = p_values(y, x)
    return np.where(few[..., None] | np.isnan(p), False, p > half_p)


def reorder(Y, X, idx):
    """idx: (orders, n) positions. Returns the same people in each order."""
    return Y[idx], X[idx]


def shuffles(n, k, rng):
    return np.argsort(rng.random((k, n)), axis=1)


def wrong_calls(stop, found):
    """The halfway call and the ending disagree: stopped a study that would have found
    something, or let one go on that found nothing."""
    return stop == found


def excess_wrong(Y, X, order, rng, k=1000, share=0.5):
    """One study. Wrong calls in `order`, and in k shuffled orders of the same people.
    Returns (share wrong in this order, array of k shares wrong when shuffled), averaged over measures."""
    found = p_values(Y, X) < FINAL_P
    real = wrong_calls(says_stop(Y[order], X[order], share), found).mean()
    y, x = reorder(Y, X, shuffles(len(X), k, rng))
    return real, wrong_calls(says_stop(y, x, share), found).mean(-1)


def h1_shares(stop, found):
    """Share of doomed studies caught, and share of the others wrongly stopped."""
    return (stop & ~found).sum() / max((~found).sum(), 1), (stop & found).sum() / max(found.sum(), 1)


def verdict_h1(wrong, line=0.10):
    """wrong: (low, high) interval for the share wrongly stopped."""
    return "supported" if wrong[1] < line else "contradicted" if wrong[0] > line else "inconclusive"


def verdict_h2(real, sites, line=0.10):
    """real, sites: (low, high) intervals for the extra wrong calls."""
    if real[1] < line and sites[1] < line:
        return "supported"
    if real[0] > line or sites[0] > line:
        return "contradicted"
    return "inconclusive"


def order_p_value(real, shuffled):
    """Permutation test: does the real order give more wrong calls than shuffled ones?"""
    return (1 + np.sum(np.asarray(shuffled) >= real - 1e-12)) / (1 + len(shuffled))


def stopped_given_ending(final_p, share=0.5, half_p=HALF_P):
    """Chance that the check stops a study that ends at `final_p`, over shuffled orders.
    Uses only that everyone is equally likely to come early (large-sample formula)."""
    zf, c = norm.isf(final_p / 2), norm.isf(half_p / 2)
    m, s = zf * np.sqrt(share), np.sqrt(1 - share)
    return norm.cdf((c - m) / s) - norm.cdf((-c - m) / s)


def pick(pool, k, rng, weight=None):
    """k different people from pool; with weights (from a bootstrap), more often the heavier ones."""
    if weight is None:
        return rng.choice(pool, k, replace=False)
    w = weight[pool]
    pool, w = pool[w > 0], w[w > 0]
    return pool[np.argsort(rng.exponential(size=len(pool)) / w)[:k]]
