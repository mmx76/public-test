"""Every way of using a chart that the plan compares, for many made-up studies at once.

A made-up study is a set of real people with a made-up group (0/1) or outcome. Its brain values are arrays (studies, people, measures).
A chart is calibrated to the study's controls by maximum likelihood, with or without the 2022 code's penalty: ggfit.c for the generalized gamma
(checked against P-0008's refit() in test_engine.py) and refit() itself for the Box-Cox t.
Nothing here reads data. test_engine.py checks each test against scipy or statsmodels."""
import os, sys
import numpy as np
from scipy import special as sc, stats
sys.path.insert(1, os.environ.get("P0008_CODE", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../P-0008-calibrate-brain-chart/code")))
from refit import refit                                          # P-0008
from dist import bct_z

def _compile():
    """Builds ggfit.c with gcc on first use, in the user's cache folder."""
    import ctypes, hashlib, subprocess
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ggfit.c"); d = os.path.expanduser("~/.cache/p0019"); os.makedirs(d, exist_ok=True); so = f"{d}/ggfit-{hashlib.sha256(open(src, 'rb').read()).hexdigest()[:12]}.so"
    if not os.path.exists(so): subprocess.run(["gcc", "-O3", "-march=native", "-fPIC", "-shared", src, "-o", f"{so}.{os.getpid()}", "-lm"], check=True); os.replace(f"{so}.{os.getpid()}", so)
    return ctypes.CDLL(so), ctypes.POINTER(ctypes.c_double)
_C, _P = _compile()

def fit_gg(D, G, nu, prior=None):
    """Offsets for rows of n people: D = log(y) - log(average), G = log spread, nu one per row, prior: SDs (rows x 2) or None."""
    D, G = np.ascontiguousarray(D, float), np.ascontiguousarray(G, float); nu = np.ascontiguousarray(nu, float); pr = np.zeros((len(D), 2)) if prior is None else np.ascontiguousarray(prior, float); out = np.empty((len(D), 2)); f = lambda a: a.ctypes.data_as(_P)
    bad = _C.ggfit(D.shape[0], D.shape[1], f(D), f(G), f(nu), f(pr), f(out))
    if bad: print(f"{bad} of {len(D)} calibrations of {D.shape[1]} people did not settle", flush=True)
    return out

# ---------- z-scores from a chart, finite for any person ----------
def _side(p, upper, logp):
    """z from the smaller tail probability p; where p underflows, from its logarithm."""
    z = np.asarray(sc.ndtri(np.maximum(p, 1e-300))); bad = p < 1e-290
    if bad.any(): z = np.where(bad, sc.ndtri_exp(np.minimum(logp(), -1e-300)), z)
    return np.where(upper, -z, z)

def z_gg(d, sigma, nu):
    """d = log(y / mu). Generalized gamma in the gamlss parametrization."""
    nu = np.where(np.abs(nu) < 1e-3, 1e-3, nu); th = np.broadcast_to(1 / (sigma * nu) ** 2, d.shape); x = th * np.exp(np.clip(nu * d, -700, 700)); up = x > th; p = np.empty(d.shape); p[up], p[~up] = sc.gammaincc(th[up], x[up]), sc.gammainc(th[~up], x[~up])
    def logp():                                                  # leading terms of the gamma tails, used only where the probability underflows
        with np.errstate(all="ignore"): return th * np.log(x) - x - sc.gammaln(th) - np.log(np.where(up, x - th + 1, th - x * th / (th + 1)))
    z = _side(p, up, logp); return np.where(np.broadcast_to(nu < 0, d.shape), -z, z)

def z_bct(d, sigma, nu, tau):
    """Box-Cox t. The truncation is negligible for these charts but kept."""
    nu = np.where(np.abs(nu) < 1e-3, 1e-3, nu); t = bct_z(np.exp(d), 1., sigma, nu); b = 1 / (sigma * np.abs(nu)); c = sc.stdtr(tau, b); cut = np.where(nu > 0, sc.stdtr(tau, -b), 0); up0 = np.where(nu > 0, 0, sc.stdtr(tau, -b))
    lo, up = np.maximum(sc.stdtr(tau, t) - cut, 0) / c, np.maximum(sc.stdtr(tau, -t) - up0, 0) / c; w = up < lo; return _side(np.maximum(np.where(w, up, lo), 1e-289), w, None)

class Chart:
    """One chart's parameters for the people of one site: lmu, lsig (people x measures), nu and tau (measures), prior SDs of the site offsets (measures x 2), cols: which measures it has."""
    def __init__(s, fam, lmu, lsig, nu, tau=None, prior=None, cols=None): s.fam, s.lmu, s.lsig, s.nu, s.tau, s.prior, s.cols = fam, lmu, lsig, np.asarray(nu, float), tau, prior, np.arange(lmu.shape[1]) if cols is None else np.asarray(cols)
    def z(s, ly, idx, off, only=None, was=None):
        """ly: log values of the chart's measures (studies, people, measures); idx: people; off: (studies, people, measures, 2) or None.
        only (studies x people, True/False) and was: the people whose values changed, and everyone's scores before that."""
        if only is not None: out = was.copy(); out[only] = s.z(ly[only], idx[only], None if off is None else off[only]); return out
        a, b = (0, 0) if off is None else (off[..., 0], off[..., 1]); d = ly - s.lmu[idx] - a; sg = np.exp(s.lsig[idx] + b); return z_gg(d, sg, s.nu) if s.fam == "GG" else z_bct(d, sg, s.nu, s.tau)

def offsets(ch, ly, idx, fit_on, scan, penal=False, few=5):
    """The site's offsets in log average and log spread, by maximum likelihood on the people in fit_on (studies x people, True/False), for each scanner.
    A scanner with fewer than `few` of them in a study gets the offsets of all of them together. Returns (studies, people, measures, 2)."""
    S, n, m = ly.shape; out = np.empty((S, n, m, 2)); sc_id = scan[idx]; levels = np.unique(sc_id)
    def fit(mask, rows):
        cnt = mask.sum(1); res = np.full((S, m, 2), np.nan)
        for k in np.unique(cnt[rows]):
            r = rows[cnt[rows] == k]; w = np.argsort(~mask[r], axis=1, kind="stable")[:, :k]; L = np.take_along_axis(ly[r], w[:, :, None], 1); ii = np.take_along_axis(idx[r], w, 1); M, G = ch.lmu[ii], ch.lsig[ii]
            f = lambda x: x.transpose(0, 2, 1).reshape(len(r) * m, k); nu = np.tile(ch.nu, len(r)); pr = np.tile(np.where(np.isfinite(ch.prior), np.maximum(ch.prior, 1e-4), 1e-4), (len(r), 1)) if penal else None
            if ch.fam == "GG": o = fit_gg(f(L - M), f(G), nu, pr)
            else: wide = lambda v: np.broadcast_to(np.tile(v, len(r))[:, None], (len(r) * m, k)); o = refit(np.exp(f(L)), (np.exp(f(M)), np.exp(f(G)), wide(ch.nu), wide(np.minimum(ch.tau, 1e5))), "BCT", 2)[:, :2]
            res[r] = o.reshape(len(r), m, 2)
        return res
    if len(levels) == 1: o = fit(fit_on, np.arange(S)); return np.broadcast_to(o[:, None], (S, n, m, 2))
    pooled = fit(fit_on, np.arange(S))
    for l in levels:
        mask = fit_on & (sc_id == l); ok = np.where(mask.sum(1) >= few)[0]; o = pooled.copy()
        if len(ok): o[ok] = fit(mask, ok)[ok]
        out = np.where((sc_id == l)[:, :, None, None], o[:, None], out)
    return out

# ---------- linear models, many at once ----------
def ns3(a):
    """Natural cubic spline with 3 degrees of freedom, no intercept, for each row of a: knots at the ends and the terciles."""
    k = np.quantile(a, [0, 1 / 3, 2 / 3, 1], axis=1).T; h = np.maximum(k[:, -1] - k[:, 0], 1e-9)[:, None]; u, k = (a - k[:, :1]) / h, (k - k[:, :1]) / h; c = lambda j: np.clip(u - k[:, j:j + 1], 0, None) ** 3
    d = lambda j: (c(j) - c(3)) / np.maximum(k[:, 3:4] - k[:, j:j + 1], 1e-9); return np.stack([u, d(0) - d(2), d(1) - d(2)], 2)

def basis(cols):
    """Orthonormal basis of [1, cols] for each study; a column that adds nothing (one sex, one scanner) is dropped. Returns Q (studies, people, p) and the rank."""
    S, n = cols[0].shape[:2]; X = np.concatenate([np.ones((S, n, 1))] + [c if c.ndim == 3 else c[:, :, None] for c in cols], 2); Q = np.zeros_like(X); rank = np.zeros(S, int)
    for j in range(X.shape[2]):
        v = X[:, :, j].astype(float); size = np.sqrt((v ** 2).sum(1))
        for _ in range(2): v = v - np.einsum("snp,sp->sn", Q, np.einsum("snp,sn->sp", Q, v))
        r = np.sqrt((v ** 2).sum(1)); ok = r > 1e-7 * np.maximum(size, 1e-300); Q[:, :, j] = np.where(ok[:, None], v / np.where(ok, r, 1)[:, None], 0); rank += ok
    return Q, rank

def t_p(t, df): return 2 * sc.stdtr(df, -np.abs(t))

class Study:
    """Tests of x (group or outcome) for many studies. x: (studies, people)."""
    def __init__(s, x, age, male, scan, group):
        s.x, s.group, (s.S, s.n) = x, group, x.shape; lev = np.unique(scan); s.scan = [(scan == l).astype(float) for l in lev[1:]]
        s.B = dict(none=basis(s.scan) if s.scan else basis([np.zeros_like(x)]), lin=basis([age, male] + s.scan), spl=basis([ns3(age), male] + s.scan))
    def lm(s, Y, terms, robust=False):
        """Coefficient of x and its p-value in Y ~ x + terms, for each measure."""
        Q, rank = s.B[terms]; rx = s.x - np.einsum("snp,sp->sn", Q, np.einsum("snp,sn->sp", Q, s.x)); RY = Y - np.einsum("snp,spm->snm", Q, np.einsum("snp,snm->spm", Q, Y), optimize=True); xx = (rx ** 2).sum(1)[:, None]; b = np.einsum("sn,snm->sm", rx, RY) / xx; df = (s.n - rank - 1)[:, None]
        if not robust: rss = (RY ** 2).sum(1) - b ** 2 * xx; return b, t_p(b / np.sqrt(np.maximum(rss, 0) / df / xx), df)
        e = RY - b[:, None] * rx[:, :, None]; h = (Q ** 2).sum(2) + rx ** 2 / xx; se = np.sqrt((((rx / (1 - h))[:, :, None] * e) ** 2).sum(1)) / xx; return b, t_p(b / se, df)       # HC3
    def plain(s, Y):
        """No age or sex terms: Welch's t-test for groups, Pearson for an outcome. With two scanners, a linear model with a scanner term."""
        if s.scan or not s.group: return s.lm(Y, "none")
        g = s.x[:, :, None]; n1 = g.sum(1); n0 = s.n - n1; m1, m0 = (Y * g).sum(1) / n1, (Y * (1 - g)).sum(1) / n0; v1 = (((Y - m1[:, None]) ** 2) * g).sum(1) / (n1 - 1) / n1; v0 = (((Y - m0[:, None]) ** 2) * (1 - g)).sum(1) / (n0 - 1) / n0
        return m1 - m0, t_p((m1 - m0) / np.sqrt(v1 + v0), (v1 + v0) ** 2 / (v1 ** 2 / (n1 - 1) + v0 ** 2 / (n0 - 1)))
    def raw(s, Y):
        """As plain(), never with a scanner term: for scores that were already adjusted to each scanner."""
        keep, s.scan = s.scan, []; Q = s.B["none"]; s.B["none"] = (np.full((s.S, s.n, 1), 1 / np.sqrt(s.n)), np.ones(s.S, int)); r = s.plain(Y); s.scan, s.B["none"] = keep, Q; return r
    def ranktest(s, K):
        """Wilcoxon's rank-sum test for groups, Spearman's correlation for an outcome. K: ranks of the scores within each study."""
        if not s.group: xr = ranks(s.x[:, :, None]); keep, s.x = s.x, xr[:, :, 0]; r = s.raw(K); s.x = keep; return r[1]
        n1 = s.x.sum(1)[:, None]; n0 = s.n - n1; U = np.einsum("sn,snm->sm", s.x, K) - n1 * (n1 + 1) / 2; mean = n1 * n0 / 2; return np.minimum(1, 2 * sc.ndtr(-(np.abs(U - mean) - .5) / np.sqrt(n1 * n0 * (s.n + 1) / 12)))

def ranks(Y):
    """Ranks within each study and measure (no ties expected; ties get their order)."""
    o = np.argsort(Y, axis=1, kind="stable"); r = np.empty(Y.shape); np.put_along_axis(r, o, np.broadcast_to(np.arange(1., Y.shape[1] + 1)[None, :, None], Y.shape), 1); return r

# ---------- made-up groups and outcomes ----------
def standard(a): return (a - a.mean()) / a.std()

def split_strength(score, n, gap, target, rng, reps=400):
    """How strongly a group has to depend on score for the older half of n people drawn from it to be `gap` SDs apart in `target`."""
    if gap == 0: return 0.
    N = len(score); ix = np.argsort(rng.random((reps, N)), 1)[:, :n]; s, t, e = score[ix], target[ix], rng.standard_normal((reps, n)); h = n // 2
    def got(k): o = np.argsort(-(k * s + e), 1); return (np.take_along_axis(t, o[:, :h], 1).mean() - np.take_along_axis(t, o[:, h:], 1).mean())
    lo, hi = 0., 40.
    if got(hi) < gap: return np.nan
    for _ in range(40): mid = (lo + hi) / 2; lo, hi = (mid, hi) if got(mid) < gap else (lo, mid)
    return (lo + hi) / 2

def halves(age, n, gap, S, rng, by=None):
    """S studies of n people drawn from a site, split into two equal halves (the larger half are controls if n is odd) with patients `gap` SDs older; or, with by=(values, difference), differing in that instead."""
    N = len(age); z = standard(age) if by is None else by[0]; d = gap if by is None else by[1]; k = split_strength(z, n, d, z, rng)
    if np.isnan(k): return None
    ix = np.argsort(rng.random((S, N)), 1)[:, :n]; o = np.argsort(-(k * z[ix] + rng.standard_normal((S, n))), 1); g = np.zeros((S, n)); np.put_along_axis(g, o[:, :n // 2], 1., 1); return ix, g

def tilted(age, n1, n0, gap, S, rng):
    """n1 patients and n0 controls drawn from a site without replacement, with weights exp(+k z) and exp(-k z), so that their ages are `gap` SDs apart on average."""
    z = standard(age); N = len(z)
    def draw(k, reps, r):
        e = -np.log(r.exponential(size=(reps, N))); a = np.argsort(-(k * z + e), 1)[:, :n1]; e2 = -np.log(r.exponential(size=(reps, N))); np.put_along_axis(e2, a, -np.inf, 1); b = np.argsort(-(-k * z + e2), 1)[:, :n0]; return a, b
    def got(k): a, b = draw(k, 400, np.random.default_rng(7)); return z[a].mean() - z[b].mean()
    lo, hi = 0., 30.
    if gap and got(hi) < gap: return None
    for _ in range(40 if gap else 0): mid = (lo + hi) / 2; lo, hi = (mid, hi) if got(mid) < gap else (lo, mid)
    a, b = draw((lo + hi) / 2 if gap else 0., S, rng); return np.concatenate([a, b], 1), np.repeat([[1.] * n1 + [0.] * n0], S, 0)

def narrower(age, n, S, rng, gap=.5, ratio=.5):
    """n/2 controls drawn as they come, and n/2 patients `gap` SDs older whose ages are half as spread out, weighted from the site's own ages. Returns the studies and the achieved gap and ratio."""
    z = standard(age); N = len(z); h = n // 2; dens = stats.gaussian_kde(z, .25)(z); best = None
    def draw(m, s, reps, r):
        w = -.5 * ((z - m) / s) ** 2 - np.log(dens); a = np.argsort(-(w - np.log(r.exponential(size=(reps, N)))), 1)[:, :h]; e = r.random((reps, N)); np.put_along_axis(e, a, np.inf, 1); b = np.argsort(e, 1)[:, :h]; return a, b
    for m in np.linspace(-.5, 1.5, 21):
        for s in (.2, .3, .4, .5, .6):
            a, b = draw(m, s, 60, np.random.default_rng(7)); d, q = z[a].mean() - z[b].mean(), (z[a].std(1) / z[b].std(1)).mean(); c = (d - gap) ** 2 + (q - ratio) ** 2
            if best is None or c < best[0]: best = (c, m, s, d, q)
    a, b = draw(best[1], best[2], S, rng); return np.concatenate([a, b], 1), np.repeat([[1.] * h + [0.] * h], S, 0), best[3:]

def power_shift(n1, n0, power=.8):
    """The shift, in SDs, that a two-sample t-test finds with this power."""
    df = n1 + n0 - 2; c = stats.t.ppf(.975, df); f = np.sqrt(1 / n1 + 1 / n0); from scipy.optimize import brentq
    return brentq(lambda d: stats.nct.sf(c, df, d / f) - power, 1.5 * f, 4 * f)       # the other tail adds less than 1 in a million
