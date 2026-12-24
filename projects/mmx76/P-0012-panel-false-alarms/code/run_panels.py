"""Every method at every site, with 39 local people and the other sizes. Written by AI (Claude). See ../PREREGISTRATION.md, sections 3 to 6. Resumable.
    python3 run_panels.py brain|blood private_dir out_dir [workers] [draws]      out_dir gets one file per site and size, with rates only."""
import os, pickle, sys, time
import numpy as np
from multiprocessing import Pool
import panel as P, panels as Q                          # P-0012, locked
import batch as B
from site_bct import Chart

STRICT = 1 + .005 * np.arange(121)                      # the steps of the fair comparison in H2
TAILS = (.05, .01, .0026, .00025); SEED = 20261223; NEW = 20; CHUNK = 20
DATA = {}


def data(folder, panel, fam):
    k = (folder, panel, fam)
    if k not in DATA: DATA[k] = pickle.load(open(f"{folder}/{panel}.{fam}.pkl", "rb"))
    return DATA[k]


def several(D, d, ks, cuts, c_shared, g, size=3.):
    """k tests pushed at once in each new person, chosen and signed at random. For each method: share of pushed tests caught, share of flags that are false, any false flag."""
    out = {}
    for k in ks:
        n, m = D.y.shape[2], D.y.shape[3]; H = np.zeros((n, m), bool); np.put_along_axis(H, np.argsort(g.random((n, m)), 1)[:, :k], True, 1)
        kind = np.where(H, np.where(g.random((n, m)) < .5, D.kinds.index(-size), D.kinds.index(size)), 0); p, zn, zl = D.mixed(d, kind)
        f = dict(usual=p < P.ALPHA, bonferroni=P.bonferroni(p), bh=P.benjamini_hochberg(p), shared=p <= c_shared, conformal=P.conformal(zn, zl)) | {a: p <= 2 * P.ndtr(-c) for a, c in cuts.items()}
        for a, v in f.items(): out[k, a] = (v[H].mean(), ((v & ~H).sum(1) / np.maximum(v.sum(1), 1)).mean(), (v & ~H).any(1).mean())
    return out


def one(job):
    folder, panel, fam, i, n, draws, dst = job
    if os.path.exists(dst): return dst, 0.
    t = time.time(); np.seterr(all="ignore"); X = data(folder, panel, fam); s = X["sites"][i]; r = X["ref"][s["part"]]; m = len(X["tests"]); main = n == 39 and fam == "BCT"
    c = Chart(s["y"], s["par"], s["sd"], fam, s["half"]); w = s["weight"]; local, new = B.picks(len(c.x), n, draws, NEW, [SEED, i, n], w)
    pushes = () if fam == "GG" else (2., 3., 4.) if main else (3.,); full = [np.arange(m)]; cut = [P.ALPHA / r["effective"]]; refs = [P.Reference(r["R"], seed=i)] if fam == "BCT" else None
    ks = sorted({1, 3, max(int(round(.1 * m)), 1)}); g = np.random.default_rng([SEED, i, n, 1]); rows, units = [], {}
    if main and panel == "blood": six = [x for y in Q.related_sets(r["R"], 6) for x in y]; six_cut = [P.ALPHA / P.effective_tests(r["R"][np.ix_(S, S)], draws=100_000) for S in six]
    for a in range(0, draws, CHUNK):
        lo, ne = local[a:a + CHUNK], new[a:a + CHUNK]; D = B.Draws(c, lo, ne, pushes, leave_out=fam == "BCT")
        for d in range(len(lo)):
            adj = D.one(d); al, ca = Q.one_draw(adj, ne[d], lo[d], full, cut, sizes=pushes, strict=STRICT, refs=refs); p = adj.p(None, None, None); low = p.min(1)
            e = dict(alarm={k: v[0].mean(-1) for k, v in al.items()}, catch={k: v[0] for k, v in ca.items()}, tails=[(p <= x).mean() for x in TAILS], people=len(low), quick={k: (low <= P.ALPHA / v).mean() for k, v in r["quick"].items()})
            if w is not None:
                for q, f in zip(ne[d], al["usual"][0]): u = units.setdefault((int(s["stratum"][q]), int(s["unit"][q])), [0, 0]); u[0] += int(f); u[1] += 1
            if main:
                own = D.left[d]; e["several"] = several(D, d, ks, dict(zip(Q.MIDDLE, (P.nudged_correlations(refs[0], own), P.nudged_scores(refs[0], own)))), cut[0], g)
                for side in (1, -1): x = Q.one_draw(D.one(d, side), ne[d], lo[d], full, [float(P.ndtr(-r["one_side"]))], sizes=(3.,)); e["side", side] = ({k: np.ravel(v[0].mean(-1))[0] for k, v in x[0].items()}, {k[1]: np.ravel(v[0])[0] for k, v in x[1].items()})
                if panel == "blood": x = Q.one_draw(adj, ne[d], lo[d], six, six_cut); e["six"] = {k: np.array([np.ravel(u)[0] for u in x[1][3., k]]) for k in ("bonferroni", "conformal", "shared")}
            rows.append(e)
        del D
    out = dict(panel=panel, fam=fam, site=s["name"], group=s["group"], people=len(c.x), local=n, rows=rows, units=units)
    if main and panel == "blood": out["six_share"] = [P.ALPHA / x / 6 for x in six_cut]
    pickle.dump(out, open(dst + ".tmp", "wb")); os.replace(dst + ".tmp", dst); return dst, time.time() - t


def jobs(folder, panel, out, draws):
    for n in (39, 19, 59, 79):
        X = data(folder, panel, "BCT"); size = [len(s["ids"]) for s in X["sites"]]
        for i in Q.sites_for(size, n): yield folder, panel, "BCT", int(i), n, draws, f"{out}/{panel}.BCT.{n}.{i}.pkl"
        if n == 39:
            for i in Q.sites_for(size, n): yield folder, panel, "GG", int(i), n, draws, f"{out}/{panel}.GG.{n}.{i}.pkl"


if __name__ == "__main__":
    panel, folder, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True); draws = int(sys.argv[5]) if len(sys.argv) > 5 else dict(blood=200, brain=100)[panel]; J = list(jobs(folder, panel, out, draws))
    with Pool(int(sys.argv[4]) if len(sys.argv) > 4 else 4) as pool:
        for k, (f, t) in enumerate(pool.imap_unordered(one, J), 1): print(k, "/", len(J), os.path.basename(f), f"{t:.0f} s", flush=True)
