# Is the distance from the beta-binomial fit right? One site of N people, 400 draws, against the true rate of each draw.
import warnings; warnings.filterwarnings("ignore")
import numpy as np; from multiprocessing import Pool; from refit import *; from ebayes import *
from betabin import fit; from summarise import distance
P = {"GG": (1., .09, 1.5), "BCT": (1., .09, .8, 12.)}; SD = np.array([.054, .112])
def job(a):
    fam, N, n, s = a; g = np.random.default_rng([N, n, s]); par = P[fam]; site = np.zeros(4); site[:2] = g.normal(0, SD); y = quant(g.random(N), par, site, fam)
    o = np.argsort(g.random((400, N)), 1); c, te = o[:, :n], y[o[:, n:]]; m = N - n; ye = y[c]; e, nd, w = eb_fit(ye, par, fam, SD); r = []
    for off, cc in ((refit(ye, par, fam, 1), 1.96), (refit(ye, par, fam, 2), cut(n, 1)), (e, eb_cut(e, nd, w, par, fam))):
        q = norm.cdf(cc); lo, hi = quant(1 - q, par, off, fam), quant(q, par, off, fam); true = cdf(lo, par, site, fam) + 1 - cdf(hi, par, site, fam)
        mu, k = fit(((te < lo[:, None]) | (te > hi[:, None])).sum(1), m); r += [abs(true - .05).mean(), float(distance(mu * k, (1 - mu) * k))]
    return r
if __name__ == "__main__":
    print("true and fitted distance in points: location, adjusted, empirical Bayes")
    with Pool(4) as p:
        for fam in P:
            for N, n in ((70, 10), (110, 10), (110, 50), (200, 50)): 
                x = 100 * np.array(p.map(job, [(fam, N, n, s) for s in range(80)])); print(fam, N, n, np.round(x.mean(0), 2), "SE of gap", np.round([(x[:, 2 * i + 1] - x[:, 2 * i]).std() / 80 ** .5 for i in range(3)], 2), flush=True)
