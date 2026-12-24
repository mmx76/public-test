"""Small tables that need no new run: the spread over single sets of local people, charts that stopped early, and the exploratory checks. Written by AI (Claude).
    python3 finish_tables.py brain_private blood_private out_dir results_dir"""
import os, pickle, sys
import pandas as pd
import summarise as U

fb, fl, out, res = sys.argv[1:5]; d = pd.read_csv(f"{res}/methods.tsv", sep="\t"); name = {v: k for k, v in U.NAMES.items()}; S = {}
for i, r in d.iterrows():
    k = (r.panel, r.local_people); S[k] = S.get(k) or U.load(out, r.panel, "BCT", r.local_people); d.loc[i, ["single_set_5th", "single_set_95th", "single_sets_above_10_percent"]] = U.single_sets(S[k], name[r.method])
d.to_csv(f"{res}/methods.tsv", sep="\t", index=False, float_format="%.5g")
s = pd.concat([pd.read_csv(f"{f}/refit_stopped.csv").assign(panel=p) for p, f in (("blood", fl), ("brain", fb))]); s["family"] = s.chart.str.extract(r"\.(BCT|GG)\.")[0]
s.groupby(["panel", "family"]).agg(charts=("chart", "size"), typical_move_in_sd=("median_move", "median"), largest_move_in_sd=("largest", "max")).reset_index().to_csv(f"{res}/charts_that_stopped_early.tsv", sep="\t", index=False, float_format="%.3g")
m = [pickle.load(open(f"{out}/more.{k}.pkl", "rb")) for k in ("many", "as_recorded") if os.path.exists(f"{out}/more.{k}.pkl")]; pd.DataFrame(m).to_csv(f"{res}/exploratory_checks.tsv", sep="\t", index=False, float_format="%.5g")
