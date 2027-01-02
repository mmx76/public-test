"""Checks of the code on made-up data. Usage: python -m pytest test_code.py"""
import csv
import hashlib
import pathlib
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(pathlib.Path(__file__).parent / "simulated"))
import analyze as A
import checks as C
import install_check as I
import run_tool
import scans
from make_ratings import COUNTS, ratings, scores


def test_bet_matches_a_plain_loop_and_its_error_rates():
    rng = np.random.default_rng(1)
    for pp in (C.MISSED, C.FLAGGED):
        x = (rng.random((20000, 300)) < pp[0]).astype(int); calls, end = C.end_points(x, *pp); s, c = C.law(pp[0], 300, *pp)
        for row, a, b in zip(x[:200], calls, end):
            m, want = 1., ("unclear", 0)
            for i, v in enumerate(row):
                m *= pp[1] / pp[0] if v else (1 - pp[1]) / (1 - pp[0])
                if C.call(m) != "unclear": want = (C.call(m), i + 1); break
            assert want == (a, b)
        assert abs((calls == "short").mean() - s.sum()) < .006 and abs((calls == "close").mean() - c.sum()) < .01
        assert s.sum() <= .05 and C.law(pp[1], 3000, *pp)[1].sum() <= .05
        for n in (129, 400): assert C.whole(pp[0], n, *pp)["short"] <= .05 and C.whole(pp[1], n, *pp)["close"] <= .05


def test_choice_of_scans(tmp_path):
    ratings(np.random.default_rng(2), tmp_path / "r.tsv"); s, counts = scans.choose(tmp_path / "r.tsv")
    assert counts == COUNTS and s.qc_determination.value_counts().to_dict() == {"Pass": 400, "Artifact": 200, "Fail": 129} and s.participant_id.is_unique
    assert s.equals(scans.choose(tmp_path / "r.tsv")[0]) and not set(s.participant_id) & {f"MADEUP{i:05d}" for i in range(2330, 2336)}


@pytest.mark.parametrize("missed,verdict", [(.05, "supported"), (.35, "contradicted")])
def test_whole_run_can_go_both_ways(tmp_path, missed, verdict):
    rng = np.random.default_rng(3); ratings(rng, tmp_path / "r.tsv"); s, counts = scans.choose(tmp_path / "r.tsv"); p = scores(rng, s, missed)
    r = A.run(s, p, counts, orders=300); bad = s.qc_determination == "Fail"
    assert r["h1"]["verdict"] == verdict and r["h1"]["errors"] == int((p.share_flagged[bad] <= .5).sum()) and r["h1"]["scans"] == 129
    assert r["good_scans_flagged"]["call"] == "close" and sum(v["scans"] for v in r["missed_by_site"].values()) == 129
    with pytest.raises(AssertionError): A.run(s, p.iloc[1:], counts, orders=10)
    bad = bad.to_numpy(); q = p.copy(); q.loc[bad, "share_flagged"] = np.nan
    with pytest.raises(AssertionError): A.run(s, q, counts, orders=10)
    q = p.copy(); i = np.flatnonzero(bad)[:3]; q.loc[i, "share_flagged"] = np.nan; h = A.run(s, q, counts, orders=10)["h1"]   # no answer is a miss
    assert h["errors"] == int((p.share_flagged[np.setdiff1d(np.flatnonzero(bad), i)] <= .5).sum()) + 3


def test_number_of_scans_rated():
    e = np.zeros(129, int); r = A.replay(e, 2330, *C.MISSED, orders=4000)          # never wrong: the bet always ends at the 26th bad scan
    assert r["calls"]["close"] == 1 and abs(r["scans_rated_mean"] - 26 * 2331 / 130) < 6 and r["scans_people_rate_in_all_mean"] == r["scans_rated_mean"]
    r = A.replay(np.ones(129, int), 2330, *C.MISSED, orders=100); assert r["calls"]["short"] == 1 and r["scans_people_rate_in_all_mean"] == 2330


def test_running_the_app(tmp_path):
    app = tmp_path / "app"; app.mkdir(); img = tmp_path / "x.nii.gz"; img.write_bytes(b"made up")
    (app / "fake.py").write_text("import sys,pathlib,glob\nassert all('-' not in pathlib.Path(s).name[4:] for s in glob.glob(sys.argv[1]+'/sub-*'))\nf=list(pathlib.Path(sys.argv[1]).rglob('*_T1w.nii.gz'))\nassert len(f)==1\n"
                                 "o=pathlib.Path(sys.argv[2])/'sub'/'ses';o.mkdir(parents=True)\n(o/'tot_df.csv').write_text('subid,proba,x_proba,y_proba,z_proba\\na,0.73,0.7,0.8,0.6\\n')\n")
    rows = [dict(id=f"UM-1-{i}", url=img.as_uri(), md5=hashlib.md5(b"made up").hexdigest()) for i in range(2)]
    with open(tmp_path / "f.csv", "w", newline="") as g: w = csv.DictWriter(g, rows[0]); w.writeheader(); w.writerows(rows)
    for _ in range(2): run_tool.main(tmp_path / "f.csv", app, "w", tmp_path / "s.csv", command=(sys.executable, "fake.py"))
    s = pd.read_csv(tmp_path / "s.csv"); assert list(s.id) == ["UM-1-0", "UM-1-1"] and s.iloc[0, 1:].tolist() == [.73, .7, .8, .6]
    run_tool.main(tmp_path / "f.csv", app, "w", tmp_path / "n.csv", command=(sys.executable, "-c", "pass")); assert pd.read_csv(tmp_path / "n.csv").share_flagged.isna().all()
    run_tool.main(tmp_path / "f.csv", app, "w", tmp_path / "n.csv", command=(sys.executable, "fake.py")); assert pd.read_csv(tmp_path / "n.csv").equals(s)
    with pytest.raises(ValueError): run_tool.read_one({**rows[0], "md5": "0"}, app, "w", tmp_path / "log")


def test_install_check():
    rng = np.random.default_rng(4); d = pd.DataFrame(dict(subid=[f"X-005{i:04d}" for i in range(200)] + [f"Y-002{i:04d}" for i in range(50)], proba=rng.random(250) * 100))
    c = I.choose(d); assert len(c) == 20 and (c.proba > 50).sum() == 10 and c.id.str.contains("-005").all()
    s = pd.DataFrame(dict(id=c.id, share_flagged=0., x=c.proba / 100 + .03, y=c.proba / 100, z=c.proba / 100)); assert I.compare(c, s)["passed"]
    s.loc[s.index[:3], "x"] += .06; assert not I.compare(c, s)["passed"] and not I.compare(c, s.iloc[1:])["passed"]
