"""Secondary analysis 2: the empirical Bayes refit against how unusual a site is. Each site's offsets come from all its controls,
in units of the chart's own SD between sites. Usage: python3 far_sites.py charts_dir people.csv out_dir result.csv"""
import glob, os, sys
import numpy as np, pandas as pd
from refit import refit
charts, people, out, dst = sys.argv[1:5]; rows = []
who = pd.read_csv(people, usecols=["id", "site"])
for f in sorted(glob.glob(f"{charts}/*.csv")):
    measure, fam, _ = os.path.basename(f)[:-4].rsplit(".", 2); d = pd.read_csv(f).merge(who, on="id")
    for site, s in d.groupby("site"):
        if len(s) < 70: continue
        par = tuple(s[c].to_numpy()[None] for c in ["mu", "sigma", "nu"] + (["tau"] if fam == "BCT" else [])); a, b = refit(s.y.to_numpy()[None], par, fam, 2)[0][:2]
        rows.append((measure, fam, site, a / s.sd_mu.iloc[0] if s.sd_mu.iloc[0] > 0 else np.nan, b / s.sd_sigma.iloc[0] if s.sd_sigma.iloc[0] > 0 else np.nan))
z = pd.DataFrame(rows, columns=["measure", "family", "site", "z_location", "z_spread"])
t = pd.concat(pd.read_csv(f) for f in glob.glob(f"{out}/*.csv")); t = t[t.arm.isin(["eb", "adjusted"]) & t.n.isin([10, 30])]
w = t.pivot_table(index=["measure", "family", "site"], columns=["arm", "n"], values="total"); w.columns = [f"{a}_{n}" for a, n in w.columns]
r = z.merge(w.reset_index(), on=["measure", "family", "site"]); r["spread_group"] = pd.cut(r.z_spread, [-np.inf, -2, -1, 1, 2, np.inf], labels=["below -2", "-2 to -1", "-1 to 1", "1 to 2", "above 2"])
s = r.groupby(["family", "spread_group"], observed=False).agg(pairs=("site", "size"), sites=("site", "nunique"), eb_10=("eb_10", "mean"), adjusted_10=("adjusted_10", "mean"), eb_30=("eb_30", "mean"), adjusted_30=("adjusted_30", "mean")).round(4)
s.to_csv(dst); print(s.to_string())
