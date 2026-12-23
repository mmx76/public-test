"""Download NHANES files and build the healthy reference sample of the plan (section 5.1).

Files stay in DATA (outside the repository). Usage: python nhanes_data.py
"""
import os
import pathlib
import urllib.request

import numpy as np
import pandas as pd

DATA = pathlib.Path(os.environ.get("NHANES_DIR", pathlib.Path.home() / "sci-commons-data" / "nhanes"))
URL = "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/{year}/DataFiles/{name}.xpt"
CYCLES = {"2013-2014": ("2013", "H"), "2015-2016": ("2015", "I"), "2017-2018": ("2017", "J"), "2021-2023": ("2021", "L")}
FILES = ["DEMO", "BIOPRO", "MCQ", "DIQ", "KIQ_U", "HUQ", "RXQ_RX"]
ANALYTES = {
    "ALT": "LBXSATSI", "Albumin": "LBXSAL", "Alkaline phosphatase": "LBXSAPSI", "AST": "LBXSASSI",
    "Bicarbonate": "LBXSC3SI", "Blood urea nitrogen": "LBXSBU", "Calcium": "LBXSCA", "Chloride": "LBXSCLSI",
    "Creatine phosphokinase": "LBXSCK", "Creatinine": "LBXSCR", "GGT": "LBXSGTSI", "Iron": "LBXSIR",
    "LDH": "LBXSLDSI", "Phosphorus": "LBXSPH", "Potassium": "LBXSKSI", "Sodium": "LBXSNASI",
    "Total bilirubin": "LBXSTB", "Total protein": "LBXSTP", "Uric acid": "LBXSUA"}
TOLD = ["DIQ010", "MCQ160B", "MCQ160C", "MCQ160D", "MCQ160E", "MCQ160F", "MCQ160G", "MCQ160O", "MCQ160P",
        "KIQ022", "MCQ220", "MCQ170L"]

# NHANES conversion equations, new = a + b * old (log10 for alkaline phosphatase in T2).
# Typed from the BIOPRO_J and BIOPRO_L documentation and checked against those pages on 2026-12-22.
CONVERT = {
    "T2": {"ALT": (-2.653, .9869), "Albumin": (-.0108, .9581), "Alkaline phosphatase": ("log10", .04288, .9986),
           "AST": (-3.695, .9822), "Blood urea nitrogen": (-.4484, .9992), "Creatine phosphokinase": (-1.131, 1.068),
           "Creatinine": (.06608, .9515), "GGT": (-2.938, 1.243), "Iron": (4.597, 1.023), "LDH": (-2.407, 1.167),
           "Uric acid": (-.2495, 1.073)},
    "T3": {"Alkaline phosphatase": (-.6745, 1.106), "ALT": (1.477, .9663), "Blood urea nitrogen": (-.09197, .9798),
           "Bicarbonate": (-1.341, .9788), "Creatine phosphokinase": (-.5307, 1.017), "Chloride": (-9.942, 1.088),
           "GGT": (-1.031, 1.059), "Iron": (1.693, 1.008), "Potassium": (-.2283, 1.083), "LDH": (-2.513, 1.021),
           "Sodium": (-60.07, 1.432), "Total bilirubin": (-.01772, .9881)}}


def convert(transfer, analyte, x):
    eq = CONVERT.get(transfer, {}).get(analyte)
    if eq is None:
        return None
    if eq[0] == "log10":
        return 10 ** (eq[1] + eq[2] * np.log10(x))
    return eq[0] + eq[1] * x


def fetch():
    DATA.mkdir(parents=True, exist_ok=True)
    for year, s in CYCLES.values():
        for f in FILES:
            out = DATA / f"{f}_{s}.xpt"
            if not out.exists():
                urllib.request.urlretrieve(URL.format(year=year, name=f"{f}_{s}"), out)


def read_xpt(path):
    t = pd.read_sas(path, format="xport")
    t.columns = [c.upper() for c in t.columns]
    num = t.select_dtypes("number").columns
    t[num] = t[num].mask(t[num].abs() < 1e-70, 0.0)      # pandas reads a SAS zero as 5.4e-79
    return t


def read(cycle):
    s = CYCLES[cycle][1]
    d = read_xpt(DATA / f"DEMO_{s}.xpt")
    for f in FILES[1:]:
        t = read_xpt(DATA / f"{f}_{s}.xpt")
        if f == "RXQ_RX":                                # one row per medicine: keep the yes/no answer
            col = next(c for c in ("RXDUSE", "RXQ033", "RXQ050") if c in t)
            t = t.groupby("SEQN", as_index=False)[col].first().rename(columns={col: "RX"})
        d = d.merge(t, on="SEQN", how="left", suffixes=("", "_dup"))
    return d


def healthy(d, no_medicines=False):
    """Rows that pass section 5.1's rules. Unknown and missing answers count as 'no'."""
    keep = d["RIDAGEYR"].between(20, 79)
    keep &= d["RIDEXPRG"] != 1
    for v in TOLD:
        if v in d:
            keep &= d[v] != 1
    keep &= ~d["HUQ010"].isin([4, 5])
    if no_medicines:
        keep &= d["RX"] != 1
    return d[keep]


def sample(cycle, **kw):
    d = healthy(read(cycle), **kw).copy()
    d["w"] = d["WTPH2YR"] if cycle == "2021-2023" else d["WTMEC2YR"]
    d["sex"] = d["RIAGENDR"].map({1: "male", 2: "female"})
    d = d.rename(columns={"SDMVSTRA": "stratum", "SDMVPSU": "psu"})
    return d[["SEQN", "sex", "stratum", "psu", "w", *ANALYTES.values()]]


if __name__ == "__main__":
    fetch()
    for c in CYCLES:                                     # counts only
        s = sample(c)
        print(c, s[s.w > 0].groupby("sex")[list(ANALYTES.values())].count().T.to_string())
