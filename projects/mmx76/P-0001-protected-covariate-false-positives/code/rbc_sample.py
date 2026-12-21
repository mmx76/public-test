"""Build the analysis sample from local copies of RBC files (section 3 of the plan).

Usage: python rbc_sample.py BIDS_ROOT BRAINMEASURES_DIR OUT_CSV
  BIDS_ROOT holds <study>_BIDS clones (participant and T1 QC tables).
  BRAINMEASURES_DIR holds <study>__sub-..._brainmeasures.tsv files from <study>_FreeSurfer.
OUT_CSV is written outside the repository: it is participant-level data and is never committed.
"""
import glob
import os
import sys
import pandas as pd

STUDIES = ["BHRC", "CCNP", "HBN", "NKI", "PNC"]
HEMI = ["Left", "Right"]
SUBCORT = ["Thalamus_Proper", "Caudate", "Putamen", "Pallidum", "Hippocampus", "Amygdala", "Accumbens_area"]
FEATURES = ([f"{h}_{r}_Volume_mm3" for r in SUBCORT for h in HEMI]
            + ["Cortex_MeanThickness_lh", "Cortex_MeanThickness_rh",
               "Cortex_PialSurfArea_lh", "Cortex_PialSurfArea_rh",
               "TotalGray_TotalGrayVol", "EstimatedTotalIntraCranialVol_eTIV"])
PFACTOR = "p_factor_mcelroy_harmonized_all_samples"


def norm(s):
    return s.astype(str).str.replace("-", "", regex=False).str.replace("ses", "", regex=False).str.replace("sub", "", regex=False)


def main(bids_root, bm_dir, out_csv):
    rows = []
    for st in STUDIES:
        p = pd.read_csv(f"{bids_root}/{st}_BIDS/study-{st}_desc-participants.tsv", sep="\t", dtype=str)
        q = pd.read_csv(f"{bids_root}/{st}_BIDS/study-{st}_desc-T1_qc.tsv", sep="\t", dtype=str)
        q = q.rename(columns={"participant": "participant_id"})
        for d in (p, q):
            d["pid"] = norm(d["participant_id"])
            d["sid"] = norm(d["session_id"])
        keep = ["pid", "sid", "qc_determination"] + (["t1_duplicate_qc"] if "t1_duplicate_qc" in q else [])
        m = p.merge(q[keep], on=["pid", "sid"], how="left")
        m = m[m["qc_determination"] == "Pass"]
        if "t1_duplicate_qc" in m:
            m = m[m["t1_duplicate_qc"].fillna("Include") == "Include"]
        m["age"] = pd.to_numeric(m["age"], errors="coerce")
        m = m[m["sex"].isin(["Male", "Female"]) & m["age"].between(5, 22)]
        bm = []
        for f in glob.glob(os.path.join(bm_dir, f"{st}__*_brainmeasures.tsv")):
            t = pd.read_csv(f, sep="\t", dtype={"subject_id": str, "session_id": str})
            bm.append(t[["subject_id"] + (["session_id"] if "session_id" in t else []) + FEATURES])
        bm = pd.concat(bm, ignore_index=True)
        bm["pid"] = norm(bm["subject_id"])
        if "session_id" in bm and bm["session_id"].notna().all():
            bm["sid"] = norm(bm["session_id"])
            m = m.merge(bm.drop(columns=["subject_id", "session_id"]), on=["pid", "sid"], how="inner")
        else:
            m = m.merge(bm.drop(columns=[c for c in ["subject_id", "session_id"] if c in bm]), on="pid", how="inner")
        m = m.dropna(subset=FEATURES)
        m = m[(m[FEATURES].astype(float).abs() < float("inf")).all(axis=1)]
        # Earliest session: lowest age, then the first session in sort order. Some BHRC and NKI
        # rows repeat the same age for a later session, so age alone does not pick the earliest.
        m = m.sort_values(["age", "sid"], kind="mergesort").groupby("pid", as_index=False).head(1)
        m["study"] = st
        rows.append(m[["study", "study_site", "age", "sex", PFACTOR] + FEATURES])
    out = pd.concat(rows, ignore_index=True).rename(columns={"study_site": "site", PFACTOR: "pfactor"})
    n_site = out["site"].value_counts()
    out = out[out["site"].isin(n_site[n_site >= 50].index)]
    out.to_csv(out_csv, index=False)
    print(out.groupby("site").agg(n=("age", "size"), with_pfactor=("pfactor", lambda v: v.notna().sum())).to_string())
    print("total", len(out))


if __name__ == "__main__":
    main(*sys.argv[1:4])
