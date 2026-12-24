"""Which regions fail, and whether the site or the chart's shape goes with it (amendment of 23 December 2026).
From all of a site's people: its offsets in units of the chart's SD between sites, and the rate left once both offsets are fitted to everyone.
Offsets in spread are held within 5 SDs, because some charts estimate almost no difference in spread between sites, which makes the unit close to zero.
Usage: python3 regions_why.py charts_dir people.csv out_dir results_dir"""
import glob, os, sys
import numpy as np, pandas as pd
from scipy.stats import norm, spearmanr
from refit import refit, cdf
from run import params
from report import GLOBAL, LIM
from regions import ARMS, TOP, load, cube

def site_facts(charts, people):
    who = pd.read_csv(people, usecols=["id", "site"], dtype={"site": str}); rows = []
    for f in sorted(glob.glob(f"{charts}/*.csv")):
        measure, fam, _ = os.path.basename(f)[:-4].rsplit(".", 2)
        if measure in GLOBAL: continue
        for site, s in pd.read_csv(f).merge(who, on="id").groupby("site"):
            if len(s) < 70: continue
            par = params(s, fam); y = s.y.to_numpy(); o = refit(y[None], tuple(p[None] for p in par), fam, 2)[0]; z = norm.ppf(np.clip(cdf(y, par, o, fam), 1e-12, 1 - 1e-12))
            sd = lambda v, k: v / s[k].iloc[0] if s[k].iloc[0] > 0 else np.nan
            rows.append((fam, measure, site, sd(o[0], "sd_mu"), sd(o[1], "sd_sigma"), (abs(z) > norm.ppf(.975)).mean() - .05))
    return pd.DataFrame(rows, columns=["family", "measure", "site", "location", "spread", "misfit"])

def main(charts, people, out, res):
    t = load(out); f = site_facts(charts, people); rows, names, sites = [], [], []
    for fam, q in f.groupby("family"):
        r = q.groupby("measure").agg(location=("location", lambda v: v.abs().mean()), spread=("spread", lambda v: v.clip(-5, 5).mean()), wide_sites=("spread", lambda v: (v > 2).sum()), misfit=("misfit", "mean"))
        for arm in ARMS:
            for n in (5, 10, 50):
                w = cube(t, fam, arm, n); m = w.mean(); x = q.set_index(["site", "measure"]).join(w.stack().rename("rate"), how="inner"); hi = x[x.rate > LIM]
                rows.append(dict(family=fam, method=arm, controls=n, **{f"rank_correlation_{k}": spearmanr(m[r.index], r[k], nan_policy="omit")[0] for k in ("location", "spread", "misfit")}, pairs=len(x), pairs_above_10=len(hi),
                                 of_those_spread_above_1=(hi.spread > 1).mean(), of_those_misfit_above_2_points=(hi.misfit > .02).mean(), all_spread_above_1=(x.spread > 1).mean(), all_misfit_above_2_points=(x.misfit > .02).mean()))
                if arm in ("ebplain", "eb") and n in (5, 10): sites += [dict(family=fam, method=arm, controls=n, site=s, regions_above_10=int(c), highest=x.rate.xs(s, level="site").max()) for s, c in (w > LIM).sum(axis=1).items()]
                if n == 10:
                    for i, k in enumerate(m.sort_values(ascending=False).index[:TOP], 1): names.append(dict(family=fam, method=arm, rank=i, measure=k, rate=m[k], highest_site=w[k].max(), sites_above_10=int((w[k] > LIM).sum()), **r.loc[k]))
    for d, n in ((pd.DataFrame(rows), "worst-region-why"), (pd.DataFrame(names), "worst-regions-at-10"), (pd.DataFrame(sites), "worst-region-by-site")): d.round(4).to_csv(f"{res}/{n}.csv", index=False); print(n, len(d))
    print(pd.DataFrame(rows).query("controls == 10").round(2).to_string(index=False))

if __name__ == "__main__": main(*sys.argv[1:5])
