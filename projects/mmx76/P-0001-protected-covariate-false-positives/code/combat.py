"""ComBat (Johnson et al. 2007) with parametric empirical Bayes, location and scale,
following the neuroCombat conventions, plus a fit-then-apply ("predict") step.

Y is n x V (subjects x features). batch is an integer array of length n (0..S-1).
X is an n x p covariate matrix without an intercept (the batch dummies act as one).
"""
import numpy as np


def _priors(gamma_hat, delta_hat):
    gamma_bar = gamma_hat.mean(axis=1)
    t2 = gamma_hat.var(axis=1, ddof=1)
    m = delta_hat.mean(axis=1)
    s2 = delta_hat.var(axis=1, ddof=1)
    a = (2 * s2 + m ** 2) / s2
    b = (m * s2 + m ** 3) / s2
    return gamma_bar, t2, a, b


def _eb(sdat, gamma_hat, delta_hat, gamma_bar, t2, a, b, conv=1e-4, max_iter=1000):
    n = sdat.shape[0]
    g_old, d_old = gamma_hat.copy(), delta_hat.copy()
    for _ in range(max_iter):
        g_new = (t2 * n * gamma_hat + d_old * gamma_bar) / (t2 * n + d_old)
        sum2 = ((sdat - g_new) ** 2).sum(axis=0)
        d_new = (0.5 * sum2 + b) / (n / 2.0 + a - 1.0)
        change = max(np.max(np.abs(g_new - g_old) / np.abs(g_old)),
                     np.max(np.abs(d_new - d_old) / np.abs(d_old)))
        g_old, d_old = g_new, d_new
        if change < conv:
            break
    return g_new, d_new


def fit(Y, batch, X):
    """Fit ComBat. Returns a dict of parameters that `apply` uses."""
    Y = np.asarray(Y, float)
    n, V = Y.shape
    S = int(batch.max()) + 1
    B = np.zeros((n, S))
    B[np.arange(n), batch] = 1.0
    D = np.hstack([B, X]) if X is not None and X.shape[1] else B
    coef, *_ = np.linalg.lstsq(D, Y, rcond=None)
    n_s = B.sum(axis=0)
    grand_mean = (n_s / n) @ coef[:S]
    beta = coef[S:]
    var_pooled = ((Y - D @ coef) ** 2).mean(axis=0)
    stand_mean = grand_mean + (X @ beta if beta.shape[0] else 0.0)
    sdat = (Y - stand_mean) / np.sqrt(var_pooled)
    gamma_hat = np.vstack([sdat[batch == s].mean(axis=0) for s in range(S)])
    delta_hat = np.vstack([sdat[batch == s].var(axis=0, ddof=1) for s in range(S)])
    gamma_bar, t2, a, b = _priors(gamma_hat, delta_hat)
    gamma_star = np.empty_like(gamma_hat)
    delta_star = np.empty_like(delta_hat)
    for s in range(S):
        g, d = _eb(sdat[batch == s], gamma_hat[s], delta_hat[s], gamma_bar[s], t2[s], a[s], b[s])
        gamma_star[s], delta_star[s] = g, d
    return dict(grand_mean=grand_mean, beta=beta, var_pooled=var_pooled,
                gamma_star=gamma_star, delta_star=delta_star,
                gamma_hat=gamma_hat, delta_hat=delta_hat,
                gamma_bar=gamma_bar, t2=t2, a=a, b=b)


def apply(params, Y, batch, X):
    """Harmonize Y with fitted parameters (the predict step when Y holds new subjects)."""
    Y = np.asarray(Y, float)
    stand_mean = params["grand_mean"] + (X @ params["beta"] if params["beta"].shape[0] else 0.0)
    sd = np.sqrt(params["var_pooled"])
    sdat = (Y - stand_mean) / sd
    adj = (sdat - params["gamma_star"][batch]) / np.sqrt(params["delta_star"][batch])
    return adj * sd + stand_mean


def combat(Y, batch, X):
    return apply(fit(Y, batch, X), Y, batch, X)
