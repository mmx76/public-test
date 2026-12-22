"""Builds the NHANES table for this plan. Written by AI (Claude).

Reads the public .xpt files from a folder outside the repository, given as an argument by run.py.
No file is downloaded or opened before the plan is merged. test_code.py tests this module on files it makes up.
The file reader, the merge and the recoding of the covariates are copied from the companion plan
P-0011-minimum-shared-results, so that both plans use the same people and the same exposures.
"""
import struct
from pathlib import Path
import numpy as np

CYCLES = [1999 + 2 * i for i in range(10)]
EARLIER, LATER = CYCLES[:5], CYCLES[5:]
SUFFIX = dict(zip(CYCLES, ["", "_B", "_C", "_D", "_E", "_F", "_G", "_H", "_I", "_J"]))
URL = "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/{year}/DataFiles/{file}.xpt"
OLD_LABS = {1999: ["LAB25", "LAB13", "LAB10"], 2001: ["L25_B", "L13_B", "L10_B"], 2003: ["L25_C", "L13_C", "L10_C"]}

OUTCOMES = {"lymphocytes": "LBDLYMNO", "monocytes": "LBDMONO", "neutrophils": "LBDNENO", "eosinophils": "LBDEONO",
            "red cells": "LBXRBCSI", "hemoglobin": "LBXHGB", "cell volume": "LBXMCVSI", "red cell width": "LBXRDW",
            "platelets": "LBXPLTSI", "platelet volume": "LBXMPSI", "total cholesterol": "LBXTC", "HDL": "LBDHDD",
            "HbA1c": "LBXGH", "systolic": "BPXSY", "diastolic": "BPXDI", "pulse": "BPXPLS"}
HDL = {1999: "LBDHDL", 2001: "LBDHDL", 2003: "LBXHDD"}                       # named differently in the first cycles

RACE = ["mexican", "hispanic", "black", "other"]                             # reference: non-Hispanic white
EXPOSURES = ["BMI", "smoking", "income"]
OWN = ["age", "sex"]                                                         # what every earlier study adjusted for
EXTRA = RACE + ["below_hs", "above_hs", "income", "smoking", "BMI"]          # what the next study may add


def files(cycle):
    s = SUFFIX[cycle]
    labs = OLD_LABS.get(cycle, ["CBC" + s, "TCHOL" + s, "HDL" + s, "GHB" + s])
    return ["DEMO" + s, *labs, "BPX" + s, "BMX" + s, "SMQ" + s]


def ibm(b):
    """IBM hexadecimal floating point to float, with missing values as nan."""
    b = b.ljust(8, b"\0")
    if b[1:] == b"\0" * 7:
        return 0. if b[0] == 0 else np.nan
    m = int.from_bytes(b[1:], "big") / 2 ** 56
    return (-1 if b[0] & 128 else 1) * m * 16. ** ((b[0] & 127) - 64)


def read_xpt(path):
    """Numeric variables of a one-member SAS transport (version 5) file."""
    raw = Path(path).read_bytes()
    at = raw.index(b"HEADER RECORD*******NAMESTR HEADER RECORD!!!!!!!")
    count, size = int(raw[at + 54:at + 58]), 140
    at += 80
    fields = []
    for i in range(count):
        r = raw[at + i * size:at + (i + 1) * size]
        kind, _, length, _ = struct.unpack(">hhhh", r[:8])
        fields.append((r[8:16].decode().strip(), kind, length, struct.unpack(">i", r[84:88])[0]))
    at = raw.index(b"HEADER RECORD*******OBS     HEADER RECORD!!!!!!!", at) + 80
    width = sum(f[2] for f in fields)
    body = raw[at:]
    rows = [body[i:i + width] for i in range(0, len(body) - width + 1, width)]
    while rows and not rows[-1].strip():
        rows.pop()
    return {n: np.array([ibm(r[p:p + l]) for r in rows]) for n, kind, l, p in fields if kind == 1}


def merge(parts):
    """Left join on SEQN, onto the first part."""
    ids, out = parts[0]["SEQN"], {}
    for p in parts:
        where = {s: i for i, s in enumerate(p["SEQN"])}
        k = np.array([where.get(s, -1) for s in ids])
        for name, v in p.items():
            if name not in out:
                out[name] = np.where(k >= 0, v[k], np.nan)
    return out


def pressure(d, stem):
    """Mean of the readings taken, leaving out the first when there are more. A diastolic of zero counts as not taken."""
    r = np.stack([d[f"{stem}{i}"] for i in (1, 2, 3, 4)])
    r = np.where(r > 0, r, np.nan)
    more = (~np.isnan(r)).sum(0) > 1
    first = np.argmax(~np.isnan(r), 0)
    r[first[more], np.flatnonzero(more)] = np.nan
    n = (~np.isnan(r)).sum(0)
    return np.where(n > 0, np.nansum(r, 0) / np.maximum(n, 1), np.nan)


def recode(d, cycle):
    """One cycle: adults 20 to 79, not pregnant, examined. Codes for refused and don't know become missing."""
    keep = (d["RIDAGEYR"] >= 20) & (d["RIDAGEYR"] <= 79) & (d["WTMEC2YR"] > 0) & (d["RIDEXPRG"] != 1)
    race, edu = d["RIDRETH1"], np.where(d["DMDEDUC2"] <= 5, d["DMDEDUC2"], np.nan)
    ever, now = d["SMQ020"], d["SMQ040"]
    smoking = np.where((ever == 1) & (now <= 3), (now <= 2) * 1., np.where(ever == 2, 0., np.nan))
    has = lambda v, f: np.where(np.isnan(v), np.nan, f)
    col = {"age": d["RIDAGEYR"], "sex": (d["RIAGENDR"] == 2) * 1., "income": d["INDFMPIR"], "BMI": d["BMXBMI"],
           "smoking": smoking, "mexican": has(race, race == 1), "hispanic": has(race, race == 2),
           "black": has(race, race == 4), "other": has(race, race == 5), "below_hs": has(edu, edu <= 2),
           "above_hs": has(edu, edu >= 4)}
    y = {name: pressure(d, v) if v in ("BPXSY", "BPXDI") else d[HDL.get(cycle, v) if name == "HDL" else v]
         for name, v in OUTCOMES.items()}
    return {"w": d["WTMEC2YR"][keep], "stratum": d["SDMVSTRA"][keep], "psu": d["SDMVPSU"][keep],
            "x": {k: v[keep] for k, v in col.items()}, "y": {k: v[keep] for k, v in y.items()}}


def load(folder):
    return {c: recode(merge([read_xpt(Path(folder) / (f + ".xpt")) for f in files(c)]), c) for c in CYCLES}


def pair(table, outcome, exposure):
    """For one outcome and one exposure: the people with complete data on everything, from all cycles together."""
    names = [exposure] + OWN + [e for e in EXTRA if e != exposure]
    parts = []
    for c, t in table.items():
        a = np.column_stack([t["y"][outcome]] + [t["x"][v] for v in names])
        ok = ~np.isnan(a).any(1)
        parts.append((a[ok], t["w"][ok] / t["w"][ok].sum(), np.full(ok.sum(), c), t["stratum"][ok], t["psu"][ok]))
    a, w, cycle, stratum, psu = (np.concatenate(p) for p in zip(*parts))
    return {"y": a[:, 0], "x": a[:, 1:], "names": names, "w": w, "cycle": cycle, "stratum": stratum, "psu": psu}
