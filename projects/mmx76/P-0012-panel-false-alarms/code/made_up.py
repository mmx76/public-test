"""Made-up people in the layout of the real tables, to test every step before the real files are read. Written by AI (Claude).
    python3 made_up.py out_dir      Writes out_dir/brain/people.csv, measures.txt and out_dir/blood/blood.csv, tests.txt, steps.csv."""
import os, sys
import numpy as np, pandas as pd
from scipy.special import ndtr
import simulate as S, simulate_h2 as H                  # P-0012, locked
from refit import quant                                 # P-0008

SITES = [150, 110, 95, 90, 80, 70, 64, 60, 55, 50, 48, 46, 30, 25, 20, 12]


def draw(g, z, age, male, mu, slope, sigma, nu, tau, a, b):
    m = mu * np.exp(slope * (age - 45) / 50 + .05 * male + a); return quant(np.clip(ndtr(z), 1e-12, 1 - 1e-12), (m, sigma * np.exp(b + .1 * male), nu, tau), np.zeros(4), "BCT")


def brain(g, tests=12):
    R = S.blocks(tests, 6, .6); L = np.linalg.cholesky(R); rows = []; names = [f"{h}_r{i}_{k}" for k in ("thickness", "area") for h in ("lh", "rh") for i in range(tests // 4)]
    for s, N in enumerate(SITES):
        age, male, z = g.uniform(18, 75, N), g.integers(0, 2, N), g.standard_normal((N, tests)) @ L.T
        v = {n: draw(g, z[:, j], age, male, 3. if "thick" in n else 900., -.15, .06, 1., 12., g.normal(0, .035), g.normal(0, .1)) for j, n in enumerate(names)}
        rows.append(pd.DataFrame(dict(id=np.arange(N) + 1000 * s, study="x", institution="", site=s, age=age.round(1), sex=male, group=f"study:{s - s % 2 if s < 6 else s}", **{n: x.round(3 if "thick" in n else 0) for n, x in v.items()})))
    d = pd.concat(rows, ignore_index=True); d["fold"] = d.group.map({u: i % 5 for i, u in enumerate(sorted(d.group.unique()))}); return d, names


def blood(g, N=700):
    R = H.blood_like(); L = np.linalg.cholesky(R); names = [f"T{j:02d}" for j in range(19)]; rows, steps = [], []
    for r, c in enumerate(("2013-2014", "2015-2016", "2017-2018", "2021-2023")):
        age, male, z = g.integers(20, 80, N).astype(float), g.integers(0, 2, N), g.standard_normal((N, 19)) @ L.T; u = g.integers(0, 30, N)
        d = dict(id=np.arange(N) + 10_000 * r, round=c, age=age, sex=np.where(male, "male", "female"), stratum=100 * r + u // 2, psu=1 + u % 2, w=(x := g.gamma(1.5, size=N)) / x.mean())
        for j, n in enumerate(names):
            sg = .05 + .02 * j; v = draw(g, z[:, j], age, male, 100., .1, sg, .3, 10., g.normal(0, .3 * sg), g.normal(0, .06)); st = [1., .1][j % 2]; d[n] = np.maximum(np.round(v / st) * st, st / 2); steps.append((c, n, st))
        rows.append(pd.DataFrame(d))
    return pd.concat(rows), names, pd.DataFrame(steps, columns=["round", "test", "step"])


if __name__ == "__main__":
    o = sys.argv[1]; g = np.random.default_rng(int(sys.argv[2]) if len(sys.argv) > 2 else 1); [os.makedirs(f"{o}/{x}", exist_ok=True) for x in ("brain", "blood")]
    d, n = brain(g); d.to_csv(f"{o}/brain/people.csv", index=False); open(f"{o}/brain/measures.txt", "w").write("\n".join(n) + "\n")
    d, n, s = blood(g); d.to_csv(f"{o}/blood/blood.csv", index=False); s.to_csv(f"{o}/blood/steps.csv", index=False); open(f"{o}/blood/tests.txt", "w").write("\n".join(n) + "\n")
