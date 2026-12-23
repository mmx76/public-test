"""The registered analysis, from the downloaded files to summary tables. Run: python3 analyze.py DATA_FOLDER RESULTS_FOLDER

Section numbers are the plan's. Nothing with a row per person is written.
"""
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import nibabel as nib
import numpy as np
import pandas as pd
import statsmodels.api as sm

from breakeven import *
from get_data import outline

SEED, DRAWS, BOOT = 18, 1000, 2000
BASE, FORMS = 425, 25                                       # a person without questionnaires, and the questionnaires
NEO = ["NEO_N", "NEO_E", "NEO_O", "NEO_A", "NEO_C"]
SCAN4 = ["area", "thickness", "subcortical_gray", "white_matter"]
SUBCORTICAL = ["Thalamus-Proper", "Caudate", "Putamen", "Pallidum", "Hippocampus", "Amygdala", "Accumbens-area"]
PENALTIES = np.r_[0, np.logspace(-3, 3, 40)]                # multiples of the number of measures, as in simulated/


# ---- files to tables ----

def table(path):
    return pd.read_csv(path, sep="\t", na_values=["n/a", "NA"], dtype={"participant_id": str})


def coded(column, codes):
    """Words to numbers. An unknown word stops the run instead of turning into a missing value."""
    odd = set(column.dropna()) - set(codes)
    if odd:
        raise ValueError(f"{column.name}: unexpected {odd}")
    return column.map(codes).astype(float)


def brain(folder):
    """The four simple scan measures, and the richer set of 143."""
    def fs(name):
        t = pd.read_csv(folder / "derivatives/fs_stats" / name, sep="\t")
        return t.set_index(t.columns[0]).rename_axis("participant_id")
    vol = fs("data-subcortical_type-aseg_measure-volume_hemi-both.tsv")
    area, thick = ({h: fs(f"data-cortical_type-aparc_measure-{m}_hemi-{h}.tsv") for h in ("lh", "rh")}
                   for m in ("area", "thickness"))
    white = {h: area[h][f"{h}_WhiteSurfArea_area"] for h in ("lh", "rh")}
    total = white["lh"] + white["rh"]
    simple = pd.DataFrame({
        "area": total,
        "thickness": sum(thick[h][f"{h}_MeanThickness_thickness"] * white[h] for h in ("lh", "rh")) / total,
        "subcortical_gray": vol["SubCortGrayVol"],
        "white_matter": vol["CerebralWhiteMatterVol"]})
    parts = [t[[c for c in t if c.startswith(f"{h}_") and "WhiteSurfArea" not in c and "MeanThickness" not in c]]
             for m in (area, thick) for h, t in m.items()]
    rich = pd.concat(parts + [(vol[f"Left-{s}"] + vol[f"Right-{s}"]).rename(s) for s in SUBCORTICAL], axis=1)
    if rich.shape[1] != 143:
        raise ValueError(f"{rich.shape[1]} regional measures instead of 143")
    return simple.join(rich)


def aomic(folder, outcome):
    t = table(folder / "participants.tsv").set_index("participant_id")
    big = "education_level" in t
    x = pd.DataFrame({"y": t[outcome], "age": t.age,
                      "male": coded(t.sex, {"female": 0, "male": 1, "F": 0, "M": 1})})
    if big:
        level = coded(t.education_level, {"low": 0, "medium": 1, "high": 2})
        x["edu_medium"], x["edu_high"] = (level == 1).where(level.notna()), (level == 2).where(level.notna())
        x["background"] = t.background_SES
    else:
        x["edu_academic"] = coded(t.education_category, {"applied": 0, "academic": 1})
    x["bmi"] = t.BMI.where(t.BMI > 0)                       # 0 is how a missing value was entered
    basic = list(x.columns[1:])
    forms = NEO + ["STAI_T"] * big
    x = x.join(t[forms]).join(brain(folder), how="inner").dropna().astype(float)
    return x, basic, forms


def volume(path):
    """Cubic centimeters inside an outline."""
    img = nib.load(path)
    return np.count_nonzero(np.asanyarray(img.dataobj) > 0) * abs(np.linalg.det(img.affine[:3, :3])) / 1000


def soop(folder):
    """Everyone with the cheap measures and an outline; y is missing for people without a Rankin score."""
    t = table(folder / "participants.tsv").set_index("participant_id")
    x = pd.DataFrame({"y": t.gs_rankin_6isdeath, "age": pd.to_numeric(t.age.replace("89+", "89")),
                      "male": coded(t.sex, {"F": 0, "M": 1}), "nihss": t.nihss})
    files = {s: folder.parent / outline(s) for s in x.index}
    x = x[[files[s].exists() for s in x.index]].dropna(subset=["age", "male", "nihss"])
    with ThreadPoolExecutor(8) as pool:
        x["log_stroke"] = np.log1p(list(pool.map(lambda s: volume(files[s]), x.index)))
    return x.astype(float)


# ---- models ----

def fit(x, y, ridge):
    """Coefficients on the original scale. Ridge: standardized, one penalty, generalized cross-validation."""
    n, p = x.shape
    mx, sx, my = x.mean(0), x.std(0), y.mean()
    sx = np.where(sx > 0, sx, 1)                            # a measure that is constant in this draw gets no weight
    u, s, vt = np.linalg.svd((x - mx) / sx, full_matrices=False)
    ok = s > 1e-9 * s[0]
    u, s, vt = u[:, ok], s[ok], vt[ok]
    z = u.T @ (y - my)
    keep = np.ones(len(s))
    if ridge:
        grid = PENALTIES if len(s) < n - 1 else PENALTIES[1:]
        shrink = s ** 2 / (s ** 2 + grid[:, None] * p)
        rss = np.sum((y - my) ** 2) - np.sum(z ** 2) + np.sum(((1 - shrink) * z) ** 2, axis=1)
        keep = shrink[np.argmin(rss / (n - 1 - shrink.sum(1)) ** 2)]
    b = vt.T @ (keep * z / s) / sx
    return my - mx @ b, b


def test_r2(x, y, train, ridge):
    a, b = fit(x[train], y[train], ridge)
    out = ~train
    return 1 - np.mean((y[out] - a - x[out] @ b) ** 2) / np.var(y[out])


def r2_all(y, x):
    """Adjusted R2 of the whole set of measures."""
    n, p = x.shape
    a, b = fit(x, y, False)
    return 1 - np.sum((y - a - x @ b) ** 2) / (n - p - 1) / np.var(y, ddof=1)


def weighted_share(y, cheap, scan, w):
    """Adjusted partial R2 with weights."""
    n, p, q = len(y), cheap.shape[1], scan.shape[1]
    r = np.sqrt(w / w.mean())

    def sse(x):
        x = np.c_[np.ones(n), x] * r[:, None]
        return np.sum((y * r - x @ np.linalg.lstsq(x, y * r, rcond=None)[0]) ** 2)
    return 1 - (sse(np.c_[cheap, scan]) / (n - p - q - 1)) / (sse(cheap) / (n - p - 1))


def score_weights(d):
    """One over the chance of having a Rankin score, given age, sex, severity and stroke volume."""
    x = sm.add_constant(d[["age", "male", "nihss", "log_stroke"]].to_numpy())
    chance = sm.GLM(d.y.notna().astype(float).to_numpy(), x, family=sm.families.Binomial()).fit().fittedvalues
    return 1 / chance


# ---- the plan ----

def main_tests(sets):
    """Section 5."""
    rows = []
    for name, (y, cheap, scan) in sets.items():
        share, low, high = partial_r2(y, cheap, scan)
        for budget in (SMALL, LARGE):
            line = break_even(budget, cheap.shape[1], scan.shape[1])
            skip = SKIP_LINE if name == "intelligence" and budget == SMALL else line
            rows.append(dict(outcome=name, people=len(y), r2_cheap=r2_all(y, cheap), r2_both=r2_all(y, np.c_[cheap, scan]),
                             share=share, low=low, high=high, budget=budget, skip_line=skip, worth_line=line,
                             verdict=verdict(low, high, line, skip),
                             role={("intelligence", SMALL): "H1", ("intelligence", LARGE): "H2",
                                   ("stroke", SMALL): "check"}.get((name, budget), "estimate")))
    return pd.DataFrame(rows)


def budgets(main, terms):
    """Section 7, item 1: budget where the scan starts to pay."""
    rows = []
    for name, d in main.drop_duplicates("outcome").set_index("outcome").iterrows():
        for person in (100, 450, 1000):
            for scan in (250, 325, 800):
                at = {k: break_even_budget(d[k], *terms[name], person, scan) for k in ("share", "high", "low")}
                rows.append(dict(outcome=name, person=person, scan=scan, budget=at["share"],
                                 budget_low=at["high"], budget_high=at["low"]))
    return pd.DataFrame(rows)


def forms_or_scan(d, basic, forms):
    """Section 7, item 2: start with the basics, then add the questionnaires or the scan."""
    y, x = d.y.to_numpy(), {"basics": basic, "basics and forms": basic + forms, "basics and scan": basic + SCAN4}
    price = {"basics": BASE, "basics and forms": BASE + FORMS, "basics and scan": BASE + SCAN}
    rows = []
    for name, columns in x.items():
        row = dict(design=name, price=price[name], r2=r2_all(y, d[columns].to_numpy()))
        if name != "basics":
            extra = columns[len(basic):]
            row["share"], row["low"], row["high"] = partial_r2(y, d[basic].to_numpy(), d[extra].to_numpy())
        for b in (SMALL, LARGE):
            n = people(b, price[name])
            row[f"people_{b}"], row[f"r2_new_people_{b}"] = n, expected_r2(row["r2"], n, len(columns))
            if name != "basics":
                row[f"line_{b}"] = break_even(b, len(basic), len(extra), BASE, price[name] - BASE)
        rows.append(row)
    return pd.DataFrame(rows)


def small_studies(d, cheap, rng):
    """Section 7, item 3: draw real small studies and test each model on everyone who was not drawn."""
    y = d.y.to_numpy()
    rich = [c for c in d if c not in ["y", *cheap, *SCAN4]]
    x = {"cheap": d[cheap].to_numpy(), "simple scan": d[cheap + SCAN4].to_numpy(), "rich scan": d[cheap + rich].to_numpy()}
    size = {"cheap": people(SMALL), "simple scan": people(SMALL, scan=SCAN), "rich scan": people(SMALL, scan=SCAN)}
    models = [("cheap", False), ("cheap", True), ("simple scan", False), ("simple scan", True), ("rich scan", True)]
    got = {m: np.empty(DRAWS) for m in models}
    for i in range(DRAWS):
        order = {n: np.isin(np.arange(len(y)), rng.permutation(len(y))[:n]) for n in set(size.values())}
        for m in models:
            got[m][i] = test_r2(x[m[0]], y, order[size[m[0]]], m[1])
    rows = []
    for (name, ridge), v in got.items():
        gap = v - got["cheap", ridge]
        rows.append(dict(design=name, method="ridge" if ridge else "ordinary", people=size[name], measures=x[name].shape[1],
                         r2_new_people=v.mean(), low=np.quantile(v, .025), high=np.quantile(v, .975),
                         gain_over_cheap=gap.mean(), draws_where_scan_wins=np.nan if name == "cheap" else np.mean(gap > 0),
                         formula=np.nan if ridge else expected_r2(r2_all(y, x[name]), size[name], x[name].shape[1])))
    return pd.DataFrame(rows)


def stroke_weighted(d, rng):
    """Section 7, item 5. The interval is from 2,000 bootstrap samples, with the weights estimated again in each."""
    def one(s):
        w, has = score_weights(s), s.y.notna().to_numpy()
        s = s[has]
        return weighted_share(s.y.to_numpy(), s[["age", "male", "nihss"]].to_numpy(), s[["log_stroke"]].to_numpy(), w[has])
    boot = [one(d.iloc[rng.integers(0, len(d), len(d))]) for _ in range(BOOT)]
    line = break_even(SMALL, 3, 1)
    low, high = np.quantile(boot, [.025, .975])
    return pd.DataFrame([dict(people=len(d), with_score=int(d.y.notna().sum()), share=one(d), low=low, high=high,
                              line=line, verdict=verdict(low, high, line))])


def run(data, out):
    data, out = Path(data), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    young, basic, forms = aomic(data / "ds003097", "IST_intelligence_total")
    patients = soop(data / "ds004889")
    cheap, scored = basic + forms, patients.dropna()
    sets = {"intelligence": (young.y, young[cheap], young[SCAN4]),
            "stroke": (scored.y, scored[["age", "male", "nihss"]], scored[["log_stroke"]])}
    sets = {k: tuple(a.to_numpy() for a in v) for k, v in sets.items()}
    results = {"main": main_tests(sets)}
    results["budgets"] = budgets(results["main"], {"intelligence": (len(cheap), 4), "stroke": (3, 1)})
    results["forms_or_scan"] = forms_or_scan(young, basic, forms)
    results["small_studies"] = small_studies(young, cheap, rng)
    other = {}
    for name, d in (("PIOP1", "ds002785"), ("PIOP2", "ds002790")):
        x, b, f = aomic(data / d, "raven_score")
        other[name] = tuple(a.to_numpy() for a in (x.y, x[b + f], x[SCAN4]))
    results["other_people"] = main_tests(other)
    results["stroke_weighted"] = stroke_weighted(patients, rng)
    for name, t in results.items():
        t.to_csv(out / f"{name}.tsv", sep="\t", index=False, float_format="%.6g")
    return results


if __name__ == "__main__":
    pd.set_option("display.width", 200, "display.max_columns", 30)
    for name, t in run(*sys.argv[1:3]).items():
        print(f"\n{name}\n{t.round(4).to_string(index=False)}")
