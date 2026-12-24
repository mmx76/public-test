"""Puts the charts, people and reference correlations of one panel together. Written by AI (Claude). Nothing here is printed or saved outside the private folder.
    python3 panel_data.py brain|blood private_dir       writes private_dir/<panel>.<family>.pkl"""
import os, pickle, sys
import numpy as np, pandas as pd
import panel as P, panels as Q                          # P-0012, locked

TAU_MAX = 1e5                                           # as in P-0008's run.py
STEP = {"thickness": .001, "area": 1., "volume": 1.}    # how FreeSurfer's tables round
BIG = 45                                                # healthy people a site needs: 39 local ones and 6 others


def weighted_correlation(z, w=None):
    w = np.ones(len(z)) if w is None else np.asarray(w, float); x = z - np.average(z, axis=0, weights=w); c = (x * w[:, None]).T @ x; d = np.sqrt(np.diag(c)); return c / d / d[:, None]


def chart_files(folder, names, fam, part):
    """{test: table by id}. A test with no chart is left out and listed."""
    got = {n: f"{folder}/charts/{n}.{fam}.{part}.csv" for n in names}; miss = [n for n, f in got.items() if not os.path.exists(f)]
    return {n: pd.read_csv(f).set_index("id") for n, f in got.items() if n not in miss}, miss


def reference(folder, names, part, w=None):
    z = pd.concat({n: pd.read_csv(f"{folder}/ref/{n}.{part}.csv").set_index("id").z for n in names}, axis=1); assert z.notna().all().all()
    z = z.clip(-8, 8); return weighted_correlation(z.to_numpy(), None if w is None else w.loc[z.index].to_numpy()), len(z)


def site(name, ids, T, names, fam, sd, half, **more):
    y = np.stack([T[n].loc[ids, "y"].to_numpy(float) for n in names], 1); cols = ("mu", "sigma", "nu") + (("tau",) if fam == "BCT" else ())
    par = [tuple(np.minimum(T[n].loc[ids, c].to_numpy(float), TAU_MAX) if c == "tau" else T[n].loc[ids, c].to_numpy(float) for c in cols) for n in names]
    return dict(name=str(name), ids=np.asarray(ids), y=y, par=par, sd=sd, half=half, fam=fam, **more)


def brain(folder, fam, step=STEP):
    d = pd.read_csv(f"{folder}/people.csv").set_index("id"); names = [n for n in open(f"{folder}/measures.txt").read().split() if n.rsplit("_", 1)[1] in step and n[:3] in ("lh_", "rh_")]
    parts = sorted(d.fold.unique()); lost = sorted({m for k in parts for m in chart_files(folder, names, fam, k)[1]}); names = [n for n in names if n not in lost]; sites, ref = [], {}
    for k in parts:
        T, _ = chart_files(folder, names, fam, k); ids = T[names[0]].index; assert all((T[n].index == ids).all() for n in names)
        R, n = reference(folder, names, k); ref[k] = dict(R=R, people=n); e = d.loc[ids]; assert (e.fold == k).all()
        sd = np.array([[T[n].sd_mu.iloc[0], T[n].sd_sigma.iloc[0]] for n in names]); half = np.array([step[n.rsplit("_", 1)[1]] / 2 / T[n].unit.iloc[0] for n in names])
        for s, x in e.groupby("site"):
            sites.append(site(s, np.sort(x.index), T, names, fam, sd, half, part=k, group=x.group.iloc[0], weight=None))
    sites.sort(key=lambda s: (-len(s["ids"]), s["name"])); return dict(panel="brain", fam=fam, tests=names, lost=lost, sites=sites, ref=ref)


def typical_difference(rounds):
    """One SD for location (in units of the spread between people) and one for log scale, learned from all tests together: rounds of the chart only.
    rounds: one row per test and round, with location and scale as distances from the average round, and sigma."""
    k = rounds["round"].nunique(); n = rounds.test.nunique() * (k - 1)
    return np.sqrt(((rounds.location / rounds.sigma) ** 2).sum() / n), np.sqrt((rounds.scale ** 2).sum() / n)


def blood(folder, fam):
    d = pd.read_csv(f"{folder}/blood.csv").set_index("id"); names = open(f"{folder}/tests.txt").read().split(); st = pd.read_csv(f"{folder}/steps.csv").set_index(["round", "test"]).step
    parts = sorted(d["round"].unique()); lost = sorted({m for k in parts for m in chart_files(folder, names, fam, k)[1]}); names = [n for n in names if n not in lost]; sites, ref = [], {}
    for k in parts:
        T, _ = chart_files(folder, names, fam, k); r = pd.concat([pd.read_csv(f"{folder}/rounds/{n}.{fam}.{k}.csv") for n in names]); assert k not in set(r["round"])
        a, b = typical_difference(r); sg = r.groupby("test").sigma.first(); sd = np.array([[a * sg[n], b] for n in names])
        R, n = reference(folder, names, k, d.w); ref[k] = dict(R=R, people=n, typical=(a, b)); ids = T[names[0]].index.to_numpy()
        half = np.array([st[k, n] / 2 / T[n].unit.iloc[0] for n in names]); e = d.loc[ids]
        sites.append(site(k, ids, T, names, fam, sd, half, part=k, group=k, weight=e.w.to_numpy(), stratum=e.stratum.to_numpy(), unit=e.psu.to_numpy()))
    return dict(panel="blood", fam=fam, tests=names, lost=lost, sites=sites, ref=ref)


if __name__ == "__main__":
    panel, folder = sys.argv[1:3]
    for fam in ("BCT", "GG"):
        D = dict(brain=brain, blood=blood)[panel](folder, fam); g = np.random.default_rng(20261223)
        for k, r in D["ref"].items():
            r["effective"] = P.effective_tests(r["R"]); w, v = np.linalg.eigh(r["R"]); A = v * np.sqrt(np.clip(w, 0, None))
            r["one_side"] = float(np.quantile(np.concatenate([(g.standard_normal((20_000, len(w))) @ A.T).max(1) for _ in range(20)]), 1 - P.ALPHA))
            r["quick"] = dict(nyholt=P.nyholt(r["R"]), li_ji=P.li_ji(r["R"]), galwey=P.galwey(r["R"]))
        pickle.dump(D, open(f"{folder}/{panel}.{fam}.pkl", "wb")); n = [len(s["ids"]) for s in D["sites"]]
        print(panel, fam, len(D["tests"]), "tests; left out:", D["lost"], "; sites", len(n), "; people", sum(n), "; big enough", sum(x >= BIG for x in n), "in", len({s["group"] for s in D["sites"] if len(s["ids"]) >= BIG}), "groups")
