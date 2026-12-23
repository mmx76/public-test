"""Made-up people only: what the plan's two predictions would show if the world worked in different ways.

Usage: python3 simulate.py SCENARIO REPEATS SEED   (one row per repeat)
       python3 simulate.py table FILE...           (summary table)
       python3 simulate.py size                    (scans used and calls, by true difference)
       python3 simulate.py errors                  (chance of ever crossing a line, stopping at any time)
The made-up datasets copy only sizes, people per site and quarter, and the shares of men and of older
people. Brain effects are guesses.
"""
import sys
import numpy as np
from everyscan import (paths, decide, ending, wrong, halfway, reaches, design, shuffles, pick,
                       verdict_h1, verdict_h2, D_MIN, E_EFFECT, E_NOTHING)

M, PLANNED = 10, 128                      # brain measures; planned size of a drawn study
METHODS = ("every scan", "wald", "halfway")
SITES = np.array([  # people per quarter at four sites, first scan in 2022
    [4, 0, 0, 0], [1, 0, 0, 0], [9, 1, 0, 0], [30, 6, 4, 11], [29, 8, 16, 15], [17, 6, 15, 15], [19, 9, 11, 14],
    [20, 16, 18, 9], [24, 16, 15, 13], [27, 28, 32, 22], [22, 29, 23, 20], [29, 24, 22, 26], [18, 35, 19, 25],
    [21, 33, 35, 30], [3, 22, 24, 17], [13, 24, 26, 23], [11, 17, 17, 19], [0, 2, 8, 24], [0, 0, 0, 2]])
SMALL = [(39, 47), (72, 67), (102, 25), (35, 39), (29, 22), (45, 26), (30, 30)]
# size: how large effects are. tau: SD between sites of the true effect. drift: scanner drift over a study, in SDs.
# just: every effect about this large. first: how strongly patients are scanned first in the small studies. fade: share of the effect gone by the end.
WORLDS = {
    "steady, tiny effects": dict(size=.4),
    "steady, medium effects": dict(),
    "steady, larger effects": dict(size=1.6),
    "sites differ a little": dict(tau=.15),
    "sites differ a lot": dict(tau=.5),
    "scanner drifts": dict(drift=1.),
    "patients first, scanner drifts": dict(first=.9, drift=1.),
    "patients first, scanner drifts a lot": dict(first=.9, drift=2.),
    "effect fades": dict(fade=1.),
    "effects just too small to matter": dict(just=.35),
}


def noise(n, rng, rho=.4):
    return np.sqrt(rho) * rng.standard_normal((n, 1)) + np.sqrt(1 - rho) * rng.standard_normal((n, M))


def world(rng, size=1., tau=0., drift=0., fade=0., first=0., just=None):
    d_age = size * (.45 + .25 * rng.standard_normal(M))
    d_sex = size * .25 * rng.standard_normal(M)
    d_aut = size * .10 * rng.standard_normal(M)
    if just:
        d_age, d_sex, d_aut = just + .05 * rng.standard_normal((3, M))
    q = np.repeat(np.arange(len(SITES)), SITES.sum(1))
    site = np.concatenate([rng.permutation(np.repeat(np.arange(4), r)) for r in SITES])
    n = len(q); tm = np.arange(n) / n
    age = rng.uniform(50, 80, n); old, male = age >= 65, rng.random(n) < .31
    keep = 1 - fade * tm
    dev = tau * rng.standard_normal((2, 4, M))
    Y = noise(n, rng) + drift * tm[:, None] + .3 * rng.standard_normal((4, M))[site]
    Y += keep[:, None] * ((old - .5)[:, None] * (d_age + dev[0][site]) + (male - .5)[:, None] * (d_sex + dev[1][site]))
    pan = dict(Y=Y, site=site, old=old, male=male, age=(age - 65) / 8.7)
    ns = np.maximum(21, np.round(np.exp(rng.normal(3.75, .5, 24)))).astype(int)
    s = np.repeat(np.arange(24), ns)
    aut = rng.random(len(s)) < rng.uniform(.3, .6, 24)[s]
    dv = tau * rng.standard_normal((24, M))
    A = dict(Y=noise(len(s), rng) + .5 * rng.standard_normal((24, M))[s] + (aut - .5)[:, None] * (d_aut + dv[s]),
             site=s, aut=aut, cov=rng.standard_normal((len(s), 2)))
    small = []
    for a, b in SMALL:
        g = np.r_[np.ones(a, bool), np.zeros(b, bool)]
        g = g[np.argsort(rng.random(a + b) - first * g)]
        u = np.arange(a + b) / (a + b)
        d = size * (.15 + .3 * rng.standard_normal(M))
        small.append((noise(a + b, rng) + drift * u[:, None] + ((g - .5) * (1 - fade * u))[:, None] * d, g))
    return pan, A, small


def contrasts(pan):
    return ((pan["old"], pan["male"].astype(float)[:, None]), (pan["male"], pan["age"][:, None]))


def draw_equal(g, pool, k, rng, w=None):
    return rng.permutation(np.r_[pick(pool[g[pool]], k, rng, w), pick(pool[~g[pool]], k, rng, w)])


def h1(pan, A, rng, draws=60, wp=None, wa=None):
    """Drawn studies of PLANNED people. For each method, a table (comparison, measure) of mean scans
    used and of each call; and the difference in the whole dataset, in SDs."""
    use, calls, whole = {k: [] for k in METHODS}, {k: [] for k in METHODS}, []
    k = PLANNED // 2

    def add(y, x):
        r = decide(paths(y, x)); r["halfway"] = halfway(y, x, PLANNED)
        for m, (c, u) in r.items():
            use[m].append(u.mean(0)); calls[m].append([(c == v).mean(0) for v in (1, 0, -1)])
    fullw = lambda w, n: np.arange(n) if w is None else np.repeat(np.arange(n), w.astype(int))
    for g, cov in contrasts(pan):
        X = design(g, cov, pan["site"]); f = fullw(wp, len(g))
        whole.append(ending(pan["Y"][f], X[f])[1])
        i = np.array([draw_equal(g, np.arange(len(g)), k, rng, wp) for _ in range(draws)])
        add(pan["Y"][i], X[i])
    g = A["aut"]; X = design(g, A["cov"], A["site"]); f = fullw(wa, len(g)); ns = A["site"].max() + 1
    whole.append(ending(A["Y"][f], X[f])[1])
    has = np.ones(len(g)) if wa is None else wa
    I = []
    for _ in range(draws):
        o = rng.permutation(ns)
        for j in range(1, ns + 1):
            pool = np.flatnonzero(np.isin(A["site"], o[:j]) & (has > 0))
            if min(g[pool].sum(), (~g[pool]).sum()) >= k:
                break
        I.append(draw_equal(g, pool, k, rng, wa))
    I = np.array(I)
    add(A["Y"][I], X[I])
    return {m: np.array(v) for m, v in use.items()}, {m: np.array(v) for m, v in calls.items()}, np.array(whole)


def h1_caught(calls, whole, method="every scan"):
    """Share of doomed studies told 'nothing that matters' before the end. Doomed: the difference in
    the whole dataset is below D_MIN. Every doomed comparison counts equally."""
    return calls[method][:, 2][np.abs(whole) < D_MIN].mean()


def extra_wrong(Y, X, rng, k):
    """One study in its order (first row) and k shuffles of the same people. Wrong calls, by method."""
    n = len(X); idx = np.r_[np.arange(n)[None], shuffles(n, k, rng)]
    p, d = ending(Y, X)
    r = decide(paths(Y[idx], X[idx]))
    return np.array([wrong(r[m][0], p, d).mean(1) for m in METHODS[:2]])


def h2_real(pan, small, rng, studies=9, k=60):
    n, out = len(pan["site"]), []
    for j in range(studies):
        i = np.arange(j, n, studies)
        for g, cov in contrasts(pan):
            out.append(extra_wrong(pan["Y"][i], design(g[i], cov[i], pan["site"][i]), rng, k))
    for Y, g in small:
        out.append(extra_wrong(Y, design(g, np.zeros((len(g), 0)), np.zeros(len(g))), rng, k))
    w = np.mean(out, 0)                                    # method, order
    return np.r_[w[:, 0] - w[:, 1:].mean(1), w[0, 1:].std(), w[0, 1:].mean()]


def h2_sites(pan, A, rng, draws=24, k=4):
    out = []
    for g, cov in contrasts(pan):
        X, e = design(g, cov, pan["site"]), []
        for _ in range(draws):
            i = np.concatenate([rng.choice(np.flatnonzero(pan["site"] == s), 100, False) for s in rng.permutation(4)])
            w = extra_wrong(pan["Y"][i], X[i], rng, k)[0]; e.append(w[0] - w[1:].mean())
        out.append(np.mean(e))
    e = []
    for _ in range(draws):
        i = np.concatenate([rng.permutation(np.flatnonzero(A["site"] == s)) for s in rng.choice(24, 6, False)])
        w = extra_wrong(A["Y"][i], design(A["aut"][i], A["cov"][i], A["site"][i]), rng, k)[0]; e.append(w[0] - w[1:].mean())
    out.append(np.mean(e))
    return out


def boot_weights(site, rng, sites_too):
    """How often each person is drawn. People within site; for the autism data the sites as well."""
    u = np.unique(site); w = np.zeros(len(site))
    for s in (rng.choice(u, len(u)) if sites_too else u):
        m = np.flatnonzero(site == s)
        np.add.at(w, rng.choice(m, len(m)), 1)
    return w


def simple(rng, d, n, B, kind="normal"):
    """B plain two-group studies with one measure and one covariate, breaking one assumption at a time."""
    g = np.argsort(np.argsort(rng.random((B, n)), 1), 1) < (n // 5 if "unequal" in kind else n // 2)
    e = rng.standard_normal((B, n))
    if kind == "skewed":
        e = (np.exp(e * .5) - np.exp(.125)) / np.sqrt((np.exp(.25) - 1) * np.exp(.25))
    if kind == "unequal spread":           # small group, twice the SD
        e = e * np.where(g, 2, 1); e /= np.sqrt(.2 * 4 + .8)
    tm = np.arange(n) / n
    if kind == "drift":                     # one SD over the study, groups arrive evenly
        e = e + tm
    if kind == "drift, patients first":     # and patients mostly come first
        g = np.take_along_axis(g, np.argsort(rng.random((B, n)) - .5 * g, 1), 1); e = e + tm
    X = np.stack([g * 1., np.ones((B, n)), rng.standard_normal((B, n))], -1)
    return (e + d * g)[..., None], X


def main():
    a = sys.argv
    if a[1] == "size":
        rng = np.random.default_rng(3); print("true_d", *(f"{m}: effect\tnothing\tno_answer\tscans" for m in METHODS), sep="\t")
        for d in (0, .1, .2, .3, .4, .5, .65, .8, 1.2):
            y, x = simple(rng, d, PLANNED, 4000); r = decide(paths(y, x)); r["halfway"] = halfway(y, x, PLANNED)
            print(d, *(f"{np.mean(c == 1):.2f}\t{np.mean(c == -1):.2f}\t{np.mean(c == 0):.2f}\t{u.mean():.0f}" for c, u in r.values()), sep="\t", flush=True)
    elif a[1] == "errors":
        rng = np.random.default_rng(4); print("case\tfalse_effect_ever_if_d_0\tfalse_nothing_ever_if_d_0.5\tfalse_nothing_ever_if_d_0.8")
        for k in ("normal", "skewed", "unequal spread", "drift", "drift, patients first"):
            o = [np.mean(reaches(paths(*simple(rng, d, 400, 3000, k)))[w] >= np.log(l)) for d, w, l in ((0, "effect", E_EFFECT), (.5, "nothing", E_NOTHING), (.8, "nothing", E_NOTHING))]
            print(k, *(f"{v:.3f}" for v in o), sep="\t", flush=True)
    elif a[1] == "bootstrap":
        rng = np.random.default_rng(int(a[2])); pan, A, _ = world(rng); f = lambda r: h1_caught(r[1], r[2])
        b = [f(h1(pan, A, rng, 60, boot_weights(pan["site"], rng, False), boot_weights(A["site"], rng, True))) for _ in range(40)]
        print(f"caught {f(h1(pan, A, rng)):.3f}, bootstrap mean {np.mean(b):.3f}, sd {np.std(b, ddof=1):.3f}")
    elif a[1] == "table":
        rows = {}
        for f in a[2:]:
            for l in open(f):
                w, *v = l.rstrip("\n").split("\t"); rows.setdefault(w, []).append([float(x) for x in v])
        print("world\trepeats\tdoomed_caught\tcaught_wald\tcaught_halfway\tscans_all\tscans_wald\tscans_halfway\tH1_supported\tH1_contradicted\textra_wrong_real\textra_wrong_sites\tH2_supported\tH2_contradicted")
        for w in WORLDS:
            if w not in rows: continue
            r = np.array(rows[w]); sd = 1.96 * r.std(0, ddof=1); si = r[:, 9:12].mean(1); ss = 1.96 * si.std(ddof=1); sr = 1.96 * r[:, 8]
            v1 = [verdict_h1(x[0] - sd[0], x[0] + sd[0]) for x in r]; v2 = [verdict_h2((x[6] - q, x[6] + q), (m - ss, m + ss)) for x, m, q in zip(r, si, sr)]
            f = lambda v, k: f"{np.mean([x == k for x in v]):.2f}"
            print(w, len(r), *(f"{x:.3f}" for x in r.mean(0)[:3]), *(f"{x:.0f}" for x in r.mean(0)[3:6]), f(v1, "supported"), f(v1, "contradicted"), f"{r[:, 6].mean():.3f}", f"{si.mean():.3f}", f(v2, "supported"), f(v2, "contradicted"), sep="\t")
            print("  half-widths: caught", sd[0].round(3), "real", sr.mean().round(3), "sites", ss.round(3), "wrong when shuffled", r[:, 12].mean().round(3), file=sys.stderr)
    else:
        w, reps = a[1], int(a[2]); rng = np.random.default_rng(int(a[3]))
        for _ in range(reps):
            pan, A, small = world(rng, **WORLDS[w]); u, c, W = h1(pan, A, rng); q = h2_real(pan, small, rng)
            print(w, *(f"{x:.5f}" for x in (*(h1_caught(c, W, m) for m in METHODS), *(u[m].mean() for m in METHODS), *q[:3], *h2_sites(pan, A, rng), q[3])), sep="\t", flush=True)


if __name__ == "__main__":
    main()
