"""Checks of the code on made-up data. Usage: python -m pytest test_code.py"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).parent / "simulated"))
import analyze as A
import checks
import load
import replay as R
from make_people import as_file, people


def test_error_rates_and_both_sides_can_win():
    for p0, p1 in ((.1, .2), (.3, .4)):
        at0, at1 = (checks.summary(*checks.one_by_one(p, p0, p1)) for p in (p0, p1))
        assert at0["short"] <= .05 and at1["close"] <= .05 and at0["close"] > .95 and at1["short"] > .95
        for p in (p0 / 2, 1.2 * p1): assert abs(sum(checks.summary(*checks.one_by_one(p, p0, p1))[k] for k in ("short", "close")) - 1) < 1e-6
        n, c = checks.fixed(p0, p1); rng = np.random.default_rng(1)
        assert (rng.binomial(n, p0, 200000) >= c).mean() <= .052 and (rng.binomial(n, p1, 200000) < c).mean() <= .052
        sizes, b, _ = checks.looks(p0, p1)
        assert checks.looks_law(p0, b, sizes)[:, 0].sum() <= .05 and checks.looks_law(p1, b, sizes)[:, 1].sum() <= .05


def test_replay_matches_a_plain_loop_and_the_calculation():
    rng = np.random.default_rng(2); x = (rng.random(2000) < .15).astype(int); call, used = R.replay(x, .1, .2)
    for s in range(0, 1700, 37):
        money, n, c = 1., 0, 0
        for v in x[s:s + 300]:
            money *= 2 if v else .8 / .9; n += 1
            if money >= 20 * (1 - 1e-9) or money <= (1 + 1e-9) / 20: c = 1 if money > 1 else -1; break
        assert (c, n) == (call[s], used[s])
    x = (rng.random((3000, 300)) < .1).astype(int); r = [R.replay(v, .1, .2) for v in x]
    e = checks.summary(*checks.one_by_one(.1, .1, .2))
    assert abs(np.mean([c[0] == 1 for c, _ in r]) - e["short"]) < .015 and abs(np.mean([u[0] for _, u in r]) - e["mean"]) < 4


def test_looks_match_a_plain_loop():
    rng = np.random.default_rng(3); x = (rng.random(900) < .15).astype(int); sizes, b, _ = checks.looks(.1, .2); call, used = R.replay_looks(x, b, sizes)
    for s in range(0, 600, 41):
        for (hi, lo), n in zip(b, sizes):
            k = x[s:s + n].sum()
            if k >= hi or k <= lo: break
        assert (call[s], used[s]) == (1 if k >= hi else -1, n)


def test_known_cut_offs():
    s = np.random.default_rng(4).normal(size=3658); assert R.cut_off(s, .1).sum() == 366 and s[R.cut_off(s, .1) == 1].max() < s[R.cut_off(s, .1) == 0].min()


def test_file_and_whole_run(tmp_path):
    rng = np.random.default_rng(5); d = people(rng); as_file(d, rng, tmp_path / "f.csv"); e, log = load.load(tmp_path / "f.csv")
    assert log["people, one record each"] == len(d) - 5 and load.load(tmp_path / "f.csv", "first")[1]["people, one record each"] == len(d) - 4
    assert "PID_OMRS" not in e and e.date.is_monotonic_increasing
    r = A.run(e, tmp_path / "out", load.load(tmp_path / "f.csv", "first")[0], orders=2); w = r["wrong_calls"]["one by one"]
    assert w["verdict"] == "supported" and abs(w["estimate"] - .041) < .03 and abs(r["wrong_calls_random_order"]["one by one"] - .041) < .012
    assert 60 < r["patients_with_tb"]["one by one"]["estimate"] < 85 and len(list((tmp_path / "out").iterdir())) == 6 and len(r["repeats_of_h1"]) == 5
