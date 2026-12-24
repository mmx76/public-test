"""Blood: everyone in the round scored against each draw of local people, not just 20. Written by AI (Claude). A check on H1, and the spread over single sets of local people.
    python3 everyone.py private_dir out_dir [draws]      Uses the same draws of 39 local people as run_panels.py."""
import os, pickle, sys
import numpy as np
from multiprocessing import Pool
import panel as P, batch as B, run_panels as RP
from site_bct import Chart


def one(a):
    folder, i, draws, part, parts = a; np.seterr(all="ignore"); X = RP.data(folder, "blood", "BCT"); s = X["sites"][i]; r = X["ref"][s["part"]]; m = len(X["tests"])
    c = Chart(s["y"], s["par"], s["sd"], "BCT", s["half"]); local, _ = B.picks(len(c.x), 39, draws, RP.NEW, [RP.SEED, i, 39], s["weight"]); out = []
    for d in range(part, draws, parts):
        p = c.p(c.x, np.arange(len(c.x)), local[d]); w = s["weight"].copy(); w[local[d]] = 0; w /= w.sum(); low = p.min(1)
        out.append([(w * v).sum() for v in (low < P.ALPHA, low <= P.ALPHA / m, P.benjamini_hochberg(p).any(1), low <= P.ALPHA / r["effective"])])
    return i, out


if __name__ == "__main__":
    folder, out = sys.argv[1:3]; draws = int(sys.argv[3]) if len(sys.argv) > 3 else 200
    with Pool(4) as pool: r = pool.map(one, [(folder, i, draws, k, 5) for i in range(4) for k in range(5)], chunksize=1)
    pickle.dump({i: np.array([x for j, o in r if j == i for x in o]) for i in range(4)}, open(f"{out}/everyone.pkl", "wb")); print("done")
