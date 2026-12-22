"""Secondary analyses 6 and 7 of the plan: 90% and 99% intervals, and calibration controls of a different age.
Usage: python3 secondary.py charts_dir people.csv out_dir [draws] [workers]. One output file per chart file, resumable."""
import os, sys, zlib, warnings
import numpy as np, pandas as pd
from multiprocessing import Pool
from calibrate import site_measure
from run import COLS, MAIN, EXTRA
warnings.filterwarnings("ignore"); LEVELS = {.10: .20, .01: .02}          # interval's alpha: limit on the average rate, double the target

def one(a):
    f, people, out, draws = a; name = os.path.basename(f)[:-4]; measure, fam, _ = name.rsplit(".", 2); dst = f"{out}/{name}.csv"
    if os.path.exists(dst): return name
    d = pd.read_csv(f).merge(pd.read_csv(people, usecols=["id", "site", "group", "age"]), on="id"); rows = []
    for site, s in d.groupby("site"):
        s = s.sort_values("id"); y = s.y.to_numpy(); N = len(y); sd = (s.sd_mu.iloc[0], s.sd_sigma.iloc[0])
        par = tuple(s[c].to_numpy() for c in (["mu", "sigma", "nu"] + (["tau"] if fam == "BCT" else []))); kw = dict(draws=draws, key=str(site), prior=sd)
        if N >= 70:
            for al in LEVELS: rows += [r + (f"level_{1 - al:.2f}", site, N) for r in site_measure(y, par, fam, MAIN + EXTRA + ([199] if al == .01 else []), alpha=al, **kw)]
        if N >= 80:
            by_age = np.argsort(s.age.to_numpy(), kind="stable"); mix = np.random.default_rng([2, zlib.crc32(str(site).encode())]).permutation(N); h = N // 2
            for nm, (p, q) in dict(young_to_old=(by_age[:h], by_age[h:]), old_to_young=(by_age[h:], by_age[:h]), random_1=(mix[:h], mix[h:]), random_2=(mix[h:], mix[:h])).items():
                rows += [r + (nm, site, N) for r in site_measure(y, par, fam, [30], pools=(p, q), **kw)]
    t = pd.DataFrame(rows, columns=COLS + ["analysis", "site", "N"]).assign(measure=measure, family=fam); t.to_csv(dst + ".tmp", index=False); os.replace(dst + ".tmp", dst); return name

if __name__ == "__main__":
    charts, people, out = sys.argv[1:4]; draws = int(sys.argv[4]) if len(sys.argv) > 4 else 1000; os.makedirs(out, exist_ok=True)
    fs = sorted(f"{charts}/{f}" for f in os.listdir(charts) if f.endswith(".csv"))
    with Pool(int(sys.argv[5]) if len(sys.argv) > 5 else os.cpu_count()) as p: list(p.imap_unordered(one, [(f, people, out, draws) for f in fs]))
