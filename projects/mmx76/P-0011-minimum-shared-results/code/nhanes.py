"""Builds the NHANES table for this plan. Written by AI (Claude).

Reads the public .xpt files from a folder outside the repository, given as an argument by run.py.
No file is downloaded or opened before the plan is merged. test_code.py tests this module on files it makes up.
"""
import struct
from pathlib import Path
import numpy as np

CYCLES = [1999 + 2 * i for i in range(10)]
EARLIER, LATER = CYCLES[:5], CYCLES[5:]
SUFFIX = dict(zip(CYCLES, ["", "_B", "_C", "_D", "_E", "_F", "_G", "_H", "_I", "_J"]))
LAB = {1999: "LAB18", 2001: "L40_B", 2003: "L40_C"}
URL = "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/{year}/DataFiles/{file}.xpt"

TESTS = {"ALT": "LBXSATSI", "albumin": "LBXSAL", "alkaline phosphatase": "LBXSAPSI", "AST": "LBXSASSI",
         "bicarbonate": "LBXSC3SI", "blood urea nitrogen": "LBXSBU", "calcium": "LBXSCA", "chloride": "LBXSCLSI",
         "creatinine": "LBXSCR", "GGT": "LBXSGTSI", "iron": "LBXSIR", "LDH": "LBXSLDSI", "phosphorus": "LBXSPH",
         "potassium": "LBXSKSI", "sodium": "LBXSNASI", "bilirubin": "LBXSTB", "total protein": "LBXSTP",
         "uric acid": "LBXSUA"}
RENAMED_2001 = {"LBXSAPSI", "LBXSCR", "LBXSLDSI", "LBXSPH", "LBXSTB"}         # released as LBD... in 2001-2002
CREATININE = {1999: (.147, 1.013), 2005: (-.016, .978)}                       # corrections the documentation recommends

RACE = ["mexican", "hispanic", "black", "other"]                             # reference: non-Hispanic white
EXPOSURES = {"BMI": ["BMI"], "smoking": ["smoking"], "income": ["income"]}
OWN = ["age", "sex"]                                                         # what every earlier study adjusted for
EXTRA = RACE + ["below_hs", "above_hs", "income", "smoking", "BMI"]          # what the next study may add


def files(cycle):
    s = SUFFIX[cycle]
    return ["DEMO" + s, LAB.get(cycle, "BIOPRO" + s), "BMX" + s, "SMQ" + s]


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
    lab = {}
    for name, v in TESTS.items():
        v = v.replace("LBX", "LBD") if cycle == 2001 and v in RENAMED_2001 else v
        a = d[v].copy()
        if name == "creatinine" and cycle in CREATININE:
            a = CREATININE[cycle][0] + CREATININE[cycle][1] * a
        lab[name] = a[keep]
    return {"w": d["WTMEC2YR"][keep], "x": {k: v[keep] for k, v in col.items()}, "y": lab}


def load(folder):
    return {c: recode(merge([read_xpt(Path(folder) / (f + ".xpt")) for f in files(c)]), c) for c in CYCLES}


def pair(table, test, exposure):
    """For one blood test and one exposure: per cycle, the columns [outcome, exposure, own..., extra...] and the weights.
    The same people are used for every question: complete on everything, with a positive outcome (for the log)."""
    extra = [e for e in EXTRA if e != exposure]
    names = ["y", exposure] + OWN + extra
    out = {}
    for c, t in table.items():
        a = np.column_stack([t["y"][test]] + [t["x"][v] for v in names[1:]])
        ok = ~np.isnan(a).any(1) & (np.nan_to_num(a[:, 0]) > 0)
        out[c] = (a[ok], t["w"][ok])
    return names, out
