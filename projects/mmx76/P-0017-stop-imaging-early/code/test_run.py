"""Checks of the scripts that read real files, on made-up people. Usage: python3 test_run.py [h1 h2 tables ...] (all, if none is named)"""
import os, sys, tempfile
import numpy as np, pandas as pd
import run_p0017 as R, made_up, tables, measure
from everyscan import design, ending, wrong, decide, paths, D_MIN
from simulate import h1 as plan_h1, h1_caught, world, WORLDS

TMP = tempfile.mkdtemp()


def fake(name="steady, medium effects", seed=5):
    f = f"{TMP}/{seed}.npz"; made_up.table(name, seed, f); return f


def test_drawn_studies_are_what_the_plan_says():
    pan, a, _ = R.load(fake()); r = np.random.default_rng(1)
    for data, name in R.large(pan, a):
        for w in (None, R.boot_weights(data["site"], r, name == "autism")):
            i, X, Y = R.studies(data, name, 128, 20, r, w); g = data["contrasts"][name][0]
            assert i.shape == (20, 128) and (g[i].sum(1) == 64).all() and all(len(set(k)) == 128 for k in i)
            assert w is None or (w[i] > 0).all()
    i, _, _ = R.studies(a, "autism", 128, 20, r); assert max(len(np.unique(a["site"][k])) for k in i) < 12


def test_h1_agrees_with_the_plans_simulation_code():
    # the plan's code and this one, on the same made-up people (head size left at zero, so the models are the same)
    rng = np.random.default_rng(9); p, A, _ = world(rng); u, c, W = plan_h1(p, A, rng, 300)
    old = dict(Y=p["Y"], site=p["site"], contrasts={"older or younger": (p["old"], p["male"][:, None] * 1.), "men or women": (p["male"], p["age"][:, None])})
    b = dict(Y=A["Y"], site=A["site"], group=A["aut"], contrasts={"autism": (A["aut"], A["cov"])}); r = R.h1(old, b, 300)
    assert np.allclose([v["d"] for v in r.values()], W) and abs(R.caught(r, "every scan") - h1_caught(c, W)) < .03


def test_real_order_studies_are_dealt_in_order():
    pan, a, small = R.load(fake()); S = R.real_studies(pan, small); assert len(S) == 25
    assert np.allclose(S[2][1], pan["Y"][1::9]) and (np.diff(pan["day"]) > 0).all()
    n, w = R.h2real(pan, small, 5); assert w.shape == (25, 2, 6) and (w >= 0).all() and (w <= 1).all()
    p, d = ending(S[0][1], S[0][2]); c = decide(paths(S[0][1][None], S[0][2][None]))["every scan"][0][0]
    assert np.isclose(w[0, 0, 0], wrong(c, p, d).mean())


def test_site_by_site_finds_sites_that_disagree():
    f = lambda w, s: np.mean([v[0] - v[2] for v in R.h2sites(*R.load(fake(w, s))[:2], 25, 8).values()])
    assert f("sites differ a lot", 4) > .06 and abs(f("steady, medium effects", 2)) < .03


def test_bootstrap_adds_no_wrong_calls_of_its_own():
    pan, a, _ = R.load(fake("steady, medium effects", 2)); x = [np.mean([v[0] - v[2] for v in R.h2sites(pan, a, 8, 5, b).values()]) for b in range(8)]
    assert abs(np.mean(x)) < .02


def test_restart_gives_the_same_line():
    pan, a, _ = R.load(fake()); x, y = (R.caught(R.h1(pan, a, 10, 7), "every scan") for _ in range(2)); assert x == y


def test_outliers_are_found_within_site():
    r = np.random.default_rng(0); y = r.standard_normal((200, 10)); s = np.repeat([0, 1], 100); y[s == 1] += 50; y[3, 2] = 9; y[150, 4] = 60
    assert list(np.flatnonzero(tables.outlier(y, s))) == [3, 150]


def test_tables_from_made_up_files():
    r = np.random.default_rng(0); d = f"{TMP}/t"; os.makedirs(f"{d}/vol", exist_ok=True); os.makedirs(f"{d}/ds003653", exist_ok=True); n = 90
    ids = [f"sub-{i:03d}" for i in range(n)]; key = [f"ds003653__{i}" for i in ids]
    v = {"subject": key, "total intracranial": 1.5e6 + 1e5 * r.standard_normal(n)}
    for s in tables.SYNTHSEG.values():
        for h in ("left", "right"):
            v[f"{h} {s}"] = 1000 + 50 * r.standard_normal(n)
    v.update({f"ctx-{h}-r{j}": np.ones(n) for h in ("lh", "rh") for j in range(34)}); v = pd.DataFrame(v); q = pd.DataFrame({"subject": key, "a": .8, "b": .9}); q.loc[4, "b"] = .64; v.loc[7, "left caudate"] = 9000
    v[:50].to_csv(f"{d}/vol/vol_1.csv", index=False); v[50:].to_csv(f"{d}/vol/vol_2.csv", index=False); q.to_csv(f"{d}/vol/qc_1.csv", index=False)
    pd.DataFrame(dict(participant_id=ids, age=30, sex="F", group=["UD"] * 40 + ["HC"] * 49 + ["HCconvertedMDD"])).to_csv(f"{d}/ds003653/participants.tsv", sep="\t", index=False)
    scans = pd.DataFrame(dict(dataset="ds003653", person=ids, file=ids, arrival=[f"2020-01-01T{23 - i // 4:02d}:00:00" for i in range(n)], first_time="")); S, ctx = tables.synthseg(f"{d}/vol")
    log = []; o = tables.openneuro("ds003653", scans, S, ctx, d, log)
    assert len(o) == n - 3 and not {"sub-004", "sub-007", "sub-089"} & set(o.index) and o.arrival.is_monotonic_increasing and o.group.sum() == 38
    assert np.isclose(o.hippocampus["sub-000"], v["left hippocampus"][0] + v["right hippocampus"][0]) and np.isclose(o["lateral ventricle"]["sub-000"], np.log(v["left lateral ventricle"][0] + v["right lateral ventricle"][0]))


def test_finished_scans_are_skipped():
    d = f"{TMP}/m"; os.makedirs(d, exist_ok=True)
    for f in ("vol_ds1__sub-1", "qc_ds1__sub-1", "vol_ds1__sub-2", "tmp_vol_ds1__sub-3", "qc_ds1__sub-3"):       # only the first has both files
        open(f"{d}/{f}.csv", "w").write("subject,x\n")
    assert measure.finished(d) == {"ds1__sub-1"}


def test_processor_types_enter_the_model():
    f = fake(); (p, a, s), (q, _, r) = R.load(f), R.load(f, machine=True); z = np.load(f)
    c, m = p["contrasts"]["men or women"][1], q["contrasts"]["men or women"][1]; assert m.shape[1] == c.shape[1] + 2 and np.array_equal(m[:, -2:], np.column_stack([z["pan/fast"], z["pan/third"]]))
    for k in s:                                                                                                  # a type that nobody has is left out
        assert r[k]["cov"].shape[1] == s[k]["cov"].shape[1] + 1
    g, cov = q["contrasts"]["men or women"]; i, X, Y = R.studies(q, "men or women", 128, 40, np.random.default_rng(1))
    one = next(k for k in i if z["pan/third"][k].sum() == 0); assert np.isfinite(ending(Y[one], X[one])[0]).all()   # a study without the third type still gives estimates


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_") and (len(sys.argv) < 2 or any(w in k for w in sys.argv[1:])):
            f(); print("ok", k, flush=True)
