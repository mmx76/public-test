"""Exploratory (not pre-registered as a test): does a closed-form approximation predict
the false positive rates seen in the permutation and simulation analyses?

Location-only ComBat without shrinkage, with the outcome x protected, fits y = a_site + b x + e
and returns y* = b_hat x + residual. Regressing y* on x without site gives the same b_hat, but
the naive standard error uses all of x's variance, while b_hat's true variance uses only the
within-site part, a share (1 - R2), where R2 is the share of x's variance explained by site.
So the naive t statistic is the correct one times 1/sqrt(1 - R2), and at a two-sided 5% level
    predicted FPR = 2 * (1 - Phi(1.96 * sqrt(1 - R2))).
For case status, R2 equals Cramer's V squared.

Controls-only location ComBat estimates each site's mean from its n0_s controls only. Cases
then carry that estimation error, and the difference in means has variance
    sigma2 * (1/n1 + sum_s (n1_s / n1)^2 / n0_s)
against the naive sigma2 * (1/n1 + 1/n0). With k2 the ratio of the two,
    predicted FPR = 2 * (1 - Phi(1.96 / sqrt(k2))).

The script reruns the same replicates as run_analysis.py (same seeds), records each
replicate's prediction and observed share of significant features, bins replicates by
prediction, and writes the binned summary.

Usage: OMP_NUM_THREADS=1 python formula_check.py SAMPLE_CSV OUT_TSV [REPLICATES] [WORKERS]
"""
import os
import sys
from multiprocessing import Pool

import numpy as np
import pandas as pd
from scipy import stats

SAMPLE, OUT_TSV = sys.argv[1], sys.argv[2]
REPS = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
WORKERS = int(sys.argv[4]) if len(sys.argv) > 4 else os.cpu_count()
sys.argv = [sys.argv[0], SAMPLE, "/dev/null", str(REPS)]
import run_analysis as RA  # noqa: E402  (reads SAMPLE and REPS from sys.argv)
import p0001 as P  # noqa: E402

Z = stats.norm.ppf(0.975)


def pred_protected(r2):
    return 2 * stats.norm.sf(Z * np.sqrt(1 - r2))


def pred_controls(case, site, S):
    n1s = np.array([np.sum((site == s) & (case == 1)) for s in range(S)])
    n0s = np.array([np.sum((site == s) & (case == 0)) for s in range(S)])
    n1, n0 = n1s.sum(), n0s.sum()
    k2 = (1 / n1 + np.sum((n1s / n1) ** 2 / n0s)) / (1 / n1 + 1 / n0)
    return 2 * stats.norm.sf(Z / np.sqrt(k2))


def record(rows, info, out, case=None, x=None, site=None, S=None):
    if case is not None:
        r2 = P.cramers_v(case, site, S) ** 2
        preds = {"A1": pred_protected(r2), "A2": pred_controls(case, site, S)}
    else:
        r2 = P.r2_on_site(x, site)
        preds = {"B1": pred_protected(r2)}
    for m, p in preds.items():
        rows.append(dict(info, method=m, r2=r2, predicted=p, observed=float((out[m] < 0.05).mean())))


def perm_task(args):
    kind, val = args
    df, sites, site, C, Y = RA.load(pfactor_only=(kind == "pfactor"))
    S = len(sites)
    rng = np.random.default_rng(RA.seed("perm", kind, val))
    rows, info = [], dict(analysis="permutation", outcome=kind, level=val, site_multiplier=np.nan)
    for _ in range(REPS):
        if kind == "case":
            case = P.draw_case(site, S, val, rng)
            record(rows, info, P.run_case(Y, site, S, C, case), case=case, site=site, S=S)
        else:
            x = (P.draw_cont(site, S, val, rng) if kind == "cont"
                 else P.shuffle_within(df["pfactor"].to_numpy(float), site, rng))
            record(rows, info, P.run_cont(Y, site, S, C, x), x=x, site=site)
    return rows


def sim_task(args):
    kind, val, mult = args
    p = RA.sim_params()
    site, S, C, base = p["site"], p["S"], p["C"], p["base"]
    sigma, tau, lam, theta = p["sigma"], p["tau"], p["lam"], p["theta"]
    V = len(sigma)
    rng = np.random.default_rng(RA.seed("sim", kind, val, mult, "full", 0.0))
    rows, info = [], dict(analysis="simulation", outcome=kind, level=val, site_multiplier=mult)
    for _ in range(REPS):
        gamma = rng.normal(size=(S, V)) * tau
        delta2 = theta / rng.gamma(lam, 1.0, size=(S, V))
        logd = 0.5 * np.log(delta2)
        logd -= logd.mean(axis=0)
        gamma, logd = mult * gamma, mult * logd
        e = rng.normal(size=(len(site), V))
        Y = base + sigma * (gamma[site] + np.exp(logd)[site] * e)
        if kind == "case":
            case = P.draw_case(site, S, val, rng)
            record(rows, info, P.run_case(Y, site, S, C, case), case=case, site=site, S=S)
        else:
            x = P.draw_cont(site, S, val, rng)
            record(rows, info, P.run_cont(Y, site, S, C, x), x=x, site=site)
    return rows


if __name__ == "__main__":
    perm = [("case", d) for d in P.D_VALUES] + [("cont", c) for c in P.C_VALUES] + [("pfactor", 0.0)]
    sims = [(k, v, m) for k, vals in (("case", P.D_VALUES), ("cont", P.C_VALUES)) for v in vals
            for m in (0.0, 0.5, 1.0, 2.0)]
    with Pool(WORKERS) as pool:
        rows = [r for part in pool.map(perm_task, perm, chunksize=1) for r in part]
        rows += [r for part in pool.map(sim_task, sims, chunksize=1) for r in part]
    d = pd.DataFrame(rows)
    d["group"] = np.where(d.analysis == "permutation", "permutation", "simulation, site effects x " + d.site_multiplier.astype(str))
    d["outcome"] = d.outcome.replace({"pfactor": "cont"}).where(d.outcome != "pfactor", "pfactor")
    out = []
    for (g, o, m), sub in d.groupby(["group", "outcome", "method"]):
        sub = sub.assign(bin=pd.qcut(sub.predicted.rank(method="first"), 10, labels=False))
        for b, bb in sub.groupby("bin"):
            share = bb.observed
            out.append(dict(group=g, outcome=o, method=m, bin=int(b), replicates=len(bb),
                            r2_mean=bb.r2.mean(), predicted=bb.predicted.mean(), observed=share.mean(),
                            observed_lo=share.mean() - 1.96 * share.std(ddof=1) / np.sqrt(len(bb)),
                            observed_hi=share.mean() + 1.96 * share.std(ddof=1) / np.sqrt(len(bb))))
    pd.DataFrame(out).to_csv(OUT_TSV, sep="\t", index=False, float_format="%.4f")
    # overall agreement, printed for the record
    s = d.groupby(["group", "outcome", "method"]).agg(predicted=("predicted", "mean"), observed=("observed", "mean"))
    print(s.round(4).to_string())
