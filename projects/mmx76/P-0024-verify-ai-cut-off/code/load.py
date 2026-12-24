"""Reads the published Dhaka file, keeping only the columns the plan uses. No other column is loaded.

The record number is used once, to find repeated records, and then dropped.
Get it with: git clone https://github.com/ZZQin/MachineBGD, then git checkout 8c5d4ec
File: "2.0 Version Comparison/MDF.csv"
"""
import pandas as pd

AI = {"CAD4TBv6": "CAD4TB 6", "CAD4TBv7": "CAD4TB 7", "qXRv2": "qXR 2", "qXRv3": "qXR 3"}


def load(path, repeats="drop"):
    "one row per person: date of the X-ray reading, TB on Xpert (1 or 0), four AI scores; and how many each step removed"
    d = pd.read_csv(path, usecols=["PID_OMRS", "Radiology.Result", "Result.Date", "Age", "Xpert2Outcome_num", *AI],
                    encoding_errors="replace", low_memory=False)
    log = {"rows in the file": len(d)}
    d["date"] = pd.to_datetime(d["Result.Date"], format="%Y-%m-%d", errors="coerce")      # the day the X-ray was read
    d["tb"] = pd.to_numeric(d.Xpert2Outcome_num)
    d = d[d.date.notna()]; log["with a date"] = len(d)
    d = d[d.Age >= 15]; log["aged 15 or older"] = len(d)
    d = d[d["Radiology.Result"].notna() & ~d["Radiology.Result"].isin(["", "Image Unclear"])]; log["readable X-ray"] = len(d)
    ai = list(AI)
    d[ai] = d[ai].apply(pd.to_numeric, errors="coerce")
    d = d[d[ai].notna().all(axis=1) & (d[ai] >= 0).all(axis=1) & d.tb.isin([0, 1])]; log["all four scores and an Xpert result"] = len(d)
    d = d[["PID_OMRS", "date", "tb", *ai]].sort_values("date", kind="stable").drop_duplicates()
    if repeats == "drop":
        d = d[~d.PID_OMRS.duplicated(keep=False)]
    else:
        d = d.drop_duplicates("PID_OMRS")
    log["people, one record each"] = len(d); log["with TB"] = int(d.tb.sum())
    return d.drop(columns="PID_OMRS").rename(columns=AI).sort_values("date", kind="stable").reset_index(drop=True), log
