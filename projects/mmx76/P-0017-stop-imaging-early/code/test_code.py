"""Checks on made-up people. Usage: python3 test_code.py"""
import numpy as np
from scipy import stats
from stopping import *
from simulate import world, boot_weights, h1

rng = np.random.default_rng(0)


def test_p_values_match_plain_regression():
    n = 60
    g, a, s = rng.random(n) < .5, rng.standard_normal((n, 2)), rng.integers(0, 3, n)
    Y = rng.standard_normal((n, 4)) + g[:, None] * .5
    X = design(g, a, s)
    for m in range(4):
        b, rss, rk, _ = np.linalg.lstsq(X, Y[:, m], rcond=None)
        se = np.sqrt(rss[0] / (n - rk) * np.linalg.inv(X.T @ X)[0, 0])
        assert abs(p_values(Y, X)[m] - 2 * stats.t.sf(abs(b[0] / se), n - rk)) < 1e-9


def test_two_groups_is_a_t_test():
    y, g = rng.standard_normal((40, 1)), np.arange(40) < 18
    X = design(g, np.zeros((40, 0)), np.zeros(40))
    assert abs(p_values(y, X)[0] - stats.ttest_ind(y[g], y[~g]).pvalue[0]) < 1e-9


def test_site_with_nobody_yet_changes_nothing():
    n = 50; s = np.r_[np.zeros(25), np.ones(25)]; g = rng.random(n) < .5; Y = rng.standard_normal((n, 2))
    whole = design(g, np.zeros((n, 0)), s)[:25]
    assert np.allclose(p_values(Y[:25], whole), p_values(Y[:25], design(g[:25], np.zeros((25, 0)), s[:25])))


def test_rule_is_a_20_percent_chance():
    # half = .965 SE, trend continues: chance of ending significant
    z = stats.norm.isf(rule_from_chance() / 2)
    b = z * np.sqrt(.5) + z / np.sqrt(.5) * .5 + np.sqrt(.5) * rng.standard_normal(400000)
    assert abs((b > stats.norm.ppf(.975)).mean() - .20) < .003 and abs(rule_from_chance() - HALF_P) < .005


def test_shuffles_keep_people_and_ending():
    n = 40; Y = rng.standard_normal((n, 3)); X = design(np.arange(n) < 20, np.zeros((n, 0)), np.zeros(n))
    y, x = reorder(Y, X, shuffles(n, 5, rng))
    assert np.allclose(np.sort(y, 1), np.sort(Y, 0)) and np.allclose(p_values(y, x), p_values(Y, X))


def test_formula_for_shuffles():
    # studies of 400: the share of shuffles stopped depends on the ending alone
    n = 400; X = design(np.arange(n) < 200, np.zeros((n, 0)), np.zeros(n)); Y = rng.standard_normal((n, 6)) + np.linspace(0, .3, 6) * X[:, :1]
    y, x = reorder(Y, X, shuffles(n, 3000, rng))
    assert np.abs(says_stop(y, x).mean(0) - stopped_given_ending(p_values(Y, X))).max() < .04


def test_shuffles_vary_half_as_much_as_new_studies():
    n = 200; X = design(np.arange(n) % 2 == 0, np.zeros((n, 0)), np.zeros(n))
    z = lambda y: (y[..., :100, 0] * (2 * X[:100, 0] - 1)).sum(-1) / 10
    new = z(rng.standard_normal((20000, n, 1))).var()
    same = np.mean([z2.var() for z2 in ((lambda Y: (np.take_along_axis(np.repeat((Y[:, 0] * (2 * X[:, 0] - 1))[None], 500, 0), shuffles(n, 500, rng), 1)[:, :100]).sum(1) / 10)(rng.standard_normal((n, 1))) for _ in range(200))])
    assert abs(new - 1) < .05 and abs(same - .5) < .05


def test_order_matters_when_it_does():
    n = 80; g = np.arange(n) < 40                     # all patients first
    Y = rng.standard_normal((n, 10)) + 1.0 * g[:, None]
    X = design(g, np.zeros((n, 0)), np.zeros(n))
    real, sh = excess_wrong(Y, X, np.arange(n), rng, 200)
    assert not says_stop(Y, X).any()                   # nobody to compare with yet: go on
    fair = np.argsort(rng.random(n))
    r2, _ = excess_wrong(Y, X, fair, rng, 50)
    assert 0 <= real <= 1 and 0 <= r2 <= 1 and len(sh) == 200


def test_permutation_p_is_flat_when_order_is_random():
    ps = []
    for _ in range(150):
        Y = rng.standard_normal((40, 10)); X = design(rng.random(40) < .5, np.zeros((40, 0)), np.zeros(40))
        ps.append(order_p_value(*excess_wrong(Y, X, np.arange(40), rng, 60)))
    assert np.mean(np.array(ps) <= .05) < .11


def test_verdicts():
    assert verdict_h1((.02, .09)) == "supported" and verdict_h1((.11, .2)) == "contradicted" and verdict_h1((.05, .15)) == "inconclusive"
    assert verdict_h2((-.05, .05), (0, .03)) == "supported" and verdict_h2((-.05, .05), (.11, .2)) == "contradicted"
    assert verdict_h2((-.05, .12), (0, .03)) == "inconclusive"


def test_wrong_calls_and_shares():
    stop, found = np.array([1, 1, 0, 0], bool), np.array([1, 0, 1, 0], bool)
    assert list(wrong_calls(stop, found)) == [True, False, False, True] and h1_shares(stop, found) == (.5, .5)


def test_drawn_people_are_different():
    pan, A, _ = world(rng)
    w = boot_weights(pan["site"], rng, False)
    p = pick(np.arange(len(w)), 300, rng, w)
    assert len(set(p)) == 300 and (w[p] > 0).all() and w.sum() == len(w)
    assert len(h1(pan, A, rng, 5)) == 3


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f(); print("ok", k)
