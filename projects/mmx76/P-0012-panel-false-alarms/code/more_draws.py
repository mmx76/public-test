"""Two checks on the blood panel added after the second calculation (see ../AMENDMENT-2026-12-23-checks.md). Exploratory. Written by AI (Claude).
    python3 more_draws.py blood_private_dir out_dir many|as_recorded [draws a round]
many: H1 and H2's measure with more draws. as_recorded: the same with a recorded value taken as it stands."""
import os, pickle, sys
import numpy as np
from multiprocessing import Pool
import panel as P, panels as Q, batch as B, run_panels as RP
from site_bct import Chart


def part(a):
    folder, i, kind, k, draws, dst = a
    if os.path.exists(dst): return i, pickle.load(open(dst, "rb"))
    np.seterr(all="ignore"); X = RP.data(folder, "blood", "BCT"); s = X["sites"][i]; r = X["ref"][s["part"]]; m = len(X["tests"]); c = Chart(s["y"], s["par"], s["sd"], "BCT", s["half"] * (kind == "many"))
    lo, ne = B.picks(len(c.x), 39, draws, RP.NEW, [RP.SEED, i, 39, 1000 + k], s["weight"]); out = []
    for d0 in range(0, draws, RP.CHUNK):
        D = B.Draws(c, lo[d0:d0 + RP.CHUNK], ne[d0:d0 + RP.CHUNK], (3.,), leave_out=False)
        for d in range(D.local.shape[0]):
            al, ca = Q.one_draw(D.one(d), ne[d0 + d], lo[d0 + d], [np.arange(m)], [P.ALPHA / r["effective"]], sizes=(3.,), strict=RP.STRICT)
            out.append(np.concatenate([[al["usual"][0].mean(), al["bonferroni"][0].mean(), al["bh"][0].mean()], al["shared"][0].mean(-1), al["conformal"][0].mean(-1), ca[3., "shared"][0], ca[3., "conformal"][0], np.ravel(ca[3., "bonferroni"][0])]))
    out = np.array(out); pickle.dump(out, open(dst + ".tmp", "wb")); os.replace(dst + ".tmp", dst); return i, out


def summary(rows):
    """rows: one table of draws per round. Rates averaged over rounds, and H2's difference after the fair comparison."""
    K = len(RP.STRICT); v = np.array([r.mean(0) for r in rows]); a = v.mean(0); sh, co = a[3:3 + K], a[3 + K:3 + 2 * K]; i, j = int((sh <= P.ALPHA + 1e-12).argmax()), int((co <= P.ALPHA + 1e-12).argmax())
    d = v[:, 3 + 2 * K + i] - v[:, 3 + 3 * K + j]; return dict(any_ordinary_flag=a[0], bonferroni=a[1], bh=a[2], borrowed=sh[0], conformal=co[0], borrowed_raised=RP.STRICT[i] - 1, conformal_raised=RP.STRICT[j] - 1, caught_borrowed=v[:, 3 + 2 * K + i].mean(), caught_conformal=v[:, 3 + 3 * K + j].mean(), caught_bonferroni=a[-1], difference=d.mean(), by_round=" ".join(f"{x:.4f}" for x in d), any_ordinary_flag_by_round=" ".join(f"{x:.4f}" for x in v[:, 0]))


if __name__ == "__main__":
    folder, out, kind = sys.argv[1:4]; draws = int(sys.argv[4]) if len(sys.argv) > 4 else 2000; os.makedirs(out, exist_ok=True); size = 200
    with Pool(4) as pool: r = pool.map(part, [(folder, i, kind, k, size, f"{out}/more.{kind}.{i}.{k}.pkl") for k in range(draws // size) for i in range(4)], chunksize=1)
    rows = [np.concatenate([x for j, x in r if j == i]) for i in range(4)]; S = summary(rows); one = np.array([summary([x for j, x in r][4 * k:4 * k + 4])["difference"] for k in range(draws // size)])
    S |= dict(kind=kind, draws_a_round=draws, sd_of_the_difference_with_200_draws=one.std(ddof=1), lowest_block=one.min(), highest_block=one.max()); print(S); pickle.dump(S, open(f"{out}/more.{kind}.pkl", "wb"))
