"""Fetch the open tables and stroke outlines from OpenNeuro's public storage. Run: python3 get_data.py DATA_FOLDER

Only small published tables and hand-drawn outlines are fetched, never an MRI. Keep DATA_FOLDER outside the repository.
"""
import csv
import hashlib
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HOST = "https://s3.amazonaws.com/openneuro.org/"
FS = ["data-subcortical_type-aseg_measure-volume_hemi-both.tsv"] + [
    f"data-cortical_type-aparc_measure-{m}_hemi-{h}.tsv" for m in ("area", "thickness") for h in ("lh", "rh")]
TABLES = [f"{d}/participants.tsv" for d in ("ds003097", "ds002785", "ds002790", "ds004889")] + [
    f"{d}/derivatives/fs_stats/{f}" for d in ("ds003097", "ds002785", "ds002790") for f in FS]


def outline(person):
    return f"ds004889/derivatives/lesion_masks/{person}/dwi/{person}_space-TRACE_desc-lesionAcute_mask.nii.gz"


def fetch(folder, path):
    """Checksum of the file, or None if the dataset has no such file."""
    to = Path(folder) / path
    if not to.exists():
        to.parent.mkdir(parents=True, exist_ok=True)
        for wait in (2, 4, 8, 16, None):
            try:
                body = urllib.request.urlopen(HOST + path, timeout=60).read()
                break
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    return None
                if wait is None:
                    raise
            except OSError:
                if wait is None:
                    raise
            time.sleep(wait)
        part = to.with_name(to.name + ".part")
        part.write_bytes(body)
        part.rename(to)
    return hashlib.sha256(to.read_bytes()).hexdigest()


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    sums = {p: fetch(folder, p) for p in TABLES}
    if None in sums.values():
        sys.exit(f"Missing: {[p for p, s in sums.items() if s is None]}")
    with open(folder / "ds004889/participants.tsv", newline="") as f:
        people = [r["participant_id"] for r in csv.DictReader(f, delimiter="\t")]
    with ThreadPoolExecutor(16) as pool:
        sums.update(zip(map(outline, people), pool.map(lambda s: fetch(folder, outline(s)), people)))
    found = {p: s for p, s in sums.items() if s}
    (folder / "checksums.tsv").write_text("".join(f"{s}\t{p}\n" for p, s in sorted(found.items())))
    print(f"{len(TABLES)} tables, {len(found) - len(TABLES)} outlines for {len(people)} people")
