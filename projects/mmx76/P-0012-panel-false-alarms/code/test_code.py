"""Tests on made-up numbers. Written by AI (Claude).   P0008=<P-0008 code folder> python3 test_code.py"""
import os, sys, time
import numpy as np
from scipy.stats import norm
sys.path.insert(0, os.environ.get("P0008", os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../P-0008-calibrate-brain-chart/code")))
import decide as D, panel as P, panels as Q, simulate as S


def test_bh_by_hand():
    p = np.array([[.01, .02, .03, .9, .9], [.04, .9, .9, .9, .9], [.001, .9, .9, .9, .021], [0, 1, 1, 1, 1.]])
    assert P.benjamini_hochberg(p).tolist() == [[True] * 3 + [False] * 2, [False] * 5, [True, False, False, False, False], [True] + [False] * 4]
    g = np.random.default_rng(0); p = g.random((3000, 7)) ** 2; m = 7
    for q, f in zip(p, P.benjamini_hochberg(p)):
        k = max([i for i in range(1, m + 1) if np.sort(q)[i - 1] <= .05 * i / m], default=0)
        assert (f == (q <= .05 * k / m) & (k > 0)).all()
    assert (P.benjamini_hochberg(p) >= P.bonferroni(p)).all()


def test_rank():
    assert [P.rank_needed(n) for n in (18, 19, 38, 39, 59, 79)] == [0, 1, 1, 2, 3, 4]


def test_conformal_by_hand():
    local = np.array([[[1, 2.], [3, 0], [0, 1]]]).repeat(2, 0); local = np.concatenate([local] * 13, 1)     # 39 people
    new = np.array([[3.1, 2.9], [3., 5.]])
    assert P.conformal(new, local).tolist() == [[True, False], [False, True]]


def test_conformal_rate_is_exact_even_with_a_wrong_chart():
    g, a = np.random.default_rng(1), []
    for _ in range(3000):
        x = g.standard_t(3, (20, 5)) + g.standard_t(3, (20, 1))         # heavy tails, related tests, wrong spread
        a.append(P.conformal(*P.with_new_person(x[19:], x[:19], .1, .1)).any())
    assert abs(np.mean(a) - .05) < .013


def test_effective_tests():
    assert abs(P.effective_tests(np.eye(19)) - .05 / (1 - .95 ** (1 / 19))) < .5
    assert abs(P.effective_tests(np.ones((19, 19))) - 1) < .05
    two = np.kron(np.eye(2), np.ones((5, 5)))
    assert abs(P.effective_tests(two) - .05 / (1 - .95 ** .5)) < .06
    for f, e in ((P.nyholt, 19), (P.li_ji, 19), (P.galwey, 19)):
        assert abs(f(np.eye(19)) - e) < 1e-6 and abs(f(np.ones((19, 19))) - 1) < 1e-3


def test_chart_p_against_brute_force():
    g = np.random.default_rng(2); x = g.normal(.4, 1.1, (15, 1)); y = np.array([[2.5], [-3.], [.2]])
    a, b = np.meshgrid(np.linspace(-3, 3, 801), np.linspace(-.8, .8, 801))
    w = np.exp(norm.logpdf(x[:, 0][:, None, None], a, np.exp(b)).sum(0) + norm.logpdf(a, 0, .6) + norm.logpdf(b, 0, .11)); w /= w.sum()
    up = np.array([(w * norm.sf((v - a) / np.exp(b))).sum() for v in y[:, 0]])
    assert np.allclose(P.chart_p(y, x, .6, .11)[:, 0], 2 * np.minimum(up, 1 - up), rtol=2e-3)


def test_mode_is_the_highest_point():
    g = np.random.default_rng(7); x = g.normal(.7, 1.2, (12, 3)); a, b = P.mode(x.mean(0), x.var(0), 12, .6, .11)
    f = lambda a, b: norm.logpdf(x, a, np.exp(b)).sum(0) + norm.logpdf(a, 0, .6) + norm.logpdf(b, 0, .11)
    assert all((f(a, b) > f(a + u, b + v)).all() for u in (-1e-3, 0, 1e-3) for v in (-1e-3, 0, 1e-3) if u or v)


def test_chart_p_is_uniform_on_average():
    g, p = np.random.default_rng(3), []
    for _ in range(3000):
        x = g.normal(0, .6, 40) + np.exp(g.normal(0, .11, 40)) * g.standard_normal((40, 40)); p.append(P.chart_p(x[39:], x[:39], .6, .11))
    p = np.ravel(p)
    assert abs((p < .05).mean() - .05) < .004 and abs((p < .05 / 19).mean() - .05 / 19) < .0008


def test_one_push_at_a_time():
    """panels.py pushes all tests in one pass. The answer must equal pushing each alone and applying the plain rules."""
    g = np.random.default_rng(4); x = g.standard_normal((49, 6)) @ np.linalg.cholesky(S.equal(6, .6)).T
    adj = Q.Normal(x, .6, .11); new, local = np.arange(39, 49), np.arange(39); sets = [np.arange(6), np.array([1, 3, 4])]; c = [.01, .02]
    refs = [P.Reference(S.equal(len(T), .6)) for T in sets]; _, got = Q.one_draw(adj, new, local, sets, c, refs=refs)
    for i, T in enumerate(sets):
        hit = dict.fromkeys(Q.METHODS, 0.)
        for sign in (-1, 1):
            for j in range(len(T)):
                y = x[new].copy(); y[:, T[j]] = adj.pushed(new, 3. * sign)[:, T[j]]
                p = adj.p(y, new, local)[:, T]; zn, zl = adj.z(y, new, local)
                for m, f in dict(usual=p < .05, bonferroni=P.bonferroni(p), bh=P.benjamini_hochberg(p), shared=p <= c[i],
                                 conformal=P.conformal(zn[:, T], zl[:, :, T])).items():
                    hit[m] += f[:, j].mean() / (2 * len(T))
        for m in Q.METHODS:
            assert np.isclose(hit[m], np.ravel(got[3., m][i])[0]), m


def test_borrowed_against_learned():
    """The quick version for H2 against plain counting, and its three ways out: carries over, tighter at the site, wrong tails."""
    g = np.random.default_rng(10); A = np.linalg.cholesky(S.equal(8, .5)); c = P.z_of(np.float64(.05 / P.effective_tests(S.equal(8, .5))))
    z = g.standard_normal((3000, 8)) @ A.T; got = Q.borrowed_minus_learned([z], [c])[0]; same = Q.borrowed_minus_learned([z], [c], [np.ones(3000)])[0]
    hit = []
    for r in range(6000):
        i = Q.distinct(g, 3000, 1, 40)[0]; y = z[i[39:]].copy(); j = g.integers(8); y[0, j] += 3 * g.choice([-1, 1])
        hit.append(P.conformal(np.abs(y), np.abs(z[i[:39]])[None])[0, j])
    a = Q.fair(lambda f: (np.abs(z).max(1) > c * f).mean(), 1.); b = np.mean([(np.abs(z + d) > c * a).mean() for d in (-3, 3)])
    assert abs(got - (b - np.mean(hit))) < .02 and abs(got - same) < .012 and got > .01
    tight = g.standard_normal((3000, 8)) @ np.linalg.cholesky(S.equal(8, .95)).T
    assert Q.borrowed_minus_learned([tight], [c])[0] < -.05
    mixed = [z, z * 1.4]; assert np.mean(Q.borrowed_minus_learned(mixed, [c, c])) < -.02


def test_left_out():
    g = np.random.default_rng(12); x = g.standard_normal((9, 3)) + .4; z = P.left_out(x, .6, .11)
    p = P.chart_p(x[[4]], np.delete(x, 4, 0), .6, .11)[0]
    assert np.allclose(2 * norm.sf(np.abs(z[4])), p) and (np.sign(z[:, 0])[np.argsort(x[:, 0])[[0, -1]]] == [-1, 1]).all()


def test_middle_options():
    g = np.random.default_rng(13); R = S.equal(6, .3); ref = P.Reference(R, draws=200_000); c = np.quantile(ref.top, .95)
    x = g.standard_normal((39, 6))
    assert abs(P.nudged_correlations(ref, x, share=0, draws=200_000) - c) < .01                      # no nudge gives the borrowed cutoff
    big = g.standard_normal((4000, 6)) @ np.linalg.cholesky(S.equal(6, .9)).T                        # a full nudge gives the site's own
    assert abs(P.nudged_correlations(ref, big, share=1, draws=100_000) - np.quantile(P.Reference(S.equal(6, .9), 200_000).top, .95)) < .03
    s = np.zeros((39, 6)); s[:, 0] = np.arange(39) / 39                                              # no local score near the cutoff
    got = P.nudged_scores(ref, s); assert abs((ref.top > got).mean() - .05 * 78 / 39) < .001
    s[:4, 1] = 9; got = P.nudged_scores(ref, s); assert got == 9                                     # 4 of 39 far out is more than the 3.9 allowed
    s[0, 1] = 0; got = P.nudged_scores(ref, s); assert 9 > got and abs(39 * (ref.top > got).mean() + 3 - 3.9) < .02
    assert abs(P.nudged_scores(ref, s, weight=1e7) - c) < .01
    assert P.nudged_scores(ref, x, weight=0) == np.sort(np.abs(x).max(1))[-2]                        # conformal's rank


def test_real_chart_left_out():
    """With a chart that is normal in all but name, the real-chart version must agree with the normal one."""
    from site_bct import Chart
    g = np.random.default_rng(14); y = 100 * np.exp(g.normal(0, .01, 2)) * (1 + .02 * g.standard_normal((39, 2)))
    n = np.full(39, 1.); c = Chart(y, [(100 * n, .02 * n, n, 1e5 * n)] * 2, np.tile([.01, .1], (2, 1)), "BCT")
    a = c.local_z(np.arange(39)); b = P.left_out((y / 100 - 1) / .02, .5, .1)
    assert np.abs(a - b).max() < .04, np.abs(a - b).max()


def test_every_size():
    """All methods at each planned number of local people: conformal keeps 5%, and the two middle options stay near it."""
    R = S.equal(5, .5); L = np.linalg.cholesky(R); ref = P.Reference(R); c = 2 * P.ndtr(-np.quantile(ref.top, .95))
    for n in Q.SIZES:
        g, got = np.random.default_rng(n), []
        for _ in range(250):
            adj = Q.Normal(g.normal(0, .6, 5) + np.exp(g.normal(0, .11, 5)) * (g.standard_normal((n + 60, 5)) @ L.T), .6, .11)
            a, k = Q.one_draw(adj, np.arange(n, n + 60), np.arange(n), [np.arange(5)], [c], refs=[ref])
            got.append([a[m].mean() for m in ("conformal",) + Q.MIDDLE])
        got = np.mean(got, 0); assert abs(got[0] - .05) < .011 and (np.abs(got[1:] - .055) < .015).all(), (n, got)


def test_sites_for_each_size():
    people = [100, 85, 84, 65, 64, 45, 44, 25]
    assert [len(Q.sites_for(people, n)) for n in Q.SIZES] == [6, 6, 4, 2]


def test_strict_steps():
    g = np.random.default_rng(11); adj = Q.Normal(g.standard_normal((59, 5)), .6, .11)
    a, c = Q.one_draw(adj, np.arange(39, 59), np.arange(39), [np.arange(5)], [.01], strict=(1., 1.2, 1.5))
    for m in ("shared", "conformal"):
        assert a[m].shape == (1, 3, 20) and (np.diff(a[m].mean(-1)[0]) <= 0).all() and (np.diff(c[3., m][0]) < 0).all()


def test_related_sets():
    R = S.blocks(24, 6, .8); tight, loose = Q.related_sets(R, 6)
    assert all((t // 6 == j // 6).all() for j, t in enumerate(tight)) and all(np.bincount(x // 6).max() <= 3 for x in loose)
    assert all(j in t and j in x and len(set(t)) == len(set(x)) == 6 for j, (t, x) in enumerate(zip(tight, loose)))


def test_edge_against_plain_counting():
    g = np.random.default_rng(8); z = g.standard_normal((1500, 6)) @ np.linalg.cholesky(S.equal(6, .7)).T; got = []
    for r in range(4000):
        i = Q.distinct(g, 1500, 1, 40)[0]; j = g.integers(6); y = z[i[39:]].copy(); y[0, j] += 3 * g.choice([-1, 1])
        got.append(P.conformal(np.abs(y), np.abs(z[i[:39]])[None])[0, j])
    c = max(norm.isf(.025 / 6), np.quantile(np.abs(z).max(1), .95)); b = np.mean([(np.abs(z + s) > c).mean() for s in (-3, 3)])
    assert abs(Q.edge(z, [np.arange(6)])[0] - (np.mean(got) - b)) < .025


def test_h3_finds_a_difference_only_when_there_is_one():
    g = np.random.default_rng(9); L = np.linalg.cholesky(np.kron(np.eye(2), S.equal(6, .9) - np.eye(6)) * np.kron([[1, 0], [0, 0]], np.ones((6, 6))) + np.eye(12))
    z = g.standard_normal((2000, 12)) @ L.T; e, lo, hi = Q.h3(z, np.repeat(np.arange(20), 100), [np.arange(6)], [np.arange(6, 12)], reps=60)
    assert lo > .05 and lo < e < hi


def test_decisions():
    assert D.verdict(.51, .7, .5) == "supported" and D.verdict(.4, .49, .5) == "contradicted" and D.verdict(.4, .6, .5) == "inconclusive"
    m, lo, hi = D.group_mean([1, 1, 3], ["a", "a", "b"]); assert np.isclose(m, 5 / 3) and lo == 1 and hi == 3
    e, lo, hi = D.cluster_mean(np.array([0, 1, 1, 1.]), np.array([1, 1, 2, 2.]), [("A", 1)] * 2 + [("B", 1)] * 2, [1, 2, 1, 2])
    assert np.isclose(e, .75) and lo == .5 and hi == 1
    assert D.matched_level([[.08, .05, .02]], [.05, .03, .01]) == 1 and D.matched_level([[.04, .03, .02]], [.05, .03, .01]) == 0
    assert D.h2((.01, .03), (-.02, .04)) == "supported" and D.h2((.01, .03), (-.04, -.01)) == "inconclusive" and D.h2((-.03, -.01), (0, 1)) == "contradicted"
    lo, hi = D.survey_interval(lambda m: m @ [0, 1, 5, 5] / 4, [0, 0, 1, 1], range(4), reps=200); assert lo == 2.5 and hi == 3
    assert D.rule(.6, 39) == "conformal" and D.rule(.95, 39) == "bonferroni"


def made_up_site(g, N, m, R, fam="BCT"):
    from refit import quant
    age = g.uniform(20, 70, N); par = []
    for j in range(m):
        mu = 10 + j + .02 * age; par.append((mu, np.full(N, .12), np.full(N, .5 + .2 * j)) + ((np.full(N, 12.),) if fam == "BCT" else ()))
    off = np.zeros((m, 4)); off[:, 0] = g.normal(0, .05, m); off[:, 1] = g.normal(0, .1, m)
    u = norm.cdf(g.standard_normal((N, m)) @ np.linalg.cholesky(R).T)
    y = np.stack([quant(u[:, j], par[j], off[[j]], fam) for j in range(m)], 1)
    return y, par, np.tile([.05, .1], (m, 1))


def test_real_chart_adjustment():
    from site_bct import Chart
    g = np.random.default_rng(5); any_flag, conf, catch = [], [], []
    for s in range(60):
        y, par, sd = made_up_site(g, 59, 5, S.equal(5, .5)); c = Chart(y, par, sd, "BCT")
        a, k, _ = Q.run_site(c, [np.arange(5)], [.05 / 5], draws=1, new=20, seed=s)
        any_flag.append(a["bonferroni"].ravel()[0]); conf.append(a["conformal"].ravel()[0]); catch.append([k[3., "bonferroni"].ravel()[0], k[3., "conformal"].ravel()[0]])
    assert .02 < np.mean(any_flag) < .08 and .02 < np.mean(conf) < .08, (np.mean(any_flag), np.mean(conf))
    assert (np.mean(catch, 0) > .45).all(), np.mean(catch, 0)


def test_recorded_steps():
    """Rounding a value never makes it look more unusual than the unrounded values it can stand for."""
    from site_bct import Chart
    g = np.random.default_rng(6); y, par, sd = made_up_site(g, 45, 2, np.eye(2)); r = np.round(y)
    a, b = Chart(y, par, sd, "BCT"), Chart(r, par, sd, "BCT", half=.5); new, local = np.arange(39, 45), np.arange(39)
    b.x[local] = y[local]                                                # same site, so only the new value differs
    assert (b.p(r[new], new, local) >= a.p(y[new], new, local) - 1e-9).all()


def test_fast_scoring_is_the_registered_one():
    """real.py solves all tests of a draw together. It must give the p-values and scores of site_bct.Chart."""
    from real import Fast, Scored
    from site_bct import Chart
    g = np.random.default_rng(3); half = np.array([0, .05, 0, .5]); local, new = np.arange(39), np.arange(39, 49)
    for fam in ("BCT", "GG"):
        y, par, sd = made_up_site(g, 60, 4, S.equal(4, .4), fam); st = np.where(half > 0, 2 * half, 1); y = np.where(half > 0, np.round(y / st) * st, y)
        a, b = Chart(y, par, sd, fam, half), Fast(y, par, sd, fam, half); f = Scored(b, new, local, b.offsets([local])[0], b.left_out([local])[0])
        assert np.allclose(a.local_z(local), f.lz, atol=1e-7)
        for s, v in zip(f.push, f.Y):
            assert s == 0 or np.allclose(a.pushed(new, s), v)
            assert np.allclose(a.p(v, new, local), f.p(v, new, local), atol=1e-10)
            assert all(np.allclose(p, q, atol=1e-7) for p, q in zip(a.z(v, new, local), f.z(v, new, local)))


def test_several_tests_off():
    """One in ten tests pushed: only those count as caught, and only the others as false."""
    import study as T
    m = 20; f = type("F", (), {})(); f.push = [0., -3., 3.]; one = np.ones((5, m)); f.tail = [(one * .5, one * .5), (one, one * 1e-9), (one * 1e-9, one)]
    f.zn = np.stack([0 * one, -9 * one, 9 * one]); f.zl = np.random.default_rng(0).standard_normal((3, 5, 39, m))
    for k, v in T.several(f, .01, (.01, .01), np.random.default_rng(1)).items():
        assert v == [1, 0, 0], (k, v)


if __name__ == "__main__":
    only = sys.argv[1:]
    for name, f in list(globals().items()):
        if name.startswith("test_") and (not only or name in only):
            t = time.time(); f(); print(f"ok {name} ({time.time() - t:.1f} s)", flush=True)
