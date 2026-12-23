"""Checks of the code on tiny made-up inputs. No rate of any method is estimated here: every check compares
the code with a slow, direct version of the same rule, with theory, or with an answer worked out by hand.
Run: python3 test_code.py      Written by AI (Claude)."""
import subprocess, sys, os
import numpy as np
from math import ceil, exp
from fractions import Fraction as Fr
from scipy.integrate import quad
from scipy.optimize import linprog
from scipy.stats import gamma, norm
import learn, truth, simulate as sim, hypotheses as hyp, nhanes, ixi, documented_changes as doc

rng = np.random.default_rng(1)
near = lambda a, b, tol=1e-9: np.allclose(a, b, atol=tol, rtol=0)


def test_ranks():
    p = Fr(975, 1000)
    for n in range(1, 3000):
        assert learn.rank_conformal(n) == min(ceil(p * (n + 1)), n)
        assert learn.rank_refit(n) == ceil(p * n)
    first = lambda f: max(n for n in range(5, 3000) if 2 * (n + 1 - f(n)) / (n + 1) > .10 + 1e-9) + 1
    assert first(learn.rank_conformal) == 19 and first(learn.rank_refit) == 19


def test_limits_are_the_plan_formula():
    y = rng.normal(size=50); L, U = -1.7, 2.1           # made-up borrowed limits
    k = learn.rank_conformal(50)
    eL, eU = np.sort(L - y), np.sort(y - U)
    lo, hi = learn.limits(sorted(y - L), sorted(y - U))
    assert near(L + lo, L - eL[k - 1]) and near(U + hi, U + eU[k - 1])
    assert near(U + hi, np.sort(y)[k - 1]) and near(L + lo, np.sort(y)[50 - k])


def test_bets():
    for b in range(4):                                    # each bet has mean 1 under a uniform u
        assert near(quad(lambda z: exp(learn.log_bets(norm.cdf(z))[b]) * norm.pdf(z), -8, 8)[0], 1, 1e-6)
    z = 0.7
    want = [norm.pdf(z, 1), norm.pdf(z, -1), norm.pdf(z, 0, 1.5), norm.pdf(z, 0, 1 / 1.5)]
    assert near(np.exp(learn.log_bets(norm.cdf(z))), np.array(want) / norm.pdf(z))


def test_rank_u():
    kept = [1.0, 2.0, 2.0, 3.0]
    assert near([learn.rank_u(2.0, kept, v) for v in (0, 1)], [1 / 5, 4 / 5])
    assert near(learn.rank_u(9.0, kept, .5), 4.5 / 5) and near(learn.rank_u(0.0, kept, .5), .5 / 5)
    # summed over which of 5 values comes last, u covers (0, 1) evenly
    vals = [1.0, 2.0, 2.0, 3.0, 7.0]
    cells = [(learn.rank_u(x, sorted(vals[:i] + vals[i + 1:]), 0), learn.rank_u(x, sorted(vals[:i] + vals[i + 1:]), 1))
             for i, x in enumerate(vals)]
    for g in np.linspace(.01, .99, 50):
        assert near(sum(np.clip((g - a) / (b - a), 0, 1) for a, b in cells) / 5, g, 1e-9)


def test_monitor_against_direct_sums():
    u = rng.uniform(size=25)
    m = learn.Monitor(alarm=1e99)
    for x in u:
        m.add(x)
    f = np.exp([learn.log_bets(x) for x in u])
    direct = [sum(np.prod(f[s:, b]) for s in range(25)) for b in range(4)]
    assert np.allclose(m.R, direct)
    b = int(np.argmax(direct))
    assert m.length_since_change() == 25 - int(np.argmax([np.prod(f[s:, b]) for s in range(25)]))


def slow_stream(y, v, rule, start, how, window, alarm, known=None, drop=False):
    """The rules of section 3, written the slow way."""
    kept, cur, out, us, alarms = [], start, [start], [], []
    for t, x in enumerate(y):
        if t == known:
            kept, us = [], []
        if drop and not cur[0] <= x <= cur[1]:
            out.append(cur); continue
        if rule == "restart":
            k = np.array([y[i] for i in kept])
            us.append((np.sum(k < x) + v[t] * (np.sum(k == x) + 1)) / (len(kept) + 1))
        kept.append(t)
        if rule == "window":
            kept = kept[-window:]
        if rule == "restart":
            f = np.exp([learn.log_bets(a) for a in us])
            R = [sum(np.prod(f[s:, b]) for s in range(len(us))) for b in range(4)]
            if np.mean(R) >= alarm:
                b = int(np.argmax(R)); n = len(us)
                since = n - int(np.argmax([np.prod(f[s:, b]) for s in range(n)]))
                alarms.append((t, kept[-since])); kept, us = kept[-max(since, 20):], []
        if len(kept) >= 20:
            s = np.sort([y[i] for i in kept]); k = learn.RANK[how](len(s))
            cur = (s[len(s) - k], s[k - 1])
        out.append(cur)
    return np.array(out), alarms


def test_streams_against_the_slow_version():
    y = np.round(np.concatenate([rng.normal(size=60), rng.normal(3, 1, 50)]), 1)      # ties and one large jump
    v = rng.uniform(size=len(y)); start = (-2.0, 2.0); alarms_seen = 0
    for how in ("conformal", "refit"):
        for rule in ("all", "window", "restart"):
            for extra in ({}, {"known": 60}, {"drop_flagged": True}):
                a, al, first = learn.run_stream(y, y, y, v, rule, start, how=how, window=39, alarm=50.0, **extra)
                b, bl = slow_stream(y, v, rule, start, how, 39, 50.0, extra.get("known"), "drop_flagged" in extra)
                assert near(a, b), (how, rule, extra)
                assert al == bl
                alarms_seen += len(al)
                assert near(a[:20], start)
    assert alarms_seen > 0
    # a slow alarm, so that more than 20 samples are kept after the restart
    a, al, first = learn.run_stream(y, y, y, v, "restart", start, alarm=1e15)
    b, bl = slow_stream(y, v, "restart", start, "conformal", 79, 1e15)
    assert near(a, b) and al == bl and len(al) == 1 and al[0][0] - al[0][1] >= 30
    assert first[al[0][0] + 1] == al[0][1]


def test_shift_of_the_borrowed_interval_does_not_matter():
    """Conformal limits without age and sex are the same whatever interval is borrowed."""
    y, v = rng.normal(size=45), rng.uniform(size=45)
    raw = learn.run_stream(y, y, y, v, "all", (-2, 2))[0]
    moved = learn.run_stream(y + 3, y - 1, y, v, "all", (1, 1))[0]
    assert near(raw[20:], moved[20:] + [-3, 1])


def test_tracking():
    out = learn.track([0, 5, 0], [0, 5, 0], (-1.0, 1.0), .1)
    assert near(out, [(-1, 1), (-.9975, .9975), (-.995, 1.095), (-.9925, 1.0925)])


def test_quantile_regression():
    age, sex = rng.uniform(20, 80, 40), rng.integers(0, 2, 40)
    X = learn.design(age, sex); y = rng.normal(size=40)
    n, p = X.shape
    for tau in (.025, .5, .975):
        b = learn.quantile_regression(X, y, tau)
        A = np.hstack([X, -X, np.eye(n), -np.eye(n)])
        r = linprog(np.r_[np.zeros(2 * p), np.full(n, tau), np.full(n, 1 - tau)], A_eq=A, b_eq=y, method="highs")
        e = y - X @ b
        assert near(np.sum(np.where(e > 0, tau * e, (tau - 1) * e)), r.fun, 1e-7)
        assert np.sum(np.abs(e) < 1e-7) >= p             # passes through p points
    # natural: straight beyond the boundary knots, smooth curve inside
    g = learn.design([5, 10, 15, 85, 90, 95], [0] * 6)
    assert near(np.diff(g[:3], 2, axis=0), 0, 1e-9) and near(np.diff(g[3:], 2, axis=0), 0, 1e-9)
    assert np.linalg.matrix_rank(learn.design(np.linspace(20, 80, 9), [0, 1] * 4 + [0])) == 4


def test_noise():
    p = np.array([.001, .025, .5, .975, .999])
    for f in truth.NOISE.values():
        assert near(f.cdf(f.ppf(p)), p, 1e-9)
    g = truth.SkewedNoise
    assert near(g.ppf(p), (gamma.ppf(p, 4) - 4) / 2)
    dens = lambda e: 2 * gamma.pdf(4 + 2 * e, 4)
    for k, want in ((0, 1), (1, 0), (2, 1), (3, 1)):                          # total, mean, variance, skewness
        assert near(quad(lambda e: e ** k * dens(e), -2, 30)[0], want, 1e-6)


def test_people_with_age_and_sex():
    for noise in ("normal", "skewed"):
        c = truth.AgeSex(noise)
        L, U = c.borrowed(c.gx, c.gs)
        assert near(c.outside_xy(L, U), .025) and near(c.gw.sum(), 1)
        for line in (L, U):                                 # the borrowed limits have the form that is refitted
            X = learn.design(c.gx, c.gs)
            assert near(X @ np.linalg.lstsq(X, line, rcond=None)[0], line, 1e-8)
        assert near(truth.AgeSex.mean(50, 1, .4), truth.AgeSex.mean(50, 1)) and near(truth.AgeSex.sd(20), 8.5)
        s = truth.size_of_change(.20, "shift", c)
        assert near(sum(c.outside_xy(L, U, shift=s)), .20, 1e-6)
        look = c.table(shift=s)(np.array([[0.0, 0.0], [1.0, -2.0]]))
        want = [c.outside_xy(L + a, U + b, shift=s) for a, b in ((0, 0), (1.0, -2.0))]
        assert near(np.array(look).T, want, 1e-5)
        lo, hi, pos, age, sex, y = c.draw(np.random.default_rng(3), 6, full=True)
        l, u = c.borrowed(age, sex)
        assert near(lo, y - l) and near(hi, y - u)
        assert np.all((lo < 0) == (pos < 0)) and np.all((hi > 0) == (pos > 1))
        # one person by hand: shift is the same for everyone, unwell counts in SD for their age, spread scales the noise
        d = [c.draw(np.random.default_rng(5), 1, sh, sp, un, full=True)[5][0] for sh, sp, un in
             ((0, 1, 0), (7, 1, 0), (0, 1, 2), (0, 2, 0))]
        a1, s1 = c.draw(np.random.default_rng(5), 1, full=True)[3:5]
        assert near(d[1] - d[0], 7) and near(d[2] - d[0], 2 * c.sd(a1)[0]) and near(d[3] - d[0], d[0] - c.mean(a1, s1)[0])
        # exact share for unwell people, by direct sum over the grid
        z = (U - c.mean(c.gx, c.gs)) / c.sd(c.gx) - 2
        assert near(c.outside_xy(L, U, unwell=2.0)[1], c.gw @ (1 - c.noise.cdf(z)))
    assert near(truth.AgeSex("normal").step_sd, 10)


def test_exact_rates():
    n = truth.Normal()
    assert near(sum(n.outside(np.array(n.start))), .05)
    assert near(truth.size_of_change(.20, "shift", n), 1.115, 1e-3) and near(truth.size_of_change(.20, "spread", n), 1.529, 1e-3)
    w = truth.Weighted([3, 1, 2, 2], [1, 1, 1, 1])
    assert w.quantile(.25) == 1 and w.quantile(.26) == 2 and w.quantile(.75) == 2 and w.quantile(.76) == 3
    assert near(w.outside(np.array([2.0, 2.0])), [.25, .25]) and near(w.outside(np.array([1.0, 3.0])), [0, 0])


def test_cases_and_states():
    t = truth.Normal()
    sh, sp = sim.states(sim.CASES["change_20"], t)
    assert near(sh[:200], 0) and near(sh[200:], 1.115, 1e-3) and near(sp, 1) and len(sh) == 701
    sh, _ = sim.states(sim.CASES["change_20_gradual"], t)
    assert sh[199] == 0 and 0 < sh[200] < sh[300] < sh[399] and near(sh[399:], sh[-1])
    _, sp = sim.states(sim.CASES["spread_down"], t)
    assert near(sp[200:], .75)
    tiny = dict(before=30, after=12, kind="shift", rate=.20)                 # one 42-sample stream, no rate estimated
    for tr in (t, truth.AgeSex("skewed")):
        c, al = sim.one_stream(tiny, tr, np.random.default_rng(2), list(sim.METHODS) + ["track", "known"])
        lo, hi = sim.tails(tiny, tr, c["fixed"][None])
        assert near((lo + hi)[0, :30], .05, 1e-5) and near((lo + hi)[0, 30:], .20, 1e-4)
        assert all(len(x) == 43 for x in c.values())
        assert near(c["known"][30:], c["known"][30])                       # frozen until 20 new samples
    tiny2 = dict(before=40, after=0)
    grid, out = sim.one_refit_stream(tiny2, truth.AgeSex("normal"), np.random.default_rng(2), rules=("all",))
    assert list(grid) == [20, 30, 40] and out["refit_xy_all"].shape == (3, 2, 122)
    assert np.all(out["refit_xy_all"][-1, 0] < out["refit_xy_all"][-1, 1])
    c = truth.AgeSex("normal"); L, U = c.borrowed(c.gx, c.gs)
    assert near(sum(c.outside_xy(U, L)), 1)                                 # limits that cross flag everyone, once


def test_summaries():
    assert sim.close_from([.2, .06, .11, .10, .05]) == 3 and sim.close_from([.05, .11]) is None and sim.close_from([.01]) == 0
    s = sim.summarise(np.array([[.01], [.03]]), np.array([[.02], [.06]]))
    assert near(s["average"], .06) and near(s["distance"], .03) and near(s["doubled"], 0) and near(s["below"], .02) and near(s["average_se"], .03 / 2 ** .5)
    assert sim.close_range([.2, .101, .099, .05], [0, .001, .001, 0], [20, 30, 40, 50]) == (40, 30, 50)


def test_estimates_and_the_signed_rank_test():
    r = hyp.paired([-1, -2, -3, -4, -5, -6, 0], .05)
    assert near(r["p"], 1 / 64) and r["supported"] and (r["lower"], r["higher"], r["zeros"]) == (6, 0, 1)
    assert near(r["median"], -3) and near(r["mean"], -3)
    assert not hyp.paired([-1, -2, -3, -4, -5, -6, 0], .01)["supported"] and not hyp.paired([0, 0, 0], .05)["supported"]
    e = hyp.estimate([0, 0, 0, 0, -1])                                      # most analytes don't differ
    assert e["median"] == 0 and near(e["mean"], -.2) and "p" not in e and "supported" not in e
    assert e["mean_interval"][0] < -.2 < e["mean_interval"][1] <= 0
    # after sample 1 of 3 comes the change; positions 1 and 2 count, position 3 is past the last sample
    flat, high = np.array([.05, .05, .05, .05]), np.array([.05, .12, .05, .12])
    assert near(hyp.share_above(high, 1), .5) and hyp.share_above(flat, 1) == 0
    ev = {a: [high, high] for a in "abcde"}; re = {a: [flat, high] for a in "abcde"}
    out = hyp.forgetting(re, ev, [1])
    assert out["moved"] == 5 and near(out["mean"], -.25) and hyp.forgetting({"a": [flat]}, {"a": [flat]}, [1])["moved"] == 0


def made_up_table(n=60, sizes=(0, 0, 2)):
    cyc, grp, val, age = [], [], [], []
    for c, s in zip(("2013-2014", "2015-2016", "2017-2018"), sizes):
        for g, move in (("healthy", 0), ("unhealthy", 5)):
            a = rng.integers(20, 80, n)
            cyc += [c] * n; grp += [g] * n; age += list(a)
            val += list(np.round(100 + s + move + .05 * a + rng.normal(size=n), 1))
    return dict(cycle=np.array(cyc), group=np.array(grp), value=np.array(val), age=np.array(age),
                weight=rng.uniform(1, 2, len(val)))


def test_weighted_quantile_regression():
    y, w = rng.normal(size=30), rng.integers(1, 4, 30)
    X = learn.design_age(rng.uniform(20, 80, 30))
    loss = lambda b, t: np.sum(np.repeat(np.where(y > X @ b, t, t - 1) * (y - X @ b), w))
    for t in (.1, .6):                                     # whole-number weights are the same as repeated rows
        a = learn.quantile_regression(X, y, t, w)
        assert near(loss(a, t), loss(learn.quantile_regression(np.repeat(X, w, 0), np.repeat(y, w), t), t), 1e-7)
    one = np.ones((30, 1))                                 # an intercept alone gives the weighted percentile
    assert near(learn.quantile_regression(one, y, .37, w)[0], truth.Weighted(y, w).quantile(.37))


def test_nhanes_people():
    t = made_up_table()
    p = nhanes.People(t, "2015-2016", "healthy")
    assert near(p.share.sum(), 1)
    start = nhanes.starting_limits(nhanes.People(t, "2013-2014", "healthy"), "age")
    c = np.array([[0.0, 0.0], [.3, -.4]])
    got = p.against(start)(c)
    for j, (a, b) in enumerate(c):                         # against a direct count, person by person
        fit = start + np.array([[a], [b]])
        L, U = (np.interp(p.age, nhanes.AGES, f) for f in fit)
        out = (p.y - (L - a) < a) | (p.y - (U - b) > b)
        for g, k in enumerate([p.age > 0, p.age < 40, (p.age >= 40) & (p.age < 60), p.age >= 60]):
            assert near(got[g, j], np.sum(p.w[k] * out[k]) / np.sum(p.w[k]))
    flat = nhanes.starting_limits(p, "sex")
    assert np.all(flat == flat[:, :1]) and near(p.outside_fit(flat)[0], p.against(flat)(np.zeros((1, 2)))[0, 0])


def test_nhanes_streams():
    t = made_up_table()
    assert nhanes.run(t, "timeline") is None                                    # too few people
    old, nhanes.MIN_PEOPLE = nhanes.MIN_PEOPLE, 50
    streams = dict(nhanes.STREAMS)
    try:
        nhanes.STREAMS["timeline"] = ("2013-2014", [("2015-2016", 30), ("2017-2018", 12)], 0)
        nhanes.STREAMS["contaminated_20"] = ("2013-2014", [("2015-2016", 40)], .2)
        assert nhanes.big_enough(t, "timeline") == (True, False)
        out = nhanes.run(t, "timeline", reps=3, reps_refit=2)
        src, new = (nhanes.People(t, c, "healthy") for c in ("2013-2014", "2017-2018"))
        for kind in ("sex", "age"):                                          # exact shares, straight from the table
            r = out[kind, "fixed"]
            assert r["average"].shape == (43,) and r["by_age"].shape == (3, 43)
            assert near(r["average"][30:], new.outside_fit(nhanes.starting_limits(src, kind))[0])
            assert near(r["doubled"], r["average"] > .10)                          # the same in every stream
            assert near(new.share @ r["by_age"][:, -1], r["average"][-1])     # age groups add up to the total
            assert near(r["age_gap"], np.abs(r["by_age"] - .05).mean(0))
        assert list(out["grid"]) == [20, 30, 40] and out["refit", "all"]["average"].shape == (3,)
        out = nhanes.run(t, "contaminated_20", reps=2, reps_refit=1)
        r, ill = out["age", "all"], nhanes.People(t, "2015-2016", "unhealthy")
        assert r["unwell_flagged"].shape == (41,) and out["correct", "age"]["unwell"].shape == (4,)
        assert near(r["unwell_beyond_healthy"], ill.share @ (r["unwell_by_age"] - r["by_age"]))
    finally:
        nhanes.MIN_PEOPLE = old; nhanes.STREAMS.update(streams)


def test_values_equal_to_a_limit_are_not_outside():
    rng, n = np.random.default_rng(3), 300                          # coarse values, so many people sit on the limits
    t = dict(cycle=np.full(n, "2013-2014"), value=rng.integers(3, 9, n) / 10, weight=rng.uniform(1, 2, n),
             age=rng.integers(20, 80, n), group=np.full(n, "healthy"))
    p = nhanes.People(t, "2013-2014", "healthy")
    exact = [0.4, 0.7]                                              # limits that miss these values by rounding error only
    for off in (-1e-15, 0, 1e-15):
        start = np.array([np.full(60, exact[0] + off), np.full(60, exact[1] - off)])
        want = p.w[(t["value"] < .35) | (t["value"] > .75)].sum()
        assert near(p.outside_fit(start)[0], want) and near(p.against(start)(np.zeros((1, 2)))[0, 0], want)


def test_planned_comparisons():
    grid = np.array([20, 30, 40, 50])
    never, late, early = [.2] * 4, [.2, .2, .2, .05], [.05] * 4
    assert [hyp.samples_needed(x, grid) for x in (never, late, early)] == [60, 50, 20]
    r = hyp.learning({a: [never, late] for a in "abcde"}, {a: [early, early] for a in "abcde"}, grid)
    assert near(r["mean"], (60 + 50) / 2 - 20) and "supported" not in r
    curve = lambda x: np.append(np.zeros(500), x)
    r = hyp.age_gap({a: [curve(.01), curve(.03)] for a in "abcde"}, {a: [curve(.04), curve(.02)] for a in "abcde"})
    assert near(r["mean"], -.01)
    r = hyp.contamination({"a": [curve(.1)]}, {"a": [curve(.5)]})
    assert near(r["mean"], -.4)
    x = np.zeros(501); x[401:] = .02; y = np.zeros(501); y[:401] = 1; y[401:] = .03      # only 401 to 500 count
    assert near(hyp.cost_of_forgetting({"a": [x]}, {"a": [y]})["mean"], -.01)
    good, bad = dict(mean=-.1), dict(mean=0.)
    assert hyp.default_rule(good, good, 40, 20) and not hyp.default_rule(good, good, 41, 20)
    assert not hyp.default_rule(bad, good, 30, 20) and not hyp.default_rule(good, bad, 30, 20)
    assert not hyp.default_rule(good, good, None, 20)


def test_hypotheses_and_answers():
    names = "abcde"
    stay = lambda x, n=501: np.full(n, float(x))
    never = {a: [np.array([.05, .05, .06, .06, .2, .2, .2])] for a in names}    # first change after 2, second after 4
    fixed = {a: [np.array([.05, .05, .06, .06, .2, .05, .2])] for a in names}   # the last entry is past the stream
    assert hyp.moved_by_change(never, [2]) == [] and len(hyp.moved_by_change(never, [2, 4])) == 5
    pair = lambda x, y, k="abcdefg": ({a: [stay(x)] for a in k}, {a: [stay(y)] for a in k})
    one, two, three = hyp.h1((fixed, never), [2, 4]), hyp.h2(pair(.03, 0, names)), hyp.h3(pair(.1, .5))
    assert near(one["median"], 1 / 4 - 2 / 4) and near(one["p"], 1 / 32) and one["testable"] and one["supported"]
    assert near(two["median"], .03) and two["supported"] and near(three["median"], -.4) and three["supported"]
    assert hyp.answer(one, two, three) == dict(healthy="yes", unknown_health="no")
    harm, weak = hyp.h2(pair(.06, 0, names)), hyp.h3(pair(.1, .5, names))       # five blood tests can't reach 0.01
    assert near(harm["mean"], .06)                                             # reported without the margin
    assert hyp.answer(one, harm, weak) == dict(healthy="only after a change", unknown_health="no recommendation")
    four = lambda d: {a: d[a] for a in names[:4]}
    few = hyp.h1((four(fixed), four(never)), [2, 4])
    assert not few["supported"] and hyp.answer(few, two, three)["healthy"] == "not answered"
    same = hyp.h1((never, never), [2, 4])
    assert hyp.answer(same, two, three)["healthy"] == "no evidence that updating is worth it"


def test_ixi_stream():
    hosp = np.array(["HH", "Guys", "Guys", "IOP", "HH", "Guys"]); date = np.array([1, 5, 2, 0, 0, 2]); pid = np.array([1, 2, 9, 4, 5, 3])
    assert list(ixi.scan_order(hosp, date, pid)) == [5, 2, 1, 4, 0]
    z = rng.normal(size=(45, 2)); lo, hi = z + 1.96, z - 1.96
    f = ixi.flagged(lo, hi, z, np.arange(45), rule="all")
    c = learn.run_stream(lo[:, 1], hi[:, 1], z[:, 1], np.zeros(45), "all", (0, 0))[0]
    assert np.array_equal(f[:, 1], [(lo[i, 1] < c[i, 0]) or (hi[i, 1] > c[i, 1]) for i in range(45)])
    assert np.array_equal(f[:20], np.abs(z[:20]) > 1.96) and near(ixi.in_blocks(f, 40), [f[:40].mean(), f[40:].mean()])
    real, below, rand = ixi.order_test(lo, hi, z, np.arange(45), n_orders=3)
    assert 0 <= below <= 1 and len(rand) == 3
    age, sex = rng.uniform(20, 80, 90), rng.integers(0, 2, 90); y = 50 + .1 * age[:, None] + rng.normal(size=(90, 2))
    order = rng.permutation(90)
    a, b, pos, rest = ixi.starting_interval(y, age, sex, order, 80)
    assert list(rest) == list(order[40:]) and np.all(b < a) and np.all((a < 0) == (pos < 0)) and np.all((b > 0) == (pos > 1))
    X = learn.design(age, sex); src = order[:40]
    assert near(y[:, 1] - a[:, 1], X @ learn.quantile_regression(X[src], y[src, 1], .025))


def test_documented_changes():
    assert near(doc.outside("albumin"), .05, 1e-4) and near(doc.outside("ALP"), .05, 1e-4)
    assert near(doc.outside("LDH", lambda x: x + 85), norm.sf(1.96 - 85 * 3.92 / 85), 1e-3)     # moved by its full width


def test_the_study_refuses_to_run():
    here = os.path.dirname(os.path.abspath(__file__))
    r = subprocess.run([sys.executable, os.path.join(here, "simulate.py"), "--out", "/tmp/x", "--case", "healthy",
                        "--truth", "no_covariates"], capture_output=True, text=True)
    assert r.returncode != 0 and "Merge the pre-registration first" in r.stderr


if __name__ == "__main__":
    bad = 0
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            try:
                f(); print("ok  ", name)
            except Exception as e:
                bad += 1; print("FAIL", name, type(e).__name__, e)
    sys.exit(bad)
