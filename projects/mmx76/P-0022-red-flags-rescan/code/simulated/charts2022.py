"""Made-up people only: what happens when red flags come from the published 2022 brain charts, adjusted to each scanner (plan, section 6)?
Usage: python3 charts2022.py CURVES_CSV    (about 7 minutes on 4 cores; writes charts2022.tsv beside this file)

CURVES_CSV is written by export_thickness.R. Its columns ta and tb are the standard deviations of the charts' own study effects in log average
and log spread. Keep it outside the repository: the charts' licence is CC BY-NC-ND 4.0.
Each made-up study has the people and scanners of precision.py, with thickness of the charts' 34 regions. Every scanner shifts the log average
and log spread by amounts drawn from the charts' own study effects. The adjustment and the cutoff are the code of P-0008."""
import csv, os, pathlib, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.stats import norm
import precision as P
sys.path.insert(0, os.environ.get("P0008_CODE", str(pathlib.Path(__file__).resolve().parents[3] / "P-0008-calibrate-brain-chart/code")))
from ebayes import eb_fit, eb_cut
from refit import cdf, quant


def curves(path):
    """For each region: average, spread and shape at any age and sex, and the two standard deviations of study effects."""
    rows, out = list(csv.DictReader(open(path))), []
    for m in sorted({r["measure"] for r in rows}):
        part = [[r for r in rows if r["measure"] == m and r["male"] == s] for s in "01"]
        table = np.array([[[float(r[k]) for k in ("age", "mu", "sigma", "nu")] for r in p] for p in part])
        out.append((table, np.array([float(part[0][0]["ta"]), float(part[0][0]["tb"])])))
    return out


def chart(table, age, male):
    return tuple(np.where(male, *(np.interp(age, table[s][:, 0], table[s][:, k]) for s in (1, 0))) for k in (1, 2, 3))


def flags(y, par, scanner, tau):
    """y: people x visits for one region. A person's limits rest on the other people's scans on the same scanner, both visits together."""
    out = np.zeros(y.shape, int); n = len(y)
    for s in range(4):
        on = scanner == s; people_on = np.where(on.any(1))[0]
        typical = tuple(np.median(p[people_on]) for p in par)                         # the cutoff barely depends on age and sex
        for scans in (1, 2):                                                          # people with one or two scans on this scanner
            who = people_on[on[people_on].sum(1) == scans]
            if not len(who): continue
            rest = np.stack([on & (np.arange(n) != i)[:, None] for i in who])          # who x people x visits
            pick = lambda a: np.stack([np.broadcast_to(a, y.shape)[r] for r in rest])
            others = tuple(pick(p[:, None]) for p in par)
            o, nodes, w = eb_fit(pick(y), others, "GG", tau)
            for v in (0, 1):
                j = np.where(on[who, v])[0]; i = who[j]
                if not len(i): continue
                own = tuple(p[i] for p in par)
                z = norm.ppf(np.clip(cdf(y[i, v], own, o[j], "GG"), 1e-15, 1 - 1e-15))
                c = eb_cut(o[j], nodes[j], w[j], typical, "GG")
                out[i, v] = np.sign(z) * (abs(z) > c)
    return out


def study(job):
    path, r, seed = job; rng = np.random.default_rng(seed); regions = curves(path); k, n = len(regions), len(P.PAIRS)
    P.REGIONS, P.SPREAD = k, np.exp(.35 * norm.ppf((np.arange(k) + .5) / k))
    rho = np.where(P.SAME[:, None], P.rhos(r[0]), P.rhos(r[1])); z = P.people(rng, n, rho, 0)
    age, male = rng.uniform(20, 60, n), rng.random(n) < .5; order = rng.permutation(k)  # which region is the most reliable
    y, chart_flags = np.empty_like(z), np.empty(z.shape, int)
    for q in range(k):
        table, tau = regions[order[q]]; par = chart(table, age, male); site = np.zeros((4, 4)); site[:, :2] = rng.normal(0, tau, (4, 2))
        y[:, :, q] = np.stack([quant(norm.cdf(z[v, :, q]), par, site[P.PAIRS[:, v]], "GG") for v in (0, 1)])
        chart_flags[:, :, q] = flags(y[:, :, q].T, par, P.PAIRS, tau).T
    known = np.sign(z) * (abs(z) > norm.ppf(.975)); a = (age - 40) / 20; out = []
    X = np.column_stack([np.ones(n), a, a ** 2, male]); main = P.held(P.scores(1e4 * y, P.PAIRS, X))
    count = lambda f: (2 * ((f[0] == f[1]) & (f[0] != 0)).sum(1), (f != 0).sum((0, 2)))
    for g in (P.SAME, ~P.SAME):
        for num, den in (count(known), count(chart_flags), main): out += [num[g].sum(), den[g].sum(), g.sum() * 2 * k]
    return out


if __name__ == "__main__":
    lines = ["group\tr\tshare_known_limits\tshare_2022_charts\tshare_main_method\tflagged_2022_charts\tflagged_main_method"]
    with ProcessPoolExecutor(4) as pool:
        for i, r in enumerate(((.83, .78), (.93, .90), (.97, .97))):
            o = np.array(list(pool.map(study, [(sys.argv[1], r, 5000 + 1000 * i + j) for j in range(int(sys.argv[2]) if len(sys.argv) > 2 else 80)]))).sum(0).reshape(2, 3, 3)
            for g, name in enumerate(("same scanner", "other scanner")):
                share, flagged = o[g, :, 0] / o[g, :, 1], o[g, :, 1] / o[g, :, 2]
                lines.append("\t".join([name, str(r[g]), *(f"{x:.3f}" for x in (*share, *flagged[1:]))])); print(lines[-1], flush=True)
    pathlib.Path(__file__).with_suffix(".tsv").write_text("\n".join(lines) + "\n")
