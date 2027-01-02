"""The analysis of PREREGISTRATION.md, sections 4 to 7, apart from the published charts (published_charts.py).
Usage: analysis.py DATA_NPZ OUT_FOLDER    (DATA_NPZ from read_stats.py; writes summary tables only)"""
import csv, pathlib, sys
import numpy as np
from scipy.stats import multivariate_normal, norm, t as student

LINE, LINKS, GROUPS = 2 / 3, ((0, 1), (0, 2), (1, 3)), ("same scanner", "other scanner")
PAIRINGS = {"Prisma B twice": (1, 1), "Cima.X twice": (2, 2), "Prisma A and Prisma B": (0, 1), "Prisma A and Cima.X": (0, 2), "Prisma B and Vida": (1, 3)}


# ---------- section 4: who is left out ----------

def poor_quality(Q, scanner):
    """People x visits. A scan is poor if Q is more than 3 scaled MADs below the median of all scans on its scanner."""
    poor = np.zeros(Q.shape, bool)
    for s in np.unique(scanner):
        on = scanner == s; middle = np.median(Q[on]); poor[on] = Q[on] < middle - 3 * 1.4826 * np.median(abs(Q[on] - middle))
    return poor


# ---------- section 5: scores and red flags ----------

def scores(y, scanner, X, average=True, spread=True):
    """y: visits x people x measures. X: people x visits x covariates. Every correction for a person comes from everyone else's scans.
    Returns the scores and each scanner's log spread from all people (average zero over the four)."""
    n, p, Y, D = y.shape[1], X.shape[2], y.transpose(1, 0, 2), np.eye(4)[scanner]
    def rest(a): return a.sum(0) - a                                                    # sums over everyone else
    d, dy = D[:, 0] - D[:, 1], y[0] - y[1]
    if average: a = np.linalg.pinv(rest(np.einsum("ia,ib->iab", d, d)), hermitian=True) @ rest(np.einsum("ia,ik->iak", d, dy))
    else: a = np.zeros((n, 4, y.shape[2]))
    XX, XD, XY = rest(np.einsum("iva,ivb->iab", X, X)), rest(np.einsum("iva,ivb->iab", X, D)), rest(np.einsum("iva,ivk->iak", X, Y))
    b = np.linalg.solve(XX, XY - XD @ a)
    left = Y - np.einsum("iva,iak->ivk", X, b) - np.einsum("iva,iak->ivk", D, a)
    if not spread: return left.transpose(1, 0, 2)
    Z, coef, logs, sides = np.concatenate([X, D], 2), np.concatenate([b, a], 1), [], []
    for link in LINKS:
        on = np.sort(scanner, 1); on = (on == link).all(1); ss = []
        if on.sum() < 2: raise ValueError(f"scanners {link} are no longer linked")
        for s in link:                                                                  # this scanner's scan of each person in the pair, whichever visit
            w = (on[:, None] & (scanner == s)).astype(float); zv, yv = np.einsum("iva,iv->ia", Z, w), np.einsum("ivk,iv->ik", Y, w)
            zz, zy, yy = rest(np.einsum("ia,ib->iab", zv, zv)), rest(np.einsum("ia,ik->iak", zv, yv)), rest(yv ** 2)
            ss.append(yy - 2 * (coef * zy).sum(1) + (coef * (zz @ coef)).sum(1))
        logs.append(np.log(ss[0] / ss[1]) / 2); sides.append(np.eye(4)[link[0]] - np.eye(4)[link[1]])
    logsd = np.einsum("sg,gik->isk", np.linalg.pinv(np.array(sides)), np.array(logs))      # the pseudo-inverse sets the average of the four to zero
    return (left / np.exp(np.einsum("ivs,isk->ivk", D, logsd))).transpose(1, 0, 2)


def others_quantiles(z):
    """For each person: the 2.5% and 97.5% limits from all other people's scores, both visits (position .025 (M + 1), interpolated)."""
    n = z.shape[1]; out = np.empty((2, n, z.shape[2]))
    for i in range(n):
        ranked = np.sort(np.delete(z, i, 1).reshape(2 * (n - 1), -1), axis=0); M = len(ranked)
        q = .025 * (M + 1) - 1; k = int(q)
        out[0, i] = ranked[k] + (q - k) * (ranked[k + 1] - ranked[k]); out[1, i] = ranked[M - 1 - k] + (q - k) * (ranked[M - 2 - k] - ranked[M - 1 - k])
    return out


def quantile_flags(z):
    z = np.round(z, 9); lo, hi = np.round(others_quantiles(z), 9)
    return (z > hi).astype(int) - (z < lo).astype(int)


def standard_scores(z):
    """Score divided by the standard deviation of everyone else's scores in the region (section 7, second analysis)."""
    n, s, ss = z.shape[1], z.sum((0, 1)), (z ** 2).sum((0, 1)); m = 2 * (n - 1)
    s, ss = s - z.sum(0), ss - (z ** 2).sum(0)
    return z / np.sqrt((ss - s ** 2 / m) / (m - 1))


def by_measure(f, y, *per_person):
    """Runs f(y, *per_person) for each set of measures with the same people. A person who lacks a measure at one visit is left out of that measure."""
    whole = ~np.isnan(y).any(0); out = np.full(y.shape, np.nan)
    for pattern in np.unique(whole, axis=1).T:
        cols = (whole == pattern[:, None]).all(0); out[np.ix_(range(2), pattern, cols)] = f(y[np.ix_(range(2), pattern, cols)], *(a[pattern] for a in per_person))
    return out


# ---------- section 6: the share that holds up ----------

def counts(flag, pick=None):
    """Per person: red flags also present at the other visit, and all red flags. `pick` keeps some of them as the first scan's flags."""
    f = np.nan_to_num(flag); keep = np.ones(f.shape, bool) if pick is None else pick
    back = (f[0] == f[1]) & (f[0] != 0)
    return (back & keep).sum((0, 2)), ((f != 0) & keep).sum((0, 2))


def standard_error(m, d):
    n, p = len(m), m.sum() / d.sum(); return np.sqrt(n / (n - 1) * ((m - p * d) ** 2).sum()) / d.sum()


def interval(m, d):
    p = m.sum() / d.sum()
    if p in (0, 1): return p, np.nan, np.nan
    half = student.ppf(.975, len(m) - 1) * standard_error(m, d) / (p * (1 - p)); mid = np.log(p / (1 - p))
    return p, 1 / (1 + np.exp(half - mid)), 1 / (1 + np.exp(-half - mid))


def verdict(lo, hi):
    return "supported" if hi < LINE else "contradicted" if lo > LINE else "inconclusive"


def per_person(m, d):
    q = m[d > 0] / d[d > 0]; return interval(q, np.ones(len(q)))


def expected_share(z):
    """Share that would hold up if scores were normal with each measure's own scan-rescan correlation."""
    c = norm.ppf(.025); r = [np.corrcoef(z[0][ok, k], z[1][ok, k])[0, 1] for k in range(z.shape[2]) for ok in [~np.isnan(z[:, :, k]).any(0)]]
    return np.mean([multivariate_normal([0, 0], [[1, min(x, .999999)], [min(x, .999999), 1]]).cdf([c, c]) / .025 for x in r])


def icc_a1(z):
    """Intraclass correlation for absolute agreement, single measurement, two visits (McGraw and Wong 1996)."""
    x = z.T[~np.isnan(z).any(0)]; n = len(x); g = x.mean(); rows = 2 * ((x.mean(1) - g) ** 2).sum() / (n - 1); cols = n * ((x.mean(0) - g) ** 2).sum()
    error = ((x - x.mean(1)[:, None] - x.mean(0) + g) ** 2).sum() / (n - 1)
    return (rows - error) / (rows + error + 2 * (cols - error) / n)


# ---------- everything ----------

def design(age, male, head=None):
    a = (age - 40) / 10; X = np.column_stack([np.ones(len(a)), a, a ** 2, male]).astype(float); X = np.repeat(X[:, None], 2, 1)
    return X if head is None else np.concatenate([X, ((head - 1.5e6) / 1.5e5)[:, :, None]], 2)


def analyze(d, log=print):
    """d: the arrays of read_stats.py. Returns rows (analysis, group, share, low, high, people, flags, note)."""
    rows, poor = [], poor_quality(d["quality"], d["scanner"]).any(1)
    people = [("all", ~np.isnan(d["quality"]).any(1)), ("kept", ~poor)]
    for name, who in people:
        for pairing, (s, t) in PAIRINGS.items(): rows.append(("people " + name, pairing, "", "", "", int((who & (np.sort(d["scanner"], 1) == sorted((s, t))).all(1)).sum()), "", ""))
    def group(sc): same = sc[:, 0] == sc[:, 1]; return dict(zip(GROUPS, (same, ~same)))
    def report(name, flag, sc, note=False, pick=None):
        m, n = counts(flag, pick)
        for g, w in group(sc).items():
            if not n[w].sum(): rows.append((name, g, "", "", "", int(w.sum()), 0, "")); continue
            p, lo, hi = interval(m[w], n[w]); rows.append((name, g, p, lo, hi, int(w.sum()), int(n[w].sum()), verdict(lo, hi) if note else ""))
    def score(measure, who, head=False, **how):
        X = design(d["age"][who], d["male"][who], d["head"][who] if head else None); sc = d["scanner"][who]
        z = by_measure(lambda y, s, x: scores(y, s, x, **how), d[measure][:, who], sc, X); return z, by_measure(quantile_flags, z), sc
    kept = ~poor; z, flag, sc = score("thickness", kept); std = by_measure(standard_scores, z)
    report("main", flag, sc, note=True); m, n = counts(flag)
    # estimates 1 to 9
    for g, w in group(sc).items(): rows.append(("1 measurement error alone", g, expected_share(z[:, w]), "", "", int(w.sum()), "", ""))
    w = group(sc)[GROUPS[0]]; diff = m[w].sum() / n[w].sum() - m[~w].sum() / n[~w].sum(); se = np.hypot(standard_error(m[w], n[w]), standard_error(m[~w], n[~w]))
    rows.append(("2 same minus other", "both", diff, diff - 1.959964 * se, diff + 1.959964 * se, len(w), "", ""))
    for pairing, pair in PAIRINGS.items():
        w = (np.sort(sc, 1) == sorted(pair)).all(1); rows.append(("2 by pairing", pairing, *(interval(m[w], n[w]) if n[w].sum() else ("",) * 3), int(w.sum()), int(n[w].sum()), ""))
    report("3 shared reference", score("thickness", kept, average=False, spread=False)[1], sc)
    size = abs(std)
    for name, pick in (("under 2.5", size < 2.5), ("2.5 to 3", (size >= 2.5) & (size <= 3)), ("above 3", size > 3)): report("4 score " + name, flag, sc, pick=pick)
    report("5 too thin", np.where(flag < 0, flag, 0), sc); report("5 too thick", np.where(flag > 0, flag, 0), sc)
    for g, w in group(sc).items():
        scan_any, again = (np.nan_to_num(flag) != 0).any(2)[:, w].any(0), m[w] > 0
        rows += [("6 people with any flag", g, scan_any.mean(), "", "", int(w.sum()), "", ""), ("6 of those, people with a same flag again", g, again[scan_any].mean(), "", "", int(scan_any.sum()), "", "")]
    for measure in ("area", "volume"): report("7 " + measure, score(measure, kept, head=True)[1], sc)
    names, icc = list(d["thickness_names"]), {g: [icc_a1(z[:, w, k]) for k in range(z.shape[2])] for g, w in group(sc).items()}
    for g in GROUPS: q = np.percentile(icc[g], [50, 0, 100]); rows.append(("8 intraclass correlation (median, lowest, highest region)", g, *q, "", "", ""))
    vz, vflag, _ = score("volume", kept, head=True); vnames = list(d["volume_names"])
    for f, ns, x in [(flag, names, f"{s}.entorhinal") for s in ("lh", "rh")] + [(vflag, vnames, f"{s}-Hippocampus") for s in ("Left", "Right")]:
        mm, nn = counts(f[:, :, [ns.index(x)]])
        for g, w in group(sc).items(): rows.append(("9 " + x, g, mm[w].sum() / nn[w].sum() if nn[w].sum() else "", "", "", int(w.sum()), int(nn[w].sum()), "no interval by plan"))
    # section 7
    everyone = np.ones(len(poor), bool); f, s = score("thickness", everyone)[1:]; report("sensitivity 1 poor quality kept", f, s, note=True)
    report("sensitivity 2 beyond 1.96", np.where(np.isnan(std), np.nan, np.sign(std) * (abs(std) > 1.96)), sc, note=True)
    for g, w in group(sc).items(): rows.append(("sensitivity 3 each person equal", g, *per_person(m[w], n[w]), int((n[w] > 0).sum()), "", "not compared with 2/3"))
    report("sensitivity 4 averages only", score("thickness", kept, spread=False)[1], sc, note=True)
    ok = ~np.isnan(z); rows += [("flagged, share of scores", f"scanner {s}", np.mean(np.nan_to_num(flag)[x] != 0), "", "", "", "", "") for s in range(4) for x in [ok & (sc.T == s)[:, :, None]]]
    return rows


if __name__ == "__main__":
    out = pathlib.Path(sys.argv[2]); out.mkdir(exist_ok=True); rows = analyze(dict(np.load(sys.argv[1])))
    with open(out / "main.tsv", "w") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n"); w.writerow("analysis group share low high people flags note".split())
        w.writerows([[f"{x:.4f}" if isinstance(x, float) else x for x in r] for r in rows])
