"""Simulation of every planned verification test under 11 shifts (written before any result was seen).

Usage: python3 sim_run.py --out ../simulated/full   (about 12 minutes on four cores; writes a large .csv.gz, kept local)
"""
from __future__ import annotations

import argparse
import os
import time
from multiprocessing import Pool

import numpy as np
import pandas as pd

import tt_core as T

BASE_SEED = 20261214
N_TRAIN, M_CAL = 3000, 1000
NS = [10, 20, 40, 80]
T_SEQ = 200
PEEK_NS = list(range(10, 201, 5))
NU0, TAU0 = -0.3, 1.1
SHIFTS = ["null", "loc0.25", "loc0.5", "loc0.75", "scale0.8", "scale1.25", "scale1.5",
          "skew", "tails", "concept", "contam"]
COVS = ["C0", "C1"]
MODELS = ["M1_shash", "M2_normal"]

_mom = {}
_NULLS = T.NullTable(n_draws=100_000)


def std_eps(rng, size, nu=NU0, tau=TAU0):
    if (nu, tau) not in _mom:
        _mom[(nu, tau)] = T.shash_moments(nu, tau)
    m, s = _mom[(nu, tau)]
    return (T.shash_rvs(rng, size, nu, tau) - m) / s


def mu_fn(a, male):
    return 2.6 - 0.006 * (a - 20) - 0.00004 * (a - 20) ** 2 + 0.03 * male


def sd_fn(a):
    return 0.10 + 0.0008 * (a - 20)


def draw_x(rng, n, cov):
    a = rng.uniform(20, 90, n) if cov == "C0" else rng.uniform(55, 90, n)
    return a, rng.integers(0, 2, n)


def shifted_eps(rng, n, a, shift):
    e = std_eps(rng, n)
    if shift == "null":
        return e
    if shift.startswith("loc"):
        return e + float(shift[3:])
    if shift.startswith("scale"):
        return e * float(shift[5:])
    if shift == "skew":
        return std_eps(rng, n, nu=0.3)
    if shift == "tails":
        return std_eps(rng, n, tau=0.8)
    if shift == "concept":
        return e + 0.6 * (a - 55) / 35
    if shift == "contam":
        return e - 3.0 * (rng.random(n) < 0.10)
    raise ValueError(shift)


def harm_truth(n_mc=1_000_000):
    rng = np.random.default_rng([BASE_SEED, 999])
    ref = std_eps(rng, n_mc)
    qlo, qhi = np.quantile(ref, [0.025, 0.975])
    rows = []
    for cov in COVS:
        for sh in SHIFTS:
            a, _ = draw_x(rng, n_mc, cov)
            e = shifted_eps(rng, n_mc, a, sh)
            plo, phi = np.mean(e < qlo), np.mean(e > qhi)
            rows.append(dict(cov=cov, shift=sh, pi_lo=plo, pi_hi=phi,
                             harmful=bool(max(plo, phi) >= 0.05)))
    return pd.DataFrame(rows)


def one_draw(rd):
    t0 = time.time()
    rng = np.random.default_rng([BASE_SEED, rd])
    a, s = draw_x(rng, N_TRAIN + M_CAL, "C0")
    y = mu_fn(a, s) + sd_fn(a) * std_eps(rng, len(a))
    tr, ca = slice(0, N_TRAIN), slice(N_TRAIN, None)
    nulls = _NULLS
    charts = {"M1_shash": T.Chart("shash").fit(a[tr], s[tr], y[tr]),
              "M2_normal": T.Chart("normal").fit(a[tr], s[tr], y[tr])}
    cal = {}
    for mname, ch in charts.items():
        u = ch.pit(a[ca], s[ca], y[ca])
        cal[mname] = dict(u=u, sorted=np.sort(u), z=T.stats.norm.ppf(u), age=a[ca], male=s[ca])
    rows, seq_rows = [], []
    for cov in COVS:
        for sh in SHIFTS:
            R = int(os.environ.get('TT_SITES', 40))
            A = np.empty((R, T_SEQ)); S = np.empty((R, T_SEQ), int); Y = np.empty((R, T_SEQ))
            for r in range(R):
                A[r], S[r] = draw_x(rng, T_SEQ, cov)
                Y[r] = mu_fn(A[r], S[r]) + sd_fn(A[r]) * shifted_eps(rng, T_SEQ, A[r], sh)
            for mname, ch in charts.items():
                c = cal[mname]
                U = ch.pit(A.ravel(), S.ravel(), Y.ravel()).reshape(R, T_SEQ)
                # sequential e-process
                pseq = T.sequential_conformal_p(U, c["sorted"], rng)
                logM = T.eprocess(pseq)
                tau = T.eprocess_reject_time(logM)
                # peeking T7 (null and a few cells only, to bound cost)
                do_peek = sh in ("null", "loc0.5", "scale1.25")
                for r in range(R):
                    rec = dict(draw=rd, rep=r, cov=cov, shift=sh, model=mname, e_stop=tau[r])
                    for n in NS:
                        u = U[r, :n]
                        z = T.stats.norm.ppf(u)
                        rec[f"T1_{n}"] = T.t1_conformal_ad(u, c["sorted"], nulls, rng)
                        rec[f"T2_{n}"] = T.t2_naive_ad(u, nulls)
                        rec[f"T3_{n}"] = T.t3_zmoment(u)
                        idx = T.match_reference(A[r, :n], S[r, :n], c["age"], c["male"], 3, rng)
                        rec[f"T4_{n}"] = T.t4_c2st(z, A[r, :n], S[r, :n], c["z"][idx], c["age"][idx],
                                                   c["male"][idx], rng)
                        rec[f"T5b_{n}"] = T.t5b_binomial(u)
                        rec[f"T8_{n}"] = T.t8_lrt(z, A[r, :n], S[r, :n])
                        rec[f"T8b_{n}"] = T.t8_lrt(z, A[r, :n], S[r, :n], transport=True)
                        rec[f"UCB_{n}"] = T.harm_ucb(u)
                        rec[f"E_{n}"] = int(tau[r] <= n)
                        rec[f"Emax_{n}"] = float(np.exp(logM[r, n - 1]))
                    rec["T5_20"] = T.t5_clsi20(U[r, :20])
                    if do_peek:
                        first = np.inf
                        for n in PEEK_NS:
                            if T.t1_conformal_ad(U[r, :n], c["sorted"], nulls, rng) <= T.ALPHA:
                                first = n
                                break
                        rec["peek_first"] = first
                    rows.append(rec)
    df = pd.DataFrame(rows)
    print(f"draw {rd} done in {time.time() - t0:.0f}s", flush=True)
    return df


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--draws", type=int, default=50)
    ap.add_argument("--procs", type=int, default=4)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    harm_truth().to_csv(os.path.join(args.out, "harm_truth.csv"), index=False)
    with Pool(args.procs) as pool:
        parts = pool.map(one_draw, range(args.draws), chunksize=1)
    pd.concat(parts).to_csv(os.path.join(args.out, "sim_results.csv.gz"), index=False)


if __name__ == "__main__":
    main()
