"""The main numbers a second time, with separate code. Written by AI (Claude).

Shares nothing with build_table.py, nhanes.py, learn.py or hypotheses.py: it reads the NHANES files again and applies
the health rules from the text of P-0007's plan, solves the starting limits as a different linear program, follows the
streams in C with other random numbers, and does the signed-rank test by counting sign patterns.
    python3 check_nhanes.py --plan-merged --files <folder with the .xpt files> --out <folder>
"""
import argparse, ctypes, json, os, subprocess, sys, tempfile
from multiprocessing import Pool
import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.sparse import eye, hstack, csr_matrix

CYCLES = ["H", "I", "J", "L"]
TESTS = dict(zip("ALT,Albumin,Alkaline phosphatase,AST,Bicarbonate,Blood urea nitrogen,Calcium,Chloride,Creatine phosphokinase,"
                 "Creatinine,GGT,Iron,LDH,Phosphorus,Potassium,Sodium,Total bilirubin,Total protein,Uric acid".split(","),
                 "SATSI SAL SAPSI SASSI SC3SI SBU SCA SCLSI SCK SCR SGTSI SIR SLDSI SPH SKSI SNASI STB STP SUA".split()))
# diabetes; weak or failing kidneys; heart failure, coronary disease, angina, heart attack, stroke; emphysema, COPD; cancer; liver
SAID_YES = ["DIQ010", "KIQ022", "MCQ160B", "MCQ160C", "MCQ160D", "MCQ160E", "MCQ160F", "MCQ160G", "MCQ160O",
            "MCQ160P", "MCQ220", "MCQ170L"]
REPS = 2000


class Group(ctypes.Structure):
    _fields_ = [("n", ctypes.c_int)] + [(k, ctypes.POINTER(ctypes.c_double)) for k in ("a", "b", "s", "cum", "as_", "aw", "bs", "bw")]


def people(folder):
    out = []
    for c in CYCLES:
        read = lambda f: pd.read_sas(os.path.join(folder, f"{f}_{c}.xpt"), format="xport").set_index("SEQN")
        d = read("DEMO").join([read(f) for f in ("BIOPRO", "MCQ", "DIQ", "KIQ_U", "HUQ")], how="left")
        d = d[(d.RIDAGEYR >= 20) & (d.RIDAGEYR <= 79) & ~(d.RIDEXPRG == 1)]
        yes = sum((d[v] == 1).astype(int) for v in SAID_YES if v in d) + d.HUQ010.isin([4, 5]).astype(int)
        t = pd.DataFrame({"c": c, "woman": d.RIAGENDR == 2, "age": d.RIDAGEYR, "ill": yes > 0,
                          "w": d["WTPH2YR" if c == "L" else "WTMEC2YR"]})
        out.append(pd.concat([t, d[["LBX" + v for v in TESTS.values()]]], axis=1))
    return pd.concat(out)


def curve(age):
    """Straight line in age outside the knots 20 and 80, cubic between them with a knot at 50 (truncated powers)."""
    x = (np.asarray(age, float) - 20) / 60
    f = lambda k: (np.maximum(x - k, 0) ** 3 - np.maximum(x - 1, 0) ** 3) / (1 - k)
    return np.column_stack([np.ones_like(x), x, f(0) - f(.5)])


def fit(age, y, w, tau):
    """Primal problem: coefficients free, one positive and one negative residual for each person."""
    X, n = curve(age), len(y)
    w = w / w.mean()
    r = linprog(np.concatenate([np.zeros(3), tau * w, (1 - tau) * w]), A_eq=hstack([csr_matrix(X), eye(n), -eye(n)]).tocsc(),
                b_eq=y, bounds=[(None, None)] * 3 + [(0, None)] * (2 * n), method="highs-ds")
    return r.x[:3]


_keep, _lib = [], None


def group(d, col, L, U):
    if not len(d):
        return Group(0)
    y, w, i = d[col].to_numpy(float), d.w.to_numpy(float) / d.w.sum(), d.age.to_numpy(int)
    near = lambda x: np.where(np.abs(x) < 1e-8, 0, x)         # a value equal to a limit is not outside it
    a, b = near(y - L[i - 20]), near(y - U[i - 20])
    oa, ob = np.argsort(a), np.argsort(b)
    arrays = [a, b, a / (a - b), np.cumsum(w), a[oa], np.cumsum(w[oa]), b[ob], np.cumsum(w[ob])]
    arrays = [np.ascontiguousarray(x, float) for x in arrays]; _keep.append(arrays)
    return Group(len(y), *[x.ctypes.data_as(ctypes.POINTER(ctypes.c_double)) for x in arrays])


def one(job):
    global _lib
    so, d, col, seed = job
    if _lib is None:
        _lib = ctypes.CDLL(so)
    d = d[d[col].notna() & (d.w > 0)]
    src = d[(d.c == "H") & ~d.ill]
    lim = [curve(np.arange(20, 80)) @ fit(src.age, src[col].to_numpy(float), src.w.to_numpy(float), t) for t in (.025, .975)]
    res = {}
    for stream, cyc, size, share in (("timeline", "IJL", [200, 500, 500], 0.), ("healthy", "I", [500], 0.), ("contaminated", "I", [500], .2)):
        G = (Group * (2 * len(cyc)))(*[group(d[(d.c == c) & (d.ill == bad)], col, *lim) for c in cyc for bad in (False, True)])
        n = sum(size)
        for r, rule in enumerate(("never", "all", "last79", "restart")):
            out, al = np.zeros((n + 1, 6)), np.zeros(n)
            _lib.run(G, len(cyc), (ctypes.c_int * len(size))(*size), ctypes.c_double(share), r, REPS, ctypes.c_uint64(seed * 10 + r),
                     out.ctypes.data_as(ctypes.c_void_p), al.ctypes.data_as(ctypes.c_void_p))
            res[f"{stream}/{rule}"] = out / REPS
            res[f"{stream}/{rule}/alarms"] = al / REPS
    res["width"] = float(np.average((lim[1] - lim[0])[src.age.to_numpy(int) - 20], weights=src.w))
    _keep.clear()
    return res


def signed_rank(d):
    """One-sided p for values below zero, by building the exact distribution of the rank sum; normal curve with ties."""
    d = d[d != 0]; n = len(d)
    if n == 0:
        return 1.0
    m = np.abs(d); rank = np.array([(m < x).sum() + ((m == x).sum() + 1) / 2 for x in m]); plus = rank[d > 0].sum()
    if len(set(m)) < n:                                     # ties: the same normal approximation as scipy's
        from math import erfc, sqrt
        t = np.unique(m, return_counts=True)[1]
        return .5 * erfc(-(plus - n * (n + 1) / 4) / sqrt((n * (n + 1) * (2 * n + 1) - (t ** 3 - t).sum() / 2) / 24) / sqrt(2))
    ways = np.zeros(n * (n + 1) // 2 + 1); ways[0] = 1
    for r in range(1, n + 1):
        ways[r:] = ways[r:] + ways[:-r]
    return ways[:int(plus) + 1].sum() / 2.0 ** n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan-merged", action="store_true"); ap.add_argument("--files", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if not a.plan_merged:
        sys.exit("This runs the study. Merge the pre-registration first, then pass --plan-merged.")
    so = os.path.join(tempfile.mkdtemp(), "check.so")
    subprocess.run(["gcc", "-O2", "-shared", "-fPIC", "-o", so, os.path.join(os.path.dirname(os.path.abspath(__file__)), "check_streams.c"), "-lm"], check=True)
    d = people(a.files)
    keys = [(t, s) for t in TESTS for s in (True, False)]
    with Pool() as pool:
        got = dict(zip(keys, pool.map(one, [(so, d.loc[d.woman == s, ["c", "age", "ill", "w", "LBX" + TESTS[t]]], "LBX" + TESTS[t], i + 1)
                                            for i, (t, s) in enumerate(keys)], chunksize=1)))
    np.savez_compressed(os.path.join(a.out, "check_nhanes.npz"), **{f"{t}/{'women' if s else 'men'}/{k}": v for (t, s), r in got.items() for k, v in r.items()})
    both = lambda t, f: (f(got[t, True]) + f(got[t, False])) / 2
    above = lambda x: np.mean(x[200:1200, 0] > .10)
    h1 = np.array([both(t, lambda r: above(r["timeline/restart"]) - above(r["timeline/never"])) for t in TESTS])
    h2 = np.array([both(t, lambda r: r["healthy/restart"][1:, 1].mean() - r["healthy/never"][1:, 1].mean()) for t in TESTS])
    h3 = np.array([both(t, lambda r: r["contaminated/restart"][500, 3] - r["contaminated/never"][500, 3]) for t in TESTS])
    moved = [t for t in TESTS if any(both(t, lambda r: r["timeline/never"][i, 0]) > .10 for i in (200, 700))]
    out = {k: dict(p=float(signed_rank(x - m)), median=float(np.median(x)), mean=float(x.mean()), values=dict(zip(TESTS, map(float, x))))
           for k, x, m in (("H1", h1, 0), ("H2", h2, .05), ("H3", h3, 0))}
    out["moved"] = moved
    json.dump(out, open(os.path.join(a.out, "check.json"), "w"), indent=1)
    print("written")


if __name__ == "__main__":
    main()
