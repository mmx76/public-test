"""Where each chosen scan is, and its checksum, from the public dataset's own index. No image is opened.

Usage: python list_files.py hbn CLONE_OF_HBN_BIDS scans.csv files.csv    (the clone needs no images: git clone --filter=blob:none --no-checkout)
       python list_files.py abide chosen.csv files.csv                   (the 20 scans of install_check.py)
"""
import csv
import pathlib
import re
import subprocess
import sys
import urllib.request

COMMIT, PLACE = "0da06af656996c9838929eb5b274a693eaa1adb8", "https://fcp-indi.s3.amazonaws.com/data/Projects/RBC/HBN_BIDS/"


def files(clone, ids, commit=COMMIT):
    git = lambda *a: subprocess.run(["git", "-C", str(clone), *a], check=True, capture_output=True, text=True).stdout
    where = {}
    for f in git("ls-tree", "-r", "--name-only", commit).splitlines():
        m = re.match(r"sub-(\w+)/.*_T1w\.nii\.gz$", f)
        if m: where.setdefault(m[1], []).append(f)
    for i in ids:
        f, = where[i]                                      # exactly one T1 per child
        key = pathlib.PurePosixPath(git("show", f"{commit}:{f}").strip()).name
        yield dict(id=i, url=PLACE + key, md5=re.match(r"MD5E-s\d+--([0-9a-f]{32})\.nii\.gz$", key)[1])


def abide(ids, place="https://fcp-indi.s3.amazonaws.com/data/Projects/ABIDE/RawDataBIDS/"):
    "ABIDE 1 names look like UM-1-0050375: site, then number. The store gives the checksum"
    for i in ids:
        site, n = i.rsplit("-", 1); url = f"{place}{site.replace('-', '_')}/sub-{n}/anat/sub-{n}_T1w.nii.gz"
        with urllib.request.urlopen(urllib.request.Request(url, method="HEAD")) as r: yield dict(id=i, url=url, md5=r.headers["ETag"].strip('"'))


if __name__ == "__main__":
    kind, *a = sys.argv[1:]
    with open(a[-2]) as g: ids = [r["participant_id" if kind == "hbn" else "id"] for r in csv.DictReader(g)]
    with open(a[-1], "w", newline="") as g: w = csv.DictWriter(g, ["id", "url", "md5"]); w.writeheader(); w.writerows(files(a[0], ids) if kind == "hbn" else abide(ids))
