"""Checks on made-up people. Usage: python3 test_code.py"""
import numpy as np
from scipy import stats
from everyscan import *
from simulate import world, boot_weights, h1, h1_caught, extra_wrong, simple, WORLDS

rng = np.random.default_rng(0)


def test_running_t_equals_a_full_regression_each_time():
    n = 60; g = rng.random(n) < .5; s = np.r_[np.zeros(20), rng.integers(0, 3, 40)]
    X = design(g, rng.standard_normal((n, 2)), s); Y = rng.standard_normal((n, 3))
    T, G, D = t_path(Y[None], X[None])
    for m in (10, 21, 25, 40, 60):             # new sites open at person 21 or later
        x = X[:m, X[:m].any(0)]
        for j in range(3):
            b, rss, rk, _ = np.linalg.lstsq(x, Y[:m, j], rcond=None)
            assert rk == x.shape[1] and D[0, m - 1] == m - rk
            v = np.linalg.inv(x.T @ x)[0, 0]
            assert np.allclose([T[0, m - 1, j], G[0, m - 1]], [b[0] / np.sqrt(rss[0] / (m - rk) * v), v], rtol=1e-5)
        p, d = ending(Y[:m], X[:m])
        assert np.allclose(p, 2 * stats.t.sf(np.abs(T[0, m - 1]), D[0, m - 1]), atol=1e-6)


def test_likelihood_ratio_matches_scipy():
    t = np.linspace(-6, 6, 25)
    for df, lam in ((5., 1.), (20., 2.), (150., 4.)):
        got = log_lr(t[None, None], np.array([[(.5 / lam) ** 2]]), np.array([[df]]), .5)[0, 0]
        assert np.allclose(got, stats.nct.logpdf(t, df, lam) - stats.t.logpdf(t, df), atol=2e-3)


def test_effect_e_value_is_the_average_likelihood_ratio():
    t, g, df = np.array([[[1.3]]]), np.array([[.05]]), np.array([[40.]])
    d = np.linspace(-4, 4, 4001) * TAU
    lr = np.exp([log_lr(t, g, df, x)[0, 0, 0] for x in d]) * stats.norm.pdf(d, 0, TAU)
    assert abs(np.log(np.trapezoid(lr, d)) - log_e_effect(t, g, df)[0, 0, 0]) < 1e-3


def test_e_values_average_one_when_true():
    # after a fixed number of scans: 'no difference' for the effect e-value, d = +0.5 for the other
    y, x = simple(rng, 0, 40, 60000); assert abs(np.exp(paths(y, x)["effect"][:, -1]).mean() - 1) < .1
    y, x = simple(rng, .5, 40, 60000); assert abs(np.exp(paths(y, x)["not_up"][:, -1]).mean() - 1) < .1


def test_larger_effects_only_lower_the_evidence_for_nothing():
    # the same noise with a larger true difference: evidence against '+0.5 or more' is lower after every scan
    e = rng.standard_normal((50, 100, 1)); g = rng.random((50, 100)) < .5
    X = np.stack([g * 1., np.ones((50, 100))], -1)
    a, b = (paths(e + d * g[..., None], X)["not_up"] for d in (.5, .8))
    assert (b <= a + 1e-6).all()


def test_errors_hold_when_stopping_at_any_time():
    y, x = simple(rng, 0, 300, 4000); assert (reaches(paths(y, x))["effect"] >= np.log(E_EFFECT)).mean() < ALPHA + .01
    y, x = simple(rng, .5, 300, 4000); assert (reaches(paths(y, x))["nothing"] >= np.log(E_NOTHING)).mean() < BETA + .02


def test_shift_scale_and_covariates_change_nothing():
    n = 50; g = rng.random(n) < .5; c = rng.standard_normal((n, 1)); X = design(g, c, np.zeros(n)); Y = rng.standard_normal((n, 2))
    a, b = paths(Y[None], X[None]), paths((7 * Y + 3 + 2 * c)[None], X[None])
    assert all(np.allclose(a[k], b[k], atol=1e-4) for k in a)


def test_one_group_only_is_no_evidence():
    n = 40; X = design(np.arange(n) < 20, np.zeros((n, 0)), np.zeros(n))
    assert all((v[0, :20] == 0).all() for v in paths(rng.standard_normal((1, n, 2)), X[None]).values())


def test_calls():
    L = lambda *v: np.log(np.array(v, float))[None, :, None]
    p = dict(effect=L(1, 25, 1), not_up=L(1, 1, 6), not_down=L(6, 1, 1), wald=L(1, 1, .1))
    r = decide(p)
    assert (r["every scan"][0][0, 0], r["every scan"][1][0, 0]) == (1, 2) and (r["wald"][0][0, 0], r["wald"][1][0, 0]) == (-1, 3)
    p["effect"] = L(1, 1, 1); assert (decide(p)["every scan"][0][0, 0], decide(p)["every scan"][1][0, 0]) == (-1, 3)
    p["not_up"] = L(1, 1, 1); assert (decide(p)["every scan"][0][0, 0], decide(p)["every scan"][1][0, 0]) == (0, 3)


def test_wrong_and_verdicts():
    assert list(wrong(np.array([1, 1, -1, -1, 0]), np.array([.2, .01, .01, .3, .5]), np.array([.1, .6, -.7, .2, .9]))) == [True, False, True, False, False]
    assert (verdict_h1(.51, .7), verdict_h1(.4, .49), verdict_h1(.4, .7)) == ("supported", "contradicted", "inconclusive")
    assert verdict_h2((-.01, .04), (0, .04)) == "supported" and verdict_h2((-.01, .04), (.06, .2)) == "contradicted" and verdict_h2((0, .06), (0, .01)) == "inconclusive"


def test_order_p_value_is_flat_when_order_is_random():
    ps = []
    for _ in range(60):
        n = 100; Y = rng.standard_normal((n, 10)) + .3 * (np.arange(n) % 2)[:, None]
        w = extra_wrong(Y, design(np.arange(n) % 2 == 1, np.zeros((n, 0)), np.zeros(n)), rng, 40)[0]
        ps.append(order_p_value(w[0], w[1:]))
    assert np.mean(np.array(ps) <= .05) < .15


def test_drawn_people_are_different():
    pan, A, _ = world(rng); w = boot_weights(pan["site"], rng, False); p = pick(np.arange(len(w)), 300, rng, w)
    assert len(set(p)) == 300 and (w[p] > 0).all() and w.sum() == len(w)
    u, c, W = h1(pan, A, rng, 3); assert W.shape == (3, 10) and 0 <= h1_caught(c, W) <= 1


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f(); print("ok", k)
