"""OpenBHB: the plan's secondary tables, the sequential test with the rate named, and extra checks on H3.

Usage: python openbhb_extra.py out_dir [counts_site_in_study.tsv]    (out_dir holds openbhb_transfers.tsv)
"""
import itertools
import sys

import numpy as np
import pandas as pd

import run_openbhb as ro
import transfers as tr
import verify_bounds as vb


def need(p, _seen={}):
    """People each kind of test needs at a true total of p (section 3), at beta 0.20 and 0.05."""
    if p not in _seen:
        r = {}
        for beta in (.2, .05):
            s = vb.sprt_exact(p, beta)
            r[f"fixed_named_{beta}"] = vb.first_n(lambda n: vb.np_power(n, p), 1 - beta)
            r[f"sequential_named_mean_{beta}"] = s[0]
            r[f"sequential_floor_named_{beta}"] = vb.wald_floor(p, beta)[0]
        r["sequential_floor_not_named"] = vb.power_one_floor(p) if hasattr(vb, "power_one_floor") else np.log(20) / vb.kl(p, .05)
        _seen[p] = r
    return _seen[p]


def exact_bootstrap(t, unit="site"):
    """The H3 bootstrap with every one of the k^k resamples counted instead of 10,000 drawn at random."""
    g = [x.best_fixed_n.to_numpy(float)[(x.cls == "doubled").to_numpy()] for _, x in t.groupby(unit)]
    m = np.array([np.median(np.concatenate(c)) for c in itertools.product(g, repeat=len(g)) if sum(x.size for x in c)])
    return [float(v) for v in np.percentile(m, [2.5, 97.5])], float((m <= 40).mean())


if __name__ == "__main__":
    out = sys.argv[1]
    t = pd.read_csv(f"{out}/openbhb_transfers.tsv", sep="\t", dtype={"site": str})
    d = t[t.cls == "doubled"]
    pd.concat([d[["site", "measure", "family", "total"]].reset_index(drop=True),
               pd.DataFrame([need(round(p, 5)) for p in d.total])], axis=1).to_csv(
        f"{out}/openbhb_people_needed.tsv", sep="\t", index=False, float_format="%.5g")
    rows = []
    for fam, x in t.groupby("family"):
        dd, ce = x[x.cls == "doubled"], x[x.cls == "close enough"]
        rows.append(dict(family=fam, transfers=len(x), **{c.replace(" ", "_"): int((x.cls == c).sum()) for c in ("doubled", "halved", "close enough", "undecided")},
                         one_tail_doubled_but_not_total=int((x.tail_doubled & (x.cls != "doubled")).sum()),
                         one_step_accepts_doubled=1 - dd.one_step.mean(), two_step_accepts_doubled=1 - dd.two_step.mean(),
                         one_step_rejects_close=ce.one_step.mean(), two_step_rejects_close=ce.two_step.mean()))
    pd.DataFrame(rows).T.to_csv(f"{out}/openbhb_summary.tsv", sep="\t", header=False, float_format="%.4g")
    print(pd.DataFrame(rows).T.to_string(header=False))
    extra = []
    for fam, x in t.groupby("family"):
        extra.append(dict(check="as registered", family=fam, **tr.median_need(x, "site")))
        ci, below = exact_bootstrap(x)
        extra.append(dict(check="every resample counted", family=fam, result="", median=np.nan, lo=ci[0], hi=ci[1], units=np.nan))
        for s in sorted(x.site.unique()):
            extra.append(dict(check=f"without site {s}, needing 4 sites", family=fam, **tr.median_need(x[x.site != s], "site", min_units=4)))
    if len(sys.argv) > 2:
        c = ro.table(pd.read_csv(sys.argv[2], sep="\t", dtype={"site": str}))
        c.iloc[:, :12].to_csv(f"{out}/openbhb_site_in_study.tsv", sep="\t", index=False, float_format="%.5g")
        for fam, x in c.groupby("family"):
            extra.append(dict(check="a site in two studies counted as two", family=fam, **tr.median_need(x, "site")))
    e = pd.DataFrame(extra); e.to_csv(f"{out}/openbhb_h3_checks.tsv", sep="\t", index=False, float_format="%.5g"); print(e.to_string())
