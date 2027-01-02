"""Fetch each scan, check it, and give it to BrainQCNet exactly as its authors wrote it. Nothing here reads a human rating.

The app is github.com/garciaml/BrainQCNet_CPU at commit a1c01c0, installed by its own Makefile, with the authors' weights.
Usage: python run_tool.py files.csv APP_FOLDER WEIGHTS_FOLDER scores.csv
files.csv has the columns id, url and md5. Images are deleted as soon as they are read. It picks up where it stopped, and tries
again any scan without an answer. A failed download or a wrong checksum stops it. The app's messages go to scores.csv.log.
"""
import csv
import hashlib
import pathlib
import re
import subprocess
import sys
import tempfile
import urllib.request


KEEP = {"share_flagged": "proba", "x": "x_proba", "y": "y_proba", "z": "z_proba"}   # share of all slices flagged, then along each axis


def read_one(row, app, weights, log, command=("venv/bin/python3", "run.py")):
    "the app's answer, between 0 and 1, or blanks if it gives none"
    with tempfile.TemporaryDirectory() as t:
        t = pathlib.Path(t); name = "sub-" + re.sub(r"\W", "", row["id"]); anat = t / "in" / name / "anat"; anat.mkdir(parents=True)
        f = anat / f"{name}_T1w.nii.gz"; urllib.request.urlretrieve(row["url"], f)
        if hashlib.md5(f.read_bytes()).hexdigest() != row["md5"]: raise ValueError(f"wrong checksum: {row['id']}")
        for _ in range(2):                                 # one retry, then no answer
            with open(log, "a") as g:
                g.write(f"== {row['id']}\n"); g.flush()
                subprocess.run([*command, str(t / "in"), str(t / "out"), "participant", "--modeldir", str(weights)], cwd=app, stdout=g, stderr=g)
            out = list((t / "out").rglob("tot_df.csv"))
            if out:
                with open(out[0]) as g: a = next(csv.DictReader(g))
                return {k: float(a[v]) for k, v in KEEP.items()}
    return dict.fromkeys(KEEP, "")


def main(files, app, weights, scores, **kw):
    scores = pathlib.Path(scores); old = []
    if scores.exists():
        with open(scores) as g: old = [r for r in csv.DictReader(g) if r["share_flagged"]]
    with open(files) as g: rows = [r for r in csv.DictReader(g) if r["id"] not in {o["id"] for o in old}]
    with open(scores, "w", newline="") as g:
        w = csv.DictWriter(g, ["id", *KEEP]); w.writeheader(); w.writerows(old)
        for r in rows: w.writerow({"id": r["id"], **read_one(r, app, weights, f"{scores}.log", **kw)}); g.flush()


if __name__ == "__main__": main(*sys.argv[1:])
