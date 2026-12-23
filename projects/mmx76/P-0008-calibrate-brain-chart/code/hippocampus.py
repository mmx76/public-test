"""Left and right hippocampal gray matter volumes from OpenBHB's CAT12 table, for the same people, folds and sites as the 204 regions.
Writes people.csv and measures.txt for fit_charts.R. Keep both folders outside the repository. Prints counts only.
Usage: OPENBHB_DIR=... python3 hippocampus.py ready/people.csv out_folder"""
import os, re, sys
from pathlib import Path
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(1, os.environ.get("OPENBHB_LOADER", f"{HERE}/../../P-0007-verify-reference-interval/code"))

def columns(cols):
    """One gray matter column for each side, e.g. lHip_GM_Vol."""
    out = {}
    for side, word in (("lh", "left"), ("rh", "right")):
        c = [c for c in cols if re.search(r"hip", c, re.I) and not re.search(r"para|csf|wm", c, re.I) and re.match(rf"({side[0]}(?=hip)|{side}|{word})", c, re.I)]
        if len(c) != 1: raise SystemExit(f"{len(c)} {word} hippocampus columns: {c or [x for x in cols if re.search('hip', x, re.I)][:20]}")
        out[f"{side}_hippocampus_cat12"] = c[0]
    return out

def build(roi, people):
    from openbhb_load import key, pick
    c = columns(roi.columns); d = pd.DataFrame({"id": key(roi[pick(roi.columns, "participant_id", "subject", "id")])} | {k: roi[v].astype(float) for k, v in c.items()})
    if d.id.duplicated().any(): raise SystemExit("repeated ids in the CAT12 table: settle these first")
    p = people[["id", "site", "group", "fold", "age", "sex"]].copy(); p["id"] = key(p.id); e = p.merge(d, on="id", validate="1:1"); ok = (e[list(c)] > 0).all(axis=1)
    print(f"{len(p)} people, {len(e)} with CAT12 volumes, {ok.sum()} above zero on both sides"); return e[ok], list(c)

if __name__ == "__main__":
    from openbhb_load import DATA
    fs = [f for f in sorted(DATA.rglob("*.csv")) if re.search("cat12", str(f), re.I) and re.search("roi", f.name, re.I)]
    if not fs: raise SystemExit(f"no CAT12 ROI table under {DATA}")
    print("read", [f.name for f in fs]); e, ms = build(pd.concat([pd.read_csv(f, sep=None, engine="python") for f in fs]), pd.read_csv(sys.argv[1]))
    out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); e.to_csv(out / "people.csv", index=False); (out / "measures.txt").write_text("\n".join(ms) + "\n")
