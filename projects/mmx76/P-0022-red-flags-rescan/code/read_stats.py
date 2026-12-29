"""FreeSurfer's statistics files to arrays. Prints counts only, never a brain measure.
Usage: read_stats.py STATS_FOLDER PARTICIPANTS_TSV OUT_NPZ
STATS_FOLDER holds one <scan>.tar.gz per scan (its stats/ and scripts/ folders). OUT_NPZ has a row per person: keep it out of the repository."""
import csv, pathlib, re, sys, tarfile
import numpy as np

SIDES, SCANNERS, VISITS = ("lh", "rh"), "ABCO", ("ses-1", "ses-2")
BUILD = "freesurfer-linux-ubuntu22_x86_64-7.4.1-20230614-7eb8460"
STRUCTURES = [f"{s}-{x}" for s in ("Left", "Right") for x in ("Thalamus", "Caudate", "Putamen", "Pallidum", "Hippocampus", "Amygdala", "Accumbens-area", "Lateral-Ventricle")]


def table(text):
    head = re.search(r"^# ColHeaders\s+(.*)$", text, re.M).group(1).split()
    return {row["StructName"]: row for row in (dict(zip(head, l.split())) for l in text.splitlines() if l.strip() and l[0] != "#")}


def measure(text, name):
    return float(re.search(rf"^# Measure {name}, .*, ([-0-9.eE+]+), \S+$", text, re.M).group(1))


def one_scan(path):
    with tarfile.open(path) as t:
        text = {m.name.split("/", 1)[1]: t.extractfile(m).read().decode(errors="replace") for m in t.getmembers() if m.isfile()}
    if text["scripts/build-stamp.txt"].strip() != BUILD: raise ValueError(f"{path.name}: another FreeSurfer build")
    aseg, out = text["stats/aseg.stats"], {}
    for s in SIDES:
        for region, row in table(text[f"stats/{s}.aparc.stats"]).items():
            out["thickness", f"{s}.{region}"], out["area", f"{s}.{region}"] = float(row["ThickAvg"]), float(row["SurfArea"])
    volumes = table(aseg)
    for x in STRUCTURES:
        if x in volumes: out["volume", x] = float(volumes[x]["Volume_mm3"])
    out["head", "eTIV"] = measure(aseg, "EstimatedTotalIntraCranialVol")
    holes = [measure(aseg, f"{s}SurfaceHoles") for s in SIDES]
    out["quality", "Q"] = np.mean([2 - 2 * h for h in holes])                            # plan, section 4
    return out


def read(folder, participants):
    people, scans = [], []
    for row in csv.DictReader(open(participants), delimiter="\t"):
        files = [next(iter(sorted(pathlib.Path(folder).glob(f"{row['participant_id']}_{v}_*.tar.gz"))), None) for v in VISITS]
        if None in files: continue                                                      # no scan at one visit, or FreeSurfer failed twice
        people.append(row); scans.append([one_scan(f) for f in files])
    names = {k: sorted({n for p in scans for s in p for kind, n in s if kind == k}) for k in ("thickness", "area", "volume")}
    get = lambda kind, n: np.array([[s.get((kind, n), np.nan) for s in p] for p in scans])  # people x visits
    out = {k: np.stack([get(k, n) for n in names[k]], -1).transpose(1, 0, 2) for k in names} | {f"{k}_names": np.array(v) for k, v in names.items()}
    for k in ("thickness", "area", "volume"): out[k][out[k] <= 0] = np.nan                # FreeSurfer writes 0 when it finds no region
    return out | dict(quality=get("quality", "Q"), head=get("head", "eTIV"), age=np.array([float(p["age"]) for p in people]), male=np.array([p["sex"] == "M" for p in people]),
                      scanner=np.array([[SCANNERS.index(p[f"scanner_{v}"]) for v in VISITS] for p in people]), person=np.array([p["participant_id"] for p in people]))


if __name__ == "__main__":
    d = read(sys.argv[1], sys.argv[2]); np.savez(sys.argv[3], **d)
    print(len(d["age"]), "people with both scans;", {k: d[k].shape[2] for k in ("thickness", "area", "volume")}, "measures;", {k: int(np.isnan(d[k]).sum()) for k in ("thickness", "area", "volume")}, "missing values")
