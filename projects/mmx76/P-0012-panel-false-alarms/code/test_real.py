"""Tests of the scripts that read the real files, on made-up numbers. Written by AI (Claude).   P0008=<P-0008 code folder> python3 test_real.py"""
import os, sys
import numpy as np, pandas as pd
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.environ.get("P0008", "../../P-0008-calibrate-brain-chart/code")]
import batch as B, load_blood as L, panel as P, panel_data as PD, panels as Q, simulate as S, test_code as T
from site_bct import Chart


def test_batch_equals_the_locked_code():
    """run_site of the locked code and the faster version give the same rates for every method, push and step."""
    g = np.random.default_rng(5); y, par, sd = T.made_up_site(g, 90, 6, S.equal(6, .5)); y = np.round(y, 1)
    for fam in ("BCT", "GG"):
        q = par if fam == "BCT" else [p[:3] for p in par]; c = Chart(y, q, sd, fam, half=.05); sets = [np.arange(6), np.array([0, 2, 4])]; shared = [.05 / 5, .05 / 3]
        refs = lambda: [P.Reference(S.equal(len(s), .5)) for s in sets]; w = g.gamma(1., size=90) if fam == "GG" else None
        a, k, _ = Q.run_site(c, sets, shared, n=19, draws=4, new=20, seed=3, refs=refs(), sizes=(2., 3.), strict=(1, 1.1), weight=w)
        lo, ne = B.picks(90, 19, 4, 20, 3, w); D = B.Draws(c, lo, ne, (2., 3.)); r = refs(); out = [Q.one_draw(D.one(d), ne[d], lo[d], sets, shared, refs=r, sizes=(2., 3.), strict=(1, 1.1)) for d in range(4)]
        for m in a: assert np.allclose(a[m], np.mean([o[0][m].mean(-1) for o in out], 0)), m
        for m in k: assert np.allclose(k[m], np.mean([o[1][m] for o in out], 0)), m
        x = c.x[ne[1]].copy(); kind = np.zeros((20, 6), int); kind[:, 2] = D.kinds.index(3.); kind[:5, 4] = D.kinds.index(-2.); x[:, 2] = c.pushed(ne[1], 3.)[:, 2]; x[:5, 4] = c.pushed(ne[1], -2.)[:5, 4]
        p, zn, zl = D.mixed(1, kind); z = c.z(x, ne[1], lo[1]); assert np.allclose(p, c.p(x, ne[1], lo[1])) and np.allclose(zn, z[0]) and np.allclose(zl, z[1])


def test_one_side():
    """High and low side p-values add up to the two-sided one, and a push up is only seen on the high side."""
    g = np.random.default_rng(6); y, par, sd = T.made_up_site(g, 60, 4, np.eye(4)); c = Chart(y, par, sd, "BCT"); lo, ne = B.picks(60, 39, 2, 20, 1); D = B.Draws(c, lo, ne, (3.,))
    u, l, t = (D.one(0, s).p(None, None, None) for s in (1, -1, 0)); assert np.allclose(np.minimum(1, 2 * np.minimum(u, l)), t)
    for s in (1, -1):
        a, k = Q.one_draw(D.one(0, s), ne[0], lo[0], [np.arange(4)], [.0125], sizes=(3.,)); y3 = c.pushed(ne[0], 3. * s); i = D.kinds.index(3. * s)
        assert np.allclose(y3, D.y[i, 0]) and np.isclose(np.ravel(k[3., "bonferroni"])[0], ((D.up if s > 0 else D.lo)[i, 0] <= .0125).mean()) and np.ravel(k[3., "bonferroni"])[0] > .3


def test_recording_step_and_zeros():
    assert L.recording_step([.1, .2, .3, .34, .4, .5, .7]) == .1 and L.recording_step([4, 5, 6, 9]) == 1
    d = pd.DataFrame(dict(SEQN=[1., 2, 3, 4], RIDAGEYR=[20., 30, 40, 50], RIAGENDR=[1, 2, 1, 2], SDMVSTRA=[1, 1, 2, 2], SDMVPSU=[1, 2, 1, 2], W=[1., 3, 0, 2], a=[0., .1, .2, .3], b=[1., 2, 3, np.nan]))
    x, step, zeros = L.panel(d, dict(A="a", B="b"), "W"); assert list(x.id) == [1, 2] and np.allclose(x.w, [.5, 1.5]) and np.allclose(x.A, [.05, .1]) and zeros == dict(A=1, B=0)


def test_typical_difference():
    g = np.random.default_rng(7); rows = []
    for t in range(400):
        a, b = g.normal(0, .3, 3), g.normal(0, .08, 3)
        for r in range(3): rows.append(dict(test=t, round=r, location=(a[r] - a.mean()) * .2, scale=b[r] - b.mean(), sigma=.2))
    a, b = PD.typical_difference(pd.DataFrame(rows)); assert abs(a - .3) < .02 and abs(b - .08) < .006


def test_weighted_correlation():
    g = np.random.default_rng(8); z = g.standard_normal((200, 3)); w = g.integers(1, 5, 200); assert np.allclose(PD.weighted_correlation(z, w), np.corrcoef(np.repeat(z, w, 0).T))


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"): f(); print("ok", n, flush=True)
