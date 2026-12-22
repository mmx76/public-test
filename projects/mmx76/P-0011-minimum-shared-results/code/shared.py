"""What a new study can work out from each level of shared results. Written by AI (Claude).

Levels, from least to most:
    verdict   direction, whether p < 0.05, and n
    estimate  coefficient, standard error and n, from the model the earlier study ran
    moments   n, means and covariance matrix of the outcome, the exposure and every covariate
    raw       the people themselves
Every function takes one entry per earlier study. Each study keeps its own intercept, so a shift between studies
(a new laboratory, say) never counts as an effect. Arrays may carry leading batch dimensions.
"""
import math
from statistics import NormalDist
import numpy as np

Z = NormalDist().inv_cdf
CRIT, POWER = Z(.975), .90
cdf = np.vectorize(lambda x: .5 * math.erfc(-x / math.sqrt(2)), otypes=[float])


# --- what a study shares ---------------------------------------------------------------------------------------------
def moments(columns, w=None):
    """columns: (..., people, variables). Returns n, means and covariances (divided by n, not n - 1)."""
    a = np.asarray(columns, float)
    if w is None:
        mean = a.mean(-2)
        c = a - mean[..., None, :]
        return a.shape[-2], mean, np.einsum("...ij,...ik->...jk", c, c) / a.shape[-2]
    w = w / w.sum()
    mean = w @ a
    c = a - mean
    return len(a), mean, (c * w[:, None]).T @ c


def fit(n, cov, use, studies=1):
    """Least squares from a covariance matrix. use = [outcome, exposure, covariates...] as positions.
    Returns the exposure's coefficient, its standard error, and v = n x SE^2, the variance one person contributes."""
    y, x = use[0], list(use[1:])
    A = cov[..., np.ix_(x, x)[0], np.ix_(x, x)[1]]
    empty = np.einsum("...jj->...j", A) == 0              # a category nobody in these studies belongs to is left out
    A = A + empty[..., None] * np.eye(len(x))
    b = cov[..., x, y]
    inv = np.linalg.inv(A)
    beta = np.einsum("...jk,...k->...j", inv, b)
    rss = cov[..., y, y] - np.einsum("...j,...j->...", beta, b)
    v = rss * inv[..., 0, 0] * n / (n - studies - len(x) + empty.sum(-1))
    return beta[..., 0], np.sqrt(v / n), v


# --- what the next study makes of it ---------------------------------------------------------------------------------
def pool_estimates(beta, se, n, keep=None):
    """Inverse-variance pooling over the last axis. keep marks the studies that shared anything."""
    keep = np.ones(np.shape(beta), bool) if keep is None else keep
    w = np.where(keep, 1 / np.square(se), 0.)
    tot = w.sum(-1)
    with np.errstate(all="ignore"):
        b, s = (w * beta).sum(-1) / tot, tot ** -.5
        return b, s, s ** 2 * np.where(keep, n, 0).sum(-1)


def pool_moments(n, cov, use, keep=None):
    """Adds the within-study covariances (last-but-two axis = study) and fits once. Equal to the raw-data fit."""
    n = np.broadcast_to(np.asarray(n, float), cov.shape[:-2])
    k = np.ones(n.shape) if keep is None else keep.astype(float)
    N, m = (n * k).sum(-1), k.sum(-1)
    empty = m == 0
    pooled = np.einsum("...s,...sjk->...jk", n * k, cov) / np.where(empty, 1, N)[..., None, None]
    pooled = np.where(empty[..., None, None], np.eye(cov.shape[-1]), pooled)
    with np.errstate(all="ignore"):
        b, s, v = fit(np.where(empty, np.nan, N), pooled, use, m)
    return b, s, v


def votes(positive, negative, silent):
    """Counts of significant positive, significant negative and non-significant studies of equal size.
    Returns the likelihood ratio z for 'no effect', signed (vote counting after Hedges and Olkin 1980)."""
    d = np.linspace(-8, 8, 3201)
    p, q = np.clip(cdf(d - CRIT), 1e-300, 1), np.clip(cdf(-d - CRIT), 1e-300, 1)
    s = np.clip(1 - p - q, 1e-300, 1)
    L = np.multiply.outer(positive, np.log(p)) + np.multiply.outer(negative, np.log(q)) + np.multiply.outer(silent, np.log(s))
    i = L.argmax(-1)
    lr = 2 * (np.take_along_axis(L, i[..., None], -1)[..., 0] - L[..., 1600])
    return np.sign(np.round(d[i], 9)) * np.sqrt(np.maximum(lr, 0))


def plan(beta, v):
    """People needed for 90% power at two-sided 5%, taking the earlier estimate at face value."""
    return (CRIT + Z(POWER)) ** 2 * v / np.square(beta)


def miss(n, beta, v, v_robust=None):
    """Chance that a study of n people does not reach p < 0.05 in the true direction.
    v is the variance the usual test assumes, and v_robust the one the estimate really has."""
    r = 1. if v_robust is None else np.sqrt(np.asarray(v_robust) / v)
    return cdf((CRIT - np.sqrt(np.asarray(n) / v) * np.abs(beta)) / r)


def missed(beta, planned_v, truth, truth_v, truth_robust):
    """Chance that the study planned from (beta, planned_v) misses the true effect. A wrong direction counts as missed."""
    n = plan(beta, planned_v)
    return n, np.where(beta * truth > 0, miss(n, truth, truth_v, truth_robust), 1.)


def fit_small(m, cov, use):
    """As fit, for one small study (m people) at a time: categories nobody belongs to, or that can't be told apart, are
    left out. Coefficient and v are nan if the exposure itself can't be told apart from the rest."""
    y, x = use[0], list(use[1:])
    A, b = cov[..., np.ix_(x, x)[0], np.ix_(x, x)[1]], cov[..., x, y]
    d = np.sqrt(np.maximum(np.einsum("...jj->...j", A), 0))
    d = np.where(d > 1e-6, d, 1.)
    val, vec = np.linalg.eigh(A / d[..., None] / d[..., None, :])
    good = val > 1e-8
    inv = np.einsum("...ij,...j,...kj->...ik", vec, np.where(good, 1 / np.where(good, val, 1), 0), vec) / d[..., None] / d[..., None, :]
    beta = np.einsum("...jk,...k->...j", inv, b)
    rss = cov[..., y, y] - np.einsum("...j,...j->...", beta, b)
    df = m - 1 - good.sum(-1)
    lost = np.where(good, 0, vec[..., 0, :] ** 2).sum(-1) > 1e-6
    ok = (df > 0) & ~lost & (rss > 0)
    v = np.where(ok, rss * inv[..., 0, 0] * m / np.where(df > 0, df, 1), np.nan)
    return np.where(ok, beta[..., 0], np.nan), v


def resample(columns, cluster, reps=10_000, seed=11):
    """Means of several columns over the same bootstrap samples of whole blood tests: (columns, reps)."""
    c, cluster = np.asarray(columns, float), np.asarray(cluster)
    ids = np.unique(cluster)
    tot = np.stack([c[:, cluster == i].sum(1) for i in ids], 1)
    m = np.array([(cluster == i).sum() for i in ids])
    k = np.random.default_rng(seed).integers(len(ids), size=(reps, len(ids)))
    return tot[:, k].sum(-1) / m[k].sum(1)


def bootstrap_mean(values, cluster, reps=10_000, seed=11):
    """Mean over pairs with a 95% interval from resampling whole blood tests."""
    values, cluster = np.asarray(values, float), np.asarray(cluster)
    ids = np.unique(cluster)
    tot = np.array([values[cluster == i].sum() for i in ids])
    m = np.array([(cluster == i).sum() for i in ids])
    k = np.random.default_rng(seed).integers(len(ids), size=(reps, len(ids)))
    return values.mean(), *np.quantile(tot[k].sum(1) / m[k].sum(1), [.025, .975])
