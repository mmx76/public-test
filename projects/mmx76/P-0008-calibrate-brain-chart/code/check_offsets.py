"""The same known-shift site through this study's own refits. Usage: python3 check_offsets.py out_dir"""
import sys
import numpy as np, pandas as pd
from scipy.stats import norm
from refit import refit, cdf, quant
from ebayes import eb_fit
from calibrate import k_reform
for fam in ("GG", "BCT"):
    d = pd.read_csv(f"{sys.argv[1]}/offset_{fam}.csv"); cols = ["mu", "sigma", "nu"] + (["tau"] if fam == "BCT" else [])
    c, t = (d[d.set == s] for s in ("cal", "test")); pc = tuple(c[x].to_numpy()[None] for x in cols); pt = tuple(t[x].to_numpy() for x in cols); y = t.y.to_numpy(); yc = c.y.to_numpy()
    for nm, o in (("refit", refit(yc[None], pc, fam, 2)[0]), ("empirical Bayes", eb_fit(yc[None], pc, fam, (.04, .1))[0][0])):
        z = norm.ppf(cdf(y, pt, o, fam)); print(f"{fam} own {nm}: offsets {o[0]:.3f}, {o[1]:.3f}; rate {np.mean(np.abs(z) > 1.96):.3f}")
    q = lambda p, par: quant(p, par, np.zeros(4), fam); pc1 = tuple(x[0] for x in pc); k = k_reform(len(yc), .05); cl = np.sort(q(.025, pc1) - yc)[k - 1]; cu = np.sort(yc - q(.975, pc1))[k - 1]
    print(f"{fam} own ReForm: rate {np.mean((y < q(.025, pt) - cl) | (y > q(.975, pt) + cu)):.3f}; no calibration {np.mean((y < q(.025, pt)) | (y > q(.975, pt))):.3f}")
