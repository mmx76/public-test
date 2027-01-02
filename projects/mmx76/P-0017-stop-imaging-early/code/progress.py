"""How far the measuring is: counts and times only, no volumes. Usage: python3 progress.py FOLDER [N]   (FOLDER holds scans_shuffled.tsv and volumes/)"""
import csv, json, os, sys, time
from measure import finished, key

root, n = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 6
R = list(csv.DictReader(open(f"{root}/scans_shuffled.tsv"), delimiter="\t")); v = f"{root}/volumes"; F = set(os.listdir(v)); done = finished(v); bad = {x[7:-4] for x in F if x.startswith("failed_")}
for k in range(n):
    m = [key(r) for i, r in enumerate(R) if i % n == k]; d = [x for x in m if x in done]; s = []
    for x in d[-12:]:
        try:
            s.append(json.load(open(f"{v}/info_{x}.json"))["seconds"])
        except (OSError, ValueError):
            pass
    t = sorted(s)[len(s) // 2] if s else 0
    print(f"share {k}: {len(d)} of {len(m)} done, {len(set(m) & bad)} failed twice, {t} s a scan, {(len(m) - len(d)) * t / 3600:.1f} hours left")
print(f"all: {len(done)} of {len(R)}", time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime()))
