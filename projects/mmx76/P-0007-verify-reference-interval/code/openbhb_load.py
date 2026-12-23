"""Load OpenBHB's public tables and build one row per participant.

Written from OpenBHB's documentation before the tables were seen, and run on them unchanged. Every lookup stops
with the names it found if it can't match one. This script does not download anything: downloading
OpenBHB means agreeing to its data use terms, which a person has to do.

Put participants.tsv, qc.tsv and every desikan_roi_features.csv (train and validation) under OPENBHB_DIR.
Usage: python openbhb_load.py [out.csv]   prints counts per site; writes the table outside the repository.
"""
import os
import pathlib
import re
import sys

import numpy as np
import pandas as pd

DATA = pathlib.Path(os.environ.get("OPENBHB_DIR", pathlib.Path.home() / "sci-commons-data" / "openbhb"))
KINDS = {"area": r"(surf(ace)?_?)?area", "volume": r"(gray_?matter_?)?vol(ume)?|gmv", "thickness": r"(average_?|avg_?)?thickness"}


def pick(cols, *names):
    low = {c.lower(): c for c in cols}
    for n in names:
        if n in low:
            return low[n]
    raise SystemExit(f"none of {names} among {list(cols)[:40]}")


def key(s):
    return s.astype(str).str.replace(r"^sub-", "", regex=True).str.replace(r"\.0$", "", regex=True)


def region_columns(cols, kind):
    """The 68 region columns of one kind, as {'lh-bankssts': column}."""
    out = {}
    for c in cols:
        m = re.search(r"(?P<h>lh|rh)[-_. ](?P<rest>.+)$", c, re.I)
        if not m or re.search(r"std|curv|index|gauss", c, re.I):
            continue
        rest = re.split(r"[-_. ]+", m["rest"].lower())
        name, tail = rest[0], "_".join(rest[1:]) + "|" + c[:m.start()].lower()
        if any(re.fullmatch("(?:" + KINDS[kind] + r")(_mm.*)?", part.strip("_")) for part in tail.split("|")):
            out[f"{m['h'].lower()}-{name}"] = c
    if len(out) != 68:
        raise SystemExit(f"found {len(out)} of 68 {kind} columns among {list(cols)[:30]}")
    return out


def load():
    roi = pd.concat([pd.read_csv(f, sep=None, engine="python") for f in sorted(DATA.rglob("desikan_roi_features.csv"))])
    ppl = pd.concat([pd.read_csv(f, sep="\t") for f in sorted(DATA.rglob("participants.tsv"))]).drop_duplicates()
    pid, rid = pick(ppl.columns, "participant_id"), pick(roi.columns, "participant_id", "subject", "id")
    A, V, T = (region_columns(roi.columns, k) for k in ("area", "volume", "thickness"))
    area, thick = roi[[A[r] for r in A]].to_numpy(float), roi[[T[r] for r in A]].to_numpy(float)
    d = pd.DataFrame(dict(id=key(roi[rid]).to_numpy(),
                          cortical_gmv=roi[list(V.values())].sum(axis=1, min_count=68).to_numpy(),
                          mean_thickness=(area * thick).sum(1) / area.sum(1),
                          rh_entorhinal_thickness=roi[T["rh-entorhinal"]].to_numpy(float)))
    p = pd.DataFrame(dict(id=key(ppl[pid]), age=ppl[pick(ppl.columns, "age")].astype(float),
                          sex=ppl[pick(ppl.columns, "sex", "gender")].astype(str),
                          site=ppl[pick(ppl.columns, "site")].astype(str),
                          study=ppl[pick(ppl.columns, "study", "dataset", "cohort")].astype(str)))
    for name, t in (("participants", p), ("features", d)):
        if t.id.duplicated().any():
            raise SystemExit(f"{t.id.duplicated().sum()} repeated ids in {name}: settle these before going on")
    d = d.merge(p, on="id", how="inner", validate="one_to_one")
    print(f"{len(roi)} feature rows, {len(p)} participants, {len(d)} matched")
    return d.dropna()


if __name__ == "__main__":
    d = load()
    n = d.groupby(["study", "site"]).size().sort_values(ascending=False)
    print(n.to_string()); print("sites with at least 100:", int((n >= 100).sum()))
    if len(sys.argv) > 1:
        d.to_csv(sys.argv[1], index=False)
