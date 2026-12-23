"""Do the packages reproduce P-0008? Runs chartlocal on P-0008's own charts, sites and draws, one local sample at a time, and
compares the share of healthy people flagged with P-0008's own code on the same draws and with its published table. The draws
are the first of the 1,000 behind that table.

Usage: python3 checks/p0008_rates.py P-0008_folder charts_folder people.csv [draws] [processes]
The charts folder and people.csv are made by P-0008's code and hold one row per person, so they stay outside the repository.
Prints averages only."""
import csv
import pathlib
import sys
import warnings
import zlib
from collections import defaultdict
from multiprocessing import Pool

import numpy as np

import chartlocal as cl

STUDY, CHARTS = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
DRAWS = int(sys.argv[4]) if len(sys.argv) > 4 else 3
SIZES, METHODS = (5, 10, 20, 50), {"loc": "shift", "plain": "plain", "adjusted": "adjusted", "eb": "eb"}
GLOBAL = {"mean_thickness", "total_area", "total_volume"}
sys.path.insert(0, str(STUDY / "code"))
SITE = {r["id"]: r["site"] for r in csv.DictReader(open(sys.argv[3], newline=""))}
warnings.filterwarnings("ignore")


def one_chart(path):
    from calibrate import site_measure                         # P-0008's own code
    family, sites, out = path.name.split(".")[1], defaultdict(list), []
    for r in csv.DictReader(open(path, newline="")):
        sites[SITE[r["id"]]].append(r)
    names = ["mu", "sigma", "nu"] + (["tau"] if family == "BCT" else [])
    for site, rows in sites.items():
        n_all = len(rows)
        if n_all < 20:
            continue
        y, p = np.array([float(r["y"]) for r in rows]), {k: np.array([float(r[k]) for r in rows]) for k in names}
        if family == "BCT":
            p["tau"] = np.minimum(p["tau"], 1e5)
        none = cl.adjust_chart(None, None, family, method="none")
        out.append((family, "unadjusted", 0, site, cl.chart_score(none, y, p)["flagged"].mean(), np.nan))
        if n_all < 70:
            continue
        sd = (float(rows[0]["sd_mu"]), float(rows[0]["sd_sigma"]))
        theirs = {(r[0], r[1]): r[2] for r in site_measure(y, tuple(p.values()), family, SIZES, draws=DRAWS, key=site, prior=sd, arms=set(METHODS))}
        order = np.argsort(np.random.default_rng([0, zlib.crc32(site.encode())]).random((DRAWS, n_all)), axis=1)
        for n in SIZES:
            for arm, method in METHODS.items():
                rate = []
                for o in order:
                    a = cl.adjust_chart(y[o[:n]], {k: v[o[:n]] for k, v in p.items()}, family, sd if method == "eb" else None, method)
                    rate.append(cl.chart_score(a, y[o[n:]], {k: v[o[n:]] for k, v in p.items()})["flagged"].mean())
                out.append((family, arm, n, site, np.mean(rate), theirs[n, arm]))
    return out


if __name__ == "__main__":
    files = [f for f in sorted(CHARTS.glob("*.csv")) if f.name.split(".")[0] not in GLOBAL]
    with Pool(int(sys.argv[5]) if len(sys.argv) > 5 else 4) as pool:
        rows = [r for chart in pool.imap_unordered(one_chart, files, chunksize=4) for r in chart]
    table = {(r["family"], r["method"], int(r["controls"])): float(r["rate"])
             for r in csv.DictReader(open(STUDY / "results/controls-by-method.csv", newline="")) if r["measures"] == "all regions"}
    print(len(files), "charts,", len({r[3] for r in rows if r[2]}), "sites,", DRAWS, "local samples per site, measure and size")
    print("share of healthy people flagged, %: chartlocal and P-0008's code on the same samples, and the published average of 1,000 samples")
    for family in sorted({r[0] for r in rows}, reverse=True):
        sites = defaultdict(list)
        for f, a, _, site, mine, _ in rows:
            if (f, a) == (family, "unadjusted"):
                sites[site].append(mine)
        print(f"{family:4}none         {100 * np.mean([np.mean(v) for v in sites.values()]):6.2f}         ({len(sites)} sites)")
        for arm, method in METHODS.items():
            for n in SIZES:
                by = defaultdict(list)
                for f, a, m, site, mine, theirs in rows:
                    if (f, a, m) == (family, arm, n):
                        by[site].append((mine, theirs))
                mine, theirs = 100 * np.mean([np.mean(v, axis=0) for v in by.values()], axis=0)
                each = 100 * np.max([np.abs(np.subtract(*np.transpose(v))).max() for v in by.values()])
                print(f"{family:4}{method:9}{n:3}  {mine:6.2f} {theirs:6.2f}  published {100 * table[family, arm, n]:6.2f}   largest gap for one site and measure {each:.2f}")
