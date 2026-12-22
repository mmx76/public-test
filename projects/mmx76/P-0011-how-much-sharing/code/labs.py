"""Reads the Many Labs 2 table: one row per lab and question, no row for a person. Written by AI (Claude).

Source: the R package psymetadata, file data/manylabs2018.rda. Reading it needs the pyreadr package."""
import numpy as np

URL = "https://raw.githubusercontent.com/josue-rodriguez/psymetadata/master/data/manylabs2018.rda"
COLUMNS = ("analysis", "lab", "es_id", "yi_d", "vi_d", "ni")


def read(path):
    import pyreadr
    table = pyreadr.read_r(str(path))["manylabs2018"]
    return {c: table[c].to_numpy() for c in COLUMNS}


def questions(t):
    """Per question: estimates, standard errors and sample sizes, one per lab. Rows without a usable number are left out,
    and if a lab has more than one row for a question, the one with the lowest es_id is kept. Also counts what was dropped."""
    d, v, n = (np.asarray(t[c], float) for c in ("yi_d", "vi_d", "ni"))
    ok = np.isfinite(d) & np.isfinite(v) & np.isfinite(n) & (np.nan_to_num(v) > 0) & (np.nan_to_num(n) > 0)
    first, repeated = {}, 0
    for i in np.argsort(np.asarray(t["es_id"], float), kind="stable"):
        if ok[i]:
            key = (str(t["analysis"][i]), str(t["lab"][i]))
            repeated += key in first
            first.setdefault(key, i)
    out = {}
    for (q, _), i in first.items():
        out.setdefault(q, []).append(i)
    return ({q: (d[i], np.sqrt(v[i]), n[i]) for q, i in sorted(out.items())},
            dict(rows=len(d), unusable=int((~ok).sum()), repeated=repeated, used=len(first)))
