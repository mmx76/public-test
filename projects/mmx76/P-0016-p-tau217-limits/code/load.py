"""Reads the three published files. Written by AI (Claude). Column names come from the files' first rows.
Each function returns the healthy people and the people with Alzheimer's disease, with p-tau217 in pg/mL.
"""
import hashlib

import pandas as pd


def checksum(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def esther(path):
    """Source data for Figure 2A (.xls). Healthy: no dementia during follow-up. Patients: later Alzheimer's dementia."""
    t = pd.read_excel(path)
    t = pd.DataFrame(dict(age=t["P01ALTER"], y=t["ptau217"], dementia=t["i_dem"], later_ad=t["i_dem_alz"]))
    return t[t.dementia == 0][["age", "y"]].dropna(), t[t.later_ad == 1][["age", "y"]].dropna()


def rio(path):
    """Source data workbook (.xlsx), sheet 'Figure 2c' for p-tau217 and 'Table 1' for ages, one column per group."""
    f = pd.read_excel(path, sheet_name="Figure 2c")
    a = pd.read_excel(path, sheet_name="Table 1", header=None)
    row = next(i for i in range(5) if a.iloc[i, 0] == "CU")
    ages = pd.to_numeric(a.iloc[row + 1:, 0], errors="coerce").dropna()
    y = lambda g: pd.DataFrame(dict(y=pd.to_numeric(f[g], errors="coerce").dropna().to_numpy()))
    return y("CU"), y("AD"), ages.to_numpy()


def latin_america(plasma, covariates):
    """SAGsvsPlasma.xlsx joined to df_SAGs-covars.xlsx on the speech score and the diagnosis, which must match one to one."""
    key = ["GAP_corrected_M1", "clinical_diagnosis"]
    p, c = pd.read_excel(plasma), pd.read_excel(covariates)
    t = p[key + ["p-tau217"]].merge(c[key + ["demo_age"]], on=key, how="left", validate="one_to_one")
    t = t.rename(columns={"p-tau217": "y", "demo_age": "age"})
    g = lambda d: t[t.clinical_diagnosis == d][["age", "y"]].dropna(subset=["y"])
    return g("CN"), g("AD")
