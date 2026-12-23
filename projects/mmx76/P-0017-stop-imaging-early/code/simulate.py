"""Made-up people only: what the plan's two predictions would show if the world worked in different ways.

Usage: python3 simulate.py SCENARIO REPEATS SEED   (prints one row per repeat)
       python3 simulate.py table FILE...           (summary table)
       python3 simulate.py looks                   (how early the check can be made)
       python3 simulate.py bootstrap SEED          (width of the planned interval for H1)
The made-up aging dataset copies only the size, the number of people per site and quarter, and
the shares of men and of older people. Brain effects are guesses.
"""
import sys
import numpy as np
from stopping import design, p_values, says_stop, excess_wrong, h1_shares, verdict_h1, verdict_h2, pick, HALF_P, rule_from_chance, FINAL_P

M = 10                                    # brain measures
SITES = np.array([  # people per quarter at four sites, first scan in 2022
    [4, 0, 0, 0], [1, 0, 0, 0], [9, 1, 0, 0], [30, 6, 4, 11], [29, 8, 16, 15], [17, 6, 15, 15], [19, 9, 11, 14],
    [20, 16, 18, 9], [24, 16, 15, 13], [27, 28, 32, 22], [22, 29, 23, 20], [29, 24, 22, 26], [18, 35, 19, 25],
    [21, 33, 35, 30], [3, 22, 24, 17], [13, 24, 26, 23], [11, 17, 17, 19], [0, 2, 8, 24], [0, 0, 0, 2]])
SMALL = [(39, 47), (72, 67), (102, 25), (35, 39), (29, 22), (45, 26), (30, 30)]

# drift: scanner drift over a study, in SD. fade: share of the effect gone by the end.
# tau: SD between sites of the true effect. first: patients scanned mostly first, in the small studies.
WORLDS = {
    "steady": dict(),
    "small effects": dict(size=.5),
    "large effects": dict(size=2.),
    "sites differ a little": dict(tau=.15),
    "sites differ a lot": dict(tau=.5),
    "patients first, scanner drifts": dict(first=.9, drift=1.),
    "patients first, scanner drifts a lot": dict(first=.9, drift=3.),
    "effect fades": dict(fade=1.),
}


def noise(n, rng, rho=.4):
    return np.sqrt(rho) * rng.standard_normal((n, 1)) + np.sqrt(1 - rho) * rng.standard_normal((n, M))


def world(rng, size=1., tau=0., drift=0., fade=0., first=0.):
    d_age = size * (.45 + .25 * rng.standard_normal(M))
    d_sex = size * .25 * rng.standard_normal(M)
    d_aut = size * .10 * rng.standard_normal(M)
    d_hand = size * .03 * rng.standard_normal(M)
    # aging dataset, already in scan order
    q = np.repeat(np.arange(len(SITES)), SITES.sum(1))
    site = np.concatenate([rng.permutation(np.repeat(np.arange(4), r)) for r in SITES])
    n = len(q)
    tm = np.arange(n) / n
    age = rng.uniform(50, 80, n)
    old, male, left = age >= 65, rng.random(n) < .31, rng.random(n) < .105
    keep = 1 - fade * tm
    dev = tau * rng.standard_normal((3, 4, M))
    Y = noise(n, rng) + drift * tm[:, None] + .3 * rng.standard_normal((4, M))[site]
    Y += keep[:, None] * ((old - .5)[:, None] * (d_age + dev[0][site]) + (male - .5)[:, None] * (d_sex + dev[1][site])
                          + (left - .5)[:, None] * (d_hand + dev[2][site]))
    pan = dict(Y=Y, site=site, old=old, male=male, left=left, age=(age - 65) / 8.7)
    # autism dataset: 24 sites, no scan dates
    ns = np.maximum(21, np.round(np.exp(rng.normal(3.75, .5, 24)))).astype(int)
    s = np.repeat(np.arange(24), ns)
    aut = rng.random(len(s)) < rng.uniform(.3, .6, 24)[s]
    dv = tau * rng.standard_normal((24, M))
    A = dict(Y=noise(len(s), rng) + .5 * rng.standard_normal((24, M))[s] + (aut - .5)[:, None] * (d_aut + dv[s]),
             site=s, aut=aut, cov=rng.standard_normal((len(s), 2)))
    # seven small group studies
    small = []
    for a, b in SMALL:
        g = np.r_[np.ones(a, bool), np.zeros(b, bool)]
        k = np.argsort(rng.random(a + b) - first * g)
        g = g[k]
        u = np.arange(a + b) / (a + b)
        d = size * (.15 + .2 * rng.standard_normal(M))
        small.append((noise(a + b, rng) + drift * u[:, None] + ((g - .5) * (1 - fade * u))[:, None] * d, g))
    return pan, A, small


def X_of(g, cov, site):
    return design(g, cov, site)


def draw_equal(g, pool, k, rng, w=None):
    a, b = pool[g[pool]], pool[~g[pool]]
    return rng.permutation(np.r_[pick(a, k, rng, w), pick(b, k, rng, w)])


def h1(pan, A, rng, draws=150, k=50, looks=(.5,), wp=None, wa=None):
    """Small studies drawn from the two large datasets. wp, wa: bootstrap weights of the people.
    Returns share caught and share wrongly stopped at each look, then the share finding something."""
    S, F = [[] for _ in looks], []
    one = np.ones((len(pan["site"]), 0))
    male, age = pan["male"].astype(float), pan["age"]
    for g, cov in ((pan["old"], np.c_[male]), (pan["male"], np.c_[age]), (pan["left"], np.c_[male, age])):
        X = X_of(g, cov, pan["site"])
        idx = np.array([draw_equal(g, np.arange(len(g)), k, rng, wp) for _ in range(draws)])
        y, x = pan["Y"][idx], X[idx]
        F.append(p_values(y, x) < FINAL_P)
        for q, u in enumerate(looks):
            S[q].append(says_stop(y, x, u, HALF_P if u == .5 else rule_from_chance(.2, u)))
    st, fo = [[] for _ in looks], []
    ns = A["site"].max() + 1
    has = np.ones(len(A["site"])) if wa is None else wa
    for _ in range(draws):
        o = rng.permutation(ns); g = A["aut"]
        for j in range(1, ns + 1):
            pool = np.flatnonzero(np.isin(A["site"], o[:j]) & (has > 0))
            if min(g[pool].sum(), (~g[pool]).sum()) >= k:
                break
        i = draw_equal(g, pool, k, rng, wa)
        y, x = A["Y"][i], X_of(g[i], A["cov"][i], A["site"][i])
        fo.append(p_values(y, x) < FINAL_P)
        for q, u in enumerate(looks):
            st[q].append(says_stop(y, x, u, HALF_P if u == .5 else rule_from_chance(.2, u)))
    F = np.concatenate(F + [np.array(fo)])
    out = [h1_shares(np.concatenate(S[q] + [np.array(st[q])]), F) for q in range(len(looks))]
    return (*np.ravel(out), F.mean())


def boot_weights(site, rng, sites_too):
    """How often each person is drawn. People within site; for the autism data the sites as well."""
    u = np.unique(site); w = np.zeros(len(site))
    for s in (rng.choice(u, len(u)) if sites_too else u):
        m = np.flatnonzero(site == s)
        np.add.at(w, rng.choice(m, len(m)), 1)
    return w


def h2_real(pan, small, rng, studies=19, k=200):
    """Real order: `studies` interleaved studies from the aging dataset, twice each, and the small ones."""
    R, S = [], []
    n = len(pan["site"]); male = pan["male"].astype(float)
    for j in range(studies):
        i = np.arange(j, n, studies)
        for g, cov in ((pan["old"], np.c_[male]), (pan["male"], np.c_[pan["age"]])):
            r, s = excess_wrong(pan["Y"][i], X_of(g[i], cov[i], pan["site"][i]), np.arange(len(i)), rng, k)
            R.append(r); S.append(s)
    for Y, g in small:
        r, s = excess_wrong(Y, X_of(g, np.zeros((len(g), 0)), np.zeros(len(g))), np.arange(len(g)), rng, k)
        R.append(r); S.append(s)
    tot = np.mean(S, 0)
    return np.mean(R) - tot.mean(), tot.std()


def h2_sites(pan, A, rng, draws=60, k=8):
    """Sites one after another against the same people shuffled."""
    out = []
    male = pan["male"].astype(float)
    for g, cov in ((pan["old"], np.c_[male]), (pan["male"], np.c_[pan["age"]])):
        X = X_of(g, cov, pan["site"]); e = []
        for _ in range(draws):
            i = np.concatenate([rng.choice(np.flatnonzero(pan["site"] == s), 100, False) for s in rng.permutation(4)])
            r, s = excess_wrong(pan["Y"][i], X[i], np.arange(len(i)), rng, k)
            e.append(r - s.mean())
        out.append(np.mean(e))
    e = []
    for _ in range(draws):
        i = np.concatenate([rng.permutation(np.flatnonzero(A["site"] == s)) for s in rng.choice(24, 6, False)])
        r, s = excess_wrong(A["Y"][i], X_of(A["aut"][i], A["cov"][i], A["site"][i]), np.arange(len(i)), rng, k)
        e.append(r - s.mean())
    out.append(np.mean(e))
    return out


def main():
    if sys.argv[1] == "table":
        rows = {}
        for f in sys.argv[2:]:
            for l in open(f):
                w, *v = l.rstrip("\n").split("\t"); rows.setdefault(w, []).append([float(x) for x in v])
        print("world\trepeats\tcaught\twrongly_stopped\tshare_finding_something\tH1_supported\tH1_contradicted\textra_wrong_real_order\textra_wrong_sites\tH2_supported\tH2_contradicted")
        for w in WORLDS:
            if w not in rows: continue
            a = np.array(rows[w]); sd = a.std(0, ddof=1); z = 1.96
            v1 = [verdict_h1((r[1] - z * sd[1], r[1] + z * sd[1])) for r in a]
            si = a[:, 5:8].mean(1); ss = si.std(ddof=1)
            v2 = [verdict_h2((r[3] - z * r[4], r[3] + z * r[4]), (m - z * ss, m + z * ss)) for r, m in zip(a, si)]
            f = lambda v, k: f"{np.mean([x == k for x in v]):.2f}"
            print(w, len(a), *(f"{x:.3f}" for x in a.mean(0)[:3]), f(v1, "supported"), f(v1, "contradicted"),
                  f"{a[:, 3].mean():.3f}", f"{si.mean():.3f}", f(v2, "supported"), f(v2, "contradicted"), sep="\t")
            print("   sd", sd.round(3), "shuffle sd", a[:, 4].mean().round(3), "sites sd", ss.round(3), file=sys.stderr)
        return
    if sys.argv[1] == "looks":          # how early: caught and wrongly stopped by share of people scanned
        rng = np.random.default_rng(7); L = (.2, .3, .4, .5, .6, .7, .8); print("world", *(f"{a}_{int(100*u)}" for u in L for a in ("caught", "wrong")), sep="\t")
        for w in ("small effects", "steady", "large effects"):
            print(w, *(f"{x:.3f}" for x in np.mean([h1(*world(rng, **WORLDS[w])[:2], rng, 100, 50, L)[:-1] for _ in range(12)], 0)), sep="\t", flush=True)
        return
    if sys.argv[1] == "bootstrap":      # does the planned interval have the right width?
        rng = np.random.default_rng(int(sys.argv[2])); pan, A, _ = world(rng)
        b = [h1(pan, A, rng, 150, 50, (.5,), boot_weights(pan["site"], rng, False), boot_weights(A["site"], rng, True))[1] for _ in range(60)]
        print(f"wrongly stopped {h1(pan, A, rng)[1]:.3f}, bootstrap mean {np.mean(b):.3f}, sd {np.std(b, ddof=1):.3f}")
        return
    w, reps, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    rng = np.random.default_rng(seed)
    for _ in range(reps):
        pan, A, small = world(rng, **WORLDS[w])
        print(w, *(f"{x:.5f}" for x in (*h1(pan, A, rng), *h2_real(pan, small, rng), *h2_sites(pan, A, rng))), sep="\t", flush=True)


if __name__ == "__main__":
    main()
