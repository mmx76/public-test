"""Sections 2 and 5 of the plan: what each true error rate would lead to. Exact, except for rounding. Usage: python power.py > power_results.tsv"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).parents[1]))
import checks as C
from make_ratings import COUNTS

BAD, TOTAL = COUNTS["Fail"], sum(COUNTS.values())


def rated(p, n, scans, p0, p1):
    "averages: scans that count, scans rated before the bet ends, scans rated in all (every scan, unless the AI passes); and the chance that it ends"
    s, c = C.law(p, n, p0, p1); stop = s + c; left = 1 - stop.sum(); used = (np.arange(n + 1) * stop).sum()
    per = (scans + 1) / (n + 1)
    return used + n * left, used * per + scans * left, (np.arange(n + 1) * c).sum() * per + scans * (1 - c.sum()), 1 - left, s.sum(), c.sum()


if __name__ == "__main__":
    print(f"# lines after all {BAD} bad scans: close at {C.lines(BAD, *C.MISSED)[0]} missed or fewer, short at {C.lines(BAD, *C.MISSED)[1]} or more")
    print(f"# lines after 400 good scans: close at {C.lines(400, *C.FLAGGED)[0]} flagged or fewer, short at {C.lines(400, *C.FLAGGED)[1]} or more")
    print("which\ttrue_rate\twhole_close\twhole_unclear\twhole_short\tlook_close\tlook_short\tended_early\tcounted_scans\trated_before_it_ends\trated_in_all")
    for name, n, scans, pp, rates in (("missed", BAD, TOTAL, C.MISSED, (.05, .09, .10, .12, .15, .20, .25, .30, .385)),
                                      ("flagged", 400, round(TOTAL * 400 / COUNTS["Pass"]), C.FLAGGED, (.10, .18, .20, .25, .30, .40))):
        for p in rates:
            w = C.whole(p, n, *pp); u, r, a, e, s, c = rated(p, n, scans, *pp)
            print(f"{name}\t{p}\t{w['close']:.3f}\t{w['unclear']:.3f}\t{w['short']:.3f}\t{c:.3f}\t{s:.3f}\t{e:.3f}\t{u:.0f}\t{r:.0f}\t{a:.0f}")
