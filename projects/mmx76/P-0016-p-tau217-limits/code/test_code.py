"""Tests on made-up data. No real file is needed. Written by AI (Claude).   python3 test_code.py"""
import os
import subprocess
import sys
import tempfile
from fractions import Fraction
from math import ceil

import numpy as np
import pandas as pd
from scipy.stats import binomtest

import limits as L
import load
import run

rng = np.random.default_rng(1)


def test_rank():
    for n in range(1, 2000):
        assert L.rank(n) == min(ceil(Fraction(19, 20) * (n + 1)), n)
    assert L.updated(range(1, 21)) == 20 and L.updated(range(1, 40)) == 38 and L.updated(range(1, 101)) == 96


def test_flagged():
    assert list(L.flagged([.62, .63, .64], L.ALZPATH)) == [False, False, True]
    assert list(L.flagged([.324, .325, .326], L.LUMIPULSE)) == [False, True, True]
    assert list(L.healthy_limit([60, 69.9, 70, 80, 81])) == [.36, .36, .51, .51, .93]


def test_interval_and_verdict():
    for x, n in ((0, 49), (7, 49), (10, 394), (31, 394), (194, 194)):
        c = binomtest(x, n).proportion_ci(.975, "exact")
        assert np.allclose(L.exact(x, n), (c.low, c.high))
    assert L.region(394) == (10, 31) and L.region(194) == (3, 18) and L.region(49) == (None, 7)
    assert L.verdict(10, 394, .2) == "flags too few" and L.verdict(11, 394, .2) == "no difference from 5% shown"
    assert L.verdict(31, 394, .2).endswith("could explain") and L.verdict(120, 394, .2).startswith("flags too many")


def test_allowance():
    assert np.isclose(L.allowance([60]), .158 + .05 * .842) and np.isclose(L.allowance([40, 90]), (.104 + .38) / 2 + .05 * (1 - .242))


def test_missing_age():
    try:
        L.allowance([60, np.nan])
    except ValueError:
        return
    raise AssertionError


def test_orders_against_theory():
    """The average share of new healthy people flagged is (n + 1 - k) / (n + 1), whatever the distribution."""
    y, p = np.exp(rng.normal(size=300)), np.exp(rng.normal(1, 1, 200))
    o = L.orders(y, p, (20, 100), 4000, rng)
    assert abs(o[20][:, 1].mean() - 1 / 21) < .004 and abs(o[100][:, 1].mean() - 5 / 101) < .003
    u = o[100][0, 0]
    assert u in y and np.isclose(o[100][0, 2], (p > u).mean())


def test_mixed_and_cost():
    y, p = rng.normal(size=200), rng.normal(3, 1, 200)
    m = L.mixed(y, p, 50, .2, 500, rng)
    assert m[:, 0].mean() < m[:, 1].mean() and np.allclose(*L.mixed(y, p, 50, 0, 50, rng).T)
    d, lo, hi = L.cost(y, p, (10., False), 300, rng)            # a published limit nobody passes
    assert lo < d < hi and np.isclose(d, (p > L.updated(y)).mean())


def made_up(d):
    """Files with the layout of the real ones and made-up values."""
    n = 394 + 381
    dem = np.r_[np.zeros(394, int), np.ones(381, int)]
    pd.DataFrame(dict(P01ALTER=rng.integers(50, 76, n), ptau217=np.exp(rng.normal(-1.4, .6, n)), i_dem=dem,
                      i_dem_alz=np.r_[np.zeros(394, int), np.ones(121, int), np.zeros(260, int)])).to_excel(f"{d}/e.xlsx", index=False)
    size = dict(CU=49, aMCI=29, AD=38, LBD=22, VaD=7)
    with pd.ExcelWriter(f"{d}/r.xlsx") as w:
        pd.DataFrame({g: pd.Series(np.exp(rng.normal(-1.4, .6, k))) for g, k in size.items()}).to_excel(w, sheet_name="Figure 2c")
        ages = pd.DataFrame({i: pd.Series(rng.uniform(62, 86, k)) for i, k in enumerate(size.values())}).astype(object)
        pd.concat([pd.DataFrame([["Age"] + [None] * 4, list(size)]), ages]).to_excel(w, sheet_name="Table 1", index=False, header=False)
    g = np.repeat(["CN", "AD", "FTD"], [194, 196, 80])
    s = rng.normal(size=len(g))
    pd.DataFrame({"GAP_corrected_M1": s, "clinical_diagnosis": g, "p-tau217": np.exp(rng.normal(-2, .5, len(g)))}).to_excel(f"{d}/p.xlsx")
    o = rng.permutation(len(g))
    pd.DataFrame({"GAP_corrected_M1": s[o], "clinical_diagnosis": g[o], "demo_age": rng.integers(40, 83, len(g))}).to_excel(f"{d}/c.xlsx")


def test_whole_run():
    with tempfile.TemporaryDirectory() as d:
        made_up(d)
        h, p, age = load.rio(f"{d}/r.xlsx")
        assert (len(h), len(p), len(age)) == (49, 38, 49) and age.min() > 60
        h, p = load.latin_america(f"{d}/p.xlsx", f"{d}/c.xlsx")
        raw = pd.read_excel(f"{d}/p.xlsx"); assert np.allclose(np.sort(h.y), np.sort(raw[raw.clinical_diagnosis == "CN"]["p-tau217"]))
        cmd = [sys.executable, "run.py", "--esther", f"{d}/e.xlsx", "--rio", f"{d}/r.xlsx", "--plasma", f"{d}/p.xlsx", "--covariates", f"{d}/c.xlsx", "--out", f"{d}/t"]
        assert "Merge the pre-registration first" in subprocess.run(cmd, capture_output=True, text=True).stderr
        assert "isn't the one the plan names" in subprocess.run(cmd + ["--plan-merged"], capture_output=True, text=True).stderr
        r = subprocess.run(cmd + ["--plan-merged", "--reps", "50", "--made-up"], capture_output=True, text=True)
        assert r.returncode == 0, r.stderr
        t = pd.read_csv(f"{d}/t/main.tsv", sep="\t")
        assert list(t["healthy"]) == [394, 194, 49] and list(t["patients"]) == [121, 196, 38] and t.verdict[2] == "too few people to test"
        e = load.esther(f"{d}/e.xlsx")[0]
        assert t.flagged[0] == (e.y > .63).sum() and np.isclose(t.updated[0], np.sort(e.y)[375], rtol=1e-4)
        b = pd.read_csv(f"{d}/t/by_age.tsv", sep="\t"); b = b[(b["sample"] == "ESTHER") & (b.age == "65 and over")]
        old, top = e[e.age >= 65], np.sort(e.y)[375]
        assert np.allclose(b.share, [(old.y > .63).mean(), (old.y > top).mean()], rtol=1e-4) and list(b.healthy) == [len(old)] * 2
        o = pd.read_csv(f"{d}/t/other_limits.tsv", sep="\t"); o = o[o["sample"] == "ESTHER"].set_index("limit").share
        s = e[e.age >= 60]
        assert np.isclose(o["0.920"], (e.y > .92).mean(), rtol=1e-4)
        assert np.isclose(o.iloc[-1], (s.y > np.where(s.age < 70, .36, .51)).mean(), rtol=1e-4)
        u = pd.read_csv(f"{d}/t/unrecognized_patients.tsv", sep="\t"); assert list(u.local) == [50, 100]
        assert sorted(os.listdir(f"{d}/t")) == ["by_age.tsv", "by_local_people.tsv", "main.tsv", "other_limits.tsv", "unrecognized_patients.tsv"]


if __name__ == "__main__":
    for k, f in list(globals().items()):
        if k.startswith("test_"):
            f(); print("ok", k)
