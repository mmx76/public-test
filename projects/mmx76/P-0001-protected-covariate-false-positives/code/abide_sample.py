"""Build the ABIDE I and II analysis sample (AMENDMENT-2026-12-21-abide.md).

Usage: python abide_sample.py ABIDE_DIR OUT_CSV
ABIDE_DIR comes from get_abide.sh. OUT_CSV is participant-level data and stays outside
the repository. Prints counts by site; it never looks at diagnosis beside a brain measure.
"""
import glob
import os
import sys

import numpy as np
import pandas as pd

HEMI = ["Left", "Right"]
SUBCORT = ["Thalamus-Proper", "Caudate", "Putamen", "Pallidum", "Hippocampus", "Amygdala", "Accumbens-area"]
ASEG = [f"{h}-{r}" for r in SUBCORT for h in HEMI]
FEATURES = ([f"{h}_{r.replace('-', '_')}_Volume_mm3" for r in SUBCORT for h in HEMI]
            + ["Cortex_MeanThickness_lh", "Cortex_MeanThickness_rh",
               "Cortex_WhiteSurfArea_lh", "Cortex_WhiteSurfArea_rh",
               "TotalGray_TotalGrayVol", "IntraCranialVol"])
AGE_RANGE = (6, 30)
MIN_PER_GROUP = 10


def measures(path):
    out = {}
    for line in open(path, encoding="latin-1"):
        if line.startswith("# Measure"):
            parts = [p.strip() for p in line[len("# Measure"):].split(",")]
            out[parts[1]] = float(parts[-2])
    return out


def aseg_volumes(path):
    vols = {}
    for line in open(path, encoding="latin-1"):
        if not line.startswith("#"):
            f = line.split()
            if len(f) >= 5:
                vols[f[4]] = float(f[3])
    return vols


def features(stem):
    a, lh, rh = (f"{stem}__{f}" for f in ("aseg.stats", "lh.aparc.stats", "rh.aparc.stats"))
    if not all(os.path.exists(p) for p in (a, lh, rh)):
        return None
    vol, m, ml, mr = aseg_volumes(a), measures(a), measures(lh), measures(rh)
    row = [vol.get(s, np.nan) for s in ASEG]
    row += [ml.get("MeanThickness", np.nan), mr.get("MeanThickness", np.nan),
            ml.get("WhiteSurfArea", np.nan), mr.get("WhiteSurfArea", np.nan),
            m.get("TotalGrayVol", np.nan), m.get("eTIV", m.get("ICV", np.nan))]
    return row


def main(root, out_csv):
    a = pd.read_csv(f"{root}/pheno/abide1_phenotypic.csv")
    a = a[a["FILE_ID"] != "no_filename"]
    fail = lambda c: a[c].astype(str).str.strip().str.lower().eq("fail")
    a = a[~(fail("qc_anat_rater_2") | fail("qc_anat_rater_3"))]
    one = pd.DataFrame({"release": "ABIDE I", "site": a["SITE_ID"], "id": a["SUB_ID"].astype(str),
                        "dx": a["DX_GROUP"], "age": a["AGE_AT_SCAN"], "sex": a["SEX"],
                        "stem": [f"{root}/abide1/{f}" for f in a["FILE_ID"]]})
    rows = []
    for p in sorted(glob.glob(f"{root}/pheno/abide2_*.tsv")):
        d = pd.read_csv(p, sep="\t", encoding="latin-1", na_values=["n/a"])
        d.columns = [c.strip() for c in d.columns]
        rows.append(pd.DataFrame({"release": "ABIDE II", "site": d["site_id"].str.strip(),
                                  "id": d["participant_id"].astype(str), "dx": d["dx_group"],
                                  "age": d["age_at_scan"], "sex": d["sex"],
                                  "stem": [f"{root}/abide2/{s}" for s in d["participant_id"]]}))
    df = pd.concat([one] + rows, ignore_index=True)
    assert not df["id"].duplicated().any(), "a participant ID appears twice"
    df = df[df["dx"].isin([1, 2]) & df["sex"].isin([1, 2]) & df["age"].between(*AGE_RANGE)]
    feats = [features(s) for s in df["stem"]]
    keep = [f is not None for f in feats]
    df = df[keep].copy()
    df[FEATURES] = np.array([f for f in feats if f is not None], float)
    df = df.dropna(subset=FEATURES)
    # Robust outlier rule, applied within site and blind to diagnosis: drop a participant with any
    # feature more than 5 scaled median absolute deviations from the site median.
    def ok(g):
        med = g[FEATURES].median()
        mad = 1.4826 * (g[FEATURES] - med).abs().median()
        return ((g[FEATURES] - med).abs() <= 5 * mad).all(axis=1)
    df = df[df.groupby("site", group_keys=False).apply(ok).reindex(df.index)]
    counts = df.groupby("site")["dx"].agg(asd=lambda x: (x == 1).sum(), td=lambda x: (x == 2).sum())
    sites = counts[(counts.asd >= MIN_PER_GROUP) & (counts.td >= MIN_PER_GROUP)].index
    df = df[df["site"].isin(sites)]
    df["case"] = (df["dx"] == 1).astype(int)          # 1 = autism, 0 = typical development
    df["sex"] = np.where(df["sex"] == 1, "Male", "Female")
    df[["release", "site", "age", "sex", "case"] + FEATURES].to_csv(out_csv, index=False)
    print(df.groupby(["release", "site"])["case"].agg(n="size", asd="sum").to_string())
    print("total", len(df), "sites", df["site"].nunique())
    print("dropped sites:", sorted(set(counts.index) - set(sites)))


if __name__ == "__main__":
    main(*sys.argv[1:3])
