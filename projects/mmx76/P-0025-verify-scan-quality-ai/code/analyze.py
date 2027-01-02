"""The results in sections 4 and 6 of the plan. Only summaries are written.

Usage: python analyze.py scans.csv scores.csv ratings.tsv summary.json
"""
import json
import sys

import numpy as np
import pandas as pd

import checks as C
import scans

ORDERS, SEED, NO_ANSWER = 10000, 20270103, 5


def rate(x):
    k, n = int(x.sum()), len(x); return dict(errors=k, scans=n, rate=k / n, interval=C.interval(k, n))


def replay(errors, total, p0, p1, orders=ORDERS, seed=SEED):
    "people rate `total` scans in random order; `errors` are the AI's errors among the scans that count. How many get rated before the bet ends? Unless the AI passes, people rate the rest too"
    rng = np.random.default_rng(seed); e = rng.permuted(np.tile(errors, (orders, 1)), axis=1); calls, end = C.end_points(e, p0, p1)
    place = np.array([np.sort(rng.choice(total, len(errors), replace=False)) + 1 for _ in range(orders)])
    rated = np.where(end > 0, place[np.arange(orders), np.maximum(end, 1) - 1], total); in_all = np.where(calls == "close", rated, total)
    return dict(calls={c: float((calls == c).mean()) for c in ("close", "short", "unclear")}, scans_rated_mean=float(rated.mean()),
                scans_rated_10_50_90=[float(q) for q in np.quantile(rated, (.1, .5, .9))], scans_people_rate_in_all_mean=float(in_all.mean()))


def run(chosen, scores, counts, orders=ORDERS):
    d = chosen.merge(scores.rename(columns={"id": "participant_id"}), on="participant_id", how="left", validate="1:1", indicator=True)
    assert (d._merge == "both").all(), "a chosen scan has not been read"
    bad, good, mid = (d.qc_determination == q for q in ("Fail", "Pass", "Artifact")); total = sum(counts.values())
    none = d.share_flagged.isna(); assert none.sum() <= NO_ANSWER, "too many scans without an answer: find out why first"
    p = d.share_flagged.where(~none, np.where(good, 1., 0.))                             # no answer counts against the AI
    missed, flagged = (p[bad] <= .5).astype(int).to_numpy(), (p[good] > .5).astype(int).to_numpy()
    m = C.money(missed.sum(), len(missed), *C.MISSED); g = C.money(flagged.sum(), len(flagged), *C.FLAGGED)
    return dict(
        h1=dict(money=float(m), call=C.call(m), verdict={"close": "supported", "short": "contradicted", "unclear": "inconclusive"}[C.call(m)], **rate(missed),
                call_if_no_answer_counts_as_caught=C.call(C.money(missed.sum() - (none & bad).sum(), len(missed), *C.MISSED))),
        people_rate_until_it_ends=replay(missed, total, *C.MISSED, orders),
        good_scans_flagged=dict(money=float(g), call=C.call(g), **rate(flagged)),
        people_rate_until_good_scan_bet_ends=replay(flagged, round(total * len(flagged) / counts["Pass"]), *C.FLAGGED, orders),
        flagged_among_all_scans=float(sum(counts[q] * (p[d.qc_determination == q] > .5).mean() for q in counts) / total),
        borderline_flagged=rate((p[mid] > .5).to_numpy()),
        missed_by_site={s: rate((p[bad & (d.session_id == s)] <= .5).to_numpy()) for s in sorted(d.session_id[bad].unique())},
        cut_off_60=dict(missed=rate((p[bad] <= .6).to_numpy()), good_flagged=rate((p[good] > .6).to_numpy())),
        scans_without_an_answer=int(none.sum()))


if __name__ == "__main__":
    chosen, counts = scans.choose(sys.argv[3]); assert chosen.equals(pd.read_csv(sys.argv[1]))
    json.dump(run(chosen, pd.read_csv(sys.argv[2]), counts), open(sys.argv[4], "w"), indent=1)
