"""The test studies as one table: one row per person, with cohort, site, scanner, group, age, sex, and the measures. Prints counts only.
Usage: python3 load_tests.py data_folder out.csv        (both outside the repository)
data_folder holds rbc/ (from P-0001's get_rbc.sh and get_regions.sh), cnp/ (participants.tsv, stats/), dlbs/ (participants.tsv, Template_Structural_MRI.xlsx) and ideas/ (Figshare tables, and json/ID.json from OpenNeuro)."""
import glob, os, re, sys
import numpy as np, pandas as pd
from measures import REGIONS, MAIN, GLOBAL3, GLOBAL4, bilateral

def tidy(s): return s.astype(str).str.replace("-", "", regex=False).str.replace("ses", "", regex=False).str.replace("sub", "", regex=False)

DEEP = "Thalamus_Proper Caudate Putamen Pallidum Hippocampus Amygdala Accumbens_area VentralDC".split()
# At HBN's RU site, and in a few other scans, FreeSurfer's summary volumes are about twice the sum of their own parts, as if voxels had been counted and not mm3.
# The four measures built from them are set to missing there. The cortical measures aren't affected.
def rbc(root):
    """RBC's Desikan table (atlas "aparc") from each scan's regionsurfacestats.tsv, and its volumes from brainmeasures.tsv."""
    rows = []; cols = ["subject_id", "session_id", "atlas", "hemisphere", "StructName", "NumVert", "SurfArea", "GrayVol", "ThickAvg"]
    for st in ("BHRC", "CCNP", "HBN", "NKI", "PNC"):
        p, q = (pd.read_csv(f"{root}/{st}_BIDS/study-{st}_desc-{k}.tsv", sep="\t", dtype=str) for k in ("participants", "T1_qc")); q = q.rename(columns={"participant": "participant_id"})
        for d in (p, q): d["pid"], d["sid"] = tidy(d.participant_id), tidy(d.session_id)
        m = p.merge(q[["pid", "sid", "qc_determination"] + [c for c in ("t1_duplicate_qc",) if c in q]], on=["pid", "sid"], how="left"); n0 = m.pid.nunique(); m = m[m.qc_determination == "Pass"]
        if "t1_duplicate_qc" in m: m = m[m.t1_duplicate_qc.fillna("Include") == "Include"]
        rec = []
        for f in sorted(glob.glob(f"{root}/regions/{st}__*.tsv")):
            with open(f) as h:
                if h.readline().rstrip("\n").split("\t")[:9] != cols: raise SystemExit(f"{f}: unexpected columns")
                v = {(r[3], r[4]): r for r in (l.split("\t") for l in h if "\taparc\t" in l)}
            bf = f.replace("/regions/", "/brainmeasures/").replace("_regionsurfacestats", "_brainmeasures"); r0 = next(iter(v.values()))
            with open(bf) as h: k, w = h.readline().rstrip("\n").split("\t"), h.readline().rstrip("\n").split("\t")
            w = dict(zip(k, w)); g = lambda c: float(w[c]); rec.append((r0[0], r0[1], [[[float(v[x, r][c]) if (x, r) in v else np.nan for r in REGIONS] for x in ("lh", "rh")] for c in (8, 6, 7)],
                (g("SubCortGray_SubCortGrayVol"), g("CerebralWhiteMatter_CerebralWhiteMatterVol"), g("BrainSeg_BrainSegVol") - g("BrainSegNotVent_BrainSegVolNotVent")) if g("SubCortGray_SubCortGrayVol") < 1.5 * sum(g(f"{x}_{k}_Volume_mm3") for x in ("Left", "Right") for k in DEEP) else (np.nan,) * 3))
        A, G = np.array([r[2] for r in rec]), np.array([r[3] for r in rec]); b = bilateral(*((A[:, j, 0], A[:, j, 1]) for j in range(3))); b = b.assign(**global4(*G.T, b.total_volume), pid=tidy(pd.Series([r[0] for r in rec])).to_numpy())
        ses = pd.Series([r[1] for r in rec]); on = ["pid"]
        if not ses.isin(["", "nan", "NA"]).any(): b["sid"] = tidy(ses).to_numpy(); on = ["pid", "sid"]
        if b.duplicated(on).any(): raise SystemExit(f"{st}: {int(b.duplicated(on).sum())} repeated scans")
        m = m.merge(b, on=on, how="inner"); m["age"] = pd.to_numeric(m.age, errors="coerce"); m = m[m.age.notna() & m.sex.isin(["Male", "Female"])]
        m = m[complete(m)].sort_values(["age", "sid"], kind="mergesort").groupby("pid", as_index=False).head(1)               # the earliest scan
        print(st, "| listed", n0, "| usable", len(m)); m["cohort"], m["site"], m["scanner"], m["group"], m["male"] = st, m.study_site, m.study_site, "all", (m.sex == "Male").astype(int)
        m["pfactor"] = pd.to_numeric(m.p_factor_mcelroy_harmonized_all_samples, errors="coerce"); rows.append(m)
    return pd.concat(rows, ignore_index=True)

def global4(sub, white, vent, regions_total):
    """Subcortical gray, cerebral white matter, ventricles (BrainSegVol minus BrainSegVolNotVent) and cortex plus white matter, in mm3."""
    f = lambda x: np.asarray(x, float); return dict(subcortical_gray=f(sub), white_matter=f(white), ventricles=f(vent), cortex_and_white=f(regions_total) + f(white))

def complete(m):
    x = m[MAIN + GLOBAL3].to_numpy(float); return (np.isfinite(x) & (x > 0)).all(1)

def aparc(path):
    t = [l.split() for l in open(path) if not l.startswith("#")]; d = {r[0]: (float(r[4]), float(r[2]), float(r[3])) for r in t}; return np.array([d.get(r, (np.nan,) * 3) for r in REGIONS])   # thickness, area, volume

def cnp(root):
    p = pd.read_csv(f"{root}/participants.tsv", sep="\t"); p = p[p.diagnosis.isin(["CONTROL", "SCHZ"])]; n0 = p.diagnosis.value_counts().to_dict(); p = p[p.ghost_NoGhost == "No_ghost"]; n1 = p.diagnosis.value_counts().to_dict(); keep, L, R, S = [], [], [], []
    for s in p.participant_id:
        fs = [f"{root}/stats/{s}__{f}" for f in ("lh.aparc.stats", "rh.aparc.stats", "aseg.stats")]
        if not all(os.path.exists(f) and os.path.getsize(f) for f in fs): continue
        txt = open(fs[2]).read(); g = lambda k: float(re.search(rf"# Measure {k}, [^\n]*?, ([\d.]+), mm\^3", txt)[1])
        keep.append(s); L.append(aparc(fs[0])); R.append(aparc(fs[1])); S.append((g("SubCortGray"), g("CerebralWhiteMatter"), g("BrainSeg") - g("BrainSegNotVent")))
    L, R = np.array(L), np.array(R); b = bilateral(*((L[:, :, j], R[:, :, j]) for j in range(3)))
    b = b.assign(**global4(*np.array(S).T, b.total_volume), pid=keep)
    m = p.merge(b, left_on="participant_id", right_on="pid"); m = m[complete(m) & m.age.notna() & m.gender.isin(["M", "F"])]
    print("CNP | listed", n0, "| no scan artifact", n1, "| usable", m.diagnosis.value_counts().to_dict())
    return m.assign(cohort="CNP", site="CNP", scanner="CNP-" + m.ScannerSerialNumber.astype(int).astype(str), group=m.diagnosis.map({"CONTROL": "control", "SCHZ": "schizophrenia"}), male=(m.gender == "M").astype(int))

def dlbs(root):
    import openpyxl
    p = pd.read_csv(f"{root}/participants.tsv", sep="\t"); book = f"{root}/Template_Structural_MRI.xlsx"; sh = {k: pd.read_excel(book, sheet_name=f"{k}-W1") for k in ("CorticalThickness", "SurfaceArea", "GMVolume", "SubcorticalVolume", "GlobalVariables")}
    num = lambda t: t.apply(pd.to_numeric, errors="coerce"); ids = {k: t["S#"].astype(str) for k, t in sh.items()}
    if any(not v.equals(ids["CorticalThickness"]) for v in ids.values()): sh = {k: t.set_index(t["S#"].astype(str)).loc[ids["CorticalThickness"]].reset_index(drop=True) for k, t in sh.items()}
    def grab(sheet, tail, h):
        low = {c.lower(): c for c in sh[sheet].columns}; miss = [r for r in REGIONS if f"{h}{r}{tail}" not in low]
        if miss: raise SystemExit(f"DLBS {sheet}: no column for {h} {miss}, among {list(sh[sheet].columns)[:12]}")
        return num(sh[sheet][[low[f"{h}{r}{tail}"] for r in REGIONS]]).to_numpy(float)
    b = bilateral(*((grab(s, t, "lh"), grab(s, t, "rh")) for s, t in (("CorticalThickness", "thick"), ("SurfaceArea", "area"), ("GMVolume", "vol"))))
    g = num(sh["GlobalVariables"][["SubCortGMVol", "CortWMVol", "BrainSegVol", "BrainSegVolNotVent"]]); b = b.assign(**global4(g.SubCortGMVol, g.CortWMVol, g.BrainSegVol - g.BrainSegVolNotVent, b.total_volume))
    b["pid"] = "sub-" + ids["CorticalThickness"].str.replace(r"\.0$", "", regex=True); p["pid"] = p.participant_id.astype(str); m = p.merge(b, on="pid"); m["age"] = pd.to_numeric(m.AgeMRI_W1, errors="coerce")
    sx = m.Sex.astype(str).str.lower().str[0]; ok = complete(m) & m.age.notna() & sx.isin(["m", "f"]); m = m[ok]; print("DLBS | listed", len(p), "| matched", len(ok), "| usable", len(m))
    return m.assign(cohort="DLBS", site="DLBS", scanner="DLBS", group="all", male=(sx[ok] == "m").astype(int))

BANDS = {"Less than 20": 17.5, "15 to 20": 17.5, "Over 55": 57.5, "65 to 70": 67.5} | {f"{a} to {a + 4}": a + 2.5 for a in range(20, 65, 5)}
def ideas(root):
    """IDEAS: ages come in 5-year bands, so the middle is used; the two open-ended bands are read as 5 years wide. The scanner is the model named with each scan on OpenNeuro (Signa Excite and Signa HDx are one scanner, upgraded)."""
    import json
    P = pd.concat([pd.read_csv(f"{root}/Metadata_Controls_Release.csv").assign(group="control"), pd.read_csv(f"{root}/Metadata_Release_Anon.csv").drop_duplicates("ID")], ignore_index=True)
    left = (P.Op_Side == "L") & P.Op_Type.fillna("").str.startswith("T"); P.loc[P.group.isna(), "group"] = "other epilepsy"; P.loc[left, "group"] = "left temporal, other"; P.loc[left & (P.Pathology == "HS"), "group"] = "left temporal, sclerosis"
    T = {}
    for k, f in (("thickness", "thick"), ("area", "area"), ("volume", "vol")):
        ts = [pd.read_csv(f"{root}/{c}aparc_{f}.txt", sep="\t", index_col=0, header=None) for c in ("controls_", "")]; cat = []
        for t in ts:
            head = t.iloc[0]; body = t[~t.index.duplicated()]; x = {h: body.loc[[f"{h}_{r}_{k}" for r in REGIONS]].T.astype(float) for h in ("lh", "rh")}; 
            cat.append({h: v.set_index(pd.Index(head.astype(int).to_numpy())) for h, v in x.items()})
            second = t[t.index == f"lh.aparc.{k}"].iloc[0]
            if not (second.astype(float).to_numpy() == head.astype(float).to_numpy()).all(): raise SystemExit("left and right tables list different people")
        T[k] = {h: pd.concat([c[h] for c in cat]).loc[P.ID].to_numpy() for h in ("lh", "rh")}
    b = bilateral(*((T[k]["lh"], T[k]["rh"]) for k in ("thickness", "area", "volume"))); m = pd.concat([P, b], axis=1); m["age"] = m.Binned_Age_at_Scan.map(BANDS)
    model = [json.load(open(f"{root}/json/{i}.json"))["ManufacturersModelName"] for i in m.ID]; m["scanner"] = ["IDEAS-" + ("MR750" if "MR750" in s else "Signa") for s in model]; ok = complete(m) & m.age.notna() & m.Sex.isin(["M", "F"]); m = m[ok]
    print("IDEAS | listed", len(P), "| usable", m.group.value_counts().to_dict()); print("IDEAS scanners among controls:", m.scanner[m.group == "control"].value_counts().to_dict(), "| no age band:", int((~ok).sum()))
    return m.assign(cohort="IDEAS", site="IDEAS", pid=m.ID.astype(str), male=(m.Sex == "M").astype(int))

if __name__ == "__main__":
    root, out = sys.argv[1:3]; d = [rbc(f"{root}/rbc"), cnp(f"{root}/cnp"), dlbs(f"{root}/dlbs"), ideas(f"{root}/ideas")]
    d = pd.concat(d, ignore_index=True).reindex(columns=["cohort", "site", "scanner", "group", "pid", "age", "male", "pfactor"] + MAIN + GLOBAL3 + GLOBAL4); d.to_csv(out + ".tmp", index=False); os.replace(out + ".tmp", out)
    print(d.groupby(["cohort", "site", "group"]).agg(n=("age", "size"), with_volumes=("white_matter", "count"), age_min=("age", "min"), age_max=("age", "max"), men=("male", "mean"), with_p=("pfactor", "count")).round(2).to_string())
