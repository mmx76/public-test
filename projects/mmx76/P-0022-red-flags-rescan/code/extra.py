"""Each scanner's estimated spread (PREREGISTRATION.md, section 6, estimate 3), and exploratory checks chosen after the main results were seen.
Usage: extra.py DATA_NPZ OUT_TSV    (DATA_NPZ from read_stats.py; writes summaries only)"""
import csv, sys
import numpy as np
import analysis as A

NAMES = ("Prisma A", "Prisma B", "Cima.X", "Vida")


def corrections(y, sc, X):
    """Steps 1 to 3 of section 5 on all people at once, one measure at a time. Returns each scanner's average and spread."""
    shift, sigma = np.empty((4, y.shape[2])), np.empty((4, y.shape[2]))
    D = np.eye(4)[sc]; links = np.array([np.eye(4)[s] - np.eye(4)[t] for s, t in A.LINKS])
    for k in range(y.shape[2]):
        a = np.linalg.lstsq(D[:, 0] - D[:, 1], y[0, :, k] - y[1, :, k], rcond=None)[0]
        v = y[:, :, k].T - a[sc]; b = np.linalg.lstsq(X.reshape(-1, X.shape[2]), v.ravel(), rcond=None)[0]; e = v - X @ b
        logs = [np.log((e[on][sc[on] == s] ** 2).sum() / (e[on][sc[on] == t] ** 2).sum()) / 2 for s, t in A.LINKS for on in [(np.sort(sc, 1) == (s, t)).all(1)]]
        shift[:, k], sigma[:, k] = a - a.mean(), np.exp(np.linalg.lstsq(links, np.array(logs), rcond=None)[0])
    return shift, sigma


d = dict(np.load(sys.argv[1])); kept = ~A.poor_quality(d["quality"], d["scanner"]).any(1); rows = []
sc, age, male, head = d["scanner"][kept], d["age"][kept], d["male"][kept], d["head"][kept]
same = sc[:, 0] == sc[:, 1]; groups = dict(zip(A.GROUPS, (same, ~same))); pairing = {n: (np.sort(sc, 1) == sorted(p)).all(1) for n, p in A.PAIRINGS.items()}
X = A.design(age, male); y = d["thickness"][:, kept]; z = A.scores(y, sc, X); m, n = A.counts(A.quantile_flags(z))
def add(name, group, value, low="", high="", people="", flags=""): rows.append((name, group, value, low, high, people, flags))
def share(name, g, m, n, w): add(name, g, *A.interval(m[w], n[w]), int(w.sum()), int(n[w].sum()))

shift, sigma = corrections(y, sc, X)
for s in range(4):
    add("estimate 3: spread, median region (25th, 75th percentile)", NAMES[s], *np.percentile(sigma[s], [50, 25, 75]))
    add("average thickness against the four, mm, median region (25th, 75th percentile)", NAMES[s], *np.percentile(shift[s], [50, 25, 75]))

# exploratory
for g, w in groups.items():
    loo = [(m[w].sum() - m[i]) / (n[w].sum() - n[i]) for i in np.flatnonzero(w)]; add("exploratory: share with any one person's flags left out (lowest, highest)", g, m[w].sum() / n[w].sum(), min(loo), max(loo), int(w.sum()))
    verdicts = {A.verdict(*A.interval(m[v], n[v])[1:]) for i in np.flatnonzero(w) for v in [w & (np.arange(len(w)) != i)]}; add("exploratory: verdicts with any one person's flags left out", g, "/".join(sorted(verdicts)))
    top = np.sort(n[w])[::-1]; k = int(np.ceil(.1 * len(top))); add("exploratory: share of all flags from the tenth of people with the most", g, top[:k].sum() / top.sum(), people=k)
    add("exploratory: red flags per scan (average)", g, n[w].sum() / 2 / w.sum(), people=int(w.sum()))
per_scan = (A.quantile_flags(z) != 0).sum(2).T                                          # people x visits
for g, w in groups.items(): add("exploratory: red flags per scan (median)", g, float(np.median(per_scan[w])), people=int(w.sum())); add("exploratory: share of scans with more than three red flags", g, (per_scan[w] > 3).mean(), people=int(w.sum()))
for p in ("Prisma B twice", "Cima.X twice"):
    w = pairing[p]; add("exploratory: red flags per scan (average)", p, n[w].sum() / 2 / w.sum(), people=int(w.sum()))
    i = np.flatnonzero(w)[np.argsort(-n[w], kind="stable")[int(np.ceil(.1 * w.sum())):]]; v = np.zeros(len(w), bool); v[i] = True; share("exploratory: without the tenth of people with the most flags", p, m, n, v)
share("exploratory: another scanner, without Prisma B and Vida", "other scanner", m, n, ~same & ~pairing["Prisma B and Vida"])
for p, w in pairing.items(): add("exploratory: scan-rescan correlation of scores, median region", p, np.median([np.corrcoef(z[0][w, k], z[1][w, k])[0, 1] for k in range(z.shape[2])]), people=int(w.sum()))
for p, w in pairing.items():
    first = np.where(sc[w, 0] == A.PAIRINGS[p][0], 0, 1); a, b = head[w, first], head[w, 1 - first]
    add("exploratory: head size, second-named scanner over first, median", p, np.median(b / a), people=int(w.sum())); add("exploratory: people whose head size differs by over 10% between visits", p, int((abs(b / a - 1) > .1).sum()), people=int(w.sum()))
for measure in ("area", "volume"):
    mm, nn = A.counts(A.quantile_flags(A.scores(d[measure][:, kept], sc, X)))
    for g, w in groups.items(): share(f"exploratory: {measure}, no head size in the model", g, mm, nn, w)
    hX = A.design(age, male, head); mm, nn = A.counts(A.quantile_flags(A.scores(d[measure][:, kept], sc, hX))); share(f"exploratory: {measure} as planned, without Prisma B and Vida", "other scanner", mm, nn, ~same & ~pairing["Prisma B and Vida"])
with open(sys.argv[2], "w") as f:
    w = csv.writer(f, delimiter="\t", lineterminator="\n"); w.writerow("analysis group value low high people flags".split()); w.writerows([[f"{x:.4f}" if isinstance(x, float) else x for x in r] for r in rows])
