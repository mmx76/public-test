"""Run the P-0001 permutation and simulation analyses and write summary tables.

Usage: python run_analysis.py SAMPLE_CSV RESULTS_DIR [REPLICATES] [WORKERS]
SAMPLE_CSV comes from rbc_sample.py and stays outside the repository.
Only summary tables are written to RESULTS_DIR.
"""
import os
import sys
import zlib
from multiprocessing import Pool

import numpy as np
import pandas as pd
from scipy import stats, special

import combat
import p0001 as P
from rbc_sample import FEATURES

SAMPLE, OUT = sys.argv[1], sys.argv[2]
R = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
WORKERS = int(sys.argv[4]) if len(sys.argv) > 4 else os.cpu_count()


def load(pfactor_only=False):
    df = pd.read_csv(SAMPLE)
    if pfactor_only:
        df = df.dropna(subset=["pfactor"])
        n = df["site"].value_counts()
        df = df[df["site"].isin(n[n >= 50].index)]
    sites = sorted(df["site"].unique())
    site = df["site"].map({s: i for i, s in enumerate(sites)}).to_numpy()
    C = P.covariates(df["age"].to_numpy(), (df["sex"] == "Male").astype(float).to_numpy())
    return df, sites, site, C, df[FEATURES].to_numpy(float)


def seed(*key):
    return zlib.crc32(repr(key).encode())


def imbalance_link(reps, imb):
    out = {}
    for m in reps[0]:
        share = np.array([(r[m] < 0.05).mean() for r in reps])
        rho = stats.spearmanr(imb, share).statistic if np.std(share) > 0 else np.nan
        out[m] = (float(np.mean(imb)), float(rho))
    return out


def finish(rows_reps, imb, info):
    rows = P.summarize(rows_reps, len(FEATURES))
    link = imbalance_link(rows_reps, imb)
    for r in rows:
        r.update(info)
        r["imbalance_mean"], r["imbalance_spearman"] = link[r["method"]]
    return rows


# ---------------- permutation analysis ----------------
def perm_task(args):
    kind, val = args
    df, sites, site, C, Y = load(pfactor_only=(kind == "pfactor"))
    S = len(sites)
    rng = np.random.default_rng(seed("perm", kind, val))
    reps, imb = [], []
    for _ in range(R):
        if kind == "case":
            case = P.draw_case(site, S, val, rng)
            reps.append(P.run_case(Y, site, S, C, case)); imb.append(P.cramers_v(case, site, S))
        else:
            x = (P.draw_cont(site, S, val, rng) if kind == "cont"
                 else P.shuffle_within(df["pfactor"].to_numpy(float), site, rng))
            reps.append(P.run_cont(Y, site, S, C, x)); imb.append(P.r2_on_site(x, site))
    info = dict(analysis="permutation", outcome=kind, level=val, n=len(site), sites=S)
    return finish(reps, imb, info), [dict(r, **info) for r in P.per_feature(reps, FEATURES)]


# ---------------- simulation analysis ----------------
def sim_params():
    df, sites, site, C, Y = load()
    S = len(sites)
    X = np.column_stack([np.ones(len(site)), C, P.site_dummies(site, S)])
    B, *_ = np.linalg.lstsq(X, Y, rcond=None)
    k = 1 + C.shape[1]
    resid = Y - X @ B
    sigma = np.sqrt((resid ** 2).sum(axis=0) / (len(site) - X.shape[1]))
    site_eff = np.vstack([np.zeros(Y.shape[1]), B[k:]])
    n_s = np.bincount(site, minlength=S)
    base = X[:, :k] @ B[:k] + (n_s / n_s.sum()) @ site_eff    # mu_v + f_v(age) + b_v sex
    fit = combat.fit(Y, site, C)
    gh, dh = fit["gamma_hat"], fit["delta_hat"]
    tau = gh.std(axis=0, ddof=1)
    m, s2 = dh.mean(axis=0), dh.var(axis=0, ddof=1)
    lam = (2 * s2 + m ** 2) / s2
    theta = (m * s2 + m ** 3) / s2
    return dict(site=site, S=S, C=C, base=base, sigma=sigma, tau=tau, lam=lam, theta=theta)


def sim_task(args):
    kind, val, mult, size, effect = args
    p = sim_params()
    site_all, S, C_all, base_all = p["site"], p["S"], p["C"], p["base"]
    sigma, tau, lam, theta = p["sigma"], p["tau"], p["lam"], p["theta"]
    V = len(sigma)
    rng = np.random.default_rng(seed("sim", kind, val, mult, size, effect))
    reps, imb = [], []
    for _ in range(R):
        if size == "half":
            idx = np.concatenate([rng.choice(np.flatnonzero(site_all == s), (site_all == s).sum() // 2, replace=False)
                                  for s in range(S)])
        else:
            idx = np.arange(len(site_all))
        site, C, base = site_all[idx], C_all[idx], base_all[idx]
        gamma = rng.normal(size=(S, V)) * tau
        delta2 = theta / rng.gamma(lam, 1.0, size=(S, V))          # inverse gamma draws
        logd = 0.5 * np.log(delta2)
        logd -= logd.mean(axis=0)                                   # geometric mean 1
        gamma, logd = mult * gamma, mult * logd
        e = rng.normal(size=(len(site), V))
        Y = base + sigma * (gamma[site] + np.exp(logd)[site] * e)
        if kind == "case":
            case = P.draw_case(site, S, val, rng)
            Y = Y + effect * sigma * case[:, None]
            reps.append(P.run_case(Y, site, S, C, case)); imb.append(P.cramers_v(case, site, S))
        else:
            x = P.draw_cont(site, S, val, rng)
            Y = Y + effect * sigma * x[:, None]
            reps.append(P.run_cont(Y, site, S, C, x)); imb.append(P.r2_on_site(x, site))
    info = dict(analysis="simulation" if effect == 0 else "power", outcome=kind, level=val,
                site_multiplier=mult, sample=size, effect=effect, n=len(site), sites=S)
    return finish(reps, imb, info), []


def observed_pfactor():
    """Exploratory: unshuffled p-factor associations under B0, B1 and B3."""
    df, sites, site, C, Y = load(pfactor_only=True)
    S = len(sites)
    x = df["pfactor"].to_numpy(float)
    n = len(site)
    one = np.ones((n, 1))
    Xd = np.column_stack([one, x, C])
    Xs = np.column_stack([Xd, P.site_dummies(site, S)])
    rows = []
    for m, (Yh, X) in {"B0": (Y, Xs), "B1": (combat.combat(Y, site, np.column_stack([C, x])), Xd),
                       "B3": (combat.combat(Y, site, C), Xd)}.items():
        B = np.linalg.lstsq(X, Yh, rcond=None)[0][1]
        pv = P.ols_t(Yh, X, 1)
        for v, f in enumerate(FEATURES):
            rows.append(dict(method=m, feature=f, estimate_per_sd=B[v] * x.std() / Yh[:, v].std(), p=pv[v]))
    return rows


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    perm = [("case", d) for d in P.D_VALUES] + [("cont", c) for c in P.C_VALUES] + [("pfactor", 0.0)]
    sims = ([("case", d, m, s, 0.0) for d in P.D_VALUES for m in (0.0, 0.5, 1.0, 2.0) for s in ("full", "half")]
            + [("cont", c, m, s, 0.0) for c in P.C_VALUES for m in (0.0, 0.5, 1.0, 2.0) for s in ("full", "half")]
            + [("case", d, 1.0, "full", 0.2) for d in P.D_VALUES]
            + [("cont", c, 1.0, "full", 0.1) for c in P.C_VALUES])
    with Pool(WORKERS) as pool:
        pr = pool.map(perm_task, perm, chunksize=1)
        sr = pool.map(sim_task, sims, chunksize=1)
    pd.DataFrame([r for a, _ in pr for r in a]).to_csv(f"{OUT}/permutation_fpr.tsv", sep="\t", index=False, float_format="%.4f")
    pd.DataFrame([r for _, b in pr for r in b]).to_csv(f"{OUT}/permutation_fpr_by_feature.tsv", sep="\t", index=False, float_format="%.4f")
    sim = pd.DataFrame([r for a, _ in sr for r in a])
    sim[sim.analysis == "simulation"].to_csv(f"{OUT}/simulation_fpr.tsv", sep="\t", index=False, float_format="%.4f")
    sim[sim.analysis == "power"].rename(columns={"fpr": "power", "lo": "power_lo", "hi": "power_hi"}).drop(columns=["verdict", "fwer_bonf"]).to_csv(
        f"{OUT}/simulation_power.tsv", sep="\t", index=False, float_format="%.4f")
    pd.DataFrame(observed_pfactor()).to_csv(f"{OUT}/exploratory_observed_pfactor.tsv", sep="\t", index=False, float_format="%.4g")
    print("done")
