"""The worst-region scripts on made-up sites, with the true chart standing in for the fitted one.
40 regions share a common factor. In one the sites are far more variable than the chart expects, and in one the tails are heavier than the chart's."""
import subprocess, sys, tempfile
import numpy as np, pandas as pd
from scipy.stats import norm, t as T
from refit import quant
from regions import stats
g = np.random.default_rng(5); tmp = tempfile.mkdtemp(); J, SD, SG = 40, (.05, .1), .08; import os
sizes = [75, 90, 110, 150, 150, 200, 240, 300, 90, 80]; ms = [f"lh_r{j:02d}_thickness" for j in range(J)]; WIDE, HEAVY = 7, 23; ms[3], ms[4] = "lh_entorhinal_thickness", "rh_entorhinal_thickness"
people = pd.DataFrame([dict(id=f"p{s}_{i:03d}", site=f"s{s}", group=f"g{s // 2}", fold=s // 2) for s, N in enumerate(sizes) for i in range(N)]); os.makedirs(f"{tmp}/charts"); os.makedirs(f"{tmp}/res"); people.to_csv(f"{tmp}/people.csv", index=False)
z = .55 * g.standard_normal((len(people), 1)) + np.sqrt(1 - .55 ** 2) * g.standard_normal((len(people), J)); z[:, HEAVY] = T.ppf(norm.cdf(z[:, HEAVY]), 2.2) / 1.5
for j, m in enumerate(ms):
    o = {s: (g.normal(0, SD[0]), g.normal(0, SD[1]) + (.55 if j == WIDE else 0), 0, 0) for s in people.site.unique()}; o = np.array([o[s] for s in people.site])
    p = dict(mu=np.full(len(people), 1.), sigma=np.full(len(people), SG), nu=np.full(len(people), 1.)); y = quant(np.clip(norm.cdf(z[:, j]), 1e-12, 1 - 1e-12), tuple(p.values()), o, "GG")
    for k in people.fold.unique(): pd.DataFrame(dict(id=people.id, y=y, **p, sd_mu=SD[0], sd_sigma=SD[1]))[people.fold == k].to_csv(f"{tmp}/charts/{m}.GG.{k}.csv", index=False)
r = lambda *a: subprocess.run([sys.executable, *a], check=True)
r("run.py", f"{tmp}/charts", f"{tmp}/people.csv", f"{tmp}/out", "200", "4", "main"); r("regions_luck.py", f"{tmp}/charts", f"{tmp}/people.csv", f"{tmp}/luck.csv", "20", "4", "200")
r("regions.py", f"{tmp}/out", f"{tmp}/people.csv", f"{tmp}/res", f"{tmp}/luck.csv"); r("regions_why.py", f"{tmp}/charts", f"{tmp}/people.csv", f"{tmp}/out", f"{tmp}/res"); r("regions_figure.py", f"{tmp}/res", sys.argv[1] if len(sys.argv) > 1 else f"{tmp}/fig", "made-up data")
w = pd.read_csv(f"{tmp}/res/worst-region.csv").set_index(["method", "controls"]); L = pd.read_csv(f"{tmp}/luck.csv").set_index(["method", "controls"])
c = ["average", "worst", "worst_by_luck", "worst_by_luck_high", "worst_5pct", "worst_in_other_sites", "worst_at_a_site", "worst_region"]; print(w.loc[(slice(None), [5, 10, 50]), c].round(3).to_string())
assert w.loc[("eb", 10), "worst_region"] == ms[WIDE], "shrinkage: the region with unusual sites should be the worst"
assert w.loc[("adjusted", 50), "worst_region"] == ms[HEAVY], "MLE: the region with the wrong shape should be the worst"
assert w.loc[("eb", 10), "worst"] > w.loc[("eb", 10), "worst_by_luck_high"] and w.loc[("eb", 10), "worst_in_other_sites"] > .08
assert abs(L.loc[("plain", 5), "average"] - .185) < .006 and abs(L.loc[("adjusted", 10), "average"] - .05) < .003 and abs(L.loc[("reform", 10), "average"] - 2 / 11) < .003   # theory in the plan
r("regions_named.py", f"{tmp}/people.csv", f"{tmp}/res", f"{tmp}/out"); e = pd.read_csv(f"{tmp}/res/named-regions.csv"); assert set(e.measure) == {ms[3], ms[4]} and len(e) == 2 * 26 and (e.band_low.dropna() < e.band_high.dropna()).all()
from hippocampus import columns
assert columns(["participant_id", "lHip_GM_Vol", "rHip_GM_Vol", "lHip_CSF_Vol", "rHip_CSF_Vol", "lParHipGy_GM_Vol", "rParHipGy_GM_Vol"]) == {"lh_hippocampus_cat12": "lHip_GM_Vol", "rh_hippocampus_cat12": "rHip_GM_Vol"}
assert np.allclose(stats(np.arange(204.))[:2], [203, 198.5])
print("all checks pass", tmp)
