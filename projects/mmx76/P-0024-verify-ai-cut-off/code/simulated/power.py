"""Can H1 come out either way? Runs the plan's main test on made-up patients whose scores drift from month to month.

Usage: python power.py [sets of patients per row]
"""
import pathlib
import sys
from multiprocessing import Pool

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))
import analyze as A  # noqa: E402
from make_people import people  # noqa: E402

ROWS = ((0., 1), (.1, 1), (.15, 1), (.2, 1), (.3, 1), (.1, 6), (.2, 6))     # how large the drift is, and how many months it lasts


def one(a):
    row, seed = a; sd, lasts = ROWS[row]; d = people(np.random.default_rng([seed, int(1000 * sd), lasts]), month_sd=sd, lasts=lasts); t = d[d.tb == 1]
    q = np.array([A.R.cut_off(t["qXR 3"], .1)[t.date.dt.to_period("Q").astype(str) == k].mean() for k in t.date.dt.to_period("Q").astype(str).unique()[1:-1]])
    W, N, _, _ = A.main_test(t.date, {v: t[v].to_numpy() for v in ("CAD4TB 6", "CAD4TB 7", "qXR 2", "qXR 3")}, orders=1)
    i = A.interval(W["one by one"])
    return [row, i["estimate"], i["low"], i["high"], W["four looks"].mean(), W["fixed"].mean(), N["one by one"].mean(), N["four looks"].mean(), N["fixed"].mean(), q.min(), q.max()]


if __name__ == "__main__":
    k = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    with Pool() as p: r = np.array(p.map(one, [(s, i) for s in range(len(ROWS)) for i in range(k)], chunksize=10))
    print("drift\tmonths\twrong_one_by_one\twrong_four_looks\twrong_fixed\tsupported\tcontradicted\tinterval_covers\tinterval_width\tpatients_one_by_one\tpatients_four_looks\tpatients_fixed\tquarter_low\tquarter_high")
    for s in range(len(ROWS)):
        q = r[r[:, 0] == s]; m = q[:, 1].mean()
        print("\t".join(f"{v:.3g}" for v in (*ROWS[s], m, q[:, 4].mean(), q[:, 5].mean(), (q[:, 3] < .1).mean(), (q[:, 2] > .1).mean(), ((q[:, 2] <= m) & (m <= q[:, 3])).mean(),
                                             (q[:, 3] - q[:, 2]).mean(), q[:, 6].mean(), q[:, 7].mean(), q[:, 8].mean(), q[:, 9].mean(), q[:, 10].mean())))
