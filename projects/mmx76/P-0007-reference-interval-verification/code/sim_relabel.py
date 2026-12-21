"""Revision R1 (statistician M4): harm of the *deployed* chart, per chart family.

Refits the 50 reference charts exactly as sim_run.one_draw does (same seeds), then estimates each cell's tail
exceedance rates through the fitted chart by Monte Carlo (200k draws per fit and cell), averaged over fits.
"""
import numpy as np
import pandas as pd
from multiprocessing import Pool

import sim_run as S
import tt_core as T

import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "simulated", "harm_truth_deployed.csv")


def one(rd):
    rng = np.random.default_rng([S.BASE_SEED, rd])
    a, s = S.draw_x(rng, S.N_TRAIN + S.M_CAL, "C0")
    y = S.mu_fn(a, s) + S.sd_fn(a) * S.std_eps(rng, len(a))
    tr = slice(0, S.N_TRAIN)
    charts = {"M1_shash": T.Chart("shash").fit(a[tr], s[tr], y[tr]),
              "M2_normal": T.Chart("normal").fit(a[tr], s[tr], y[tr])}
    mc = np.random.default_rng([S.BASE_SEED, 4242, rd])
    rows = []
    for cov in S.COVS:
        for sh in S.SHIFTS:
            A, M = S.draw_x(mc, 200_000, cov)
            Y = S.mu_fn(A, M) + S.sd_fn(A) * S.shifted_eps(mc, len(A), A, sh)
            for mname, ch in charts.items():
                u = ch.pit(A, M, Y)
                rows.append(dict(draw=rd, cov=cov, shift=sh, model=mname,
                                 pi_lo=np.mean(u < 0.025), pi_hi=np.mean(u > 0.975)))
    return rows


if __name__ == "__main__":
    with Pool(2) as p:
        res = p.map(one, range(50))
    df = pd.DataFrame([r for x in res for r in x])
    g = df.groupby(["cov", "shift", "model"])[["pi_lo", "pi_hi"]].mean().reset_index()
    g["harmful"] = g[["pi_lo", "pi_hi"]].max(axis=1) >= 0.05
    g["shift"] = g["shift"].fillna("null")
    g.to_csv(OUT, index=False)
    print(g.round(4).to_string())
