"""OpenBHB analysis: classify each transfer, say what each check would need, and test H3.

Usage: python run_openbhb.py counts.tsv out_dir     (counts.tsv comes from charts.R)
"""
import sys

import pandas as pd

import transfers as tr


def table(counts):
    rows = []
    for r in counts[counts.below.notna()].itertuples():
        n, k = int(r.n), int(r.below + r.above)
        p, (lo, hi) = k / n, tr.clopper_pearson(k, n)
        b, a = r.below / n, r.above / n
        tail = any(x >= .05 and tr.clopper_pearson(x * n, n)[0] > .025 for x in (b, a))
        rows.append(dict(site=r.site, measure=r.measure, family=r.family, n=n, n_train=int(r.n_train), below=b, above=a,
                         total=p, total_lo=lo, total_hi=hi, cls=tr.classify(p, lo, hi), tail_doubled=tail, **tr.checks(p)))
    return pd.DataFrame(rows)


def main(counts, out):
    c = pd.read_csv(counts, sep="\t", dtype={"site": str})
    failed = c[c.below.isna()]
    if len(failed):
        print("charts that failed:\n", failed[["site", "measure", "family", "note"]].to_string(index=False))
    t = table(c)
    t.to_csv(f"{out}/openbhb_transfers.tsv", sep="\t", index=False, float_format="%.5g")
    print(t.groupby(["family", "measure", "cls"]).size().unstack(fill_value=0).to_string())
    sites = t.site.nunique()
    print("sites:", sites, "" if sites >= 5 else "(fewer than 5: description only, as the plan says)")
    for fam, role in (("BCT", "H3"), ("GG", "H3 repeated with GG, secondary")):
        print(role, tr.median_need(t[t.family == fam], "site"))
    return t


if __name__ == "__main__":
    main(*sys.argv[1:3])
