"""My refit against gamlss2charts (z-scores) and my ReForm step against the ReForm package. Usage: python3 check_packages.py out_dir"""
import sys
import numpy as np, pandas as pd
from scipy.stats import norm
from refit import refit, cdf, ll
from calibrate import k_reform
for fam in ("GG", "BCT"):
    d = pd.read_csv(f"{sys.argv[1]}/oos_{fam}.csv"); cols = ["mu", "sigma", "nu"] + (["tau"] if fam == "BCT" else []); g = []; dl = []
    for _, s in d.groupby("j"):
        par = tuple(s[c].to_numpy()[None] for c in cols); y = s.y.to_numpy()[None]; o = refit(y, par, fam, 2)
        g.append(np.abs(norm.ppf(cdf(y, par, o[:, None], fam))[0] - s.z.to_numpy()).max())
    g = np.array(g); print(fam, "refit vs gamlss2charts:", len(g), "samples, largest z gap: median", np.median(g).round(5), "P90", np.percentile(g, 90).round(4), "max", g.max().round(4), "within 0.01:", (g < .01).sum())
    r = pd.read_csv(f"{sys.argv[1]}/reform_{fam}.csv"); e = []
    for _, s in r.groupby("j"):
        k = k_reform(len(s), .05); e.append(max(abs(np.sort(s.lower - s.y)[k - 1] - s.cl.iloc[0]), abs(np.sort(s.y - s.upper)[k - 1] - s.cu.iloc[0])))
    print(fam, "ReForm step vs package:", len(e), "samples, largest gap", max(e))
