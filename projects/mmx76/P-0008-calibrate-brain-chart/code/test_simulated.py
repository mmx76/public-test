"""End-to-end test on made-up people: known charts, sites with known shifts, no real data."""
import sys, time, warnings
import numpy as np
from multiprocessing import Pool
from calibrate import *; from refit import cdf
from summarise import boot, answer, band
warnings.filterwarnings("ignore")
NS = [10, 20, 30, 50]; SITES = [70, 90, 110, 150, 200, 300]; M = 2

def person_par(g, N, fam):
    age = g.uniform(8, 40, N); sex = g.integers(0, 2, N)
    par = (np.exp(.05 * sex - .004 * age), np.exp(-2.4 + .005 * age), np.full(N, 1.5))
    return par + ((np.full(N, 12.),) if fam == "BCT" else ())

def job(a):
    fam, s, m = a; g = np.random.default_rng([7, s, m, fam == "BCT"]); N = SITES[s]; par = person_par(g, N, fam)
    off = np.array([g.normal(0, .05), g.normal(0, .1), 0, 0]); y = quant(g.random(N), par, off, fam)
    return fam, s, m, sum(unadjusted(y, par, fam)[2:]), site_measure(y, par, fam, NS, draws=250, key=str(s), prior=(.05, .1))

if __name__ == "__main__":
    # exact pieces
    assert [k_reform(n, .05) for n in (20, 38, 39, 40, 79)] == [20, 38, 39, 40, 78]
    assert k_reform(199, .01) == 199 and k_reform(19, .1) == 19 and abs(cutoff(20, .05, 1) - 2.2004) < 1e-3
    g = np.random.default_rng(0)
    for fam in ("GG", "BCT"):       # refit recovers known offsets in a large sample
        par = person_par(g, 20000, fam); off = np.array([.08, .2, 0, 0])
        y = quant(g.random(20000), par, off, fam); o = refit(y[None], tuple(p[None] for p in par), fam, 2)[0]
        assert np.abs(o - off).max() < .02, o
    from ebayes import eb_fit
    y = quant(g.random((50, 30)), (1., .09, 1.5), np.array([.05, .1, 0, 0]), "GG")
    gap = np.abs(eb_fit(y, (1., .09, 1.5), "GG", (50, 50))[0] - refit(y, (1., .09, 1.5), "GG", 2)).max(); assert gap < 1e-3, gap
    t0 = time.time(); jobs = [(f, s, m) for f in ("GG", "BCT") for s in range(len(SITES)) for m in range(M)]
    with Pool(4) as p: R = p.map(job, jobs, chunksize=1)
    for fam in ("GG", "BCT"):
        arms = [a[0] for a in ARMS[fam]] + ["eb", "ebplain", "reform"]; Q = np.full((2, len(SITES), M, len(NS), len(arms)), np.nan); C = np.full((len(SITES), M, len(NS), len(arms)), np.nan)
        for f, s, m, u, rows in R:
            if f == fam:
                for r in rows: C[s, m, NS.index(r[0]), arms.index(r[1])] = r[2]; Q[:, s, m, NS.index(r[0]), arms.index(r[1])] = r[5:7]
        mean, lo, hi = boot(C.mean(1), np.arange(len(SITES)))
        print(fam, "unadjusted mean", round(np.mean([u for f, s, m, u, _ in R if f == fam]), 3))
        for j, a in enumerate(arms): print("  ", a.ljust(9), np.round(mean[:, j], 3), "answer", answer(NS, mean[:, j]), "band at 10", np.round(band(Q[0, :, :, 0, j], Q[1, :, :, 0, j]), 3))
        th = [2 * (n + 1 - k_reform(n, .05)) / (n + 1) for n in NS]
        d = np.abs(mean[:, -1] - th).max(); print("   ReForm vs exact theory, largest gap", round(d, 3)); assert d < .01
    print("seconds", round(time.time() - t0, 1), "for", len(jobs), "site-measures x 250 draws")
