# Distance from 5% at sites like the chart's own (prior right).
import warnings; warnings.filterwarnings("ignore")
import numpy as np; from multiprocessing import Pool; from refit import *; from ebayes import *
P = {"GG": (1., .09, 1.5), "BCT": (1., .09, .8, 12.)}; B = 3000; SD = np.array([.054, .112])
def job(a):
    fam, n = a; g = np.random.default_rng([n, 11]); par = P[fam]; site = np.zeros((B, 4)); site[:, :2] = g.normal(0, SD, (B, 2)); y = quant(g.random((B, n)), par, site[:, None], fam)
    R = lambda o, c: (lambda q: cdf(quant(1 - q, par, o, fam), par, site, fam) + 1 - cdf(quant(q, par, o, fam), par, site, fam))(norm.cdf(c))
    f = lambda p: (round(100 * p.mean(), 1), round(100 * abs(p - .05).mean(), 2), round(100 * abs(p - .05).std() / B ** .5, 2))
    m = refit(y, par, fam, 2); o, nd, w = eb_fit(y, par, fam, SD)
    return fam, n, "loc", f(R(refit(y, par, fam, 1), 1.96)), "plain", f(R(m, 1.96)), "adj", f(R(m, cut(n, 1))), "eb", f(R(o, eb_cut(o, nd, w, par, fam))), "none", f(R(np.zeros((B, 4)), 1.96))
if __name__ == "__main__":
    with Pool(4) as p:
        for x in p.imap(job, [(f, n) for f in P for n in (5, 10, 20, 30, 40, 50)]): print(*x, flush=True)
