"""NHANES to one row per person with all 19 tests, by P-0007's health rules. Written by AI (Claude).
    NHANES_DIR=... P0007=<P-0007 code folder> python3 load_blood.py out_dir        (out_dir outside every repository). Prints counts only."""
import os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(1, os.environ.get("P0007", f"{HERE}/../../P-0007-verify-reference-interval/code"))


def recording_step(v):
    """The most common gap between neighboring recorded values."""
    gap = np.round(np.diff(np.unique(np.round(np.asarray(v, float), 6))), 6); u, c = np.unique(gap, return_counts=True)
    return float(u[c.argmax()])


def panel(d, tests, weight):
    """Complete rows with a positive weight. Weights average 1. A recorded zero becomes half a recording step."""
    d = d[(d[weight] > 0) & d[list(tests.values())].notna().all(axis=1)]
    out = pd.DataFrame(dict(id=d.SEQN.astype(int), age=d.RIDAGEYR.astype(float), sex=d.RIAGENDR.map({1: "male", 2: "female"}),
                            stratum=d.SDMVSTRA.astype(int), psu=d.SDMVPSU.astype(int), w=d[weight] / d[weight].mean()))
    step, zeros = {}, {}
    for name, col in tests.items():
        v = d[col].to_numpy(float); step[name] = recording_step(v); zeros[name] = int((v <= 0).sum()); out[name] = np.where(v <= 0, step[name] / 2, v)
    return out.reset_index(drop=True), step, zeros


if __name__ == "__main__":
    import nhanes_data as nd
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); tests = {k.replace(" ", "_"): v for k, v in nd.ANALYTES.items()}; rows, steps = [], []
    for c in nd.CYCLES:
        d, step, zeros = panel(nd.healthy(nd.read(c)), tests, "WTPH2YR" if c == "2021-2023" else "WTMEC2YR")
        print(c, len(d), "people,", d.groupby(["stratum", "psu"]).ngroups, "sampling units, zeros:", {k: v for k, v in zeros.items() if v})
        d.insert(1, "round", c); rows.append(d); steps.append(pd.DataFrame(dict(round=c, test=list(step), step=list(step.values()))))
    pd.concat(rows).to_csv(f"{out}/blood.csv", index=False); pd.concat(steps).to_csv(f"{out}/steps.csv", index=False)
    open(f"{out}/tests.txt", "w").write("\n".join(tests) + "\n")
