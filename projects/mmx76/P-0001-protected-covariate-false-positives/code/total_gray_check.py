"""Exploratory check, made after the results were known: total gray matter volume in RBC.

For 487 participants, all 471 at HBNsiteRU among them, RBC's summary volumes that count voxels
(SubCortGray, BrainSeg, Mask and the voxel part of TotalGray) are about 1.95 times too large. Their scans have
voxels of about 0.51 mm3, and the summaries appear to count each voxel as 1 mm3. The volumes of
single structures, the surface measures and eTIV don't show the problem.

Usage, in this order (SAMPLE_CSV and the folder of downloads come from get_rbc.sh and rbc_sample.py):
  python total_gray_check.py sites BRAINMEASURES_DIR SAMPLE_CSV REBUILT_CSV SITES_TSV
  python total_gray_check.py run left-out SAMPLE_CSV OUT_DIR [REPLICATES] [WORKERS]
  python total_gray_check.py run rebuilt REBUILT_CSV OUT_DIR [REPLICATES] [WORKERS]
  python total_gray_check.py compare RESULTS_DIR LEFT_OUT_DIR REBUILT_DIR OUT_TSV
"sites" counts affected participants by site and writes REBUILT_CSV, which is participant-level
and stays outside the repository. There, everyone's total gray matter is cortex volume + eight
structures on each side + cerebellar cortex. "run" repeats run_analysis.py, with the same draws
of the outcome in the permutation analysis.
"""
import glob
import os
import runpy
import sys

import numpy as np
import pandas as pd

import rbc_sample

TG = "TotalGray_TotalGrayVol"
PARTS = ["Thalamus_Proper", "Caudate", "Putamen", "Pallidum", "Hippocampus", "Amygdala", "Accumbens_area", "VentralDC"]


def sites(bm_dir, sample_csv, rebuilt_csv, sites_tsv):
    s = pd.read_csv(sample_csv)
    deep = [f"{h}_{p}_Volume_mm3" for h in rbc_sample.HEMI for p in PARTS]
    cb = [f"{h}_Cerebellum_Cortex_Volume_mm3" for h in rbc_sample.HEMI]
    want = list(dict.fromkeys(rbc_sample.FEATURES + deep + cb + ["Cortex_CortexVol", "SubCortGray_SubCortGrayVol"]))
    rows = []
    for f in sorted(glob.glob(os.path.join(bm_dir, "*_brainmeasures.tsv"))):
        t = pd.read_csv(f, sep="\t")
        vox = [c for c in t.columns if c.endswith("_NVoxels")]
        r = t[want].iloc[0].to_dict()
        r["voxel"] = t[[c.replace("_NVoxels", "_Volume_mm3") for c in vox]].sum(axis=1)[0] / t[vox].sum(axis=1)[0]
        r["study"] = os.path.basename(f).split("__")[0]
        rows.append(r)
    b = pd.DataFrame(rows)
    # the 20 measures together identify a scan, so they join the sample to its file
    key = lambda d: d["study"] + d[rbc_sample.FEATURES].astype(float).round(4).astype(str).agg("|".join, axis=1)
    b["key"], s["key"] = key(b), key(s)
    m = s[["site", "key"]].merge(b.drop_duplicates("key"), on="key", how="left", validate="many_to_one")
    assert len(m) == len(s) and m["voxel"].notna().all()
    rebuilt = m["Cortex_CortexVol"] + m[deep].sum(axis=1) + m[cb].sum(axis=1)
    ratio, total = m["SubCortGray_SubCortGrayVol"] / m[deep].sum(axis=1), m[TG] / rebuilt
    bad = ratio > 1.5
    assert (bad == (m["voxel"] < 0.9)).all()                      # affected exactly when voxels are small
    group = np.where(m["site"] == "HBNsiteRU", "HBNsiteRU",
                     np.where(bad, "affected, two other HBN sites", "everyone else"))
    g = pd.DataFrame({"group": group, "voxel_mm3": m["voxel"], "subcortical_over_parts": ratio, "total_gray_over_rebuilt": total})
    out = g.groupby("group").agg(["count", "median", "min", "max"])
    out.columns = [f"{a}_{b}" for a, b in out.columns]
    out = out.drop(columns=["subcortical_over_parts_count", "total_gray_over_rebuilt_count"]).rename(columns={"voxel_mm3_count": "n"})
    out.to_csv(sites_tsv, sep="\t", float_format="%.4f")
    print(out.T.to_string())
    s[TG] = rebuilt.to_numpy()
    s.drop(columns="key").to_csv(rebuilt_csv, index=False)


def run(version, sample_csv, out_dir, *rest):
    if version == "left-out":
        rbc_sample.FEATURES.remove(TG)
    here = os.path.dirname(os.path.abspath(__file__))
    sys.argv = ["run_analysis.py", sample_csv, out_dir, *rest]
    runpy.run_path(os.path.join(here, "run_analysis.py"), run_name="__main__")


def compare(results, left_out, rebuilt, out_tsv):
    key = ["analysis", "outcome", "level", "site_multiplier", "sample", "method"]
    tables = []
    for name, d in (("registered", results), ("left_out", left_out), ("rebuilt", rebuilt)):
        t = pd.concat([pd.read_csv(f"{d}/{f}.tsv", sep="\t") for f in ("permutation_fpr", "simulation_fpr")])
        t = t.reindex(columns=key + ["fpr", "lo", "hi", "verdict"]).fillna({"site_multiplier": 1.0, "sample": "full"})
        tables.append(t.set_index(key).add_prefix(name + "_"))
    out = pd.concat(tables, axis=1)
    assert out.notna().all().all()
    out.reset_index().to_csv(out_tsv, sep="\t", index=False, float_format="%.4f")
    for v in ("left_out", "rebuilt"):
        gap = (out[f"{v}_fpr"] - out["registered_fpr"]).abs().groupby(level="analysis").max()
        changed = out[out[f"{v}_verdict"] != out["registered_verdict"]]
        print(v, "largest change:", gap.round(4).to_dict(), "| verdicts changed:", len(changed))
        print(changed.to_string() if len(changed) else "")


if __name__ == "__main__":
    {"sites": sites, "run": run, "compare": compare}[sys.argv[1]](*sys.argv[2:])
