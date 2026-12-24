"""Testing one person at a time against testing a fixed number, for every interval that had clearly doubled.

Rate named: the sequential test of the plan (as vb.sprt_exact), with how often a run goes past the best fixed size.
Rate not named: the any-rate check against the best fixed two-sided test, which names no rate either (80% power).
Usage: python sequential.py results_dir     (needs nhanes_transfers.tsv and openbhb_transfers.tsv)
"""
import sys

import numpy as np
import pandas as pd

import verify_bounds as vb


def sprt(p1, beta=.2, p0=.05, alpha=.05, grid=12):
    """The test vb.sprt_exact picks for p1 above p0, with the law of its size: (summary at p1, P(stop at n))."""
    nmax = int(12 * max(vb.wald_floor(p1, beta, p0, alpha))) + 100
    n, best = np.arange(nmax + 1), None
    u, d = np.log(p1 / p0), np.log((1 - p1) / (1 - p0))
    A0, B0 = np.log((1 - beta) / alpha), np.log(beta / (1 - alpha))
    for A in np.linspace(A0 - .5, np.log(1 / alpha), grid):
        for B in np.linspace(B0 - .1, B0 + .5, grid):
            low, high = np.floor((B - n * d) / (u - d) + 1e-12), np.ceil((A - n * d) / (u - d) - 1e-12)
            h0, l0 = vb.walk(p0, low, high, nmax)
            h1, l1 = vb.walk(p1, low, high, nmax)
            r0, r1 = vb.summary(h0, l0), vb.summary(h1, l1)
            if r0["p_high"] <= alpha and r1["p_high"] >= 1 - beta and (best is None or r0["mean"] + r1["mean"] < best[0]):
                best = (r0["mean"] + r1["mean"], r1, h1 + l1, low, high)
    return best[1:]


def compare(p, fixed):
    r, stop, *_ = sprt(p)
    return dict(fixed_named=fixed, one_by_one_named_mean=r["mean"], one_by_one_named_p80=r["p80"],
                one_by_one_named_longer_than_fixed=1 - stop[:fixed + 1].sum(), fixed_not_named=vb.first_n(lambda n: vb.umpu_power(n, p), .8))


if __name__ == "__main__":
    out = sys.argv[1]
    a = pd.read_csv(f"{out}/nhanes_transfers.tsv", sep="\t").assign(data="blood tests", family="")
    b = pd.read_csv(f"{out}/openbhb_transfers.tsv", sep="\t", dtype={"site": str}).assign(data="brain charts")
    a["what"], b["what"] = a.transfer + " " + a.analyte + ", " + a.sex, "site " + b.site + " " + b.measure
    t = pd.concat([a, b]); t = t[t.cls == "doubled"].reset_index(drop=True)
    x = pd.concat([t[["data", "family", "what", "total"]], pd.DataFrame([compare(p, int(n)) for p, n in zip(t.total, t.best_fixed_n)]),
                   t[["any_rate_mean", "any_rate_p80", "any_rate_not5"]].rename(columns=lambda c: c.replace("any_rate", "one_by_one_not_named"))], axis=1)
    x.to_csv(f"{out}/sequential.tsv", sep="\t", index=False, float_format="%.5g")
    print(x.groupby(["data", "family"])[list(x.columns[4:])].median().T.to_string()); print(x.one_by_one_not_named_not5.min())
    print("5% against 10%:", compare(.10, 164))
