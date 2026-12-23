"""What the published rates become when the charts that stopped at gamlss2's step limit are replaced by their refits (added 23 December 2026).
Usage: python3 check_limit_rates.py limit_dir before_dir after_dir results_dir
limit_dir: from check_limit.R. before_dir and after_dir: outputs of run.py (main or more) or secondary.py for those charts, as published and refitted, with the same calibration samples.
Prints, for each average over the 204 measures, the largest change from replacing them. Writes chart-step-limit.csv if results_dir is given."""
import glob, os, sys
import numpy as np, pandas as pd
from report import GLOBAL
def load(d): t = pd.concat(pd.read_csv(f, dtype={"site": str}).assign(fold=os.path.basename(f).split(".")[2]) for f in glob.glob(f"{d}/*.csv")); return t[~t.measure.isin(GLOBAL)]
def change(before, after, J=204):
    a, b = load(before), load(after); k = [c for c in a.columns if c in ("family", "measure", "site", "n", "arm", "analysis")]
    if len(a) != len(b): raise SystemExit("the two sets differ")
    d = b.set_index(k).total.sort_index() - a.set_index(k).total.sort_index()
    if d.isna().any(): raise SystemExit("the two sets differ")
    g = [c for c in k if c != "measure"]; s = d.groupby(g).sum() / J; return d, s.groupby([c for c in g if c != "site"]).mean(), s
if __name__ == "__main__":
    limit, before, after = sys.argv[1:4]
    z = pd.concat((pd.read_csv(f) for f in glob.glob(f"{limit}/steps/*.csv")), ignore_index=True); h = z[z.steps >= 20]
    print("charts", len(z), "stopped at the limit", len(h)); print(z.assign(hit=z.steps >= 20).groupby("family").agg(charts=("hit", "size"), stopped_at_20=("hit", "sum"), most_steps_after=("steps_more", "max")))
    d, m, s = change(before, after); print(f"one measure at one site: largest change {100 * d.abs().max():.2f} points; one site's average: {100 * s.abs().max():.3f}; an average over sites: {100 * m.abs().max():.4f}"); print((100 * m).abs().sort_values(ascending=False).head(6).round(4).to_string())
    if len(sys.argv) > 4: h.assign(deviance_change=h.deviance_more - h.deviance)[["measure", "family", "fold", "steps", "steps_more", "deviance_change"]].round(3).to_csv(f"{sys.argv[4]}/chart-step-limit.csv", index=False)
