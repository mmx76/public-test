"""Healthy people adjusted to everyone at their own site: z-scores for H2's interval and for H3, and rates before any adjustment. Written by AI (Claude).
    python3 pools.py brain|blood private_dir      writes private_dir/<panel>.pool.pkl (a row per person, so never shared)"""
import pickle, sys
import numpy as np
from multiprocessing import Pool
from site_bct import Chart
import batch as B


def one(s):
    np.seterr(all="ignore"); p, z = B.unadjusted(Chart(s["y"], s["par"], s["sd"], s["fam"], s["half"])); return p, z


if __name__ == "__main__":
    panel, folder = sys.argv[1:3]; X = pickle.load(open(f"{folder}/{panel}.BCT.pkl", "rb"))
    with Pool(4) as pool: r = pool.map(one, X["sites"], chunksize=1)
    pickle.dump(dict(p=[a for a, _ in r], z=[b for _, b in r]), open(f"{folder}/{panel}.pool.pkl", "wb")); print(panel, "people", sum(len(a) for a, _ in r))
