"""NHANES: the plan's secondary tables, the sequential test with the rate named, and the sensitivity analyses of H1 and H2.

Usage: python nhanes_extra.py out_dir     (out_dir holds the four tables that run_nhanes.py writes)
"""
import sys

import pandas as pd

import transfers as tr
from openbhb_extra import need

KIND = {"nhanes_transfers": "as registered", "nhanes_no_medicines": "no prescription medicines", "nhanes_unweighted": "unweighted",
        "nhanes_converted": "limits converted with the NHANES equations"}


def summary(x):
    d, c = x[x.cls == "doubled"], x[x.cls == "close enough"]
    return dict(transfers=len(x), **{k.replace(" ", "_"): int((x.cls == k).sum()) for k in ("doubled", "halved", "close enough", "undecided")},
                one_tail_doubled_but_not_total=int((x.tail_doubled & (x.cls != "doubled")).sum()), median_total=x.total.median(),
                one_step_accepts_doubled=1 - d.one_step.mean(), two_step_accepts_doubled=1 - d.two_step.mean(),
                one_step_rejects_close=c.one_step.mean(), two_step_rejects_close=c.two_step.mean(),
                fixed_n_doubled=d.best_fixed_n.median(), any_rate_mean_doubled=d.any_rate_mean.median())


if __name__ == "__main__":
    out = sys.argv[1]
    T = {f: pd.read_csv(f"{out}/{f}.tsv", sep="\t") for f in KIND}
    rows = [dict(version=KIND[f], step=s, **summary(x if s == "all" else x[x.transfer == s]))
            for f, x in T.items() for s in ("T1", "T2", "T3", "all") if s == "all" or (x.transfer == s).any()]
    pd.DataFrame(rows).to_csv(f"{out}/nhanes_summary.tsv", sep="\t", index=False, float_format="%.4g")
    d = T["nhanes_transfers"]; d = d[d.cls == "doubled"].reset_index(drop=True)
    p = pd.concat([d[["transfer", "analyte", "sex", "total"]], pd.DataFrame([need(round(v, 5)) for v in d.total])], axis=1)
    p["fixed_named_0.2"] = d.best_fixed_n.astype(int)                # as in nhanes_transfers.tsv, from the unrounded total
    p.to_csv(f"{out}/nhanes_people_needed.tsv", sep="\t", index=False, float_format="%.5g")
    h = []
    for f, x in T.items():
        h.append(dict(hypothesis="H1", version=KIND[f], **tr.median_need(x, "analyte")))
        if f != "nhanes_converted":
            h.append(dict(hypothesis="H2", version=KIND[f], **tr.analyzer_change(x)))
    pd.DataFrame(h).to_csv(f"{out}/nhanes_h1_h2.tsv", sep="\t", index=False, float_format="%.5g")
    print(pd.DataFrame(rows).T.to_string()); print(p.to_string()); print(p.median(numeric_only=True)); print(p.min(numeric_only=True)); print(p.max(numeric_only=True)); print(pd.DataFrame(h).to_string())
