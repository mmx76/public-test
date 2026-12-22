"""Made-up people through prepare, run and report, with the true chart standing in for the fitted one."""
import os, shutil, subprocess, sys, tempfile
import numpy as np, pandas as pd
from prepare import prepare
from refit import quant
tmp = tempfile.mkdtemp(); g = np.random.default_rng(11); SD = (.05, .1); rows = []
for s in range(30):
    N = int(g.choice([25, 40, 75, 90, 130, 200])); st = ["ABIDE1", "ABIDE2", "CoRR", "S4", "S5", "S6", "S7"][s % 7]
    rows.append(pd.DataFrame(dict(study=st, institution=f"i{s // 2}", site=f"s{s:02d}", age=g.uniform(8, 40, N), sex=g.integers(0, 2, N))))
d = pd.concat(rows, ignore_index=True); d["id"] = [f"p{i:05d}" for i in range(len(d))]; ms = ["lh_a_thickness", "rh_b_area"]
charts = f"{tmp}/charts"; os.makedirs(charts)
for m in ms: d[m] = 1.
d.loc[3, "age"] = np.nan; e = prepare(d, ms); assert len(e) == len(d) - 1; print("fold sizes", e.fold.value_counts().sort_index().tolist())
assert e.groupby("group").fold.nunique().max() == 1
FIT = shutil.which("Rscript") is not None        # with R: charts are really fitted; without: the true chart stands in
off = {(m, s): (g.normal(0, SD[0]), g.normal(0, SD[1])) for m in ms for s in e.site.unique()}
for m, fam in zip(ms, ("GG", "BCT")):             # one measure made from each family
    o = np.array([off[m, s] + (0, 0) for s in e.site])
    p = dict(mu=np.exp(.05 * e.sex - .004 * e.age).to_numpy(), sigma=np.exp(-2.4 + .005 * e.age).to_numpy(), nu=np.full(len(e), 1.5))
    if fam == "BCT": p["tau"] = np.full(len(e), 12.)
    e[m] = quant(g.random(len(e)), tuple(p.values()), o, fam)
    if not FIT:
        for k in range(5): pd.DataFrame(dict(id=e.id, y=e[m], **p, sd_mu=SD[0], sd_sigma=SD[1]))[e.fold == k].to_csv(f"{charts}/{m}.{fam}.{k}.csv", index=False)
e.to_csv(f"{tmp}/people.csv", index=False)
if FIT:
    open(f"{tmp}/measures.txt", "w").write("\n".join(ms) + "\n")
    subprocess.run(["Rscript", "fit_charts.R", f"{tmp}/people.csv", f"{tmp}/measures.txt", charts], check=True)
    c = pd.concat(pd.read_csv(f"{charts}/{f}") for f in os.listdir(charts)); print("site SDs, location and spread:", c.sd_mu.median().round(3), c.sd_sigma.median().round(3), "true", SD)
subprocess.run([sys.executable, "run.py", charts, f"{tmp}/people.csv", f"{tmp}/out", "40"], check=True, stdout=subprocess.DEVNULL)
subprocess.run([sys.executable, "report.py", f"{tmp}/out", f"{tmp}/people.csv"], check=True)
subprocess.run([sys.executable, "far_sites.py", charts, f"{tmp}/people.csv", f"{tmp}/out", f"{tmp}/far_sites.csv"], check=True)
subprocess.run([sys.executable, "figures.py", f"{tmp}/out", f"{tmp}/figures", "Made-up data"], check=True); assert len(os.listdir(f"{tmp}/figures")) == 3
