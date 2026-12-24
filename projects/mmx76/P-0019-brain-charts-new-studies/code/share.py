"""Copies the results tables to the shared folder. Long tables are turned on their side (one row per measure or site), so that each has under 500 rows.
Usage: python3 share.py tables_folder out_folder results_folder"""
import glob, os, sys
import pandas as pd
from report import load, LABEL
from measures import MAIN
tab, out, res = sys.argv[1:4]; os.makedirs(res, exist_ok=True); SHORT = {"openbhb": "OpenBHB", "2022": "2022", "no chart": "no chart", "OpenBHB chart": "OpenBHB", "2022 charts": "2022"}
def wide(t, rows, cols, values, name):
    t = t.copy(); t["chart"] = t.chart.map(SHORT); t["method"] = t.method.replace(LABEL); w = t.pivot_table(index=rows, columns=cols, values=values, sort=False); w.columns = [": ".join(map(str, c)) if isinstance(c, tuple) else c for c in w.columns]; w.reset_index().to_csv(f"{res}/{name}.csv", index=False, float_format="%.4g")
for f in sorted(glob.glob(f"{tab}/*.csv")):
    n = os.path.basename(f)[:-4]; t = pd.read_csv(f)
    if n == "false-positives-by-site": wide(t, ["test", "cohort", "site", "people", "measures"], ["chart", "method"], "false_positives", n)
    elif n == "pfactor-by-measure": wide(t, ["measure"], ["chart", "method"], ["r", "q"], n)
    elif n == "patients-by-measure":
        for c, g in t.groupby("comparison"): wide(g, ["measure"], ["chart", "method"], ["estimate", "q"], "patients-" + c.replace(",", "").replace(" ", "-"))
    else: t.to_csv(f"{res}/{n}.csv", index=False)
T = pd.concat([load(out, "groups."), load(out, "outcome.")]); T = T[(T.effect == "null") & T.measure.isin(MAIN) & T.method.isin(["centile|rank", "z|plain", "chart|none", "chart|spl", "none|lin", "none|spl"])]      # false positives by measure, averaged over sites and cohorts
q = T.groupby(["run", "chart", "method", "measure", "cohort"]).rejected.mean().groupby(["run", "chart", "method", "measure"]).mean().mul(100).reset_index(); wide(q.rename(columns={"run": "test"}), ["measure"], ["test", "chart", "method"], "rejected", "false-positives-by-measure")
for f in sorted(glob.glob(f"{res}/*.csv")): n = len(pd.read_csv(f)); print(os.path.basename(f), n, "" if n <= 500 else "TOO LONG")
