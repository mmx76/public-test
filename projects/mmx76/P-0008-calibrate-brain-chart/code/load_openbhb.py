"""OpenBHB's public tables to one row per person with the 204 regional and 3 global measures (plan, section 3).
DRAFT: no OpenBHB file has been opened, so column names come from its documentation and every lookup stops with the names it found.
It uses the P-0007 loader (openbhb_load.py) for the lookups; set OPENBHB_LOADER to its folder if it isn't beside this project.
Usage: OPENBHB_DIR=... python3 load_openbhb.py institutions.csv out_folder    (out_folder must be outside the repository)
institutions.csv (site, institution) is made by hand from the site names of ABIDE I, ABIDE II and CoRR. Prints counts only."""
import os, sys
import numpy as np, pandas as pd
from prepare import prepare, SHARED
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(1, os.environ.get("OPENBHB_LOADER", f"{HERE}/../../P-0007-verify-reference-interval/code"))
EULER = -217                                     # OpenBHB's own rule: keep people above this

def build(roi, ppl, qc, inst):
    from openbhb_load import key, pick, region_columns
    rid = pick(roi.columns, "participant_id", "subject", "id"); C = {k: region_columns(roi.columns, k) for k in ("thickness", "area", "volume")}
    d = pd.DataFrame({"id": key(roi[rid])} | {f"{r.replace('-', '_')}_{k}": roi[c].astype(float) for k in C for r, c in C[k].items()})
    a, t, v = (d[[f"{r.replace('-', '_')}_{k}" for r in C["area"]]].to_numpy() for k in ("area", "thickness", "volume"))
    d["mean_thickness"], d["total_area"], d["total_volume"] = (a * t).sum(1) / a.sum(1), a.sum(1), v.sum(1)
    p = pd.DataFrame(dict(id=key(ppl[pick(ppl.columns, "participant_id")]), age=pd.to_numeric(ppl[pick(ppl.columns, "age")]), sex=ppl[pick(ppl.columns, "sex", "gender")],
                          site=ppl[pick(ppl.columns, "site")].astype(str), study=ppl[pick(ppl.columns, "study", "dataset", "cohort")].astype(str)))
    q = pd.DataFrame(dict(id=key(qc[pick(qc.columns, "participant_id")]), euler=pd.to_numeric(qc[pick(qc.columns, "euler", "euler_number", "surfholes")])))
    for n, x in dict(features=d, participants=p, quality=q).items():
        if x.id.duplicated().any(): raise SystemExit(f"{int(x.id.duplicated().sum())} repeated ids in {n}: settle these first")
    e = d.merge(p, on="id", validate="1:1").merge(q, on="id", validate="1:1"); n0 = len(e); e = e[e.euler > EULER].drop(columns="euler")
    sx = e.sex.astype(str).str.lower().str[0]; ok = {"m": 1, "f": 0, "1": 1, "0": 0}
    if not sx.isin(ok).all(): raise SystemExit(f"unexpected sex codes: {sorted(sx.unique())}")
    e["sex"] = sx.map(ok); e["institution"] = e.site.map(inst.astype({"site": str}).set_index("site").institution)
    norm = e.study.str.upper().str.replace(r"[^A-Z0-9]", "", regex=True); e["study"] = norm.map({"ABIDE1": "ABIDE1", "ABIDEI": "ABIDE1", "ABIDE2": "ABIDE2", "ABIDEII": "ABIDE2", "CORR": "CoRR"}).fillna(e.study)
    if not SHARED <= set(e.study): raise SystemExit(f"study names not recognized: {sorted(e.study.unique())}")
    miss = e[e.study.isin(SHARED) & e.institution.isna()].site.unique()
    if len(miss): raise SystemExit(f"no institution for sites {sorted(miss)}")
    ms = [c for c in d.columns if c != "id"]; print(f"{n0} people matched, {len(e)} above the quality limit"); return prepare(e, ms), ms

if __name__ == "__main__":
    from pathlib import Path
    from openbhb_load import DATA
    rd = lambda n, **k: pd.concat([pd.read_csv(f, **k) for f in sorted(DATA.rglob(n))]).drop_duplicates()
    e, ms = build(rd("desikan_roi_features.csv", sep=None, engine="python"), rd("participants.tsv", sep="\t"), rd("qc.tsv", sep="\t"), pd.read_csv(sys.argv[1]))
    out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); e.to_csv(out / "people.csv", index=False); (out / "measures.txt").write_text("\n".join(ms) + "\n")
    n = e.groupby("site").size(); print(len(ms), "measures;", "sites with at least", {k: int((n >= k).sum()) for k in (20, 70, 80, 100, 140, 219)})
