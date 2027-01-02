"""Who is left out for image quality, and how many people each pairing of scanners keeps (PREREGISTRATION.md, section 4).
Usage: who_is_kept.py STATS_FOLDER PARTICIPANTS_TSV    Run before the amendment that posts the counts.
Of FreeSurfer's results it reads two lines per scan, the numbers of surface defects. It opens no thickness, area or volume."""
import csv, pathlib, re, sys, tarfile
import numpy as np
import analysis as A
from read_stats import SCANNERS, SIDES, VISITS


def defects(path):
    with tarfile.open(path) as t:
        for line in t.extractfile(next(m for m in t if m.name.endswith("stats/aseg.stats"))):
            for s in SIDES:
                if line.startswith(f"# Measure {s}SurfaceHoles,".encode()): yield float(line.decode().split(",")[3])


people, Q, scanner = [], [], []
for row in csv.DictReader(open(sys.argv[2]), delimiter="\t"):
    files = [next(iter(sorted(pathlib.Path(sys.argv[1]).glob(f"{row['participant_id']}_{v}_*.tar.gz"))), None) for v in VISITS]
    if None in files: print("no result for both visits:", row["participant_id"][:4] + "...", [f is not None for f in files]); continue
    holes = np.array([list(defects(f)) for f in files]); assert holes.shape == (2, 2)
    people.append(row["participant_id"]); Q.append((2 - 2 * holes).mean(1)); scanner.append([SCANNERS.index(row[f"scanner_{v}"]) for v in VISITS])
Q, scanner = np.array(Q), np.array(scanner); poor = A.poor_quality(Q, scanner); out = poor.any(1)
print(len(people), "people with both scans processed;", poor.sum(), "poor scans, in", out.sum(), "people;", (~out).sum(), "people kept")
print("scanner\tscans\tmedian Q\tlimit\tlowest Q\tpoor scans")
for s in range(4):
    q = Q[scanner == s]; m = np.median(q); print(f"{'Prisma A,Prisma B,Cima.X,Vida'.split(',')[s]}\t{len(q)}\t{m:g}\t{m - 3 * 1.4826 * np.median(abs(q - m)):.1f}\t{q.min():g}\t{poor[scanner == s].sum()}")
print("pairing\tprocessed\tleft out\tkept")
for name, pair in A.PAIRINGS.items():
    w = (np.sort(scanner, 1) == sorted(pair)).all(1); print(f"{name}\t{w.sum()}\t{(w & out).sum()}\t{(w & ~out).sum()}")
same = scanner[:, 0] == scanner[:, 1]; print(f"same scanner\t{same.sum()}\t{(same & out).sum()}\t{(same & ~out).sum()}\nother scanner\t{(~same).sum()}\t{(~same & out).sum()}\t{(~same & ~out).sum()}")
