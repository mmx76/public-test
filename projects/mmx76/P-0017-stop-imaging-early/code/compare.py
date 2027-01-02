"""Do machines agree? Compares scans measured on more than one machine by difference only; no volume is printed. Usage: python3 compare.py FOLDER/check"""
import csv, glob, json, os, sys
from collections import defaultdict

by = defaultdict(dict)
for f in sorted(glob.glob(f"{sys.argv[1]}/*/vol_*.csv")):
    r = list(csv.reader(open(f))); by[os.path.basename(f)][f.split("/")[-2]] = {h: float(x) for h, x in zip(r[0][1:], r[1][1:])}
for name, w in by.items():
    k = sorted(w)
    for a, b in zip(k[:-1], k[1:]):
        d = [abs(w[a][h] - w[b][h]) / max(abs(w[a][h]), 1) for h in w[a]]
        print(f"scan {list(by).index(name) + 1}: {a} and {b}, {len(d)} volumes, {'identical' if max(d) == 0 else f'largest relative difference {max(d):.2g}'}")
cpus = {f.split("/")[-2]: json.load(open(f))["cpu"] for f in glob.glob(f"{sys.argv[1]}/*/info_*.json")}; print(cpus)
