"""GG, BCT and BCCG distributions, in the parameterisation of the R package gamlss.dist.

Parameters are tuples (mu, sigma, nu) for GG and (mu, sigma, nu, tau) for BCT. BCCG is BCT with infinite tau. The formulas are written out here so that
the Python and R versions do the same arithmetic, step for step. Keep this file in line with r/R/families.R.
"""
import numpy as np
from scipy.special import (digamma, gammainc, gammaincc, gammainccinv, gammaincinv, gammaln, ndtr, ndtri,
                           polygamma, stdtr, stdtrit)

NAMES = {"GG": ("mu", "sigma", "nu"), "BCT": ("mu", "sigma", "nu", "tau"), "BCCG": ("mu", "sigma", "nu")}
SMALL_NU = 1e-3   # nu closer to zero than this is set to it: the formulas divide by nu
MAX_TAU = 1e5     # a BCT tail this light is a normal tail


def shift(par, a, b, unit=None):
    """Parameters at a site whose offsets are a in log(mu), or a times unit in mu itself, and b in log(sigma)."""
    return (par[0] * np.exp(a) if unit is None else par[0] + a * unit, par[1] * np.exp(b)) + tuple(par[2:])


def _pt(z, v):
    return np.where(np.isinf(v), ndtr(z), stdtr(np.where(np.isinf(v), 1.0, v), z))


def _qt(p, v):
    return np.where(np.isinf(v), ndtri(p), stdtrit(np.where(np.isinf(v), 1.0, v), p))


def _gg_parts(par):
    mu, sigma, nu = par
    return mu, nu, 1 / (sigma * nu) ** 2


def _bct_bound(sigma, nu):
    return 1 / (sigma * np.abs(nu))


def tails(y, par, family):
    """P(Y <= y) and P(Y > y), each computed directly so that neither loses precision."""
    with np.errstate(all="ignore"):
        if family == "GG":
            mu, nu, th = _gg_parts(par)
            x = th * np.exp(nu * np.log(y / mu))
            lo, hi = gammainc(th, x), gammaincc(th, x)
            return np.where(nu > 0, lo, hi), np.where(nu > 0, hi, lo)
        mu, sigma, nu, tau = par
        z, b = np.expm1(nu * np.log(y / mu)) / (nu * sigma), _bct_bound(sigma, nu)
        inside, below = _pt(b, tau), _pt(-b, tau)
        pos = nu > 0
        lower = np.where(pos, _pt(z, tau) - below, _pt(z, tau)) / inside
        upper = np.where(pos, _pt(-z, tau), _pt(-z, tau) - below) / inside
        return np.clip(lower, 0, 1), np.clip(upper, 0, 1)


def zscore(y, par, family):
    """The person's z-score under the chart: the standard normal value with the same centile."""
    lower, upper = tails(y, par, family)
    return np.where(lower < upper, ndtri(lower), -ndtri(upper))


def quantile(z, par, family):
    """The measure whose z-score is z."""
    z = np.asarray(z, float)
    p = ndtr(-np.abs(z))                                    # the smaller tail
    left = z < 0
    with np.errstate(all="ignore"):
        if family == "GG":
            mu, nu, th = _gg_parts(par)
            low_side = left == (nu > 0)
            x = np.where(low_side, gammaincinv(th, p), gammainccinv(th, p))
            return mu * np.exp(np.log(x / th) / nu)
        mu, sigma, nu, tau = par
        b = _bct_bound(sigma, nu)
        inside, below = _pt(b, tau), _pt(-b, tau)
        extra = np.where(left == (nu > 0), below, 0)        # the part of the t distribution that is cut off
        t = _qt(p * inside + extra, tau)
        t = np.where(left, t, -t)
        return mu * np.exp(np.log(np.maximum(1 + nu * sigma * t, 0)) / nu)


def _log_t_pdf(z, v):
    f = np.where(np.isinf(v), 1.0, v)
    t = gammaln((f + 1) / 2) - gammaln(f / 2) - 0.5 * np.log(np.pi * f) - (f + 1) / 2 * np.log1p(z * z / f)
    return np.where(np.isinf(v), -0.5 * (z * z + np.log(2 * np.pi)), t)


def _gamma_terms(th):
    """th*log(th) - th - lgamma(th), log(th) - digamma(th) and th*trigamma(th) - 1. Series for large th, where the
    direct forms subtract nearly equal numbers."""
    big = th > 50
    s, t = np.where(big, th, 50.0), np.where(big, 50.0, th)
    u = 1 / (s * s)
    a = 0.5 * np.log(s / (2 * np.pi)) - (1 / 12 - u * (1 / 360 - u * (1 / 1260 - u / 1680))) / s
    d = 0.5 / s + u * (1 / 12 - u * (1 / 120 - u * (1 / 252 - u / 240)))
    e = 0.5 / s + u * (1 / 6 - u * (1 / 30 - u * (1 / 42 - u / 30)))
    return (np.where(big, a, t * np.log(t) - t - gammaln(t)), np.where(big, d, np.log(t) - digamma(t)),
            np.where(big, e, t * polygamma(1, t) - 1))


def loglik(y, par, family, a, b, unit=None, derivatives=True):
    """Log-likelihood of the site offsets a and b, with its gradient and second derivatives (aa, ab, bb)."""
    par = shift(par, a, b, unit)
    if np.any(par[0] <= 0):
        return -np.inf
    if family == "GG":
        mu, nu, th = _gg_parts(par)
        w = nu * np.log(y / mu)
        ew = np.expm1(w)
        g0, g1, g2 = _gamma_terms(th)
        f = np.sum(np.log(np.abs(nu)) - np.log(y) + g0 + th * (w - ew))
        if not derivatives:
            return f
        A = g1 + w - ew
        return (f, *_totals(mu, unit, nu * th * ew, -2 * th * A, -nu * nu * th * (ew + 1), -2 * nu * th * ew, 4 * th * (A - g2)))
    mu, sigma, nu, tau = par
    l = np.log(y / mu)
    e = np.exp(nu * l) / sigma
    z = np.expm1(nu * l) / (nu * sigma)
    c = _bct_bound(sigma, nu)
    log_inside = np.log(_pt(c, tau))
    f = np.sum(nu * l - np.log(y) - np.log(sigma) + _log_t_pdf(z, tau) - log_inside)
    if not derivatives:
        return f
    k = 1 / tau
    s1 = -(1 + k) * z / (1 + k * z * z)
    s2 = -(1 + k) * (1 - k * z * z) / (1 + k * z * z) ** 2
    h = np.exp(_log_t_pdf(c, tau) - log_inside)
    dh = h * (-(1 + k) * c / (1 + k * c * c) - h)
    return (f, *_totals(mu, unit, -nu - s1 * e, -1 - s1 * z + c * h, s2 * e * e + s1 * nu * e, s2 * e * z + s1 * e,
                        s2 * z * z + s1 * z - c * h - c * c * dh))


def _totals(mu, unit, ga, gb, haa, hab, hbb):
    """Sums over people, after changing from log(mu) to mu itself when the offset is in mu."""
    if unit is not None:
        d = unit / mu
        ga, haa, hab = ga * d, (haa - ga) * d * d, hab * d
    return np.array([np.sum(ga), np.sum(gb)]), np.array([np.sum(haa), np.sum(hab), np.sum(hbb)])
