"""Part 1 and part 2 for every site, measure and family. Resumable: each chart file gives one output file.
Usage: python3 run.py charts_dir people.csv out_dir [draws] [workers] [main|more|all]
main: part 1 and the methods of the hypotheses. more: refits of three and four parameters. The default is both.
A chart file is <measure>.<family>.<fold>.csv with id, y, mu, sigma, nu[, tau], and sd_mu, sd_sigma (site effect SDs)."""
import os, sys, warnings
import numpy as np, pandas as pd
from multiprocessing import Pool
from calibrate import site_measure, unadjusted
warnings.filterwarnings("ignore")
MAIN, EXTRA = [5, 8, 10, 12, 15, 20, 25, 30, 40, 50], [60, 80, 100, 120]
ARMS = dict(main=["loc", "plain", "adjusted", "eb", "reform"], more=["three", "four"], all=None)
COLS = "n arm total lower upper beta_a beta_b width shift_lower shift_upper".split()

TAU_MAX = 1e5                                                    # above this BCT is normal to 5 digits, and larger values lose precision

def params(s, fam):
    """Chart parameters of the people in s, as arrays."""
    p = [s[c].to_numpy(float) for c in ("mu", "sigma", "nu")]; return tuple(p + [np.minimum(s.tau.to_numpy(float), TAU_MAX)] if fam == "BCT" else p)

def one(a):
    f, people, out, draws, stage = a; name = os.path.basename(f)[:-4]; measure, fam, _ = name.rsplit(".", 2); dst = f"{out}/{name}.{stage}.csv"
    if os.path.exists(dst): return name
    d = pd.read_csv(f).merge(pd.read_csv(people, usecols=["id", "site", "group"]), on="id"); rows = []
    for site, s in d.groupby("site"):
        s = s.sort_values("id"); y = s.y.to_numpy(); N = len(y)       # fixed order, so all measures share the draws
        if N < 20: continue
        par = params(s, fam)
        _, _, lo, hi = unadjusted(y, par, fam)
        if stage != "more": rows.append((0, "unadjusted", lo + hi, lo, hi) + (np.nan,) * 5 + (site, N))
        if N >= 70:
            sd = (s.sd_mu.iloc[0], s.sd_sigma.iloc[0])
            rows += [r + (site, N) for r in site_measure(y, par, fam, MAIN + EXTRA, draws=draws, key=str(site), prior=sd, arms=ARMS[stage])]
    t = pd.DataFrame(rows, columns=COLS + ["site", "N"]).assign(measure=measure, family=fam)
    t.to_csv(dst + ".tmp", index=False); os.replace(dst + ".tmp", dst); return name

if __name__ == "__main__":
    charts, people, out = sys.argv[1:4]; draws = int(sys.argv[4]) if len(sys.argv) > 4 else 1000
    stage = sys.argv[6] if len(sys.argv) > 6 else "all"; os.makedirs(out, exist_ok=True); fs = sorted(f"{charts}/{f}" for f in os.listdir(charts) if f.endswith(".csv"))
    with Pool(int(sys.argv[5]) if len(sys.argv) > 5 else os.cpu_count()) as p:
        for i, nm in enumerate(p.imap_unordered(one, [(f, people, out, draws, stage) for f in fs]), 1): print(i, "/", len(fs), nm, flush=True)
