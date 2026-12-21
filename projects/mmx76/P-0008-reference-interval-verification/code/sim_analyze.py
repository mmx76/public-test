"""Rejection rates of every planned test, from sim_run.py output.

Usage: python3 sim_analyze.py [folder]   (default ../simulated/full)
Writes ../simulated/all_tests.csv (every setting) and ../simulated/all_tests_mean_power.csv (mean over unacceptable shifts).
"""
import os
import sys
import numpy as np
import pandas as pd
import tt_core as T

SIM = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "simulated")
D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(SIM, "full")
KEY = ["cov", "shift", "model"]
df = pd.read_csv(os.path.join(D, "sim_results.csv.gz"), keep_default_na=False, na_values=[""])
harm = pd.read_csv(os.path.join(D, "harm_truth.csv"), keep_default_na=False)

cols = [(t, n, f"{t}_{n}") for n in (10, 20, 40, 80) for t in ("T1", "T2", "T3", "T4", "T5b", "T8", "T8b", "E")]
cols.append(("T5", 20, "T5_20"))
rows = []
for test, n, col in cols:
    # T5, T5b and E are stored as 0/1 decisions, the rest as p-values
    reject = df[col].astype(float) if test in ("T5", "T5b", "E") else (df[col] <= T.ALPHA).astype(float)
    rows.append(reject.groupby([df[k] for k in KEY]).agg(["mean", "count"]).reset_index().assign(test=test, n=n))
R = pd.concat(rows).rename(columns={"mean": "rejected", "count": "sites"})
R["mc_se"] = np.sqrt(R.rejected * (1 - R.rejected) / R.sites)
R = R.merge(harm, on=["cov", "shift"]).rename(columns={"pi_lo": "below", "pi_hi": "above", "harmful": "unacceptable"})
R = R[KEY + ["n", "test", "rejected", "mc_se", "sites", "below", "above", "unacceptable"]].sort_values(KEY + ["n", "test"])
R.round(5).to_csv(os.path.join(SIM, "all_tests.csv"), index=False)
M = R[R.unacceptable].groupby(["cov", "model", "n", "test"]).rejected.mean().unstack("test").round(4)
M.to_csv(os.path.join(SIM, "all_tests_mean_power.csv"))
print(M.to_string())
