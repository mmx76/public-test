"""Does our copy of the AI give the scores that its authors published? 20 ABIDE 1 scans, 10 flagged and 10 not.

Their score for these scans is the mean of the shares along the three axes, so we compare that, not the share of all slices.

Usage: python install_check.py choose abide_results.csv chosen.csv
       python install_check.py compare chosen.csv scores.csv          (scores.csv from run_tool.py)
"""
import sys

import numpy as np
import pandas as pd

SEED, EACH, NEAR, NEEDED = 20270104, 10, 2.0, 18


def choose(d):
    "published share of slices flagged, in percent; ABIDE 1 numbers start with 005"
    d = d[d.subid.str.contains(r"-005\d{4}$")].drop_duplicates("subid", keep=False).sort_values("subid"); rng = np.random.default_rng(SEED)
    return pd.concat([g.iloc[rng.choice(len(g), EACH, replace=False)] for g in (d[d.proba > 50], d[d.proba <= 50])])[["subid", "proba"]].rename(columns={"subid": "id"})


def compare(chosen, scores):
    m = chosen.merge(scores, on="id", validate="1:1"); gap = (m.proba - 100 * m[["x", "y", "z"]].mean(axis=1, skipna=False)).abs(); near = int((gap <= NEAR).sum())
    return dict(near=near, of=2 * EACH, largest_gap=float(gap.max()), passed=len(m) == 2 * EACH and near >= NEEDED)


if __name__ == "__main__":
    a, b = (pd.read_csv(f) for f in sys.argv[2:4]) if sys.argv[1] == "compare" else (pd.read_csv(sys.argv[2]), None)
    print(compare(a, b)) if sys.argv[1] == "compare" else choose(a).to_csv(sys.argv[3], index=False)
