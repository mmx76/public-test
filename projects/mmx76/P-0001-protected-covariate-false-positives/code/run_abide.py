"""ABIDE I and II analyses (AMENDMENT-2026-12-21-abide.md): designs 1 and 2 (false positives),
E1 and E2 (real diagnosis, compared across methods) and E3 (closed-form check).

Usage: OMP_NUM_THREADS=1 python run_abide.py SAMPLE_CSV RESULTS_DIR [REPLICATES] [WORKERS]
SAMPLE_CSV comes from abide_sample.py and stays outside the repository.
"""
import os
import sys
import zlib
from multiprocessing import Pool

import numpy as np
import pandas as pd
from scipy import stats

import combat
import p0001 as P
from abide_sample import FEATURES

SAMPLE, OUT = sys.argv[1], sys.argv[2]
R = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
WORKERS = int(sys.argv[4]) if len(sys.argv) > 4 else os.cpu_count()
Z = stats.norm.ppf(0.975)
METHODS = ["A0", "A1", "A2", "A3", "A1s", "A2s"]


def load():
    df = pd.read_csv(SAMPLE)
    sites = sorted(df["site"].unique())
    site = df["site"].map({s: i for i, s in enumerate(sites)}).to_numpy()
    C = P.covariates(df["age"].to_numpy(), (df["sex"] == "Male").astype(float).to_numpy())
    return df, sites, site, C, df[FEATURES].to_numpy(float), df["case"].to_numpy(float)


def seed(*key):
    return zlib.crc32(repr(key).encode())


def ols(Y, X, j):
    n, k = X.shape
    XtXi = np.linalg.inv(X.T @ X)
    B = XtXi @ X.T @ Y
    rss = ((Y - X @ B) ** 2).sum(axis=0)
    t = B[j] / np.sqrt(rss / (n - k) * XtXi[j, j])
    return t, 2 * stats.t.sf(np.abs(t), n - k)


def methods(Y, site, S, C, case):
    """t statistics and p values of the case coefficient, per method and feature."""
    one = np.ones((len(site), 1))
    Xd = np.column_stack([one, case, C])
    Xs = np.column_stack([Xd, P.site_dummies(site, S)])
    Y1 = combat.combat(Y, site, np.column_stack([C, case]))
    ctrl = case == 0
    Y2 = combat.apply(combat.fit(Y[ctrl], site[ctrl], C[ctrl]), Y, site, C)
    Y3 = combat.combat(Y, site, C)
    return {"A0": ols(Y, Xs, 1), "A1": ols(Y1, Xd, 1), "A2": ols(Y2, Xd, 1), "A3": ols(Y3, Xd, 1),
            "A1s": ols(Y1, Xs, 1), "A2s": ols(Y2, Xs, 1)}


def predictions(case, site, S):
    r2 = P.cramers_v(case, site, S) ** 2
    n1s = np.bincount(site[case == 1], minlength=S).astype(float)
    n0s = np.bincount(site[case == 0], minlength=S).astype(float)
    k2 = (1 / n1s.sum() + np.sum((n1s / n1s.sum()) ** 2 / n0s)) / (1 / n1s.sum() + 1 / n0s.sum())
    return r2, 2 * stats.norm.sf(Z * np.sqrt(1 - r2)), 2 * stats.norm.sf(Z / np.sqrt(k2))


def subsample(case, site, S, d, rng, share):
    """E2: keep, within each site, the largest subsample whose autism share is the target."""
    z = rng.choice([-1.0, 1.0], S)
    ps = 1 / (1 + np.exp(-(np.log(share / (1 - share)) + d * z)))
    keep = []
    for s in range(S):
        c1 = np.flatnonzero((site == s) & (case == 1))
        c0 = np.flatnonzero((site == s) & (case == 0))
        n1, n0 = len(c1), len(c0)
        if n1 / (n1 + n0) < ps[s]:      # too few cases: keep all cases, drop controls
            k1, k0 = n1, int(round(n1 * (1 - ps[s]) / ps[s]))
        else:
            k1, k0 = int(round(n0 * ps[s] / (1 - ps[s]))), n0
        k1, k0 = min(max(k1, 5), n1), min(max(k0, 5), n0)
        keep += list(rng.choice(c1, k1, replace=False)) + list(rng.choice(c0, k0, replace=False))
    return np.sort(np.array(keep))


def task(args):
    kind, d = args
    df, sites, site, C, Y, case_real = load()
    S = len(sites)
    rng = np.random.default_rng(seed("abide", kind, d))
    reps, per, rows = [], [], []
    for _ in range(R):
        if kind == "shuffle":
            case, idx = P.shuffle_within(case_real, site, rng), np.arange(len(site))
        elif kind == "random":
            case, idx = P.draw_case(site, S, d, rng), np.arange(len(site))
        else:   # E2: real diagnosis, subsampled to a target imbalance
            idx = subsample(case_real, site, S, d, rng, case_real.mean())
            case = case_real[idx]
        out = methods(Y[idx], site[idx], S, C[idx], case)
        reps.append({m: v[1] for m, v in out.items()})
        r2, pa1, pa2 = predictions(case, site[idx], S)
        per.append(dict(r2=r2, pred_A1=pa1, pred_A2=pa2, n=len(idx),
                        **{f"obs_{m}": float((out[m][1] < 0.05).mean()) for m in METHODS},
                        **{f"dt_{m}": float(np.mean(np.abs(out[m][0] - out["A0"][0]))) for m in METHODS}))
    info = dict(design=kind, level=d)
    summ = P.summarize(reps, len(FEATURES))
    for r in summ:
        r.update(info)
        r["imbalance_r2_mean"] = float(np.mean([p["r2"] for p in per]))
        r["mean_abs_t_change_vs_A0"] = float(np.mean([p[f"dt_{r['method']}"] for p in per]))
        r["n_mean"] = float(np.mean([p["n"] for p in per]))
        if kind == "real_subsample":     # real labels: these are rejection rates, not false positives
            r["verdict"] = "not applicable (real diagnosis)"
    return summ, [dict(p, **info) for p in per]


def real_once():
    df, sites, site, C, Y, case = load()
    out = methods(Y, site, len(sites), C, case)
    rows = []
    for m, (t, p) in out.items():
        for v, f in enumerate(FEATURES):
            rows.append(dict(method=m, feature=f, t=t[v], p=p[v], t_minus_A0=t[v] - out["A0"][0][v]))
    return rows


def bins(per):
    out = []
    d = pd.DataFrame(per)
    for (design, m), sub in [((g, "A1"), x) for g, x in d.groupby("design")] + [((g, "A2"), x) for g, x in d.groupby("design")]:
        if design == "real_subsample":
            continue
        sub = sub.assign(pred=sub[f"pred_{m}"], obs=sub[f"obs_{m}"])
        sub = sub.assign(bin=pd.qcut(sub["pred"].rank(method="first"), 10, labels=False))
        for b, bb in sub.groupby("bin"):
            se = bb["obs"].std(ddof=1) / np.sqrt(len(bb))
            out.append(dict(design=design, method=m, bin=int(b), replicates=len(bb), r2_mean=bb["r2"].mean(),
                            predicted=bb["pred"].mean(), observed=bb["obs"].mean(),
                            observed_lo=bb["obs"].mean() - 1.96 * se, observed_hi=bb["obs"].mean() + 1.96 * se))
    return out


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    jobs = ([("shuffle", 0.0)] + [("random", d) for d in P.D_VALUES]
            + [("real_subsample", d) for d in (0.0, 1.0, 2.0)])
    with Pool(WORKERS) as pool:
        res = pool.map(task, jobs, chunksize=1)
    summ = pd.DataFrame([r for s, _ in res for r in s])
    per = [p for _, ps in res for p in ps]
    summ.to_csv(f"{OUT}/abide_fpr.tsv", sep="\t", index=False, float_format="%.4f")
    pd.DataFrame(real_once()).to_csv(f"{OUT}/abide_real_diagnosis.tsv", sep="\t", index=False, float_format="%.4g")
    pd.DataFrame(bins(per)).to_csv(f"{OUT}/abide_formula_check.tsv", sep="\t", index=False, float_format="%.4f")
    print(summ[["design", "level", "method", "fpr", "lo", "hi", "verdict"]].to_string())
