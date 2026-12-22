"""Tests on made-up numbers only. Written by AI (Claude). Run: python3 test_code.py"""
import struct, tempfile
from pathlib import Path
import numpy as np
import analysis as an, nhanes as nh, shared as sh

rng = np.random.default_rng(1)


def ols(X, y, w=None):
    w = np.ones(len(y)) if w is None else w
    s = np.sqrt(w)
    b, *_ = np.linalg.lstsq(X * s[:, None], y * s, rcond=None)
    return b


def test_moments_equal_raw():
    """Adding covariance matrices gives the raw-data fit with one intercept per study, for any covariate set."""
    a = [rng.normal(size=(n, 5)) @ rng.normal(size=(5, 5)) + 10 * k for k, n in enumerate((40, 70, 55))]
    m = [sh.moments(x) for x in a]
    for use in ([0, 1, 2], [0, 1, 2, 3, 4], [3, 0, 4]):
        b, se, v = sh.pool_moments([x[0] for x in m], np.stack([x[2] for x in m]), use)
        big = np.vstack(a)
        D = np.repeat(np.eye(3), [40, 70, 55], 0)
        X = np.column_stack([big[:, use[1:]], D])
        c = ols(X, big[:, use[0]])
        rss = np.sum((big[:, use[0]] - X @ c) ** 2)
        want = np.sqrt(rss / (len(big) - X.shape[1]) * np.linalg.inv(X.T @ X)[0, 0])
        assert np.allclose([b, se], [c[0], want]) and np.isclose(v, 165 * se ** 2)


def test_weighted_moments():
    a, w = rng.normal(size=(60, 3)), rng.uniform(1, 5, 60)
    n, mean, cov = sh.moments(a, w)
    c = ols(np.column_stack([a[:, 1:], np.ones(60)]), a[:, 0], w)
    assert np.isclose(sh.fit(n, cov, [0, 1, 2])[0], c[0]) and np.allclose(mean, w @ a / w.sum())


def test_same_question_estimates_nearly_raw():
    a = rng.normal(size=(5, 4000, 4)); a[..., 0] += .3 * a[..., 1] + .5 * a[..., 2]
    m = sh.moments(a)
    b, se, v = sh.fit(4000, m[2], [0, 1, 2, 3])
    e, r = sh.pool_estimates(b, se, np.full(5, 4000)), sh.pool_moments(4000, m[2], [0, 1, 2, 3])
    assert np.allclose(e, r, rtol=2e-3)


def test_nothing_shared():
    keep = np.array([[False, False], [True, False]])
    e = sh.pool_estimates(np.ones((2, 2)), np.ones((2, 2)), 50, keep)
    r = sh.pool_moments(50, np.broadcast_to(np.eye(3) + .1, (2, 2, 3, 3)), [0, 1, 2], keep)
    assert np.isnan(e[0][0]) and np.isclose(e[0][1], 1) and np.isnan(r[1][0]) and np.isfinite(r[1][1])
    one = sh.fit(50, np.eye(3) + .1, [0, 1, 2])
    assert np.allclose([x[1] for x in r], one)


def test_empty_category_is_dropped():
    a = rng.normal(size=(80, 5)); a[:, 3] = 0
    full, less = (sh.fit(80, sh.moments(a)[2], u) for u in ([0, 1, 2, 3, 4], [0, 1, 2, 4]))
    assert np.allclose(full, less)


def test_plan_and_miss():
    assert np.isclose(sh.miss(sh.plan(.2, 3.), .2, 3.), .10)
    assert np.isclose(sh.miss(sh.plan(.2 * 1.157, 3.), .2, 3.), .20, atol=1e-3)
    z = 1.5 * rng.standard_normal(400_000) + np.sqrt(100 / 4) * .4                # robust spread 1.5 times larger
    assert abs(np.mean(z < sh.CRIT) - sh.miss(100, .4, 4., 9.)) < .003


def test_votes():
    z = sh.votes(np.array([0, 5, 0, 1, 2]), np.array([0, 0, 5, 1, 0]), np.array([5, 0, 0, 3, 3]))
    assert z[0] == 0 and z[1] > 3 and np.isclose(z[1], -z[2]) and abs(z[3]) < 1e-6 and z[4] > sh.CRIT


def fake_table(effect=.0, hidden=0., n=3000, seed=2):
    """A made-up population. `hidden` links both exposure and outcome to income, race, smoking and BMI."""
    r, table = np.random.default_rng(seed), {}
    for c in nh.CYCLES:
        u = r.normal(size=(n, 4))
        race = r.choice([1, 2, 3, 4, 5], n, p=[.1, .1, .6, .15, .05])
        x = {"age": r.integers(20, 80, n) * 1., "sex": r.integers(0, 2, n) * 1.}
        x["income"] = np.clip(2.5 + u[:, 0] - hidden * (race == 4), 0, 5)
        edu = np.digitize(u[:, 1] + hidden * u[:, 0], [-.7, .3])
        x["below_hs"], x["above_hs"] = (edu == 0) * 1., (edu == 2) * 1.
        x["smoking"] = (u[:, 2] - hidden * u[:, 0] > .8) * 1.
        x["BMI"] = 28 + 5 * (u[:, 3] - hidden * u[:, 0])
        for k, v in zip(nh.RACE, (1, 2, 4, 5)):
            x[k] = (race == v) * 1.
        y = np.exp(3 + .1 * r.normal(size=n) + .002 * x["age"] + .02 * effect * x["BMI"] + .1 * hidden * x["income"])
        table[c] = {"w": r.uniform(1, 4, n), "x": x, "y": {t: y * (1 + .1 * i) for i, t in enumerate(nh.TESTS)}}
    return table


def test_part_a_runs():
    rows = an.part_a(fake_table(effect=.3, hidden=.5))
    assert len(rows) == len(nh.TESTS) * 3 * 4
    same = [r for r in rows if r["question"] == "same" and r["exposure"] == "BMI"]
    assert all(r["eligible"] and r["miss_raw"] < .3 and abs(r["n_estimate"] / r["n_raw"] - 1) < .02 for r in same)
    names, data = nh.pair(fake_table(.3, .5), "ALT", "BMI")
    a, w = data[2009]
    direct = ols(np.column_stack([a[:, 1:], np.ones(len(a))]), a[:, 0], w)[0]
    assert np.isclose(an.truth(data, [2009], names, "adjusted")["beta"], direct)


def test_robust_variance():
    n = 200_000
    x = rng.normal(size=n); a = np.column_stack([x * x * rng.normal(size=n), x, rng.normal(size=n), rng.normal(size=n)])
    t = an.truth({0: (a, np.ones(n))}, [0], ["y", "x", "age", "sex"], "same")
    assert np.isclose(t["v_robust"], 15, rtol=.1) and np.isclose(t["v"], 3, rtol=.1)          # E x^6 = 15, E x^4 = 3


def test_part_b_null_is_a_null():
    """With an outcome cut off from the exposure, raw data from everyone is wrong about 5% of the time."""
    rows = an.part_b(fake_table(effect=.3, hidden=.6), reps=1000, tests=["ALT"])
    get = lambda q, l, w: np.mean([r["answered"] for r in rows if r["null"] and r["question"] == q and r["level"] == l and r["shared_by"] == w])
    assert abs(get("adjusted", "raw", "all") - .05) < .02 and abs(get("same", "raw", "all") - .05) < .02
    assert abs(get("same", "raw", "significant") - .214) < .05                    # section 4
    assert get("adjusted", "estimate", "all") > get("adjusted", "raw", "all") + .1


def test_small_fit():
    """Agrees with fit when all is well; drops an empty category; gives nan when the exposure is constant."""
    a = rng.normal(size=(3, 30, 5)); a[1, :, 3] = 0; a[2, :, 1] = 1
    cov = sh.moments(a)[2]
    b, v = sh.fit_small(30, cov, [0, 1, 2, 3, 4])
    assert np.allclose([b[0], v[0]], [sh.fit(30, cov[0], [0, 1, 2, 3, 4])[i] for i in (0, 2)])
    assert np.allclose([b[1], v[1]], [sh.fit(30, cov[1], [0, 1, 2, 4])[i] for i in (0, 2)]) and np.isnan(b[2])


def test_wrong_direction_is_missed():
    n, m = sh.missed(np.array([.2, -.2]), 3., .2, 3., 3.)
    assert np.allclose(m, [.10, 1.]) and np.isclose(n[0], n[1])


def test_pilot_draws():
    """Pilot covariance matrices have the right average, and match a direct draw's spread."""
    a, w = rng.normal(size=(300, 3)) @ rng.normal(size=(3, 3)) + 50, rng.uniform(1, 4, 300)
    cov = an.pilots(a, w, 40, np.random.default_rng(3), 20_000)
    assert np.allclose(cov.mean(0), sh.moments(a, w)[2] * 39 / 40, rtol=.03, atol=.03)
    i = np.random.default_rng(4).choice(300, (20_000, 40), p=w / w.sum())
    assert np.isclose(cov[:, 0, 1].std(), sh.moments(a[i])[2][:, 0, 1].std(), rtol=.03)


def test_pilot_repairs():
    """Hidden links bias the published estimate. A pilot moves it back, and does better than the pilot alone."""
    r = [x for x in an.part_a_pilot(fake_table(effect=.3, hidden=.6), reps=500, tests=["ALT"]) if x["eligible"]]
    big = [x for x in r if x["pilot"] == .5]
    assert big and all(x["miss_with_estimate"] < x["miss_alone"] + .02 for x in big)
    assert all(0 <= x["miss_with_estimate"] <= 1 and x["people"] >= 24 for x in r)


def test_publication_bias():
    """Same question, small effect: significant-only sharing overstates it, so the next study is too small. Section 4."""
    rows = an.part_b(fake_table(effect=.05), reps=1000, tests=["ALT"])
    get = lambda w, c: [x[c] for x in rows if not x["null"] and x["question"] == "same" and x["exposure"] == "BMI"
                        and x["level"] == "estimate" and x["shared_by"] == w][0]
    assert get("significant", "miss_next") > get("all", "miss_next") and get("significant", "size_over_need") < 1
    assert 0 < get("all", "not_shared") < 1
    b = [dict(test=t, exposure="x", question=q, null=n, level=l, shared_by=w, eligible=True, answered=.1 if w == "all" else .3,
              miss_next=.15 if w == "all" else .45, size_over_need=.9 if w == "all" else 2.7, not_shared=.7,
              none_shared=.2) for t in range(6) for q in ("same", "adjusted") for n in (True, False)
         for l in ("estimate", "raw", "verdict") for w in ("all", "significant")]
    c = an.publication_bias(b)
    assert len(c) == 12 and all(np.isclose(x["ratio"], 3) for x in c)
    assert np.isclose(an.unheard(b)["same", "real effect", "not_shared"][0], .7)
    assert np.isclose(c[1]["difference_low"], .3) and c[1]["outcome"] == "effects missed next"


def test_decide():
    a = [dict(test=t, question=q, eligible=True, miss_estimate=e, miss_raw=.1) for t in range(8) for q, e in
         (("same", .1), ("adjusted", .4), ("older", .15), ("log", .5))]
    b = [dict(test=t, exposure="x", question="adjusted", null=True, level=l, shared_by=w, answered=v) for t in range(8)
         for l, w, v in (("estimate", "all", .15), ("raw", "all", .05), ("raw", "significant", .2), ("estimate", "significant", .3))]
    p = [dict(test=t, pilot=.1, eligible=True, miss_with_estimate=.15) for t in range(8)]
    v = an.decide(a, b, p)[0]
    assert v == {"H1": "supported", "H2 older": "supported", "H2 log": "contradicted", "H3": "supported", "H4": "supported",
                 "H5": "supported", "H6": "untestable"}
    small = lambda t, few: [dict(test=t, exposure="x", question="same", null=False, level="estimate", shared_by=w, answered=.5,
                                 eligible=True, miss_next=m, size_over_need=1.) for w, m in (("all", .1), ("significant", few))]
    for few, verdict in ((lambda t: .30, "supported"), (lambda t: .15, "contradicted"), (lambda t: .1 + .025 * t, "inconclusive")):
        assert an.decide(a, b + [r for t in range(8) for r in small(t, few(t))], p)[0]["H6"] == verdict
    broken = [x | dict(answered=.15) if (x["level"], x["shared_by"]) == ("raw", "all") else x for x in b]
    assert an.decide(a, broken, p)[0]["H3"] == "described only"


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
    with tempfile.TemporaryDirectory() as folder:
        n = 7
        for c in nh.CYCLES:
            demo, lab, bmx, smq = nh.files(c)
            s = np.arange(1, n + 1.)
            write_xpt(f"{folder}/{demo}.xpt", dict(SEQN=s, RIDAGEYR=[19, 30, 40, 80, 50, 60, 70], RIAGENDR=[1, 2, 2, 1, 1, 2, 1],
                      RIDRETH1=[1, 1, 3, 4, 4, 2, 5], DMDEDUC2=[1, 3, 9, 4, 5, 2, 4], INDFMPIR=[1, 2.5, 3, 5, np.nan, .5, 4.99],
                      WTMEC2YR=[1e4] * 7, RIDEXPRG=[np.nan, 1, 2, np.nan, np.nan, np.nan, np.nan]))
            write_xpt(f"{folder}/{bmx}.xpt", dict(SEQN=s[::-1], BMXBMI=[31.5, 30, 29, 28, 27, 26, 25]))
            write_xpt(f"{folder}/{smq}.xpt", dict(SEQN=s, SMQ020=[1, 1, 2, 1, 1, 1, 9], SMQ040=[1, 1, np.nan, 3, 2, 3, np.nan]))
            v = {(x.replace("LBX", "LBD") if c == 2001 and x in nh.RENAMED_2001 else x): [1.] * 7 for x in nh.TESTS.values()}
            write_xpt(f"{folder}/{lab}.xpt", dict(SEQN=s, **v))
        t = nh.load(folder)
        x = t[1999]["x"]
        assert x["age"].tolist() == [40, 50, 60, 70]                              # 19, 80 and pregnant left out
        assert np.allclose(x["BMI"], [27, 29, 30, 31.5]) and np.isnan(x["income"][1])
        assert x["smoking"][:3].tolist() == [0, 1, 0] and np.isnan(x["smoking"][3]) and np.isnan(x["above_hs"][0])
        assert np.isclose(t[1999]["y"]["creatinine"][0], 1.16) and np.isclose(t[2005]["y"]["creatinine"][0], .962)
        assert t[2001]["y"]["creatinine"][0] == 1 and nh.pair(t, "ALT", "BMI")[1][1999][0].shape == (1, 12)


if __name__ == "__main__":
    for name, f in list(globals().items()):
        if name.startswith("test_"):
            f(); print("ok", name)
