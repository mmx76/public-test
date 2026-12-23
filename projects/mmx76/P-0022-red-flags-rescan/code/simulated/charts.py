"""Made-up people only: what happens when red flags come from the published brain charts, scored the way the BrainChart app does (plan, section 6)?
Usage: python3 charts.py CURVES_CSV [STUDIES]    (about 15 minutes on 4 cores; writes charts.tsv beside this file)

CURVES_CSV is written by export_models.R: the average curves of the app's thickness models on the scale of their links, and the standard
deviations of the studies behind them in log average (ta) and log spread (tb). Keep it outside the repository: the licence is CC BY-NC-ND 4.0.
A stand-in for the app (github.com/brainchart/brainchart-oos, commit 32576eb), which could not be installed here. As in its source, each scanner
gets a shift in log average and in log spread by maximum likelihood, and the z-scores of the two half-sample models are averaged.
Each made-up study has the people and scanners of precision.py. A person's scanner is shifted by everyone else's scans on it."""
import csv, pathlib, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.special import stdtr, stdtrit, gammaln
from scipy.stats import norm, t as student
import precision as P


def curves(path):
    """Region -> list of one or two half-sample models: ages, table [sex][age][mu, sigma, nu, tau] on the link scale, and (ta, tb)."""
    out = {}
    for r in csv.DictReader(open(path)):
        m = out.setdefault(r["region"], {}).setdefault(r["split"], ({-1: [], 1: []}, (float(r["ta"]), float(r["tb"]))))
        m[0][int(r["sexEffect"])].append([float(r[k]) for k in ("age", "mu", "sigma", "nu", "tau")])
    return [[(np.array([m[0][-1], m[0][1]]), m[1]) for m in out[k].values()] for k in sorted(out)]


def params(table, age, male):
    """Log median, log spread, skewness, and degrees of freedom of the t distribution (capped, where it is normal anyway)."""
    mu, sigma, nu, tau = (np.where(male, *(np.interp(age, table[s][:, 0], table[s][:, k]) for s in (1, 0))) for k in (1, 2, 3, 4))
    return mu, sigma, nu, np.exp(np.minimum(tau, np.log(1e6)))


def cdf(y, par, a=0., b=0.):
    """Box-Cox t distribution (BCTo) with its log median moved by a and its log spread by b."""
    mu, sigma, nu, tau = par; s = np.exp(sigma + b)
    top = stdtr(tau, 1 / (s * abs(nu)))
    return (stdtr(tau, np.expm1(nu * (np.log(y) - mu - a)) / (nu * s)) - np.where(nu > 0, 1 - top, 0)) / top


def quant(u, par, a=0., b=0.):
    mu, sigma, nu, tau = par; s = np.exp(sigma + b)
    top = stdtr(tau, 1 / (s * abs(nu)))
    return np.exp(mu + a + np.log1p(nu * s * stdtrit(tau, u * top + np.where(nu > 0, 1 - top, 0))) / nu)


def loglik(y, par, a, b):
    mu, sigma, nu, tau = par; s = np.exp(sigma + b); e = nu * (np.log(y) - mu - a); q = np.expm1(e) / (nu * s)
    return e - np.log(y) - sigma - b + gammaln((tau + 1) / 2) - gammaln(tau / 2) - np.log(np.pi * tau) / 2 - (tau + 1) / 2 * np.log1p(q * q / tau) - np.log(stdtr(tau, 1 / (s * abs(nu))))


def slopes(y, par, a, b, h=1e-4):
    """Each scan's log likelihood: first and second derivatives in a and b, by differences."""
    f = {(i, j): loglik(y, par, a + i * h, b + j * h) for i in (-1, 0, 1) for j in (-1, 0, 1)}
    g = np.stack([f[1, 0] - f[-1, 0], f[0, 1] - f[0, -1]], -1) / (2 * h)
    ab = (f[1, 1] - f[1, -1] - f[-1, 1] + f[-1, -1]) / (4 * h * h)
    return g, np.stack([np.stack([(f[1, 0] - 2 * f[0, 0] + f[-1, 0]) / h ** 2, ab], -1), np.stack([ab, (f[0, 1] - 2 * f[0, 0] + f[0, -1]) / h ** 2], -1)], -2)


def gradient(y, par, a, b):
    mu, sigma, nu, tau = par; s = np.exp(sigma + b); e = nu * (np.log(y) - mu - a); q = np.expm1(e) / (nu * s); u = 1 / (s * abs(nu))
    w = (tau + 1) * q / (tau + q * q)
    return np.stack([w * np.exp(e) / s - nu, w * q - 1 + u * student.pdf(u, tau) / stdtr(tau, u)], -1)


def leave_out(y, par, person):
    """Shifts of one scanner for each person on it, fitted to the other people's scans, starting from the fit to everyone."""
    a = np.median(np.log(y) - par[0]); b = np.log(np.std((np.log(y) - par[0]) / np.exp(par[1])))
    for _ in range(50):
        g, H = slopes(y, par, a, b); w, V = np.linalg.eigh(H.sum(0)); step = V @ (V.T @ g.sum(0) / abs(w))   # always uphill
        size = 1.; now = loglik(y, par, a, b).sum()
        while not loglik(y, par, a + size * step[0], b + size * step[1]).sum() > now - 1e-9 and size > 1e-6: size /= 2
        a, b = a + size * step[0], b + size * step[1]
        if abs(step).max() < 1e-5: break                                                # rounding error alone moves it by up to 1e-6
    else: raise RuntimeError("the fit did not converge")
    who = np.unique(person); rest = person != who[:, None]; H = slopes(y, par, a, b)[1]
    down = np.linalg.inv(np.einsum("ij,jab->iab", rest, H)); t = np.tile([a, b], (len(who), 1))
    for _ in range(4):                                                                  # Newton steps without the person
        t -= np.einsum("iab,ib->ia", down, (gradient(y, par, t[:, :1], t[:, 1:]) * rest[:, :, None]).sum(1))
    return dict(zip(who, t))


def chart_z(y, scanner, models, age, male):
    """y: people x visits for one region. The average z-score of the region's models, as the app reports it."""
    z = np.zeros((len(models), *y.shape))
    for k, (table, _) in enumerate(models):
        par = params(table, age, male)
        for s in range(4):
            i, v = np.nonzero(scanner == s); own = tuple(p[i] for p in par)
            shift = leave_out(y[i, v], own, i); moves = np.array([shift[j] for j in i])
            z[k, i, v] = norm.ppf(np.clip(cdf(y[i, v], own, moves[:, 0], moves[:, 1]), 1e-25, 1 - 1e-16))
    return z.mean(0)


def cutoffs(scanner):
    """Usual 95% prediction limit for one new person, given the m other people on the scanner."""
    m = np.array([(scanner == s).any(1).sum() - 1 for s in range(4)])
    return student.ppf(.975, m - 1) * np.sqrt(1 + 1 / m)


def study(job):
    path, r, seed = job; rng = np.random.default_rng(seed); regions = curves(path); k, n = len(regions), len(P.PAIRS)
    rho = np.where(P.SAME[:, None], P.rhos(r[0]), P.rhos(r[1])); z = P.people(rng, n, rho, 0)
    age, male = rng.uniform(20, 60, n), rng.random(n) < .5; order = rng.permutation(k)  # which region is the most reliable
    y, charts = np.empty_like(z), np.empty_like(z)
    for q in range(k):
        models = regions[order[q]]; site = rng.standard_normal((2, 4)) * np.mean([m[1] for m in models], 0)[:, None]
        par = params(models[rng.integers(len(models))][0], age, male)                   # the truth follows one of the two half-sample models
        y[:, :, q] = np.stack([quant(norm.cdf(z[v, :, q]), par, *site[:, P.PAIRS[:, v]]) for v in (0, 1)])
        charts[:, :, q] = chart_z(y[:, :, q].T, P.PAIRS, models, age, male).T
    a = (age - 40) / 20; X = np.column_stack([np.ones(n), a, a ** 2, male]); out = []
    flag = lambda z, c: np.sign(z) * (abs(z) > c)
    count = lambda f: (2 * ((f[0] == f[1]) & (f[0] != 0)).sum(1), (f != 0).sum((0, 2)))
    results = [count(flag(z, norm.ppf(.975))), count(flag(charts, cutoffs(P.PAIRS)[P.PAIRS.T][:, :, None]))]
    results += [P.held(P.scores(y, P.PAIRS, X, spread)) for spread in (True, False)]
    for g in (P.SAME, ~P.SAME):
        for num, den in results: out += [num[g].sum(), den[g].sum(), g.sum() * 2 * k]
    return out


if __name__ == "__main__":
    lines = ["group\tr\tshare_known_limits\tshare_charts\tshare_main_method\tshare_averages_only\tflagged_charts\tflagged_main_method\tflagged_averages_only"]
    with ProcessPoolExecutor(4) as pool:
        for i, r in enumerate(((.83, .78), (.93, .90), (.97, .97))):
            o = np.array(list(pool.map(study, [(sys.argv[1], r, 5000 + 1000 * i + j) for j in range(int(sys.argv[2]) if len(sys.argv) > 2 else 150)]))).sum(0).reshape(2, 4, 3)
            for g, name in enumerate(("same scanner", "other scanner")):
                share, flagged = o[g, :, 0] / o[g, :, 1], o[g, :, 1] / o[g, :, 2]
                lines.append("\t".join([name, str(r[g]), *(f"{x:.3f}" for x in (*share, *flagged[1:]))])); print(lines[-1], flush=True)
    pathlib.Path(__file__).with_suffix(".tsv").write_text("\n".join(lines) + "\n")
