"""Runs every method on one site's real panels, healthy and with one test pushed. Written by AI (Claude).
See ../PREREGISTRATION.md, sections 4 to 6. Works on any adjustment that offers the two functions in Normal below."""
import numpy as np
import panel as P

METHODS = ("usual", "bonferroni", "bh", "shared", "conformal")
SIZES = (19, 39, 59, 79)                                    # local people. 39 is the main size, the others are secondary
MIDDLE = ("nudged correlations", "nudged scores")          # use both sets, run when reference panels are given


class Normal:
    """Site adjustment for a normal chart (made-up data). site_bct.py has the one for real charts."""
    def __init__(self, x, ta, tb):
        self.x, self.ta, self.tb = x, ta, tb
        _, self.b = P.mode(x.mean(0), x.var(0), len(x), ta, tb)

    def pushed(self, new, s):
        """The new people's values with every test pushed by s SDs of this site, each on its own."""
        return self.x[new] + s * np.exp(self.b)

    def p(self, y, new, local):
        return P.chart_p(y, self.x[local], self.ta, self.tb)

    def local_z(self, local):
        return P.left_out(self.x[local], self.ta, self.tb)

    def z(self, y, new, local):
        return P.with_new_person(y, self.x[local], self.ta, self.tb)


def kth(a, k):
    return -np.partition(-a, k - 1, axis=1)[:, k - 1]


def without_each(a):
    """Largest value along the last axis when each entry in turn is left out."""
    i = a.argmax(-1)[..., None]
    top = np.take_along_axis(a, i, -1)
    b = a.copy(); np.put_along_axis(b, i, -np.inf, -1)
    out = np.repeat(top, a.shape[-1], -1); np.put_along_axis(out, i, b.max(-1, keepdims=True), -1)
    return out


def bh_one(p, q):
    """BH when test j has p-value q[:, j] and the others keep p. Returns whether j is flagged."""
    n, m = p.shape
    s, own = np.sort(p, 1), np.zeros((n, m), bool)
    for j in range(m):
        r = np.sort(np.concatenate([np.delete(p, j, 1), q[:, [j]]], 1), 1)
        ok = r <= P.ALPHA * np.arange(1, m + 1) / m
        k = np.where(ok.any(1), m - np.argmax(ok[:, ::-1], 1), 0)
        own[:, j] = (k > 0) & (q[:, j] <= P.ALPHA * k / m)
    return own


def one_draw(adj, new, local, sets, shared, sizes=(3.,), bonf_q=(P.ALPHA,), strict=(1.,), refs=None):
    """new, local: row numbers. sets: list of test numbers for each panel. shared: p-value cutoff for each panel.
    Returns alarms {method: (panels, people)} and catches {(size, method): (panels,)}, averaged over people, tests and both
    directions. 'bonferroni' has one entry per level in bonf_q. 'shared' and 'conformal' have one per step in strict, for the
    fair comparison: a step of 1.02 makes every cutoff 2% higher in SDs. refs: a panel.Reference for each panel, for MIDDLE."""
    x = adj.x[new]
    p, (zn, zl) = adj.p(x, new, local), adj.z(x, new, local)
    k, strict = P.rank_needed(len(local)), np.asarray(strict, float)
    tighter = lambda c: 2 * P.ndtr(-P.z_of(np.float64(c)) * strict)          # p-value cutoffs of the borrowed correlations
    methods = METHODS + (MIDDLE if refs else ())
    middle = {}
    if refs:
        own = adj.local_z(local)
        for m, f in zip(MIDDLE, (P.nudged_correlations, P.nudged_scores)):
            middle[m] = [2 * P.ndtr(-f(r, own[:, S])) for r, S in zip(refs, sets)]
    alarm = {m: [] for m in methods}
    for S, c in zip(sets, shared):
        q = p[:, S]; low = q.min(1)
        alarm["usual"].append(low < P.ALPHA)
        alarm["bonferroni"].append(np.stack([low <= a / len(S) for a in bonf_q]))
        alarm["bh"].append(P.benjamini_hochberg(q).any(1))
        alarm["shared"].append(np.stack([low <= a for a in tighter(c)]))
        for m in middle:
            alarm[m].append(low <= middle[m][len(alarm[m])])
        cut = kth(zl[:, :, S].max(2), k) if k else np.full(len(new), np.inf)
        alarm["conformal"].append(np.stack([zn[:, S].max(1) > cut * a for a in strict]))
    catch = {(s, m): [] for s in sizes for m in methods}
    rest = [without_each(zl[:, :, S]) for S in sets] if k else None
    for s in sizes:
        got = {m: [0.] * len(sets) for m in methods}
        for sign in (-1, 1):
            y = adj.pushed(new, sign * s)
            q, (wn, wl) = adj.p(y, new, local), adj.z(y, new, local)
            for i, (S, c) in enumerate(zip(sets, shared)):
                a = q[:, S]
                got["usual"][i] += (a < P.ALPHA).mean() / 2
                got["bonferroni"][i] += np.array([(a <= b / len(S)).mean() for b in bonf_q]) / 2
                got["bh"][i] += bh_one(p[:, S], a).mean() / 2
                got["shared"][i] += np.array([(a <= b).mean() for b in tighter(c)]) / 2
                for m in middle:
                    got[m][i] += (a <= middle[m][i]).mean() / 2
                if k:
                    top = np.maximum(rest[i], wl[:, :, S])
                    got["conformal"][i] += np.array([(wn[:, S] > kth(top, k) * b).mean() for b in strict]) / 2
        for m in methods:
            catch[s, m] = np.array(got[m])
    return {m: np.array(v) for m, v in alarm.items()}, catch


def run_site(adj, sets, shared, n=39, draws=50, new=20, seed=0, weight=None, **kw):
    """Draws n local people and up to `new` others, again and again. With survey weights, people are drawn in proportion to
    them, with replacement. Returns the mean alarm rates and catches of the site for each panel, and each person's
    share of draws with any ordinary flag in the first panel (for the bootstrap of H1)."""
    g, N = np.random.default_rng(seed), len(adj.x)
    alarms, catches, any_flag = [], [], np.zeros((N, 2))
    for _ in range(draws):
        if weight is None:
            i = g.permutation(N)[:n + new]
        else:
            i = g.choice(N, n + new, p=weight / weight.sum())
        local, who = i[:n], i[n:]
        a, c = one_draw(adj, who, local, sets, shared, **kw)
        np.add.at(any_flag, who, np.stack([a["usual"][0], np.ones(len(who))], 1))
        alarms.append({m: v.mean(-1) for m, v in a.items()}); catches.append(c)
    mean = lambda d: {k: np.mean([x[k] for x in d], 0) for k in d[0]}
    return mean(alarms), mean(catches), any_flag


def sites_for(people, n, main=39, spare=6):
    """Which sites can be used with n local people. people: healthy people at each site. The main size needs 6 others to score, and
    no site is added for a smaller size, so 19 and 39 use the same sites."""
    return np.flatnonzero(np.asarray(people) >= max(n, main) + spare)


def related_sets(R, size=19):
    """For every test: the panel of it and its size-1 most related tests, and a panel of tests as unrelated as can be
    found by adding, one at a time, the test whose strongest link to those already in is weakest."""
    A = np.abs(np.asarray(R)); m = len(A); tight, loose = [], []
    for j in range(m):
        o = np.argsort(-A[j], kind="stable"); tight.append(np.sort(np.concatenate([[j], o[o != j][:size - 1]])))
        S, worst = [j], A[j].copy()
        while len(S) < size:
            worst[S] = np.inf; i = int(worst.argmin()); S.append(i); worst = np.maximum(worst, A[i])
        loose.append(np.sort(S))
    return tight, loose


# ---- H3: all healthy people as one large site ------------------------------------------------------------------------

def edge(z, sets, n=39, s=3., draws=20_000, seed=0, block=2_000):
    """Conformal's edge over Bonferroni in each panel: the share of single tests pushed by s SDs that it catches, minus
    Bonferroni's. z: (people, tests), each person already adjusted to their own site. n local people are drawn from the pool
    again and again. If Bonferroni's real false alarm rate in a panel is above 5%, its cutoff is first raised to give 5%."""
    g, k, grid = np.random.default_rng(seed), P.rank_needed(n), np.linspace(0, 8, 1601)
    top = np.stack([np.abs(z[:, S]).max(1) for S in sets], 1)
    beyond = np.stack([(1 - np.searchsorted(np.sort(np.abs(z[:, j] + s)), grid, "right") / len(z)
                        + 1 - np.searchsorted(np.sort(np.abs(z[:, j] - s)), grid, "right") / len(z)) / 2 for j in range(z.shape[1])])
    caught = [beyond[S].mean(0) for S in sets]
    total = np.zeros(len(sets))
    for i in range(0, draws, block):
        who = np.argsort(g.random((min(block, draws - i), len(z))), 1)[:, :n] if len(z) < 200 else distinct(g, len(z), min(block, draws - i), n)
        cut = kth(top[who], k)
        total += [np.interp(cut[:, j], grid, c).sum() for j, c in enumerate(caught)]
    b = [max(-P.ndtri(P.ALPHA / len(S) / 2), np.quantile(top[:, j], 1 - P.ALPHA)) for j, S in enumerate(sets)]
    return total / draws - np.array([np.interp(c, grid, v) for c, v in zip(b, caught)])


def distinct(g, N, rows, n):
    """n different people in each row."""
    i = g.integers(0, N, (rows, n))
    while True:
        o = np.sort(i, 1); bad = (o[:, 1:] == o[:, :-1]).any(1)
        if not bad.any():
            return i
        i[bad] = g.integers(0, N, (bad.sum(), n))


def h3(z, group, related, unrelated, reps=1000, seed=20261223, **kw):
    """Mean edge in the related panels minus the unrelated ones, with a 95% interval from redrawing whole groups of sites."""
    cut = len(related); sets = list(related) + list(unrelated)
    diff = lambda v: v[:cut].mean() - v[cut:].mean()
    g = np.random.default_rng(seed); rows = [np.flatnonzero(group == u) for u in np.unique(group)]; boot = []
    for b in range(reps):
        i = np.concatenate([rows[j] for j in g.integers(0, len(rows), len(rows))])
        boot.append(diff(edge(z[i], sets, draws=2_000, seed=b, **kw)))
    return diff(edge(z, sets, **kw)), *np.quantile(boot, [.025, .975])


# ---- H2: correlations borrowed from the reference against correlations learned from the local people ------------------

GRID = np.linspace(0, 9, 1801)


def fair(rate, cut, step=.005):
    """The cutoff, raised in small steps until the false alarm rate is at most 5%. Never lowered."""
    a = 1.
    while rate(cut * a) > P.ALPHA:
        a += step
    return a


def borrowed_minus_learned(sites, cuts, weights=None, n=39, s=3., draws=4000, seed=0):
    """One value per site: the share of single pushed tests caught with the borrowed cutoff, minus the share caught by
    conformal with n local people. sites: |z|-scale tables (people, tests), everyone adjusted to their own site. cuts: each
    site's borrowed cutoff in SDs. Whichever method has a real false alarm rate above 5% over all sites is made stricter."""
    g, k, T = np.random.default_rng(seed), P.rank_needed(n), []
    for i, z in enumerate(sites):
        w = np.ones(len(z)) if weights is None else np.asarray(weights[i], float)
        w = w / w.sum(); top = np.abs(z).max(1); o = np.argsort(top); above = 1 - np.concatenate([[0], np.cumsum(w[o])])
        rate = lambda c, t=top[o], a=above: a[np.searchsorted(t, c, "right")]
        caught = np.zeros(len(GRID))
        for j in range(z.shape[1]):
            for d in (-s, s):
                v = np.abs(z[:, j] + d); q = np.argsort(v)
                caught += (1 - np.concatenate([[0], np.cumsum(w[q])]))[np.searchsorted(v[q], GRID, "right")] / (2 * z.shape[1])
        if weights is None:
            who = distinct(g, len(z), draws, n) if len(z) > 200 else np.argsort(g.random((draws, len(z))), 1)[:, :n]
        else:
            who = np.searchsorted(np.cumsum(w), g.random((draws, n))).clip(0, len(z) - 1)
        T.append((rate, caught, kth(top[who], k)))
    a = fair(lambda f: np.mean([r(c * f) for (r, _, _), c in zip(T, cuts)]), 1.)
    b = 1. if weights is None else fair(lambda f: np.mean([r(c * f).mean() for r, _, c in T]), 1.)
    return np.array([np.interp(c * a, GRID, v) - np.interp(l * b, GRID, v).mean() for (_, v, l), c in zip(T, cuts)])
