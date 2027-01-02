"""Exploratory, added after the results: how many people a study of 128 is worth once age, sex, head size and site are in the model.
Usage: python3 information.py TABLES.npz OUT.tsv.  A study of n people, half in each group and with nothing else in the model, is worth n."""
import sys
import numpy as np, run_p0017 as R

pan, a, _ = R.load(sys.argv[1]); r = np.random.default_rng(0)
with open(sys.argv[2], "w") as o:
    o.write("comparison\tpeople scanned\tpeople's worth\n")
    for data, name in R.large(pan, a):
        i, X, _ = R.studies(data, name, R.PLANNED, 1000, r); g = np.linalg.pinv(np.swapaxes(X[i], 1, 2) @ X[i])[:, 0, 0]
        o.write(f"{name}\t{R.PLANNED}\t{(4 / g).mean():.0f}\n")
