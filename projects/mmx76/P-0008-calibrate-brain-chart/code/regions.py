"""The worst region (amendment of 23 December 2026), from the output that run.py already saved for each region and site.
Nothing is refitted or redrawn. Stops if the averages differ from the published ones.
Usage: python3 regions.py out_dir people.csv results_dir [luck.csv]
results_dir holds the published controls-by-method.csv; new tables are written beside it. luck.csv comes from regions_luck.py."""
import glob, os, sys
import numpy as np, pandas as pd
from summarise import answer
from run import MAIN
from report import GLOBAL, LIM
TOP = 10                                                         # 5% of 204 regions
ARMS = ["loc", "plain", "adjusted", "ebplain", "eb", "reform"]
STATS = ["worst", "worst_5pct", "p95"]

def stats(p):
    """Worst region, mean of the worst 10 and 95th percentile; regions on the last axis."""
    s = np.sort(p, -1); return np.stack([s[..., -1], s[..., -TOP:].mean(-1), np.percentile(p, 95, axis=-1)], -1)

def load(out):
    fs = [f for f in glob.glob(f"{out}/*.csv") if not f.endswith(".more.csv")]
    if not fs: raise SystemExit(f"no output of run.py in {out}")
    t = pd.concat(pd.read_csv(f, usecols=["n", "arm", "total", "site", "measure", "family"], dtype={"site": str}) for f in fs)
    return t[~t.measure.isin(GLOBAL)]

def cube(t, fam, arm, n):
    """sites x regions."""
    w = t[(t.family == fam) & (t.arm == arm) & (t.n == n)].pivot(index="site", columns="measure", values="total")
    if w.isna().any().any(): raise SystemExit(f"missing rates for {fam} {arm} {n}")
    return w

def other_sites(P, g, B=None):
    """Pick the worst region(s) without one group, read the rate in that group; averaged over sites."""
    one = np.zeros(len(P)); ten = np.zeros(len(P))
    for x in np.unique(g):
        o = np.argsort(P[g != x].mean(0)); i = g == x; one[i] = P[i][:, o[-1]]; ten[i] = P[i][:, o[-TOP:]].mean(1)
    return one.mean(), ten.mean()

def targets(w, g, B=10000, seed=1):
    """All targets for one method and size. w: sites x regions; g: group of each site."""
    P = w.to_numpy(); m = P.mean(0); T = stats(m); u = np.unique(g); r = dict(average=m.mean(), regions_above_10=int((m > LIM).sum()))
    S = np.array([P[g == x].sum(0) for x in u]); c = np.array([(g == x).sum() for x in u])
    W = np.random.default_rng(seed).multinomial(len(u), np.ones(len(u)) / len(u), size=B); b = stats(W @ S / (W @ c)[:, None])
    L = np.array([stats(P[g != x].mean(0)) for x in u]) if len(u) > 1 else T[None]
    for k, nm in enumerate(STATS):
        r[nm] = T[k]; r[f"{nm}_low"], r[f"{nm}_high"] = np.percentile(b[:, k], [2.5, 97.5]); r[f"{nm}_group_out_min"], r[f"{nm}_group_out_max"] = L[:, k].min(), L[:, k].max()
    r["worst_region"] = w.columns[m.argmax()]; r["worst_in_other_sites"], r["worst_5pct_in_other_sites"] = other_sites(P, g) if len(u) > 1 else (np.nan, np.nan)
    r["worst_at_a_site"] = P.max(1).mean(); r["highest_pair"] = P.max(); r["pairs_above_10"] = (P > LIM).mean(); return r

def main(out, people, res, luck=None, B=10000):
    t = load(out); grp = pd.read_csv(people, usecols=["site", "group"], dtype={"site": str}).drop_duplicates("site").set_index("site").group
    save = lambda d, n: (d.round(5).to_csv(f"{res}/{n}.csv", index=False), print(n, len(d)))
    old = f"{res}/controls-by-method.csv"; old = pd.read_csv(old).query("measures == 'all regions'").set_index(["family", "method", "controls"]).rate if os.path.exists(old) else None
    lk = pd.read_csv(luck).set_index(["family", "method", "controls"]) if luck else None; rows, wide = [], {}
    for fam in sorted(t.family.unique()):
        for arm in [a for a in ARMS if a in set(t.arm)]:
            for n in MAIN:
                w = cube(t, fam, arm, n)
                if not len(w): continue
                d = dict(family=fam, method=arm, controls=n, sites=len(w), regions=w.shape[1], **targets(w, grp[w.index].to_numpy(), B))
                if old is not None and abs(d["average"] - old[fam, arm, n]) > 1.1e-5: raise SystemExit(f"{fam} {arm} {n}: average {d['average']:.6f}, published {old[fam, arm, n]:.5f}")
                if lk is not None:
                    for s in STATS + ["worst_at_a_site", "highest_pair"]:
                        for e in ("", "_low", "_high"): d[f"{s}_by_luck{e}"] = d["average"] + lk.loc[(fam, arm, n), f"{s}{e}"]
                rows.append(d)
                if n in (5, 10, 20, 50): wide[fam, f"{arm}_{n}"] = w.mean()
        w = t[(t.family == fam) & (t.arm == "unadjusted") & t.site.isin(t[(t.arm == ARMS[0]) & (t.n == 10)].site)].pivot(index="site", columns="measure", values="total")
        rows.append(dict(family=fam, method="unadjusted", controls=0, sites=len(w), regions=w.shape[1], **targets(w, grp[w.index].to_numpy(), B)))    # the same sites before calibration
    p = pd.DataFrame(rows); print("averages match the published table" if old is not None else "no published table to compare with")
    save(p, "worst-region"); a = []
    for (fam, arm), g in p[p.controls > 0].groupby(["family", "method"], sort=False):
        g = g.set_index("controls").reindex(MAIN); a.append(dict(family=fam, method=arm, **{s: answer(MAIN, g[s]) or "more than 50" for s in ["average"] + STATS + ["worst_in_other_sites", "worst_5pct_in_other_sites"]}))
    save(pd.DataFrame(a), "worst-region-answers")
    c = pd.concat({f: pd.DataFrame({k[1]: v for k, v in wide.items() if k[0] == f}) for f in sorted(t.family.unique())}, names=["family", "measure"]).reset_index(); save(c, "calibrated-by-measure")
    u = t[t.arm == "unadjusted"]; q = u.groupby(["family", "measure"]).total      # part 1: the summaries of each region the plan promised
    s = q.agg(["mean", "median", "max"]).join(q.quantile([.25, .75, .9]).unstack().set_axis(["q25", "q75", "p90"], axis=1)).join(q.agg(lambda x: (x > LIM).sum()).rename("sites_above_10")).reset_index(); save(s, "uncalibrated-by-measure-full")
    v = []
    for fam in sorted(t.family.unique()):                         # the paper's advice
        for n in (5, 10):
            x = p[(p.family == fam) & (p.method == "eb") & (p.controls == n)].iloc[0]; v.append("holds in every region" if x.worst <= LIM else "holds in most regions" if x.worst_5pct <= LIM else "fails in some regions"); print(fam, n, "shrinkage + prediction:", f"worst {x.worst:.3f}, worst 5% {x.worst_5pct:.3f}:", v[-1])
    return p

if __name__ == "__main__": main(*sys.argv[1:5])
