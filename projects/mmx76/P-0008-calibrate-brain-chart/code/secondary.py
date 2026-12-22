"""Secondary analyses 6 and 7 of the plan: 90% and 99% intervals (with a simulated site of 500 people for the sizes real sites can't
support), and calibration controls of a different age. The methods are those of the hypotheses.
Usage: python3 secondary.py charts_dir people.csv out_dir [draws] [workers]. One output file per chart file, resumable."""
import os, sys, zlib, warnings
import numpy as np, pandas as pd
from multiprocessing import Pool
from calibrate import site_measure
from run import ARMS, COLS, MAIN, EXTRA
from refit import quant
warnings.filterwarnings("ignore"); LEVELS = {.10: .20, .01: .02}          # interval's alpha: limit on the average rate, double the target

def one(a):
    f, people, out, draws = a; name = os.path.basename(f)[:-4]; measure, fam, _ = name.rsplit(".", 2); dst = f"{out}/{name}.csv"
    if os.path.exists(dst): return name
    d = pd.read_csv(f).merge(pd.read_csv(people, usecols=["id", "site", "group", "age"]), on="id"); rows = []
    for site, s in d.groupby("site"):
        s = s.sort_values("id"); y = s.y.to_numpy(); N = len(y); sd = (s.sd_mu.iloc[0], s.sd_sigma.iloc[0])
        par = tuple(s[c].to_numpy() for c in (["mu", "sigma", "nu"] + (["tau"] if fam == "BCT" else []))); kw = dict(draws=draws, key=str(site), prior=sd, arms=ARMS["main"])
        if N >= 70:
            fits = {}
            for al in LEVELS: rows += [r + (f"level_{1 - al:.2f}", site, N) for r in site_measure(y, par, fam, MAIN + EXTRA + ([199] if al == .01 else []), alpha=al, fits=fits, **kw)]
        if N >= 80:
            by_age = np.argsort(s.age.to_numpy(), kind="stable"); mix = np.random.default_rng([2, zlib.crc32(str(site).encode())]).permutation(N); h = N // 2
            for nm, (p, q) in dict(young_to_old=(by_age[:h], by_age[h:]), old_to_young=(by_age[h:], by_age[:h]), random_1=(mix[:h], mix[h:]), random_2=(mix[h:], mix[:h])).items():
                rows += [r + (nm, site, N) for r in site_measure(y, par, fam, [30], pools=(p, q), **kw)]
    if int(name.rsplit(".", 1)[1]) == zlib.crc32(measure.encode()) % 5:          # one simulated site per measure and family
        g = np.random.default_rng([3, zlib.crc32(f"{measure}.{fam}".encode())]); s = d.iloc[g.integers(0, len(d), 500)]; sd = (s.sd_mu.iloc[0], s.sd_sigma.iloc[0])
        par = tuple(s[c].to_numpy() for c in (["mu", "sigma", "nu"] + (["tau"] if fam == "BCT" else []))); off = np.array([g.normal(0, sd[0]), g.normal(0, sd[1]), 0, 0])
        rows += [r + ("simulated_0.99", "simulated", 500) for r in site_measure(quant(g.random(500), par, off, fam), par, fam, [50, 80, 100, 120, 199, 300], alpha=.01, draws=draws, key=measure, prior=sd, arms=ARMS["main"])]
    t = pd.DataFrame(rows, columns=COLS + ["analysis", "site", "N"]).assign(measure=measure, family=fam); t.to_csv(dst + ".tmp", index=False); os.replace(dst + ".tmp", dst); return name

if __name__ == "__main__":
    charts, people, out = sys.argv[1:4]; draws = int(sys.argv[4]) if len(sys.argv) > 4 else 1000; os.makedirs(out, exist_ok=True)
    fs = sorted(f"{charts}/{f}" for f in os.listdir(charts) if f.endswith(".csv"))
    with Pool(int(sys.argv[5]) if len(sys.argv) > 5 else os.cpu_count()) as p: list(p.imap_unordered(one, [(f, people, out, draws) for f in fs]))
