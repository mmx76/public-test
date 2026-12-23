"""Adjust a GAMLSS brain chart to a new site with a few local healthy people. Keep in line with r/R/adjust.R."""
import warnings
from dataclasses import dataclass, field

import numpy as np
from scipy.optimize import brentq
from scipy.special import ndtr, ndtri, stdtr, stdtrit

from ._families import MAX_TAU, NAMES, SMALL_NU, loglik, quantile, shift, tails, zscore

METHODS = {"eb": "empirical Bayes refit", "adjusted": "refit with prediction adjustment", "plain": "plain refit",
           "shift": "shift only", "none": "chart as it is"}
LIMIT = 2.0        # offsets stay within a factor of exp(2), about 7, of the chart (or twice its mu, for mu_link "identity")
FEWEST = 5         # the smallest number of local people the methods were tested with
NO_SPREAD = 1e-3   # below this the chart is treated as having found no difference between its sites
MIN_SD = 1e-4      # a between-site SD of zero is set to this, which keeps the offset at zero
_x, _w = np.polynomial.hermite_e.hermegauss(7)
GRID = np.array([(a, b) for a in _x for b in _x])
GRID_W = np.array([a * b for a in _w / _w.sum() for b in _w / _w.sum()])


@dataclass
class AdjustedChart:
    """A chart adjusted to one site, for one measure. Made by adjust_chart()."""
    family: str
    method: str
    level: float
    n: int
    mu_shift: float               # the site's offset in log(mu), or in mu itself when mu_link is "identity"
    sigma_shift: float            # the site's offset in log(sigma)
    cutoff: float                 # a person is flagged when their z-score under the refitted chart is beyond this
    mu_link: str = "log"
    loglik: float = None          # log-likelihood of the local people under the adjusted chart
    site_sd: tuple = None
    age_range: tuple = None
    typical: tuple = field(default=None, repr=False)
    unit: float = field(default=None, repr=False)            # the unit offsets in mu are worked out in, for mu_link "identity"
    nodes: np.ndarray = field(default=None, repr=False)
    weights: np.ndarray = field(default=None, repr=False)

    def __str__(self):
        pct = lambda v: f"{100 * np.expm1(v):+.1f}%"
        location = pct(self.mu_shift) if self.mu_link == "log" else f"{self.mu_shift:+.4g}"
        return "\n".join([
            f"{self.family} chart adjusted to a new site",
            f"  method:        {METHODS[self.method]} (\"{self.method}\")",
            f"  local people:  {self.n}",
            f"  location (mu): {location} against the chart",
            f"  spread (sigma): {pct(self.sigma_shift)} against the chart",
            f"  {100 * self.level:g}% range:     z beyond {self.cutoff:.3f} (usual cutoff {ndtri((1 + self.level) / 2):.3f})"])


def _clean(params, family, size=None):
    if family not in NAMES:
        raise ValueError("family must be \"GG\", \"BCT\" or \"BCCG\"")
    try:
        par = [np.atleast_1d(np.asarray(params[k], float)) for k in NAMES[family]]
    except (KeyError, IndexError, TypeError):
        raise ValueError(f"params needs {', '.join(NAMES[family])} for a {family} chart") from None
    size = max(len(p) for p in par) if size is None else size
    if any(len(p) not in (1, size) for p in par):
        raise ValueError("params needs one value per person, or one value for everyone")
    par = [np.broadcast_to(p, size).astype(float) for p in par]
    if not all(np.isfinite(p).all() for p in par):
        raise ValueError("params has missing or infinite values")
    if any((p <= 0).any() for i, p in enumerate(par) if i != 2):
        raise ValueError("mu, sigma and tau must be above zero (give them on their natural scale, not as logs)")
    par[2] = np.where(np.abs(par[2]) < SMALL_NU, SMALL_NU, par[2])
    if family == "BCT":
        par[3] = np.minimum(par[3], MAX_TAU)
    if family == "BCCG":
        par.append(np.full(size, np.inf))
    return tuple(par)


def _refit(y, par, family, both, sd=None, unit=None):
    """The offsets with the highest likelihood (sd None) or posterior density, by Newton's method."""
    prec = np.zeros(2) if sd is None else 1 / np.square(sd)
    o = np.zeros(2)

    def value(o):
        v = loglik(y, par, family, o[0], o[1], unit, derivatives=False) - 0.5 * np.sum(prec * o * o)
        return v if np.isfinite(v) else -np.inf

    f = value(o)
    for _ in range(200):
        _, g, h = loglik(y, par, family, o[0], o[1], unit)
        g = g - prec * o
        A = np.array([[prec[0] - h[0], -h[1]], [-h[1], prec[1] - h[2]]])
        if not both:
            step = np.array([g[0] / max(abs(A[0, 0]), 1e-8), 0.0])
        else:                                                # make the curvature positive where the likelihood isn't concave
            half, gap = (A[0, 0] + A[1, 1]) / 2, np.hypot((A[0, 0] - A[1, 1]) / 2, A[0, 1])
            low = half - gap
            if low < 1e-8 * (half + gap) or half + gap <= 0:
                A = A + np.eye(2) * (abs(low) + 1e-3 * (abs(half) + gap) + 1e-8)
            det = A[0, 0] * A[1, 1] - A[0, 1] ** 2
            step = np.array([A[1, 1] * g[0] - A[0, 1] * g[1], A[0, 0] * g[1] - A[0, 1] * g[0]]) / det
        step = np.clip(step, -1, 1)
        for _ in range(60):
            new = np.clip(o + step, -LIMIT, LIMIT)
            fn = value(new)
            if fn >= f - 1e-11 * (1 + abs(f)):
                break
            step = step / 2
        else:
            break
        moved = np.max(np.abs(new - o))
        o, f = new, fn
        if moved < 1e-10:
            break
    return o


def _posterior(y, par, family, mode, sd, unit=None):
    """A small weighted set of plausible offsets around the mode (adaptive Gauss-Hermite quadrature)."""
    prec = 1 / np.square(sd)
    _, _, h = loglik(y, par, family, mode[0], mode[1], unit)
    A = np.array([[prec[0] - h[0], -h[1]], [-h[1], prec[1] - h[2]]])
    L = np.linalg.cholesky(np.linalg.inv(A))
    nodes = mode + GRID @ L.T
    lp = np.array([loglik(y, par, family, a, b, unit, derivatives=False) - 0.5 * np.sum(prec * np.array([a, b]) ** 2)
                   for a, b in nodes])
    lp = np.where(np.isfinite(lp), lp, -np.inf)
    w = np.log(GRID_W) + 0.5 * np.sum(GRID ** 2, 1) + lp
    w = np.exp(w - w.max())
    return nodes, w / w.sum()


def _beyond(r, chart):
    """How often a new local healthy person has a z-score further from zero than r, allowing for the few local people."""
    r = np.minimum(np.abs(np.asarray(r, float)), 30)
    if chart.method == "adjusted":
        return 2 * stdtr(chart.n - 1, -r * np.sqrt((chart.n - 1) / (chart.n + 1)))
    if chart.method != "eb":
        return 2 * ndtr(-r)
    mode = _at_site(chart, chart.typical)
    lo, hi = quantile(-r, mode, chart.family), quantile(r, mode, chart.family)
    out = np.zeros(r.shape)
    for (a, b), w in zip(chart.nodes[chart.weights > 0], chart.weights[chart.weights > 0]):
        site = shift(chart.typical, a, b, chart.unit)
        out = out + w * (tails(lo, site, chart.family)[0] + tails(hi, site, chart.family)[1])
    return out


def _at_site(chart, par):
    a = chart.mu_shift if chart.unit is None else chart.mu_shift / chart.unit
    return shift(par, a, chart.sigma_shift, chart.unit)


def _cutoff(chart):
    alpha = 1 - chart.level
    if chart.method == "adjusted":
        return float(-stdtrit(chart.n - 1, alpha / 2) * np.sqrt((chart.n + 1) / (chart.n - 1)))
    if chart.method != "eb":
        return float(-ndtri(alpha / 2))
    return brentq(lambda c: np.log(max(float(_beyond(c, chart)), 1e-300) / alpha), 0, 30, xtol=1e-12, rtol=1e-14)


def adjust_chart(y, params, family, site_sd=None, method="eb", level=0.95, age=None, mu_link="log"):
    """Adjust a chart to a new site with a few local healthy people.

    y        the measure in each local person
    params   the chart's parameters for each of them, for their age and sex and with the site effect set to zero:
             a dict or data frame with mu, sigma, nu, and tau for BCT, on their natural scale (not as logs)
    family   "GG", "BCT" or "BCCG", as in the R package gamlss.dist
    site_sd  two numbers: how much the chart's own sites vary, as the standard deviation of its site effects in
             log(mu) and in log(sigma). Needed for "eb"
    method   "eb", "adjusted", "plain", "shift" or "none" (the guide says which to use)
    level    size of the reference range, 0.95 for a 95% range
    age      their ages, if you want a warning when the chart is used outside them
    mu_link  the chart's link for mu. With "log" a site is some percentage above or below the chart. With "identity" it is
             above or below by some amount, and the first number of site_sd is in the units of the measure
    """
    if mu_link not in ("log", "identity"):
        raise ValueError("mu_link must be \"log\" or \"identity\"")
    if method not in METHODS:
        raise ValueError("method must be one of " + ", ".join(f'"{m}"' for m in METHODS))
    if not 0 < level < 1:
        raise ValueError("level must be between 0 and 1, such as 0.95")
    if method == "none":
        if family not in NAMES:
            raise ValueError("family must be \"GG\", \"BCT\" or \"BCCG\"")
        chart = AdjustedChart(family, method, level, 0, 0.0, 0.0, 0.0, mu_link)
        chart.cutoff = _cutoff(chart)
        return chart
    y = np.atleast_1d(np.asarray(y, float))
    n = len(y)
    if not np.isfinite(y).all() or (y <= 0).any():
        raise ValueError("y must be above zero, with no missing values")
    par = _clean(params, family, n)
    if method in ("plain", "adjusted") and n < 3:
        raise ValueError(f'method "{method}" needs at least 3 local people')
    if n < 1:
        raise ValueError("y is empty")
    sd = None
    if method == "eb":
        if site_sd is None:
            raise ValueError('method "eb" needs site_sd, the spread of the chart\'s own site effects. '
                             'Without it, use method "adjusted"')
        sd = np.asarray(site_sd, float).ravel()
        if len(sd) != 2 or not np.isfinite(sd).all() or (sd < 0).any():
            raise ValueError("site_sd must be two numbers, zero or above: for log(mu) and for log(sigma)")
    unit = float(np.median(par[0])) if mu_link == "identity" else None
    work = None if sd is None else np.maximum(sd / [unit or 1, 1], MIN_SD)
    o = _refit(y, par, family, method != "shift", work, unit)
    chart = AdjustedChart(family, method, level, n, float(o[0] * (unit or 1)), float(o[1]), 0.0, mu_link,
                          float(loglik(y, par, family, o[0], o[1], unit, derivatives=False)),
                          None if sd is None else tuple(float(s) for s in sd), unit=unit)
    if age is not None:
        age = np.asarray(age, float).ravel()
        if len(age) != n or not np.isfinite(age).all():
            raise ValueError("age needs one value per local person, with none missing")
        chart.age_range = (float(age.min()), float(age.max()))
    if method == "eb":
        chart.typical = tuple(float(np.median(p)) for p in par)
        chart.nodes, chart.weights = _posterior(y, par, family, o, work, unit)
    chart.cutoff = _cutoff(chart)
    _advise(chart, y, par, bool(np.max(np.abs(o)) >= LIMIT))
    return chart


def _advise(chart, y, par, at_limit):
    n, alpha = chart.n, 1 - chart.level
    if n < FEWEST:
        warnings.warn(f"Only {n} local people. These methods were tested with {FEWEST} or more.", stacklevel=3)
    elif chart.method == "plain":
        expected = 2 * stdtr(n - 1, ndtri(alpha / 2) * np.sqrt((n - 1) / (n + 1)))
        if expected > 2 * alpha:
            warnings.warn(f"With {n} local people, a plain refit flags about {100 * expected:.0f}% of healthy people "
                          f"on average instead of {100 * alpha:g}%. Method \"adjusted\" or \"eb\" allows for this.", stacklevel=3)
    if at_limit:
        warnings.warn("The refit stopped at its limit, far from the chart. Check the units of y and params, and mu_link.", stacklevel=3)
    if chart.method == "eb":
        still = [name for name, sd in zip(("mu", "sigma"), (chart.site_sd[0] / (chart.unit or 1), chart.site_sd[1])) if sd < NO_SPREAD]
        if still:
            warnings.warn(f"site_sd says the chart's sites hardly differ in {' or '.join(still)}, so the chart's {' and '.join(still)} "
                          "can hardly move. If that seems unlikely, use method \"adjusted\".", stacklevel=3)
    if chart.method == "eb" and n >= FEWEST:
        spread = _refit(y, par, chart.family, True, unit=chart.unit)[1]
        if spread > 2 * np.sqrt(chart.site_sd[1] ** 2 + 1 / (2 * n)):
            warnings.warn("Local people vary much more than site_sd leads one to expect. At sites like this, empirical "
                          "Bayes can still flag too many healthy people. Compare with method \"adjusted\".", stacklevel=3)


def _new_people(chart, params, age, size=None):
    if age is not None and chart.age_range is not None:
        age = np.asarray(age, float)
        lo, hi = chart.age_range
        out = int(np.sum((age < lo) | (age > hi)))
        if out:
            warnings.warn(f"{out} of {age.size} people are outside the ages of the local people used to adjust the chart "
                          f"({lo:g} to {hi:g}).", stacklevel=3)
    par = _at_site(chart, _clean(params, chart.family, size))
    if (par[0] <= 0).any():
        raise ValueError("mu is zero or below for someone after the adjustment")
    return par


def site_params(chart, params):
    """The chart's parameters for each person at the adjusted site: a dict with mu, sigma, nu, and tau for BCT."""
    return dict(zip(NAMES[chart.family], _new_people(chart, params, None)))


def chart_interval(chart, params, age=None):
    """The adjusted reference range for each person: a dict with lower and upper."""
    par = _new_people(chart, params, age)
    return {"lower": quantile(-chart.cutoff, par, chart.family), "upper": quantile(chart.cutoff, par, chart.family)}


def chart_score(chart, y, params, age=None):
    """Score people at the site: a dict with centile (0 to 1), z and flagged (outside the reference range).

    The centile allows for the few local people, so a person is flagged exactly when it is outside the range,
    below 0.025 or above 0.975 for a 95% range. A missing y gives missing scores.
    """
    y = np.atleast_1d(np.asarray(y, float))
    if (y <= 0).any():
        raise ValueError("y must be above zero")
    par = _new_people(chart, params, age, len(y))
    r = zscore(y, par, chart.family)
    half = np.maximum(_beyond(r, chart) / 2, 1e-300)
    missing = np.isnan(y)
    centile = np.where(missing, np.nan, np.where(r < 0, half, 1 - half))
    z = np.where(missing, np.nan, np.where(r < 0, ndtri(half), -ndtri(half)))
    return {"centile": centile, "z": z, "flagged": np.abs(r) > chart.cutoff}
