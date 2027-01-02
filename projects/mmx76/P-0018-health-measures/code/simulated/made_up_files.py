"""Made-up survey files and death records with the names, columns and codes of the real ones. No real data are read."""
import numpy as np
import pandas as pd


def survey_round(year, n, rng):
    """Every file of one round, already joined. Returns the table and what each person really is."""
    old = year < 2003
    age, male = rng.integers(20, 86, n).astype(float), rng.integers(0, 2, n)
    sick = rng.normal(size=n)                                # drives the questions
    blood = rng.normal(size=n)                               # drives the blood tests
    d = pd.DataFrame({"SEQN": year * 100_000.0 + np.arange(n), "RIDSTATR": rng.choice([1, 2], n, p=[.05, .95]).astype(float),
                      "RIDAGEYR": age, "RIAGENDR": 2.0 - male, "SDMVSTRA": year * 1.0 + rng.integers(0, 15, n) / 100,
                      "SDMVPSU": rng.integers(1, 3, n) * 1.0, "WTMEC2YR": rng.gamma(2, 10_000, n) + 1})
    d["SDMVSTRA"] = (year - 1999) * 10 + rng.integers(1, 16, n) * 1.0
    if old:
        d["WTMEC4YR"] = d.WTMEC2YR / 2

    def code(p, no=2, other=9):
        x = np.where(rng.random(n) < p, 1, no).astype(float)
        x[rng.random(n) < 0.01] = other
        return x

    def risk(base):
        return 1 / (1 + np.exp(-(base + sick)))
    d["HUQ010"] = np.clip(np.round(3 + sick), 1, 5)
    d["HUQ070" if year == 1999 else "HUD070" if year == 2001 else "HUQ071"] = code(risk(-2))
    d["SMQ020"] = code(0.5)
    d["SMQ040"] = np.where(d.SMQ020 == 1, rng.choice([1, 2, 3], n), np.nan)
    d["DIQ010"] = rng.choice([1, 2, 3, 9], n, p=[.14, .83, .02, .01]) * 1.0
    for c, b in zip(("MCQ160B", "MCQ160C", "MCQ160D", "MCQ160E", "MCQ160F", "MCQ160G", "MCQ160K", "MCQ220", "BPQ020"),
                    (-4, -4, -4, -4, -4, -5, -4, -3, -1)):
        d[c] = code(risk(b))
    d["KIQ020" if year == 1999 else "KIQ022"] = code(risk(-4))
    work, tool, mind, mile = ("PFQ048", "PFQ055", "PFQ056", "PFQ060B") if old else ("PFQ049", "PFQ054", "PFQ057", "PFQ061B")
    d[work], d[tool], d[mind], d["PFQ059"] = code(risk(-2)), code(risk(-3)), code(risk(-3)), code(risk(-2))
    asked = ((age >= 60) | (d[[work, mind, "PFQ059"]] == 1).any(axis=1)) & (d[tool] != 1)
    d[mile] = np.where(asked, np.clip(np.round(1.5 + sick), 1, 5), np.nan)
    d["DMDEDUC2"], d["INDFMPIR"] = rng.integers(1, 6, n) * 1.0, rng.uniform(0, 5, n)
    d["DMDMARTL"] = rng.choice([1, 2, 3, 4, 5, 6, 77], n) * 1.0
    d["WHD010"], d["WHD020"] = np.round(rng.normal(66, 4, n)), np.round(rng.normal(180, 30, n))
    d["WHD050"] = d.WHD020 + np.round(rng.normal(0, 8, n))
    d.loc[rng.random(n) < 0.02, "WHD020"] = 7777
    d["BMXBMI"], d["BMXHT"], d["BMXWAIST"], d["BMXARMC"] = (rng.normal(m, s, n) for m, s in ((28, 5), (168, 9), (99, 14), (33, 4)))
    for i in (1, 2, 3, 4):
        d[f"BPXSY{i}"], d[f"BPXDI{i}"] = rng.normal(128, 18, n), rng.normal(72, 11, n)
    d.loc[rng.random(n) < 0.8, ["BPXSY4", "BPXDI4"]] = np.nan
    d["BPXPLS"] = rng.normal(72, 11, n)
    hdl = {1999: "LBDHDL", 2001: "LBDHDL", 2003: "LBXHDD"}.get(year, "LBDHDD")
    late_name = "LBD" if year == 2001 else "LBX"
    tests = {"LBXSAL": 4.2, f"{late_name}SAPSI": 70, "LBXSASSI": 25, "LBXSATSI": 25, "LBXSGTSI": 25, f"{late_name}STB": .7,
             "LBXSBU": 14, f"{late_name}SCR": .9, "LBXGH": 5.7, "LBXSUA": 5.5, "LBXSNASI": 139, "LBXTC": 200, hdl: 53,
             "LBXWBCSI": 7, "LBXLYPCT": 30, "LBXHGB": 14, "LBXMCVSI": 90, "LBXRDW": 13, "LBXPLTSI": 250}
    if year < 2011:
        tests["LBXCRP"] = .3
    for c, middle in tests.items():
        d[c] = middle * np.exp(0.15 * (0.6 * blood + 0.8 * rng.normal(size=n)))
    d.loc[rng.random(n) < 0.06, list(tests)] = np.nan
    return d, pd.DataFrame({"id": d.SEQN.astype(int), "sick": sick, "blood": blood, "age": age, "male": male})


def death_lines(ids, eligible, died, cause, months):
    """The layout of the public linked mortality files: fixed positions, dots where there is nothing to say."""
    lines = []
    for i, e, x, c, m in zip(ids, eligible, died, cause, months):
        row = [" "] * 48
        row[0:6] = f"{i:<6d}"
        row[14] = str(e)
        row[15] = str(x) if e == 1 else "."
        row[16:19] = f"{c:03d}" if e == 1 and x == 1 else "..."
        row[42:45], row[45:48] = (f"{m + 1:>3d}", f"{m:>3d}") if e == 1 and m is not None else ("  .", "  .")
        lines.append("".join(row))
    return "\n".join(lines) + "\n"
