"""Tests on made-up numbers only. Run with: python3 test_code.py. Written by AI (Claude)."""
import tempfile
from pathlib import Path
import numpy as np
import labs, run, sharing as s
from simulate import made_up


def test_t_quantile():
    for df, x in ((4, 2.776), (14, 2.145), (30, 2.042)):
        assert abs(s.t975(df) - x) < .001


def slow_question(b, se, n, level, reps, rng):
    """The same rules written out again as a plain loop, without the shared code."""
    misses, w = [], 1 / se ** 2
    while len(misses) < reps:
        i = rng.choice(len(b), 5, replace=False)
        sig = [abs(b[k] / se[k]) > 1.959964 for k in i]
        if not any(sig):
            continue
        told = [k for k, x in zip(i, sig) if x or rng.random() < level]
        rest = [k for k in range(len(b)) if k not in i]
        guess = sum(w[k] * b[k] for k in told) / sum(w[k] for k in told)
        var = sum(n[k] for k in told) / sum(w[k] for k in told)
        size = (1.959964 + 1.281552) ** 2 * var / guess ** 2
        truth = sum(w[k] * b[k] for k in rest) / sum(w[k] for k in rest)
        var = sum(n[k] for k in rest) / sum(w[k] for k in rest)
        z = abs(truth) / (var / size) ** .5
        from statistics import NormalDist
        misses.append(NormalDist().cdf(1.959964 - z) if guess * truth > 0 else 1.)
    return np.mean(misses)


def test_against_plain_loop():
    b, se, n = made_up(np.random.default_rng(3), .35, spread=.2)
    fast = s.one_question(b, se, n, reps=40_000)["missed"]
    for level in (0, .5, .75, 1):
        slow = slow_question(b, se, n, level, 12_000, np.random.default_rng(5))
        assert abs(fast[s.LEVELS == level][0] - slow) < .012, (level, fast[s.LEVELS == level], slow)


def test_everything_and_nothing():
    """At 100% nothing is ever silent, and with only strong studies the level makes no difference."""
    b, se, n = made_up(np.random.default_rng(4), .3)
    r = s.one_question(b, se, n)
    assert r["silent"][-1] == 0 and r["silent"][0] > .05 and (np.diff(r["silent"]) <= 0).all()
    r = s.one_question(np.full(40, 1.), np.full(40, .1), np.full(40, 400.))
    assert np.ptp(r["missed"]) < 1e-9 and abs(r["missed"][0] - .1) < 1e-6 and r["silent"].max() == 0


def test_team_that_hears_nothing():
    """No lab is significant and none shares: the team runs a study of the usual size."""
    b, se = np.full((10, 5), .1), np.full((10, 5), .2)
    out = s.by_level(b, se, np.full((10, 5), 100.), np.full((10, 5), .5), .1, 4., 100.)
    assert np.isnan(out[0]).all() and out[3, 0] == 1 and out[3, -1] == 0
    assert abs(out[1, 0] - (1 - .0793)) < .01                   # power at 0.5 standard errors, right direction only


def test_too_few_labs():
    assert s.one_question(np.ones(14), np.ones(14), np.ones(14)) is None


def test_clear():
    rng = np.random.default_rng(6)
    assert not np.mean([s.is_clear(*made_up(rng, .025001)[:2]) for _ in range(300)]) > .02      # hardly any effect at all
    assert s.is_clear(*made_up(rng, .5)[:2])


def test_verdicts():
    m = np.zeros((10, len(s.LEVELS)))
    wiggle = np.linspace(-.01, .01, 10)
    m[:, s.LEVELS == .5], m[:, s.LEVELS == .75] = .10 + wiggle[:, None], .02 + wiggle[:, None]
    v = s.verdicts(m)
    assert (v["H1"][0], v["H2"][0]) == ("supported", "supported")
    v = s.verdicts(m[:, ::-1] * 0 + np.where(s.LEVELS == .5, .02, np.where(s.LEVELS == .75, .10, 0)) + wiggle[:, None] * (s.LEVELS < 1))
    assert (v["H1"][0], v["H2"][0]) == ("contradicted", "contradicted")
    m[:, s.LEVELS == .5] = .05 + wiggle[:, None]
    assert s.verdicts(m)["H1"][0] == "inconclusive" and s.verdicts(m[:4])["H1"][0] == "untestable"


def test_loss_left():
    m = np.outer(np.linspace(.5, 1, 6), 1 - s.LEVELS) * .4 + .1
    r = s.curve(m)
    assert abs(r[10]["loss_left"] - .5) < 1e-9 and r[0]["loss_left"] == 1 and r[-1]["loss_left"] == 0


def test_whole_run():
    """Writes a made-up table in the real file's format, reads it back and runs everything."""
    import pandas as pd, pyreadr
    rng, rows = np.random.default_rng(8), []
    for q in range(12):
        b, se, n = made_up(rng, .025 if q < 3 else .4)
        rows += [dict(analysis=f"q{q}", lab=f"lab{i}", es_id=len(rows) + i, yi_d=b[i], vi_d=se[i] ** 2, ni=n[i]) for i in range(len(b))]
    rows += [dict(rows[0], es_id=1e6, yi_d=99.), dict(rows[1], lab="new", es_id=1e6 + 1, vi_d=np.nan)]
    with tempfile.TemporaryDirectory() as d:
        d = Path(d)
        pyreadr.write_rdata(str(d / "x.rda"), pd.DataFrame(rows), df_name="manylabs2018")
        qs, counts = labs.questions(labs.read(d / "x.rda"))
        assert counts == dict(rows=662, unusable=1, repeated=1, used=660) and len(qs) == 12
        assert max(abs(x[0]).max() for x in qs.values()) < 50   # the repeated row, with its 99, was not used
        run.run_labs(qs, counts, d)
        text = (d / "decisions.md").read_text()
        assert "9 of 12 questions" in text and "**H1:**" in text and (d / "curve_20.tsv").exists()


def test_blood_ends_match_first_study():
    """At 0% and 100% the new code has to give what the first study's own code gives, on a made-up survey."""
    import importlib.util, blood
    import analysis as first
    path = Path(first.__file__).parent / "test_code.py"
    spec = importlib.util.spec_from_file_location("first_tests", path)
    old = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(old)
    table = old.fake_table(effect=.12)
    r = [x for x in blood.one_test(table, "ALT") if x["exposure"] == "BMI"][0]
    t = [x for x in first.part_b(table, reps=2000, tests=["ALT"]) if x["exposure"] == "BMI" and x["question"] == "same"
         and not x["null"] and x["level"] == "estimate"]
    for who, i in (("significant", 0), ("all", -1)):
        want = [x["miss_next"] for x in t if x["shared_by"] == who][0]
        assert abs(want - r["missed"][i]) < .03, (who, want, r["missed"][i])


if __name__ == "__main__":
    import time
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            t = time.time(); f(); print("ok", name, f"{time.time() - t:.1f}s")
