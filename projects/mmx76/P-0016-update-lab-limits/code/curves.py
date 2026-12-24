"""Curves behind the figures, from the NHANES streams of the registered code. Written by AI (Claude).

    python3 curves.py --code <projects/mmx76/P-0016-update-lab-limits/code> --out <folder that run_nhanes.py wrote to> --tables <folder>
Reads the output of run_nhanes.py and run_figure_streams.py and writes averages only, no row for a person:
    curves_by_test.tsv   average rate every 5 samples along the changing stream, by blood test, never updated and updated
    curves_example.tsv   average rate and the range that holds 90% of streams, ALT, by rule
    recovery.tsv         samples after the change until the average rate with updating is at 10% or less for good, by blood test and sex
    curves_refit.tsv     moved and refitted limits in the healthy stream: average rate and distance from 5% by age group
    by_age.tsv           people flagged by age group after 500 healthy samples, using all samples
    drop_flagged.tsv     rate among healthy people when flagged people are left out
    shares.tsv           unhealthy and healthy people flagged after 500 samples, by share of unhealthy people
"""
import argparse, os, sys
import numpy as np
import pandas as pd

ap = argparse.ArgumentParser()
for k in ("code", "out", "tables"):
    ap.add_argument("--" + k, required=True)
a = ap.parse_args()
sys.path.insert(0, a.code)
from analyse import Runs

folder = os.path.join(a.out, "nhanes")
R, F = Runs(folder), Runs(folder, refit=True)
both = lambda v: np.mean(v, axis=0)                                  # women and men
save = lambda d, n: d.to_csv(os.path.join(a.tables, n), sep="\t", index=False, float_format="%.5g")

at = np.arange(0, 1201, 5)
d = {"sample": at}
for rule, nm in (("fixed", "never"), ("restart", "updated")):
    for t, v in R.curves("timeline", "age", rule, "average").items():
        d[f"{t.replace('_', ' ')}: {nm}"] = both(v)[at]
save(pd.DataFrame(d), "curves_by_test.tsv")

last = lambda v: int(np.max(np.nonzero(v[200:1200] > .10)[0], initial=-1)) + 1       # samples after the change until 10% or less for good
save(pd.DataFrame([dict(blood_test=t, sex=s, samples_updated=last(v)) for t, w in R.curves("timeline", "age", "restart", "average").items()
                   for s, v in (("female", w[0]), ("male", w[1]), ("average", both(w)))]), "recovery.tsv")

d = {"sample": at}
for rule in ("fixed", "all", "window", "restart"):
    d[rule] = both(R.curves("timeline", "age", rule, "average")["ALT"])[at]
    band = both(R.curves("timeline", "age", rule, "band")["ALT"])
    d[rule + "_low"], d[rule + "_high"] = band[0][at], band[1][at]
save(pd.DataFrame(d), "curves_example.tsv")

rows = []
for st in ("healthy", "contaminated_05", "contaminated_10", "contaminated_20", "contaminated_50"):
    for rule in ("fixed", "all", "window", "restart"):
        m = lambda what: np.mean([both(v)[500] for v in R.curves(st, "age", rule, what).values()])
        rows.append(dict(stream=st, rule=rule, unhealthy_flagged=m("unwell_flagged"), healthy_flagged=m("average")))
c = [R.d[k]["correct", "age"] for k in R.d if k[2] == "healthy"]
rows.append(dict(stream="limits from all healthy people in the cycle", rule="", unhealthy_flagged=np.mean([x["unwell"][0] for x in c]),
                 healthy_flagged=np.mean([x["healthy"][0] for x in c])))
save(pd.DataFrame(rows), "shares.tsv")

save(pd.DataFrame([dict(stream=st, rule=rule, healthy_flagged_after_500=np.mean([both(v)[500] for v in R.curves(st, "age", "drop_" + rule, "average").values()]),
                        unhealthy_flagged_after_500=np.mean([both(v)[500] for v in R.curves(st, "age", "drop_" + rule, "unwell_flagged").values()]))
                   for st in ("healthy", "contaminated_20") for rule in ("all", "restart", "window")]), "drop_flagged.tsv")

by = lambda kind, what: np.mean([both(v)[:, 500] for v in R.curves("healthy", kind, "all", what).values()], axis=0)
save(pd.DataFrame([dict(limits=k, group=w, **dict(zip(("20-39", "40-59", "60-79"), by(kk, ww))))
                   for k, kk in (("with age", "age"), ("sex only", "sex")) for w, ww in (("healthy", "by_age"), ("unhealthy", "unwell_by_age"))]), "by_age.tsv")

if F.d:
    g = next(v["grid"] for k, v in F.d.items() if k[2] == "healthy")
    m = lambda kind, what: np.mean([both(v) for v in F.curves("healthy", kind, "all", what).values()], axis=0)
    save(pd.DataFrame(dict(samples=g, moved_rate=m("age_grid", "average"), refitted_rate=m("refit", "average"),
                           moved_age_gap=m("age_grid", "age_gap"), refitted_age_gap=m("refit", "age_gap"))), "curves_refit.tsv")
