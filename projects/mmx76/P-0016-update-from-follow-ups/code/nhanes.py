"""Build the two tables from public NHANES files. Not run on NHANES before the plan is merged. Tables stay outside the repository.

Usage: python3 nhanes.py <folder for the downloads>, then analyses print summaries only.
"""
import json
import pathlib
import sys
import urllib.request
import numpy as np
import pandas as pd

URL = "https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/{year}/DataFiles/{name}_{letter}.xpt"
CYCLES = {"D": 2005, "E": 2007, "F": 2009, "G": 2011, "H": 2013, "I": 2015}
EARLY, LATER = "D", {"diabetes": "EF", "iron": "EF"}
SECOND = {"diabetes": "GHI", "iron": "I"}
FILES = {"diabetes": ("DEMO", "GHB", "GLU", "OGTT", "DIQ"), "iron": ("DEMO", "CBC", "FERTIN")}
SEED = 20261224


def load(folder, letter, names):
    out = None
    for n in names:
        f = pathlib.Path(folder) / f"{n}_{letter}.xpt"
        if not f.exists():
            urllib.request.urlretrieve(URL.format(year=CYCLES[letter], name=n, letter=letter), f)
        d = pd.read_sas(f)
        out = d if out is None else out.merge(d, on="SEQN", how="inner", suffixes=("", "_dup"))
    return out


def ferritin_same_scale(x, letter):
    """Everything on the scale of the Roche E170, by the equations in the NHANES documentation."""
    if letter in "DE":
        return 10 ** (0.989 * np.log10(x) + 0.049)
    if letter == "I":
        return -0.2079 + 0.9271 * x
    return x


def glucose_same_scale(x, letter):
    """2005-2006 and 2015-2016 onto the machines used in between, by the equations in the NHANES documentation."""
    return x + 1.148 if letter == "D" else 0.4994 + 0.9776 * x if letter == "I" else x


def people(d, letter, test, a1c_counts=False, sick_below=15):
    """One cycle, one row per person who qualifies. High values are abnormal."""
    d = d[d["RIDAGEYR"].between(20, 79) & (d["RIDEXPRG"] != 1)]
    if test == "diabetes":
        pills = "DID070" if "DID070" in d else "DIQ070"
        d = d[(d["DIQ010"] != 1) & (d["DIQ050"] != 1) & (d[pills] != 1)]
        d = d.dropna(subset=["LBXGH", "LBXGLU", "LBXGLT"])
        value, weight = d["LBXGH"], d["WTSOG2YR"]
        found = glucose_same_scale(d["LBXGLU"], letter) >= 126
        sick = found | (glucose_same_scale(d["LBXGLT"], letter) >= 200)
        if a1c_counts:
            sick = sick | (value >= 6.5)
            found = found | (value >= 6.5)
    else:
        d = d[(d["RIAGENDR"] == 2) & (d["RIDAGEYR"] <= 49)].dropna(subset=["LBXHGB", "LBXFER"])
        value, weight = -d["LBXHGB"], d["WTMEC2YR"]
        ferritin = ferritin_same_scale(d["LBXFER"], letter)
        found, sick = ferritin < 15, ferritin < sick_below
    t = pd.DataFrame(dict(value=value, sick=sick, found=found, weight=weight, stratum=d["SDMVSTRA"], psu=d["SDMVPSU"]))
    return t[t["weight"] > 1e-6]   # a zero weight means no result, and pandas can read a stored zero as about 5e-79


def spread(value, rng):
    """Both measures are released to one decimal. Spread each value evenly over the 0.1 that it stands for."""
    return value + rng.uniform(-.05, .05, len(value))


def table(cycles_early, cycles_later, test, rounded=False, **kw):
    """cycles_*: list of (letter, merged file). Returns the arrays that analyse.py takes."""
    parts = [people(d, k, test, **kw).assign(period=p) for p, c in enumerate((cycles_early, cycles_later)) for k, d in c]
    t = pd.concat(parts, ignore_index=True)
    if not rounded:
        t["value"] = spread(t["value"].to_numpy(), np.random.default_rng(SEED))
    return {k: t[k].to_numpy() for k in t}


if __name__ == "__main__":
    from analyse import analyse
    from updating import RULES
    folder = pathlib.Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    marks = (100, 200, 500, 1000)
    for test, files in FILES.items():
        early = [(EARLY, load(folder, EARLY, files))]
        for name, letters in (("main", LATER[test]), ("second period", SECOND[test])):
            later = [(k, load(folder, k, files)) for k in letters]
            variants = {"plan": {}, "as rounded": dict(rounded=True)}
            if test == "diabetes":
                variants["HbA1c of 6.5% counts as disease"] = dict(a1c_counts=True)
            else:
                variants["ferritin below 25 counts as disease"] = dict(sick_below=25)
            for v, kw in variants.items():
                t = table(early, later, test, **kw)
                main = name == "main" and v == "plan"
                r = analyse(t, SEED, checkpoints=marks, tested=(("H1", "H2") if test == "diabetes" else ("H1",)) if main else ())
                counts = {f"period {p}": [int((t["period"] == p).sum()), int(t["sick"][t["period"] == p].sum())] for p in (0, 1)}
                print(json.dumps(dict(test=test, period=name, variant=v, people_and_sick=counts,
                      **{k: r[k] for k in ("loss", "recovery", "gap", "H1", "H2") if k in r},
                      estimates={f"{a} at {b}": r["estimates"][a, b] for a in RULES for b in marks}),
                      default=lambda o: np.asarray(o).round(4).tolist()))
                if v == "plan":
                    r = analyse(t, SEED, draws=2, returns=0.7, tested=())
                    print(json.dumps(dict(test=test, period=name, variant="30% never return",
                          estimates={a: r["estimates"][a, 1000] for a in RULES}), default=lambda o: np.asarray(o).round(4).tolist()))
