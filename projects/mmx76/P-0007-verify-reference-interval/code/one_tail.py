"""One tail at a time: people needed to notice that one side of the interval has gone wrong (exploratory).

For every borrowed interval with a clearly doubled tail (the plan's tail_doubled flag), take the tail with the larger
share outside and find the smallest n at which the best one-sided test of a fixed size tells it from 2.5% with 80% power.
"known": the tail to check is chosen beforehand (alpha 0.05). "both": both tails are checked, each at alpha 0.025.
Usage: python one_tail.py results_dir     (needs nhanes_transfers.tsv and openbhb_transfers.tsv)
"""
import sys

import pandas as pd

import verify_bounds as vb


def need(p, alpha, p0=.025, power=.8):
    return vb.first_n(lambda n: vb.np_power(n, p, p0, alpha), power)


if __name__ == "__main__":
    out = sys.argv[1]
    a = pd.read_csv(f"{out}/nhanes_transfers.tsv", sep="\t").assign(data="blood tests", family="")
    b = pd.read_csv(f"{out}/openbhb_transfers.tsv", sep="\t", dtype={"site": str}).assign(data="brain charts")
    a["what"], a["where"] = a.analyte + ", " + a.sex, a.transfer
    b["what"], b["where"] = b.measure, "site " + b.site
    t = pd.concat([a, b]); t = t[t.tail_doubled].copy()
    t["tail"] = ["below" if r.below > r.above else "above" for r in t.itertuples()]
    t["tail_share"] = t[["below", "above"]].max(axis=1)
    t["total_also_doubled"] = t.cls == "doubled"
    t["n_known"] = [need(p, .05) for p in t.tail_share]
    t["n_both"] = [need(p, .025) for p in t.tail_share]
    t[["data", "family", "where", "what", "tail", "tail_share", "total", "total_also_doubled", "n_known", "n_both"]].to_csv(
        f"{out}/one_tail.tsv", sep="\t", index=False, float_format="%.5g")
    g = t.groupby(["data", "family", "total_also_doubled"])[["n_known", "n_both"]].agg(["size", "median", "min", "max"])
    print(g.to_string()); print("2.5% against 5%:", need(.05, .05), "and", need(.05, .025), " total, 5% against 10%:", need(.10, .05, .05))
