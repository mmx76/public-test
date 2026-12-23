"""Ways to flag tests in one person's panel, and the effective number of tests. Written by AI (Claude).
See ../PREREGISTRATION.md, sections 3 and 4. Nothing here reads a file."""
import numpy as np
from scipy.special import ndtr, ndtri

ALPHA = .05


def bonferroni(p, q=ALPHA):
    return p <= q / p.shape[1]


def benjamini_hochberg(p, q=ALPHA):
    m = p.shape[1]
    ok = np.sort(p, 1) <= q * np.arange(1, m + 1) / m
    k = np.where(ok.any(1), m - np.argmax(ok[:, ::-1], 1), 0)
    return p <= (q * k / m)[:, None] * (k[:, None] > 0) - (k[:, None] == 0)


def rank_needed(n, q=ALPHA):
    """The panel cutoff is this many places from the top of the n local scores. 0 means that n is too small."""
    return int(np.floor(q * (n + 1) + 1e-9))


def conformal(new, local, q=ALPHA):
    """One score per person. new: (people, tests), |z| of each new person. local: (people, n, tests), |z| of the n local
    people, from the same fit that included that new person. A test is flagged when it is beyond the cutoff."""
    k = rank_needed(local.shape[1], q)
    if k == 0:
        return np.zeros(new.shape, bool)
    cut = -np.partition(-local.max(2), k - 1, axis=1)[:, k - 1]
    return new > cut[:, None]


# ---- how many separate tests a panel is worth ----------------------------------------------------------------------

def effective_tests(R, q=ALPHA, draws=400_000, seed=1):
    """Tests that act alone and would need the same cutoff: q divided by the p-value cutoff that gives a panel-wide rate
    of q when the z-scores are normal with correlation R."""
    w, v = np.linalg.eigh(np.asarray(R, float))
    A, g, top = v * np.sqrt(np.clip(w, 0, None)), np.random.default_rng(seed), []
    for i in range(0, draws, 20_000):
        top.append(np.abs(g.standard_normal((min(20_000, draws - i), len(A))) @ A.T).max(1))
    c = np.quantile(np.concatenate(top), 1 - q)
    return q / (2 * ndtr(-c))


class Reference:
    """Made-up panels with the correlations a reference site shared, for the methods that use them."""
    def __init__(self, R, draws=20_000, seed=1):
        w, v = np.linalg.eigh(np.asarray(R, float)); self.g = np.random.default_rng(seed)
        self.Z = self.g.standard_normal((draws, len(w))) @ (v * np.sqrt(np.clip(w, 0, None))).T
        self.top = np.sort(np.abs(self.Z).max(1))


def nudged_correlations(ref, local, share=.5, q=ALPHA, draws=8000):
    """Panel cutoff in SDs from a correlation table part of the way (share) from the reference's to that of the local people.
    local: signed z-scores (n, tests). The table is never written out: its draws are a mix of both."""
    x = local - local.mean(0); x = x / np.maximum(x.std(0), 1e-12)
    near = ref.g.standard_normal((draws, len(x))) @ x / np.sqrt(len(x))
    return np.quantile(np.abs(np.sqrt(1 - share) * ref.Z[:draws] + np.sqrt(share) * near).max(1), 1 - q)


def nudged_scores(ref, local, weight=None, q=ALPHA):
    """Panel cutoff in SDs where the share of scores beyond it is q, counting the reference's scores as `weight` people (as
    many as the local ones unless given) next to the local people's own. So both sets count the same at every size.
    A weight of 0 gives conformal's cutoff, and a very large one the borrowed cutoff."""
    s = np.sort(np.abs(local).max(1)); n = len(s); weight = n if weight is None else weight
    c = np.concatenate([ref.top, s]); c.sort()
    beyond = weight * (1 - np.searchsorted(ref.top, c, "right") / len(ref.top)) + n - np.searchsorted(s, c, "right")
    return c[np.argmax(beyond <= q * (weight + n) + 1e-9)]


def nyholt(R):
    e = np.linalg.eigvalsh(R); m = len(e)
    return 1 + (m - 1) * (1 - e.var(ddof=1) / m)


def li_ji(R):
    e = np.clip(np.abs(np.linalg.eigvalsh(R)), 0, None) + 1e-9
    return ((e >= 1) + (e - np.floor(e))).sum()


def galwey(R):
    e = np.clip(np.linalg.eigvalsh(R), 0, None)
    return np.sqrt(e).sum() ** 2 / e.sum()


# ---- adjusting a normal chart to a site, by empirical Bayes ------------------------------------------------------------
# A site moves every z-score by a and multiplies its spread by exp(b), with a ~ N(0, ta^2) and b ~ N(0, tb^2).
# Used for simulated panels. Real panels use the same steps with the chart's own distribution (site.py).

def mode(mean, var, n, ta, tb):
    """Posterior mode of (a, b) from n people. var divides by n."""
    a, b = np.zeros_like(mean), np.zeros_like(mean)
    for _ in range(60):
        s2 = np.exp(2 * b)
        a = mean * n * ta ** 2 / (n * ta ** 2 + s2)
        S = n * (var + (mean - a) ** 2) / s2
        step = (S - n - b / tb ** 2) / (2 * S + 1 / tb ** 2)
        b = b + step
        if np.abs(step).max() < 1e-10:
            break
    return a, b


def chart_p(y, local, ta, tb, points=33):
    """Two-sided p-values of new people under the adjusted chart: twice the smaller of P(as high or higher) and
    P(as low or lower), averaged over what is still unknown about the site. y: (people, tests), local: (n, tests)."""
    n, mean, var = len(local), local.mean(0), local.var(0)
    _, b0 = mode(mean, var, n, ta, tb)
    b = b0 + np.linspace(-6, 6, points)[:, None] / np.sqrt(2 * n + 1 / tb ** 2)
    s2 = np.exp(2 * b)
    lw = (1 - n) * b - n * var / (2 * s2) - .5 * np.log(ta ** 2 + s2 / n) - mean ** 2 / (2 * (ta ** 2 + s2 / n)) - b ** 2 / (2 * tb ** 2)
    w = np.exp(lw - lw.max(0)); w /= w.sum(0)
    pv = 1 / (n / s2 + 1 / ta ** 2)
    q = (y[None] - (pv * mean * n / s2)[:, None]) / np.sqrt(s2 + pv)[:, None]
    up = (w[:, None] * ndtr(-q)).sum(0)
    return 2 * np.minimum(up, (w[:, None] * ndtr(q)).sum(0))


def left_out(local, ta, tb):
    """Signed z-score of each local person when the site is adjusted with the others. (n, tests)"""
    out = np.empty_like(local)
    for i in range(len(local)):
        rest = np.delete(local, i, 0); out[i] = z_of(chart_p(local[[i]], rest, ta, tb))[0]
        a, _ = mode(rest.mean(0), rest.var(0), len(rest), ta, tb); out[i] *= np.sign(local[i] - a)
    return out


def with_new_person(y, local, ta, tb):
    """Full conformal: the site is adjusted again for each new person, who counts like a local one.
    Returns |z| of the new people (people, tests) and of the local people in the same fits (people, n, tests)."""
    n = len(local)
    M = (local.sum(0) + y) / (n + 1)
    V = ((local ** 2).sum(0) + y ** 2) / (n + 1) - M ** 2
    a, b = mode(M, V, n + 1, ta, tb)
    return np.abs(y - a) * np.exp(-b), np.abs(local[None] - a[:, None]) * np.exp(-b)[:, None]


def z_of(p):
    return -ndtri(p / 2)
