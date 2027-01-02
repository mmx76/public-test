"""NHANES files to one row per person. The plan's section 4 describes each measure.

people(folder, years)      survey design, the basics and the other measures
deaths(folder, years)      died within 10 or 5 years of the exam, and of what; first used after the plan locks
"""
from pathlib import Path

import numpy as np
import pandas as pd

from download import ROUNDS, death_file, survey_files

BASE = ["age", "male", "education", "income", "partner"]
NOT_SHRUNK = 2                                               # age and sex come first
QUESTIONS = ["health", "smoked", "smokes", "diabetes", "heart_failure", "heart_disease", "stroke", "lung_disease", "cancer",
             "high_pressure", "kidney_disease", "hospital", "work_limit", "walking", "memory", "said_bmi",
             "said_bmi_sq", "weight_change"]
EXAM = ["bmi", "bmi_sq", "height", "waist", "arm", "systolic", "diastolic", "pulse"]
BLOOD = ["albumin", "alk_phosphatase", "ast", "alt", "ggt", "bilirubin", "urea", "creatinine", "hba1c", "uric_acid",
         "sodium", "cholesterol", "hdl", "crp", "white_cells", "lymphocytes", "hemoglobin", "cell_volume",
         "red_cell_width", "platelets"]
LOGGED = ["alk_phosphatase", "ast", "alt", "ggt", "bilirubin", "urea", "creatinine", "hba1c", "crp", "white_cells"]
MID_BMI = 27


def first(d, *names):
    """The column under whichever name this round uses."""
    found = [n for n in names if n in d]
    if len(found) != 1:
        raise KeyError(f"expected one of {names}, found {found}")
    return d[found[0]]


def yes(d, *names):
    """1 for yes, 0 for no (and for 'borderline'), missing for refused, don't know or not answered."""
    return first(d, *names).map({1: 1, 2: 0, 3: 0}).astype(float)


def up_to(x, top):
    """Codes above `top` mean refused or don't know."""
    return x.where(x.round(6) <= top)


def any_yes(*parts):
    """1 if any is yes, 0 if every answer given is no, missing if none was given."""
    return pd.concat(parts, axis=1).max(axis=1)


def bmi(pounds, inches):
    return pounds * 0.45359237 / (inches * 0.0254) ** 2


def pressure(d, stem):
    """Mean of the readings after the first, or the first if it is the only one. Zero counts as not taken."""
    r = d[[f"{stem}{i}" for i in (1, 2, 3, 4) if f"{stem}{i}" in d]]
    r = r.where(r > 1)
    later = r.iloc[:, 1:].mean(axis=1)
    return later.where(later.notna(), r.iloc[:, 0])


def walking(d):
    """Difficulty walking a quarter of a mile, 1 (none) to 4 (can't). People who need equipment to walk weren't asked
    and count as 4. People under 60 who reported no limits weren't asked and count as 1. "Do not do this", an answer
    that exists from 2003 on, is missing."""
    equipment = first(d, "PFQ054", "PFQ055") == 1
    asked = first(d, "PFQ061B", "PFQ060B")
    x = asked.where(asked <= 4)
    not_asked = asked.isna() & (d.RIDAGEYR < 60) & d.PFQ059.notna()
    return x.mask(not_asked, 1).mask(equipment, 4)


def creatinine(d, year):
    """With the corrections that the NHANES documentation recommends for two rounds."""
    x = first(d, "LBXSCR", "LBDSCR")
    return {1999: 0.147 + 1.013 * x, 2005: -0.016 + 0.978 * x}.get(year, x)


def measures(d, year):
    """d: every file of one round, joined on the person's number."""
    out = pd.DataFrame({"id": d.SEQN.astype(int), "year": year, "stratum": d.SDMVSTRA.astype(int), "psu": d.SDMVPSU.astype(int),
                        "age": d.RIDAGEYR, "male": (d.RIAGENDR == 1).astype(float)})
    # years 1999 to 2002 come with a weight made for four years
    out["weight"] = 2 * d.WTMEC4YR if "WTMEC4YR" in d else d.WTMEC2YR
    out["health"] = up_to(d.HUQ010, 5)
    ever, now = yes(d, "SMQ020"), up_to(d.SMQ040, 3)
    out["smokes"] = now.isin([1, 2]).astype(float).where(now.notna() | (ever == 0))
    out["smoked"] = (now == 3).astype(float).where(now.notna() | (ever == 0))
    out["diabetes"] = yes(d, "DIQ010")
    out["heart_failure"] = yes(d, "MCQ160B")
    out["heart_disease"] = any_yes(yes(d, "MCQ160C"), yes(d, "MCQ160D"), yes(d, "MCQ160E"))
    out["stroke"] = yes(d, "MCQ160F")
    out["lung_disease"] = any_yes(yes(d, "MCQ160G"), yes(d, "MCQ160K"))
    out["cancer"] = yes(d, "MCQ220")
    out["high_pressure"] = yes(d, "BPQ020")
    out["kidney_disease"] = yes(d, "KIQ022", "KIQ020")
    out["hospital"] = yes(d, "HUQ071", "HUQ070", "HUD070")
    out["work_limit"] = yes(d, "PFQ049", "PFQ048")
    out["walking"] = walking(d)
    out["memory"] = yes(d, "PFQ057", "PFQ056")
    out["education"] = up_to(d.DMDEDUC2, 5)
    out["income"] = d.INDFMPIR
    out["partner"] = up_to(d.DMDMARTL, 6).isin([1, 6]).astype(float).where(up_to(d.DMDMARTL, 6).notna())
    inches, pounds, before = up_to(d.WHD010, 95), up_to(d.WHD020, 999), up_to(d.WHD050, 999)
    out["said_bmi"] = bmi(pounds, inches)
    out["said_bmi_sq"] = (out.said_bmi - MID_BMI) ** 2
    out["weight_change"] = np.log(pounds / before)
    out["bmi"], out["height"], out["waist"], out["arm"] = d.BMXBMI, d.BMXHT, d.BMXWAIST, d.BMXARMC
    out["bmi_sq"] = (out.bmi - MID_BMI) ** 2
    out["systolic"], out["diastolic"] = pressure(d, "BPXSY"), pressure(d, "BPXDI")
    out["pulse"] = d.BPXPLS.where(d.BPXPLS > 1)
    out["albumin"], out["ast"], out["alt"], out["ggt"] = d.LBXSAL, d.LBXSASSI, d.LBXSATSI, d.LBXSGTSI
    out["alk_phosphatase"] = first(d, "LBXSAPSI", "LBDSAPSI")
    out["bilirubin"] = first(d, "LBXSTB", "LBDSTB").clip(lower=0.1)
    out["urea"], out["uric_acid"], out["sodium"] = d.LBXSBU, d.LBXSUA, d.LBXSNASI
    out["creatinine"] = creatinine(d, year)
    out["hba1c"], out["cholesterol"] = d.LBXGH, d.LBXTC
    out["hdl"] = first(d, "LBDHDD", "LBDHDL", "LBXHDD")
    # 0.02 was the lowest value the test could tell from zero; the test was dropped in 2011 and came back changed
    out["crp"] = d.LBXCRP.clip(lower=0.02) if "LBXCRP" in d else np.nan
    out["white_cells"], out["lymphocytes"], out["hemoglobin"] = d.LBXWBCSI, d.LBXLYPCT, d.LBXHGB
    out["cell_volume"], out["red_cell_width"], out["platelets"] = d.LBXMCVSI, d.LBXRDW, d.LBXPLTSI
    out[LOGGED] = np.log(out[LOGGED].clip(lower=1e-3))
    return out


def read_round(folder, year):
    d = None
    for f in survey_files(year):
        t = pd.read_sas(Path(folder) / f"{f}.xpt", format="xport", encoding="ISO-8859-1")
        d = t if d is None else d.merge(t[["SEQN"] + [c for c in t if c not in d]], on="SEQN", how="left", validate="1:1")
    return d


def from_round_average(d, names=BLOOD):
    """Measure each blood test from the weighted average of its own survey round, because labs and machines changed."""
    def center(g):
        w = g[names].notna().mul(g.weight, axis=0)
        return g[names] - (g[names] * w).sum() / w.sum().replace(0, np.nan)
    return d.assign(**pd.concat([center(g) for _, g in d.groupby("year")]).loc[d.index])


def people(folder, years, read=read_round, center=True):
    """Examined adults aged 40 to 79."""
    parts = []
    for y in years:
        d = read(folder, y)
        parts.append(measures(d[(d.RIDSTATR == 2) & d.RIDAGEYR.between(40, 79)].reset_index(drop=True), y))
    d = pd.concat(parts, ignore_index=True)
    return from_round_average(d) if center else d


def read_deaths(path):
    """Column positions from the documentation of the 2019 public-use linked mortality files."""
    t = pd.read_fwf(path, colspecs=[(0, 6), (14, 15), (15, 16), (16, 19), (45, 48)], header=None, dtype=str,
                    names=["id", "eligible", "died", "cause", "months"])
    # dots or blanks mean nothing to report; anything else that isn't a number stops the run
    t = t.apply(lambda c: pd.to_numeric(c.str.strip().replace(r"^\.*$", np.nan, regex=True)))
    return t.assign(id=t.id.astype(int))


def deaths(folder, years, read=read_deaths):
    """died10, died5: any cause. heart10: heart disease or stroke. Only people who could be matched to death records.

    The files run to the end of 2019, so everyone examined by 2008 has ten years and everyone examined by 2014 has five.
    """
    t = pd.concat([read(Path(folder) / death_file(y)) for y in years], ignore_index=True)
    t = t[(t.eligible == 1) & t.died.notna()]
    out = pd.DataFrame({"id": t.id})
    for years_after in (10, 5):
        out[f"died{years_after}"] = ((t.died == 1) & (t.months <= 12 * years_after)).astype(float).where(t.months.notna())
    out["heart10"] = out.died10 * t.cause.isin([1, 5])
    return out


def link(asked, dead):
    """Examined people who could be matched to death records. People interviewed but never examined have no time since
    the exam, and drop out here. An examined person without one would mean that the files were misread."""
    d = asked.merge(dead, on="id", validate="1:1")
    if d.died10.isna().any():
        raise ValueError("someone who was examined has no follow-up time")
    return d
