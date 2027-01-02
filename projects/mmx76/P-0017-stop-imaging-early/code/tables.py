"""Join the brain measures to age, sex, site, group and arrival, and leave people out by the plan's rules.

Usage: python3 tables.py SCANS.tsv VOLUMES_DIR META_DIR ABIDE_DIR ABIDE_P0001.csv OUT.npz
Person-level data: OUT.npz stays outside any repository. Prints counts only, never a brain measure by group.
"""
import glob, json, sys
import numpy as np, pandas as pd

MEASURES = ["hippocampus", "amygdala", "thalamus", "caudate", "putamen", "pallidum", "accumbens", "lateral ventricle", "cerebral cortex", "cerebral white matter"]
SYNTHSEG = dict(zip(MEASURES, ["hippocampus", "amygdala", "thalamus", "caudate", "putamen", "pallidum", "accumbens area", "lateral ventricle", "cerebral cortex", "cerebral white matter"]))
ASEG = dict(zip(MEASURES[:8], ["Hippocampus", "Amygdala", "Thalamus-Proper", "Caudate", "Putamen", "Pallidum", "Accumbens-area", "Lateral-Ventricle"]))
PROCESSOR = {"fast": "2.60GHz", "third": "2.10GHz"}          # the rest are 2.30GHz
QC_MIN, MAD_MAX, MIN_GROUP = 0.65, 5, 15
# group table columns: (group column, patients or first group, comparison group)
SMALL = {"ds003653": (["UD"], ["HC"]), "ds007694": (["HS"], ["LS"]), "ds004466": (["syn"], ["control"]), "ds005234": (["asd"], ["td"]),
         "ds003568": (["MDD"], ["HV"]), "ds002862": (["DL", "SpD"], ["TD"]), "ds004837": (["FESZ", "FEAFF"], ["HC"])}


def read_batches(folder, kind):
    d = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(f"{folder}/{kind}_*.csv"))], ignore_index=True)
    d.columns = [c.strip().lower() for c in d.columns]
    d["key"] = d.iloc[:, 0].astype(str).str.split("/").str[-1].str.replace(".nii.gz", "", regex=False)
    return d.drop_duplicates("key").set_index("key").select_dtypes("number")


def synthseg(folder):
    """Ten measures (ventricles on a log scale), head size, 68 cortical volumes, lowest quality score."""
    v, q = read_batches(folder, "vol"), read_batches(folder, "qc")
    out = pd.DataFrame({m: v[f"left {s}"] + v[f"right {s}"] for m, s in SYNTHSEG.items()})
    out["head"] = v["total intracranial"]
    ctx = [c for c in v if c.startswith("ctx-")]
    assert len(ctx) == 68, len(ctx)
    cpu = {f.split("/info_")[1][:-5]: json.load(open(f))["cpu"] for f in glob.glob(f"{folder}/info_*.json")}
    return out.join(v[ctx]).assign(quality=q.min(axis=1), **{n: [1. * (s in cpu.get(k, "")) for k in out.index] for n, s in PROCESSOR.items()}), ctx


def aseg(stem):
    vol, m = {}, {}
    for l in open(stem + "__aseg.stats", encoding="latin-1"):
        if l.startswith("# Measure"):
            p = [x.strip() for x in l[9:].split(",")]; m[p[1]] = float(p[-2])
        elif not l.startswith("#") and len(l.split()) >= 5:
            vol[l.split()[4]] = float(l.split()[3])
    r = [vol[f"Left-{s}"] + vol[f"Right-{s}"] for s in ASEG.values()]
    return r + [m["CortexVol"], m.get("CerebralWhiteMatterVol", m.get("CorticalWhiteMatterVol")), m.get("eTIV", m.get("ICV"))]


def outlier(y, site):
    """A person with any measure more than 5 scaled median absolute deviations from the site median."""
    bad = np.zeros(len(y), bool)
    for s in np.unique(site):
        i = site == s; d = np.abs(y[i] - np.median(y[i], 0)); bad[i] = (d > MAD_MAX * 1.4826 * np.median(d, 0)).any(1)
    return bad


def participants(meta, ds):
    """person, age, sex (1 man, 0 woman, missing otherwise), group (1 first group, 0 comparison, missing otherwise), site, hand."""
    if ds == "ds004837":
        p = pd.read_csv(f"{meta}/{ds}/derivatives/participants.csv", encoding="utf-8-sig")
        p = pd.DataFrame(dict(person="sub-" + p.RECID.astype(str) + "A", age=p.AGE, sex=p.SEX, group=p.SUBTYPE2.str.strip()))
    else:
        p = pd.read_csv(f"{meta}/{ds}/participants.tsv", sep="\t", encoding="utf-8-sig").rename(columns=dict(participant_id="person", participant_age="age"))
    sex = p.sex.astype(str).str.upper().str[0].map({"M": 1., "F": 0.})
    out = pd.DataFrame(dict(person=p.person, age=pd.to_numeric(p.age, errors="coerce"), sex=sex, site=p.get("site", ds)))
    if ds in SMALL:
        a, b = SMALL[ds]; out["group"] = np.where(p.group.isin(a), 1., np.where(p.group.isin(b), 0., np.nan))
    out["right"] = p.handedness.map({"Right": 1., "Left": 0.}) if "handedness" in p else np.nan
    return out.set_index("person")


def openneuro(ds, scans, S, ctx, meta, log):
    d = scans[scans.dataset == ds].set_index("person").join(participants(meta, ds), how="left")
    d = d.join(S.rename(index=lambda k: k.split("__")[1])[S.index.str.startswith(ds)], how="left") if len(S) else d
    n = [("scanned", len(d))]
    # the order of these steps is fixed, and none of them looks at the group except the last (people outside the two groups)
    d = d[d.quality.notna() & np.isfinite(d[MEASURES + ["head"]]).all(axis=1) & (d[MEASURES + ["head"]] > 0).all(axis=1)]; n.append(("measured", len(d)))
    d = d[d.quality >= QC_MIN]; n.append(("quality", len(d)))
    d["lateral ventricle"] = np.log(d["lateral ventricle"])
    d = d[~outlier(d[MEASURES].values, d.site.values)]; n.append(("not an outlier", len(d)))
    d = d[d.age.notna() & d.sex.notna()]
    if ds in SMALL:
        d = d[d.group.notna()]
    n.append(("age, sex and group known", len(d)))
    log.append((ds, n))
    return d.sort_values(["arrival", "first_time", "file"])


def pack(d, name, out, extra=()):
    z = lambda x: (x - x.mean()) / x.std()
    out[f"{name}/Y"] = d[MEASURES].values.astype(float); out[f"{name}/age"] = d.age.values.astype(float)
    out[f"{name}/sex"] = d.sex.values.astype(float); out[f"{name}/head"] = z(d["head"].values.astype(float))
    out[f"{name}/site"] = np.unique(d.site.values.astype(str), return_inverse=True)[1]
    if "fast" in d:
        out[f"{name}/fast"], out[f"{name}/third"] = d.fast.values, d.third.values   # processor type (CHECK-2026-12-23-machines.md)
    if "arrival" in d:
        t = pd.to_datetime(d.arrival, format="ISO8601"); out[f"{name}/day"] = ((t - t.min()).dt.total_seconds() / 86400).values
    for k, v in extra:
        out[f"{name}/{k}"] = v


def abide(folder, table, log):
    """P-0001's 1,276 people. Its table has no IDs, so each row is matched to its file by five volumes that must agree exactly."""
    d = pd.read_csv(table); found = {}
    for f in glob.glob(f"{folder}/abide?/*__aseg.stats"):
        stem = f[:-len("__aseg.stats")]; v = {}
        for l in open(f, encoding="latin-1"):
            w = l.split()
            if not l.startswith("#") and len(w) >= 5:
                v[w[4]] = float(w[3])
        found.setdefault(tuple(v.get(k) for k in ("Left-Hippocampus", "Right-Hippocampus", "Left-Amygdala", "Right-Amygdala", "Left-Caudate")), []).append(stem)
    keys = zip(*(d[f"{k}_Volume_mm3"] for k in ("Left_Hippocampus", "Right_Hippocampus", "Left_Amygdala", "Right_Amygdala", "Left_Caudate")))
    stems = [found[k] for k in keys]; assert all(len(x) == 1 for x in stems)
    y = pd.DataFrame(np.array([aseg(x[0]) for x in stems], float), columns=MEASURES + ["head"]); assert np.allclose(y["head"], d.IntraCranialVol)
    y["lateral ventricle"] = np.log(y["lateral ventricle"])
    d = pd.DataFrame(dict(age=d.age, sex=(d.sex == "Male") * 1., site=d.site, group=d.case * 1.)).join(y)
    n = [("P-0001 sample", len(d))]; d = d[~outlier(d[MEASURES].values, d.site.values)]; n.append(("not an outlier", len(d)))
    log.append(("ABIDE", n)); return d


def main(scans, volumes, meta, abide_dir, abide_table, out):
    scans = pd.read_csv(scans, sep="\t", dtype=str); S, ctx = synthseg(volumes); log, z = [], {}
    pan = openneuro("ds007522", scans, S, ctx, meta, log)
    pack(pan, "pan", z, [("cortex", pan[ctx].values.astype(float)), ("right", pan.right.values.astype(float)), ("person", pan.index.values.astype(str))])
    kept = []
    for ds in SMALL:
        d = openneuro(ds, scans, S, ctx, meta, log); g = d.group.values == 1
        if min(g.sum(), (~g).sum()) < MIN_GROUP:
            log.append((ds, [("dropped, too few in a group", 0)])); continue
        pack(d, ds, z, [("group", g)]); kept.append(ds)
    a = abide(abide_dir, abide_table, log); pack(a, "abide", z, [("group", a.group.values == 1)])
    z["small"] = np.array(kept); z["ctx"] = np.array(ctx); np.savez(out, **z)
    for ds, n in log:
        print(ds, *(f"{k} {v}" for k, v in n), sep="\t")


if __name__ == "__main__":
    main(*sys.argv[1:7])
