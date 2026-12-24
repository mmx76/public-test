"""Section 8.3: a simulation of which part of a chart does the harm. Values are drawn from one chart at the real sites' ages and sexes (no brain value is used),
and scored with that chart after swapping in the other chart's average, spread or shape, one at a time and all together.
Usage: python3 which_part.py data_folder out_folder [workers] [repeats]"""
import os, sys, zlib
import numpy as np, pandas as pd
from multiprocessing import Pool
from engine import *
from methods import run_batch
from run import sites, read_chart, design, SEED
from measures import MAIN

def one(a):
    root, out, name, truth, other, kind, S = a; f = f"{out}/part_{truth}_{kind}.{name}.csv"
    if os.path.exists(f): return
    d = sites(root); d = d[d.site == name]; age, male = d.age.to_numpy(float), d.male.to_numpy(int); T, W = (read_chart(root, c, age, male, MAIN) for c in (truth, other)); n0 = len(age); rng = np.random.default_rng([SEED, 9, zlib.crc32(f"{name}{truth}{kind}".encode())])
    site = dict(age=age, male=male, scan=np.zeros(n0, int), sd=np.exp(T.lsig).mean(0), n=n0); p = T.prior
    charts = {"nothing": T, "average": Chart("GG", W.lmu, T.lsig, T.nu, prior=p), "spread": Chart("GG", T.lmu, W.lsig, T.nu, prior=p), "shape": Chart("GG", T.lmu, T.lsig, W.nu, prior=p), "all three": Chart("GG", W.lmu, W.lsig, W.nu, prior=p)}
    idx, x, group = design(kind, dict(n=400, upto=1), site, S, rng); step = max(2, 6000 // idx.shape[1]); res = {}
    def draw(ix): sg = np.exp(T.lsig[ix]); th = 1 / (sg * T.nu) ** 2; return T.lmu[ix] + np.log(rng.gamma(th) / th) / T.nu
    for i in range(0, S, step):
        s = slice(i, min(S, i + step))
        for k, v in run_batch(site, charts, draw, idx[s], x[s], group, extra=False).items(): res[k] = res.get(k, 0) + v[0] * (s.stop - s.start)
    pd.concat([pd.DataFrame(dict(site=name, truth=truth, kind=kind, wrong=c, method=m, measure=MAIN, rejected=v / S)) for (c, e, m), v in res.items() if m in ("centile|rank", "z|plain", "chart|none", "chart|lin", "chart|spl")]).to_csv(f, index=False)

if __name__ == "__main__":
    root, out = sys.argv[1:3]; W = int(sys.argv[3]) if len(sys.argv) > 3 else 4; S = int(sys.argv[4]) if len(sys.argv) > 4 else 300; os.makedirs(out, exist_ok=True)
    with Pool(W) as p: list(p.imap_unordered(one, [(root, out, n, t, o, k, S) for n in sites(root).site.unique() for t, o in (("2022", "openbhb"), ("openbhb", "2022")) for k in ("groups", "outcome")]))
