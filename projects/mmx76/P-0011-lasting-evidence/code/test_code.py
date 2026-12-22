"""Tests on made-up numbers only: python3 test_code.py. Written by AI (Claude)."""
import struct, tempfile
from pathlib import Path
import numpy as np
import analysis as an, nhanes, shift as sh


def fake_table(n=1500, seed=1, late=1., old_age=1., hidden=0., effect=.15):
    """Ten made-up cycles. late, old_age: factors on the effect in later cycles and in older people.
    hidden: extra link through income, which only the full adjustment removes."""
    rng, table = np.random.default_rng(seed), {}
    for c in nhanes.CYCLES:
        psu = rng.integers(0, 30, n)
        age, sex = rng.uniform(20, 80, n), rng.integers(0, 2, n) * 1.
        income = rng.uniform(0, 5, n)
        bmi = 28 + 5 * rng.standard_normal(n) - hidden * 2 * (income - 2.5)
        race, edu = rng.choice(5, n, p=[.6, .1, .1, .15, .05]), rng.choice(3, n)
        x = {"age": age, "sex": sex, "income": income, "BMI": bmi, "smoking": (rng.random(n) < .2) * 1.,
             "mexican": (race == 1) * 1., "hispanic": (race == 2) * 1., "black": (race == 3) * 1., "other": (race == 4) * 1.,
             "below_hs": (edu == 0) * 1., "above_hs": (edu == 2) * 1.}
        f = (late if c in nhanes.LATER else 1.) * np.where(age >= 60, old_age, 1.)
        y = {k: 10 + effect * f * (bmi - 28) / 5 + effect * (x["smoking"] + income / 2.5) - hidden * income
             + .02 * rng.standard_normal(30)[psu] + rng.standard_normal(n) for k in nhanes.OUTCOMES}
        table[c] = {"w": np.exp(.4 * rng.standard_normal(n)), "stratum": 100. * c + psu // 2, "psu": psu % 2 + 1., "x": x, "y": y}
    return table


def test_effect_is_weighted_least_squares():
    d = nhanes.pair(fake_table(300), "HDL", "BMI")
    b, _ = sh.effect(d, use=["age", "sex"])
    X = np.column_stack([d["x"][:, :3], *[(d["cycle"] == c) * 1. for c in nhanes.CYCLES]])
    assert np.isclose(b, np.linalg.solve((X * d["w"][:, None]).T @ X, (X * d["w"][:, None]).T @ d["y"])[0])


def test_standard_errors():
    """The design-based standard error matches the spread of the estimate over many made-up surveys."""
    import simulate
    rng, got = np.random.default_rng(3), []
    for _ in range(1500):
        d = simulate.survey(rng, people=30, skew=False)
        b, i = sh.effect(d, use=["age"])
        got.append((b, sh.covariance(d, [i])[0, 0]))
    b, v = np.array(got).T
    assert abs(v.mean() / b.var() - 1) < .12, v.mean() / b.var()


def test_covariance_of_two_questions():
    d = nhanes.pair(fake_table(400), "HDL", "BMI")
    same = dict(use=["age", "sex"])
    _, V = sh.two(d, same, same)
    assert np.allclose(V, V[0, 0])                                         # the same question twice moves together exactly
    ch = an.changes(d)
    _, V = sh.two(d, *ch["time"])
    assert abs(V[0, 1]) < 1e-15                                             # different cycles share nobody
    _, V = sh.two(d, *ch["adjustment"])
    assert V[0, 1] / np.sqrt(V[0, 0] * V[1, 1]) > .9                       # the same people, so nearly the same noise


def test_likelihood_peaks_at_the_ratio():
    L = sh.likelihood([[10, 6]], [np.eye(2) * .01])
    assert sh.GRID[L[0].argmax()] == -.4
    assert L[0].max() > .99


def test_kept():
    assert np.allclose(sh.kept(np.array([0, .5, -.5, 1, -2])), [1, .25, .25, 0, 0])


def test_curve_averages_one():
    from numpy.random import default_rng
    q = np.linspace(-400, 400, 4_000_001)
    for df in (15, 75):
        from math import lgamma, pi
        dens = np.exp(lgamma((df + 1) / 2) - lgamma(df / 2) - .5 * np.log(df * pi) - (df + 1) / 2 * np.log1p(q ** 2 / df))
        assert abs((sh.curve(q, 0, 1, df) * dens).sum() * (q[1] - q[0]) - 1) < 1e-3
    x = default_rng(0).normal(size=50) * 3
    t = np.linspace(-1, 1, 2001)[:, None]
    assert np.allclose(sh.worst(x, 1, 1, 15), sh.curve(x, t, 1, 15).min(0), rtol=1e-2)


def test_spread_is_free_of_noise():
    rng = np.random.default_rng(4)
    q = np.array([sh.spread(rng.standard_normal(10), np.ones(10)) for _ in range(20_000)])
    assert np.all(abs(q.mean(0)) < .03)
    assert np.isclose(sh.steps_apart(sh.NEAR), 70 / 30) and np.isclose(sh.steps_apart(sh.FAR), 95 / 15)


def test_known_changes_are_found():
    rows, series = an.measure(fake_table(late=.5, old_age=1., hidden=0.))
    bmi = [q for q in rows if q["exposure"] == "BMI"]
    t, a = an.by_change(bmi, "time"), an.by_change(bmi, "adjustment")
    assert abs(t["kept"] - .25) < .1 and a["kept"] > .9, (t, a)
    assert an.by_change(bmi, "time", exposure="income") is None            # too few outcomes: can't be tested
    out, by, g = an.decide(rows, series)
    assert set(out) >= {"H1 time", "H2 age group", "H3 adjustment", "H4 build-up"} and g["pairs"] > 5
    e = an.example(series)
    assert np.mean(e["allowance 0%"]) >= np.mean(e["allowance 25%"]) >= np.mean(e["allowance 100%"])


def test_rules():
    s = lambda lo, hi: dict(kept_low=lo, kept_high=hi)
    assert [an.side(x) for x in (s(.5, .8), s(.2, .49), s(.4, .6), None)] == ["at least half", "under half", "unclear", "untestable"]


def test_pressure():
    n = np.nan
    d = {f"P{i}": np.array(v, float) for i, v in enumerate([[120, n, 0, n], [110, 100, 70, n], [100, n, 80, n], [n, n, n, n]], 1)}
    assert np.allclose(nhanes.pressure(d, "P"), [105, 100, 80, n], equal_nan=True)


def to_ibm(x):
    if np.isnan(x): return b"." + b"\0" * 7
    if x == 0: return b"\0" * 8
    e, m = 64, abs(x)
    while m >= 1: m, e = m / 16, e + 1
    while m < 1 / 16: m, e = m * 16, e - 1
    return bytes([e | (128 if x < 0 else 0)]) + int(m * 2 ** 56).to_bytes(7, "big")


def write_xpt(path, d):
    pad = lambda b: b.ljust(-(-len(b) // 80) * 80, b" ")
    head = pad(b"HEADER RECORD*******LIBRARY HEADER RECORD!!!!!!!") + b" " * 160 + pad(b"HEADER RECORD*******NAMESTR HEADER RECORD!!!!!!!000000" + b"%04d" % len(d))
    names = b"".join(struct.pack(">hhhh", 1, 0, 8, i) + k.encode().ljust(8) + b" " * 68 + struct.pack(">i", 8 * i) + b" " * 52
                     for i, k in enumerate(d))
    rows = b"".join(to_ibm(float(v[i])) for i in range(len(d["SEQN"])) for v in d.values())
    Path(path).write_bytes(head + pad(names) + pad(b"HEADER RECORD*******OBS     HEADER RECORD!!!!!!!") + pad(rows))


def test_files_to_table():
    s, n = np.arange(1, 8.), np.nan
    with tempfile.TemporaryDirectory() as folder:
        for c in nhanes.CYCLES:
            demo, *labs, bp, bmx, smq = nhanes.files(c)
            write_xpt(f"{folder}/{demo}.xpt", dict(SEQN=s, RIDAGEYR=[19, 30, 40, 80, 50, 60, 70], RIAGENDR=[1, 2, 2, 1, 1, 2, 1],
                      RIDRETH1=[1, 2, 3, 4, 5, 1, 2], DMDEDUC2=[1, 2, 3, 4, 5, 9, 1], INDFMPIR=[1, 2, 3, 4, 5, 1, 2], RIDEXPRG=[n, 1, 2, n, n, n, n],
                      WTMEC2YR=[1, 1, 1, 1, 1, 0, 1], SDMVSTRA=[1, 1, 1, 1, 2, 2, 2], SDMVPSU=[1, 2, 1, 2, 1, 2, 1]))
            write_xpt(f"{folder}/{bmx}.xpt", dict(SEQN=s[::-1], BMXBMI=[31.5, 30, 29, 28, 27, 26, 25]))
            write_xpt(f"{folder}/{smq}.xpt", dict(SEQN=s, SMQ020=[1, 1, 2, 1, 1, 1, 9], SMQ040=[1, 1, n, 3, 2, 3, n]))
            write_xpt(f"{folder}/{bp}.xpt", dict(SEQN=s, BPXPLS=s + 60, **{f"BPX{k}{i}": s + 100 + i for k in ("SY", "DI") for i in (1, 2, 3, 4)}))
            hdl = nhanes.HDL.get(c, "LBDHDD")
            col = {"CBC": [v for k, v in nhanes.OUTCOMES.items() if v[:3] in ("LBX", "LBD") and k not in ("total cholesterol", "HDL", "HbA1c")]}
            lab = [dict(SEQN=s, **{v: s * 2 for v in col["CBC"]}), dict(SEQN=s, LBXTC=s * 3, **{hdl: s * 4}), dict(SEQN=s, LBXGH=s * 5)] \
                if len(labs) == 3 else [dict(SEQN=s, **{v: s * 2 for v in col["CBC"]}), dict(SEQN=s, LBXTC=s * 3), dict(SEQN=s, **{hdl: s * 4}), dict(SEQN=s, LBXGH=s * 5)]
            for f, v in zip(labs, lab):
                write_xpt(f"{folder}/{f}.xpt", v)
        t = nhanes.load(folder)
    for c in nhanes.CYCLES:                                                # kept: persons 3, 5 and 7
        y, x = t[c]["y"], t[c]["x"]
        assert np.allclose(y["hemoglobin"], [6, 10, 14]) and np.allclose(y["HDL"], [12, 20, 28]) and np.allclose(y["HbA1c"], [15, 25, 35])
        assert np.allclose(y["systolic"], [106, 108, 110]) and np.allclose(y["pulse"], [63, 65, 67])
        assert np.allclose(x["BMI"], [27, 29, 31.5]) and np.allclose(x["smoking"], [0, 1, n], equal_nan=True)
        assert np.allclose(t[c]["stratum"], [1, 2, 2])
    d = nhanes.pair(t, "HDL", "BMI")
    assert len(d["y"]) == 20 and np.isclose(d["w"].sum(), 10)              # person 7 has no smoking answer


if __name__ == "__main__":
    tests = [v for k, v in list(globals().items()) if k.startswith("test_")]
    for t in tests:
        t()
        print("passed", t.__name__)
    print(len(tests), "tests passed")
