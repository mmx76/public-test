"""Checks on made-up people: every test against scipy or an ordinary regression, the calibration against a direct optimizer, z-scores against scipy, and known answers for right and wrong charts.
Usage: python3 test_engine.py [quick]"""
import sys, time
import numpy as np
from scipy import stats, optimize, special as sc
from engine import *
from methods import run_batch
from dist import gg_cdf, bct_cdf
rng = np.random.default_rng(5); ok = lambda name, v, tol: (print(f"{'ok  ' if v <= tol else 'FAIL'} {name}: {v:.2g}"), v <= tol)[1]; good = []

# z-scores
y, mu, sg, nu, tau = np.exp(rng.normal(0, .15, 2000)), 1., .12, np.array([2.5]), np.array([9.]); d = np.log(y)[:, None]
for v in (2.5, -1.7, .4, 6.): good.append(ok(f"z of the generalized gamma, nu {v}", np.abs(z_gg(d, sg, np.array([v])) - stats.norm.ppf(gg_cdf(y, mu, sg, v))[:, None])[np.abs(z_gg(d, sg, np.array([v]))) < 4].max(), 1e-7))
good.append(ok("z of the Box-Cox t", np.abs(z_bct(d, sg, nu, tau) - stats.norm.ppf(bct_cdf(y, mu, sg, 2.5, 9.))[:, None]).max(), 1e-5))
far = z_gg(np.array([[-3.], [-1.5], [1.], [1.5]]), .05, np.array([1.5])); good.append(ok("far tails are finite and in order", 0 if np.isfinite(far).all() and (np.diff(far[:, 0]) > 0).all() else 1, 0))
import mpmath as mp                                             # one far value against high precision
th = mp.mpf(1) / (mp.mpf('.05') * mp.mpf('1.5')) ** 2; x = th * mp.e ** (mp.mpf('1.5') * -1.5); lp = float(mp.log(mp.gammainc(th, 0, x, regularized=True))); good.append(ok("far tail against high precision", abs(far[1, 0] - sc.ndtri_exp(lp)), .05))

# tests
S, n = 6, 41; age = rng.uniform(8, 60, (S, n)); male = rng.integers(0, 2, (S, n)).astype(float); g = np.zeros((S, n)); g[:, :20] = 1; o = rng.normal(size=(S, n)); Y = rng.normal(size=(S, n, 3)) + age[:, :, None] * .02; two = rng.integers(0, 2, (S, n))
def ols(Y, X, hc3=False):
    b, *_ = np.linalg.lstsq(X, Y, rcond=None); e = Y - X @ b; r = np.linalg.matrix_rank(X); I = np.linalg.pinv(X.T @ X); V = I * (e @ e) / (len(Y) - r)
    if hc3: h = np.einsum("ij,jk,ik->i", X, I, X); V = I @ (X.T * (e / (1 - h)) ** 2) @ X @ I
    return b[1], 2 * stats.t.sf(abs(b[1]) / np.sqrt(V[1, 1]), len(Y) - r)
def rcs(a):                                                     # an independent natural spline: the null space of the end conditions on a cubic B-spline basis
    from scipy.interpolate import BSpline
    k = np.quantile(a, [0, 1 / 3, 2 / 3, 1]); t = np.r_[[k[0]] * 4, k[1:3], [k[3]] * 4]; B = BSpline(t, np.eye(6), 3); C = np.array([B.derivative(2)(k[0]), B.derivative(2)(k[3])]); N = np.linalg.svd(C)[2][2:]; return B(a) @ N.T
for grp, x in ((True, g), (False, o)):
    st = Study(x, age, male, np.zeros((S, n), int), grp); s2 = Study(x, age, male, two, grp); e = dict(plain=0, rank=0, lin=0, spl=0, hc3=0, scanner=0, slope=0)
    P, R, L, N, H, W = st.plain(Y)[1], st.ranktest(ranks(Y)), st.lm(Y, "lin"), st.lm(Y, "spl"), st.lm(Y, "spl", True)[1], s2.lm(Y, "spl")[1]
    for i in range(S):
        for m in range(3):
            y = Y[i, :, m]; a, b = y[x[i] == 1], y[x[i] == 0]; e["plain"] = max(e["plain"], abs(P[i, m] - (stats.ttest_ind(a, b, equal_var=False).pvalue if grp else stats.pearsonr(x[i], y)[1])))
            e["rank"] = max(e["rank"], abs(R[i, m] - (stats.mannwhitneyu(a, b, method="asymptotic").pvalue if grp else stats.spearmanr(x[i], y)[1]))); one = np.ones(n)
            q = ols(y, np.c_[one, x[i], age[i], male[i]]); e["lin"] = max(e["lin"], abs(L[1][i, m] - q[1])); e["slope"] = max(e["slope"], abs(L[0][i, m] - q[0])); sp = rcs(age[i]); e["spl"] = max(e["spl"], abs(N[1][i, m] - ols(y, np.c_[one, x[i], sp[:, :], male[i]])[1]))
            e["hc3"] = max(e["hc3"], abs(H[i, m] - ols(y, np.c_[one, x[i], sp, male[i]], True)[1])); e["scanner"] = max(e["scanner"], abs(W[i, m] - ols(y, np.c_[one, x[i], sp, male[i], two[i]])[1]))
    for k, v in e.items(): good.append(ok(f"{'groups' if grp else 'outcome'}, {k}", v, 1e-7))
st = Study(g, age, np.ones((S, n)), np.zeros((S, n), int), True); good.append(ok("one sex only", max(abs(st.lm(Y, "lin")[1][i, 0] - ols(Y[i, :, 0], np.c_[np.ones(n), g[i], age[i]])[1]) for i in range(S)), 1e-7))

# calibration
N = 120; m = 4; lmu, lsig = np.log(rng.uniform(1, 3, m)) + .001 * np.arange(N)[:, None], np.log(.1) + .002 * np.arange(N)[:, None] * [1, 0, -1, 1]; nus = np.array([2., -1., .5, 5.]); prior = np.array([[.03, .1]] * 3 + [[.03, np.nan]])
ch = Chart("GG", lmu, lsig, nus, prior=prior); idx = np.argsort(rng.random((5, N)), 1)[:, :60]; ly = lmu[idx] + .07 + rng.normal(0, .13, (5, 60, m)); fit_on = rng.random((5, 60)) < .6; scn = (np.arange(N) % 3 == 0).astype(int)
def direct(L, M, G, nu, pr=None):
    def f(t):
        s = np.exp(G + t[1]); th = 1 / (s * nu) ** 2; lz = nu * (L - M - t[0]); v = (np.log(abs(nu)) + th * np.log(th) + th * lz - th * np.exp(lz) - sc.gammaln(th)).sum()
        return -(v - (0 if pr is None else .5 * ((t / np.where(np.isfinite(pr), pr, 1e-4)) ** 2).sum()))
    return optimize.minimize(f, [.0, 0.], method="Nelder-Mead", options=dict(xatol=1e-8, fatol=1e-10, maxiter=4000)).x
for pen in (False, True):
    w = 0; O = offsets(ch, ly, idx, fit_on, np.zeros(N, int), penal=pen)
    for i in range(3):
        for j in range(m): r = fit_on[i]; w = max(w, np.abs(O[i, 0, j] - direct(ly[i, r, j], lmu[idx[i, r], j], lsig[idx[i, r], j], nus[j], prior[j] if pen else None)).max())
    good.append(ok(f"calibration{' with the penalty' if pen else ''} against a direct optimizer", w, 2e-3))
O = offsets(ch, ly, idx, fit_on, scn); w = 0
for i in range(3):
    for l in (0, 1): r = fit_on[i] & (scn[idx[i]] == l); p = np.where(scn[idx[i]] == l)[0][0]; w = max(w, np.abs(O[i, p, 1] - direct(ly[i, r, 1], lmu[idx[i, r], 1], lsig[idx[i, r], 1], nus[1])).max())
good.append(ok("calibration by scanner", w, 2e-3))

from refit import refit                                         # the faster calibration against P-0008's, on 2,000 made-up samples of 5 to 200 people
w = 0
for n in (5, 12, 40, 200):
    B = 500; v = rng.choice([-3., -1., .3, 1.5, 5., 9.], B); G = np.log(rng.uniform(.04, .2, (B, 1))) + rng.normal(0, .05, (B, n)); L = rng.normal(0, 1, (B, n)) * np.exp(G) * rng.uniform(.6, 1.6, (B, 1)) + rng.normal(0, .1, (B, 1)); a = fit_gg(L, G, v); b = refit(np.exp(L), (np.ones((B, n)), np.exp(G), np.broadcast_to(v[:, None], (B, n))), "GG", 2)[:, :2]; w = max(w, np.abs(a - b).max())
    big = np.abs(b).max(1) > 1.9
good.append(ok("ggfit.c against P-0008's refit()", w, 2e-4))
ch2 = Chart("BCT", lmu, lsig, nus, tau=np.full(m, 8.), prior=prior); O = offsets(ch2, ly, idx, fit_on, np.zeros(N, int)); r = fit_on[0]
def nll(t): from dist import bct_ll; return -bct_ll(np.exp(ly[0, r, 0]), np.exp(lmu[idx[0, r], 0] + t[0]), np.exp(lsig[idx[0, r], 0] + t[1]), nus[0], 8.).sum()
good.append(ok("Box-Cox t calibration against a direct optimizer", np.abs(O[0, 0, 0] - optimize.minimize(nll, [0., 0.], method="Nelder-Mead", options=dict(xatol=1e-8, fatol=1e-10)).x).max(), 2e-3))

# known answers: a site of 300 people whose log measures follow a chart, and charts with a known mistake
def world(N, nm, wrong, seed):
    r = np.random.default_rng(seed); a = r.uniform(10, 70, N); s = r.integers(0, 2, N); z = standard(a); M = -.05 * z[:, None] + .02 * s[:, None] + np.zeros(nm); ly = M + r.normal(0, .1, (N, nm)); k = np.full(nm, .01)
    return dict(age=a, male=s, scan=np.zeros(N, int), sd=np.full(nm, .1)), Chart("GG", M + .1 * wrong * z[:, None], np.full((N, nm), np.log(.1)), k, prior=np.array([[.03, .1]] * nm)), ly
R = 60 if "quick" in sys.argv else 200; site, right, ly = world(4000, 60, 0, 1); _, bad, _ = world(4000, 60, .2, 1); t0 = time.time(); r2 = np.random.default_rng(3)
idx, g = halves(site["age"], 200, .5, R, r2); z = standard(site["age"]); good.append(ok("gap in age of the made-up groups", abs((z[idx] * g).sum(1).mean() / 100 - (z[idx] * (1 - g)).sum(1).mean() / 100 - .5), .03))
A = run_batch(site, dict(right=right, bad=bad), ly, idx, g, True, delta=power_shift(100, 100), shift_rng=r2); f = lambda *k: np.nanmean(A[k][0]); x = .5 * z[idx] + np.sqrt(.75) * r2.standard_normal(idx.shape); B = run_batch(site, dict(right=right, bad=bad), ly, idx, x, False); h = lambda *k: np.nanmean(B[k][0])
from theory_rates import fpr_formula
for lab, got, want, tol in [("right chart, centiles, groups", f("right", "null", "centile|rank"), .05, .012), ("right chart, z-scores, groups", f("right", "null", "z|plain"), .05, .012), ("right chart alone, groups", f("right", "null", "chart|none"), .05, .012), ("no chart, straight line", f("no chart", "null", "none|lin"), .05, .012),
        ("wrong slope, centiles, groups (formula)", f("bad", "null", "centile|rank"), fpr_formula(.2 / np.sqrt(1.04), .5 / np.sqrt(4.25), 200, np.sqrt(3 / np.pi)), .025), ("wrong slope with a spline", f("bad", "null", "chart|spl"), .05, .012),
        ("wrong slope, centiles, outcome (formula)", h("bad", "null", "centile|rank"), fpr_formula(.2 / np.sqrt(1.04), .5, 200, 3 / np.pi), .035), ("right chart, centiles, outcome", h("right", "null", "centile|rank"), .05, .012),
        ("power, everyone a little, no chart", f("no chart", "everyone", "none|lin"), .76, .04)]: good.append(ok(f"{lab}: {got:.3f}, expected {want:.3f}, difference", abs(got - want), tol))
print(f"{time.time() - t0:.0f} s for the known answers"); print("ALL PASS" if all(good) else f"{good.count(False)} FAILED"); sys.exit(not all(good))
