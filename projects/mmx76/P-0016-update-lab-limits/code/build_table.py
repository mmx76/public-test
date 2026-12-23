"""Build the NHANES tables for nhanes.py (section 6.1). Written by AI (Claude).

Uses nhanes_data.py, the code of the companion study P-0007, for the files, the blood tests and the health rules.
    NHANES_DIR=<folder for the files> python3 build_table.py --plan-merged --p0007 <folder with nhanes_data.py> --out <folder>
The table has one row per person and stays outside the repository. Prints counts only.
"""
import argparse, os, pickle, sys
import numpy as np

SEXES = ("female", "male")


def tables(nd):
    """{(analyte, sex): dict of arrays, one entry per person with a measured value and a weight above zero}"""
    parts = {}
    for cycle in nd.CYCLES:
        d = nd.read(cycle)
        ok = set(nd.healthy(d)["SEQN"])
        d = d[d["RIDAGEYR"].between(20, 79) & (d["RIDEXPRG"] != 1)].copy()          # pregnant women are left out altogether
        d["w"] = d["WTPH2YR"] if cycle == "2021-2023" else d["WTMEC2YR"]
        d["group"] = np.where(d["SEQN"].isin(ok), "healthy", "unhealthy")
        d["sex"] = d["RIAGENDR"].map({1: "male", 2: "female"})
        assert ok <= set(d["SEQN"])
        for a, col in nd.ANALYTES.items():
            for s in SEXES:
                x = d[(d["sex"] == s) & d[col].notna() & (d["w"] > 0)]
                parts.setdefault((a, s), []).append(dict(
                    cycle=np.full(len(x), cycle), value=x[col].to_numpy(float), weight=x["w"].to_numpy(float),
                    age=x["RIDAGEYR"].to_numpy(int), group=x["group"].to_numpy(str)))
    return {k: {c: np.concatenate([p[c] for p in v]) for c in v[0]} for k, v in parts.items()}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan-merged", action="store_true")
    ap.add_argument("--p0007", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if not a.plan_merged:
        sys.exit("This opens the study's data. Merge the pre-registration first, then pass --plan-merged.")
    sys.path.insert(0, a.p0007)
    import nhanes_data as nd
    nd.fetch()
    t = tables(nd)
    os.makedirs(a.out, exist_ok=True)
    pickle.dump(t, open(os.path.join(a.out, "nhanes_table.pkl"), "wb"))
    lines = ["analyte\tsex\tcycle\thealthy\tunhealthy\thealthy_20_39\thealthy_40_59\thealthy_60_79"]
    for (an, s), x in t.items():
        for c in nd.CYCLES:
            h = (x["cycle"] == c) & (x["group"] == "healthy")
            by = [int((h & (x["age"] >= lo) & (x["age"] < lo + 20)).sum()) for lo in (20, 40, 60)]
            lines.append("\t".join(map(str, [an, s, c, h.sum(), ((x["cycle"] == c) & ~h).sum(), *by])))
    open(os.path.join(a.out, "nhanes_counts.tsv"), "w").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
