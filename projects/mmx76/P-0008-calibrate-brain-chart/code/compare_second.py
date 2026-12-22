"""The separate R calculation against the main results, same measures. Usage: python3 compare_second.py out_dir second.csv table.csv"""
import glob, sys
import pandas as pd
a = pd.concat(pd.read_csv(f) for f in glob.glob(f"{sys.argv[1]}/*.csv")); b = pd.read_csv(sys.argv[2]); k = ["family", "site", "measure", "n", "arm"]
assert not b.duplicated(k).any(); m = b.merge(a[k + ["total"]], on=k, suffixes=("_second", "_main"), how="left"); assert m.notna().all().all()
u = m[m.n == 0]; print("uncalibrated:", len(u), "site and measure pairs, largest gap", abs(u.total_second - u.total_main).max())
print("mean over sites:", (100 * u.groupby(["family", "site"])[["total_second", "total_main"]].mean().groupby("family").mean()).round(2).to_dict())
g = (100 * m[m.n > 0].groupby(["family", "arm", "n"])[["total_second", "total_main"]].mean()); g["gap"] = g.total_second - g.total_main; g.round(3).to_csv(sys.argv[3]); print(g.round(2).unstack("n").to_string()); print("largest gap, points", g.gap.abs().max().round(2), g.gap.abs().groupby("arm").max().round(2).to_dict())
