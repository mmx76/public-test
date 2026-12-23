"""Compare third_check.R with the main tables, on the same measures. Usage: python3 compare_third.py third.csv out out_more out_sec results_dir"""
import sys, glob, os, pandas as pd
t = pd.read_csv(sys.argv[1]); ms = set(t.measure); K = ["family", "arm", "alpha", "analysis", "n", "site", "measure"]
t[["arm", "alpha"]] = t.arm.str.split(" ", expand=True); t["alpha"] = t.alpha.astype(float); t["arm"] = t.arm.replace({"shrunk": "ebplain"})
def load(d): return pd.concat(pd.read_csv(f) for f in glob.glob(f"{d}/*.csv") if os.path.basename(f).split(".")[0] in ms)
a = pd.concat([load(sys.argv[2]), load(sys.argv[3])]).assign(alpha=.05, analysis="random"); s = load(sys.argv[4]); lv = s.analysis.str.startswith("level_")
s["alpha"] = .05; s.loc[lv, "alpha"] = (1 - s.analysis[lv].str[6:].astype(float)).round(2); s["analysis"] = s.analysis.where(~lv, "random").replace({"random_1": "halves", "random_2": "halves"})
m = pd.concat([a, s])[K + ["total"]].groupby(K, as_index=False).total.mean(); j = t.merge(m, on=K, suffixes=("_third", "_main")); g = ["alpha", "analysis", "family", "arm", "n"]
j = j.dropna(subset=["total_third", "total_main"]); r = j.groupby(g + ["site"])[["total_third", "total_main"]].mean().groupby(g).mean().mul(100); r["gap"] = r.total_third - r.total_main; r["sites"] = j.groupby(g).site.nunique()
r = r.round(3).reset_index(); r.to_csv(f"{sys.argv[5]}/third-calculation.csv", index=False); r["g"] = r.gap.abs(); print(len(ms), "measures", len(r), "rows")
print(r.groupby(["alpha", "analysis", "n"]).g.agg(["max", "mean"]).round(2)); print(r.sort_values("g").tail(12).to_string())
o = pd.read_csv(sys.argv[1].replace("csv", "offsets.csv")); print(len(o), "samples; largest gap, % of SD:", (100 * o.gap_mu.abs() / o.sd_mu).max(), (100 * o.gap_sigma.abs() / o.sd_sigma).max(), "P99.9", (100 * o.gap_mu.abs() / o.sd_mu).quantile(.999), (100 * o.gap_sigma.abs() / o.sd_sigma).quantile(.999))
