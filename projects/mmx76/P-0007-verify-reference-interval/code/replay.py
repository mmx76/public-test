"""The sequential test run on real people: healthy NHANES participants, for the 11 blood test intervals that had doubled.

Exploratory: decided on after the results were known. People are drawn from the later cycle without replacement, with
chances in proportion to their survey weight, so that the first person drawn has exactly the weighted rate of the paper.
Two orders: "random" draws from everyone, and "by location" finishes one survey location (a masked variance unit, about
40 people) before it starts the next. Two rules: built for the interval's own rate, as in the paper, and built for 10%.
"calculated" is the exact answer for independent people with a constant rate.
Usage: python replay.py results_dir [repeats]     (needs NHANES_DIR, as nhanes_data.py does, and nhanes_transfers.tsv)
"""
import sys

import numpy as np
import pandas as pd

import nhanes_data as nd
import sequential
import verify_bounds as vb


def orders(w, place, how, reps, rng):
    """Row numbers of the people in the order in which they are tested, one row of the result per repeat."""
    key = rng.exponential(size=(reps, w.size)) / w                    # smallest first: successive draws in proportion to weight
    if how == "by location":
        names, at = np.unique(place, return_inverse=True)
        first = np.argsort(np.argsort(rng.exponential(size=(reps, names.size)) / np.bincount(at, w), axis=1), axis=1)
        key = first[:, at] + key / (1 + key.max())                    # locations first, then people inside each
    return np.argsort(key, axis=1)


def run(out, low, high):
    """Size and decision (1 reject, 0 accept, nan undecided) of the rule on each row of 0s and 1s."""
    n = min(out.shape[1], len(low) - 1); s = out[:, :n].cumsum(1)
    up, down = s >= high[1:n + 1], s <= low[1:n + 1]
    stop = up | down; k = stop.argmax(1); done = stop.any(1); i = np.arange(len(out))
    return np.where(done, k + 1, n), np.where(done, up[i, k], np.nan)


def tidy(size, reject):
    return dict(mean=size.mean(), median=np.median(size), p10=np.percentile(size, 10, method="inverted_cdf"), p90=np.percentile(size, 90, method="inverted_cdf"),
                rejected=np.nanmean(reject), undecided=np.isnan(reject).mean())


def exact(p, low, high):
    h, l = vb.walk(p, low, high, len(low) - 1); c = np.cumsum(h + l)
    q = [int(np.searchsorted(c, x)) for x in (.1, .5, .9)]
    return dict(mean=vb.summary(h, l)["mean"], median=q[1], p10=q[0], p90=q[2], rejected=h.sum(), undecided=1 - c[-1])


if __name__ == "__main__":
    out, reps = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 20000
    t = pd.read_csv(f"{out}/nhanes_transfers.tsv", sep="\t"); t = t[t.cls == "doubled"]
    people, rng, rows = nd.sample("2017-2018"), np.random.default_rng(20261224), []
    ten = sequential.sprt(.10)[2:]
    for r in t.itertuples():
        col = nd.ANALYTES[r.analyte]; g = people[(people.sex == r.sex) & people[col].notna() & (people.w > 0)]
        # the limits in the table are rounded to 5 digits, which is finer than any of these analytes is reported
        bad = ((g[col] < r.lower - 1e-6) | (g[col] > r.upper + 1e-6)).to_numpy(); w = g.w.to_numpy()
        p = np.average(bad, weights=w); assert abs(p - r.total) < 1e-4, (r.analyte, r.sex, p, r.total)
        place = (g.stratum * 10 + g.psu).to_numpy()
        for rule, (low, high) in (("own rate", sequential.sprt(r.total)[2:]), ("10%", ten)):
            base = dict(analyte=r.analyte, sex=r.sex, people=len(g), locations=len(np.unique(place)), rate=p, rule=rule)
            rows.append(dict(base, order="calculated", **exact(p, low, high)))
            for how in ("random", "by location"):
                size, rej = zip(*(run(bad[orders(w, place, how, 1000, rng)], low, high) for _ in range(reps // 1000)))
                rows.append(dict(base, order=how, **tidy(np.concatenate(size), np.concatenate(rej).astype(float))))
    x = pd.DataFrame(rows); x.to_csv(f"{out}/replay.tsv", sep="\t", index=False, float_format="%.5g")
    print(x.groupby(["rule", "order"], sort=False)[["mean", "p10", "p90", "rejected", "undecided"]].median().round(3).to_string())
