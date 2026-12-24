"""Do the calibration refits finish within their limit of 40 steps? Refits with 40 and 400 steps are compared, on the calibration samples of run.py (added 23 December 2026).
Usage: python3 check_small_fits.py charts_dir people.csv [charts] [draws]"""
import glob, sys, zlib
import numpy as np, pandas as pd
from refit import refit
from run import params
charts, people = sys.argv[1:3]; K, D = (int(sys.argv[i]) if len(sys.argv) > i else d for i, d in ((3, 40), (4, 100)))
fs = sorted(glob.glob(f"{charts}/*.csv")); fs = [fs[i] for i in np.random.default_rng(1).choice(len(fs), K, replace=False)]; who = pd.read_csv(people, usecols=["id", "site"]); rows = []
for f in fs:
    fam = f.rsplit(".", 3)[1]
    for site, s in pd.read_csv(f).merge(who, on="id").groupby("site"):
        s = s.sort_values("id"); N = len(s)
        if N < 70: continue
        par = params(s, fam); y = s.y.to_numpy(); o = np.argsort(np.random.default_rng([0, zlib.crc32(str(site).encode())]).random((D, N)), axis=1); sd = np.maximum(np.array([s.sd_mu.iloc[0], s.sd_sigma.iloc[0]]), 1e-4)
        for n in (5, 10, 20, 50):
            i = o[:, :n]
            for nm, pr in (("MLE", None), ("shrinkage", sd)):
                a, b = (refit(y[i], tuple(p[i] for p in par), fam, 2, it=t, prior=pr)[:, :2] for t in (40, 400)); u = np.median(par[1]); d = np.abs(a - b) / [u, 1]
                rows.append((fam, nm, n, len(d), (d.max(1) > 1e-3).sum(), d.max()))
t = pd.DataFrame(rows, columns=["family", "method", "controls", "fits", "moved", "largest"]); t = t.groupby(["family", "method", "controls"]).agg(fits=("fits", "sum"), moved=("moved", "sum"), largest=("largest", "max")); print(t.to_string()); print("moved: more than 0.001 of a person's SD in location, or 0.1% in scale. fits", t.fits.sum(), "moved", t.moved.sum())
