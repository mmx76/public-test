"""The secondary numbers used in the article a second time, with separate code. Written by AI (Claude).

Builds on check_nhanes.py and check_streams.c, which share nothing with the code that made the results. Run
check_nhanes.py first: its check_nhanes.npz is read from --out.
    python3 check_secondary.py --plan-merged --files <folder with the .xpt files> --brainnet <clone> --out <folder> --table <tsv>
"""
import argparse, ctypes, json, os, subprocess, sys, tempfile
from multiprocessing import Pool
import numpy as np
import pandas as pd
from scipy.special import ndtri
import check_nhanes as chk
from check_nhanes import Group, TESTS, curve, fit, group

RUNS, REFITS = 2000, 100
SMALL = list(range(20, 121, 10)); LARGE = [150, 180, 200, 210, 220, 250, 300, 500]
AGES = np.arange(20, 80); BANDS = [(20, 39), (40, 59), (60, 79)]
_lib = None


def library(so):
    global _lib
    if _lib is None:
        _lib = ctypes.CDLL(so); _lib.dropping.restype = ctypes.c_double
    return _lib


def outside(y, age, w, lo, hi):
    """Weighted share outside limits given by single year of age, in total and in each age band."""
    i = age.astype(int) - 20
    out = (y < lo[i] - 1e-8) | (y > hi[i] + 1e-8)
    return np.array([np.average(out, weights=w)] + [np.average(out[k], weights=w[k]) for k in ((age >= a) & (age <= b) for a, b in BANDS)])


def weighted_limits(y, w):
    o = np.argsort(y); c = np.cumsum(w[o]) / w.sum()
    return [y[o][np.searchsorted(c, t - 1e-12)] for t in (.025, .975)]


def step(m):
    return min(m, int(np.ceil(.975 * (m + 1) - 1e-9)))


def one(job):
    so, d, col, seed = job
    lib = library(so); rng = np.random.default_rng(9000 + seed)
    d = d[d[col].notna() & (d.w > 0)]
    src, now = d[(d.c == "H") & ~d.ill], d[d.c == "I"]
    lim = [curve(AGES) @ fit(src.age, src[col].to_numpy(float), src.w.to_numpy(float), t) for t in (.025, .975)]
    ok, ill = now[~now.ill], now[now.ill]
    res = {}
    G = (Group * 2)(group(ok, col, *lim), group(ill, col, *lim))
    for share in (.05, .10, .50):
        out, al = np.zeros((501, 6)), np.zeros(500)
        lib.run(G, 1, (ctypes.c_int * 1)(500), ctypes.c_double(share), 3, RUNS, ctypes.c_uint64(seed * 100 + int(share * 100)),
                out.ctypes.data_as(ctypes.c_void_p), al.ctypes.data_as(ctypes.c_void_p))
        res[f"mixed {share:.2f}"] = out[500, 3] / RUNS
    for keep in (0, 79):
        res[f"dropping {keep}"] = lib.dropping(ctypes.byref(G[0]), 500, keep, RUNS, ctypes.c_uint64(seed + keep))
    # the right range for this survey: fitted to all of its healthy people
    y, a, w = (ok[k].to_numpy(float) for k in (col, "age", "w"))
    right = [curve(AGES) @ fit(a, y, w, t) for t in (.025, .975)]
    res["right healthy"] = outside(y, a, w, *right)[0]
    res["right unhealthy"] = outside(*(ill[k].to_numpy(float) for k in (col, "age", "w")), *right)[0]
    # ranges for age against ranges for women and men only, all 500 samples kept
    flat = weighted_limits(src[col].to_numpy(float), src.w.to_numpy(float)); flat = [np.full(60, v) for v in flat]
    p = w / w.sum(); i = a.astype(int) - 20
    draws = rng.choice(len(y), size=(RUNS, 500), p=p); k = step(500)
    for name, (lo, hi) in (("age", lim), ("sex", flat)):
        down, up = np.sort((lo[i] - y)[draws], axis=1)[:, k - 1], np.sort((y - hi[i])[draws], axis=1)[:, k - 1]
        res[f"bands {name}"] = np.mean([outside(y, a, w, lo - x, hi + z) for x, z in zip(down, up)], axis=0)
    # refitting against moving, in the same streams
    sizes = SMALL + LARGE; moved, refit = np.zeros((len(sizes), 4)), np.zeros((len(sizes), 4))
    for r in range(REFITS):
        s = draws[r]
        for q, n in enumerate(sizes):
            j = s[:n]; k = step(n)
            x, z = np.sort(lim[0][i[j]] - y[j])[k - 1], np.sort(y[j] - lim[1][i[j]])[k - 1]
            moved[q] += outside(y, a, w, lim[0] - x, lim[1] + z)
            refit[q] += outside(y, a, w, *[curve(AGES) @ fit(a[j], y[j], np.ones(n), t) for t in (.025, .975)])
    res["moved"], res["refit"] = moved / REFITS, refit / REFITS
    chk._keep.clear()
    return res


def made_up(job):
    """Streams of normal values. The normal curve is stood in for by 20,001 equally likely points."""
    so, name, shift, spread, before, after, share, rule, seed, runs = job
    lib = library(so); z = ndtri((np.arange(20001) + .5) / 20001); lim = ndtri(.975)
    def points(v):
        d = pd.DataFrame(dict(y=v, w=1., age=20)); return group(d, "y", np.full(60, -lim), np.full(60, lim))
    ill = points(z + 2) if share else Group(0)
    G = (Group * 4)(points(z), ill, points(z * spread + shift), Group(0)); states = 2 if after else 1
    n = before + after; out, al = np.zeros((n + 1, 6)), np.zeros(n)
    lib.run(G, states, (ctypes.c_int * 2)(before, after), ctypes.c_double(share), rule, runs, ctypes.c_uint64(seed),
            out.ctypes.data_as(ctypes.c_void_p), al.ctypes.data_as(ctypes.c_void_p))
    chk._keep.clear(); out /= runs; al /= runs
    if after:
        above = np.nonzero(out[before:, 0] > .10)[0]
        return name, float(above[-1] + 1 if len(above) else 0)
    return name, [float(out[-1, 3]), float(al.sum()), float(out[1:501, 1].mean())]


def monitor(s, rng):
    """The restart rule for one stream of positions, by direct sums. Returns the first kept sample before each person."""
    from math import log
    k, first, start, inc, out = log(1.5), 0, 0, [], []
    for t, x in enumerate(s):
        out.append(first); old = s[first:t]
        z = ndtri((np.sum(old < x) + rng.random() * (np.sum(old == x) + 1)) / (len(old) + 1))
        inc.append([z - .5, -z - .5, -k + z * z / 2 * (1 - 1 / 2.25), k + z * z / 2 * (1 - 2.25)])
        back = np.cumsum(np.array(inc)[::-1], axis=0); R = np.exp(back).sum(axis=0)
        if R.mean() >= 1000:
            first, inc = t + 1 - max(20, int(np.argmax(back[:, R.argmax()])) + 1), []
            first = max(first, out[-1])
    return out


def brains(folder):
    x = os.path.join(folder, "inst", "extdata"); Y = {}
    for part in ("thickness", "area", "volume"):
        for side in "lr":
            t = pd.read_csv(os.path.join(x, f"IXI_aparcstats_{part}_{side}h.tsv"), sep="\t", index_col=0)
            for c in t.columns:
                if c.startswith(side + "h_") and "Mean" not in c and "WhiteSurf" not in c:
                    Y[c] = t[c]
    Y = pd.DataFrame(Y); info = pd.read_excel(os.path.join(x, "IXI.xls"))
    info["day"] = pd.to_datetime(info.STUDY_DATE, errors="coerce", format="mixed")
    info = info[["IXI_ID", "SEX_ID (1=m, 2=f)", "AGE", "day"]].drop_duplicates()
    info = info[info.groupby("IXI_ID").IXI_ID.transform("size") == 1]
    info.columns = ["id", "sex", "age", "day"]
    key = pd.DataFrame([k.split("-")[:2] for k in Y.index], columns=["id", "place"]); key["id"] = key.id.str[3:].astype(int); key["row"] = range(len(key))
    m = key.merge(info, on="id").dropna(subset=["age", "day"]); m = m[m.sex.isin([1, 2]) & m.place.isin(["Guys", "HH"])]
    m = m.sort_values(["place", "day", "id"]); n = (m.place == "Guys").sum(); half = n // 2
    y, X = Y.to_numpy(float)[m.row], np.column_stack([curve(m.age), m.sex == 1])
    from scipy.optimize import linprog
    def limits(v, t):
        k = half; A = np.hstack([X[:k], np.eye(k), -np.eye(k)])
        return X @ linprog(np.r_[np.zeros(4), np.full(k, t), np.full(k, 1 - t)], A_eq=A, b_eq=v[:k], bounds=[(None, None)] * 4 + [(0, None)] * (2 * k), method="highs-ds").x[:4]
    rng, never, kept = np.random.default_rng(77), [], []
    for j in range(y.shape[1]):
        v = y[:, j]; L, U = limits(v, .025), limits(v, .975)
        a, b, s = (L - v)[half:], (v - U)[half:], ((v - L) / (U - L))[half:]
        first = monitor(s, rng); never.append((a > 1e-9) | (b > 1e-9)); f = []
        for t in range(len(a)):
            m_ = t - first[t]
            lo, hi = (np.sort(q[first[t]:t])[step(m_) - 1] for q in (a, b)) if m_ >= 20 else (0, 0)
            f.append(a[t] > lo + 1e-9 or b[t] > hi + 1e-9)
        kept.append(f)
    g = n - half; never, kept = np.array(never), np.array(kept)
    return dict(people=[int(half), int(g), int(len(m) - n)], never=[never[:, :g].mean(), never[:, g:].mean()], updated=[kept[:, :g].mean(), kept[:, g:].mean()])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--plan-merged", action="store_true")
    for k in ("files", "brainnet", "out", "table"):
        ap.add_argument("--" + k, required=True)
    a = ap.parse_args()
    if not a.plan_merged:
        sys.exit("This runs the study. Merge the pre-registration first, then pass --plan-merged.")
    here = os.path.dirname(os.path.abspath(__file__)); so = os.path.join(tempfile.mkdtemp(), "check.so")
    subprocess.run(["gcc", "-O2", "-shared", "-fPIC", "-o", so, os.path.join(here, "check_dropping.c"), "-lm"], check=True)
    rows = []; add = lambda what, v, unit="percent": rows.append((what, 100 * v if unit == "percent" else v, unit))
    Z = np.load(os.path.join(a.out, "check_nhanes.npz"))
    get = lambda k, f: np.array([np.mean([f(Z[f"{t}/{s}/{k}"]) for s in ("women", "men")]) for t in TESTS])
    after, late = slice(200, 1200), slice(401, 501)
    for r in ("never", "restart", "all"):
        add(f"NHANES, after the change, average rate, {r}", get(f"timeline/{r}", lambda x: x[after, 0].mean()).mean())
        add(f"NHANES, after the change, share of samples over 10%, {r}", get(f"timeline/{r}", lambda x: np.mean(x[after, 0] > .10)).mean())
        add(f"NHANES, after the change, distance from 5%, {r}", get(f"timeline/{r}", lambda x: x[after, 2].mean()).mean())
        add(f"NHANES, no change, distance from 5%, {r}", get(f"healthy/{r}", lambda x: x[1:, 2].mean()).mean())
        add(f"NHANES, healthy only, unhealthy flagged at 500, {r}", get(f"healthy/{r}", lambda x: x[500, 3]).mean())
        add(f"NHANES, 20% unhealthy, unhealthy flagged at 500, {r}", get(f"contaminated/{r}", lambda x: x[500, 3]).mean())
    for r in ("restart", "last79"):
        add(f"NHANES, no change, distance from 5% at samples 401-500, {r}", get(f"healthy/{r}", lambda x: x[late, 2].mean()).mean())
    d = chk.people(a.files); keys = [(t, s) for t in TESTS for s in (True, False)]
    with Pool() as pool:
        got = pool.map(one, [(so, d.loc[d.woman == s, ["c", "age", "ill", "w", "LBX" + TESTS[t]]], "LBX" + TESTS[t], i + 1) for i, (t, s) in enumerate(keys)], chunksize=1)
        mean = lambda k: np.mean([g[k] for g in got], axis=0)
        for s in (.05, .10, .50):
            add(f"NHANES, {s:.0%} unhealthy, unhealthy flagged at 500, restart", mean(f"mixed {s:.2f}"))
        add("NHANES, leaving out flagged people, healthy flagged at 500, all", mean("dropping 0")); add("NHANES, leaving out flagged people, healthy flagged at 500, last79", mean("dropping 79"))
        add("NHANES, right range, healthy flagged", mean("right healthy")); add("NHANES, right range, unhealthy flagged", mean("right unhealthy"))
        by = lambda k, f: np.array([np.mean([f(got[2 * i + j][k]) for j in (0, 1)]) for i in range(len(TESTS))])
        gap = lambda x: np.abs(x[..., 1:] - .05).mean(axis=-1)
        for k in ("age", "sex"):
            add(f"NHANES, distance from 5% in an age group at 500, ranges by {k}", by(f"bands {k}", gap).mean())
        sizes = np.array(SMALL + LARGE)
        def need(x):
            bad = np.nonzero(x[:, 0] > .10)[0]; return sizes[bad[-1] + 1] if len(bad) else sizes[0]
        for k in ("moved", "refit"):
            v = by(k, need); add(f"NHANES, samples needed, {k}, mean over tests", v.mean(), "samples"); add(f"NHANES, samples needed, {k}, median test", np.median(v), "samples")
            g = np.mean([gap(r[k]) for r in got], axis=0)
            for n in (180, 200, 210, 220, 250, 500):
                add(f"NHANES, distance from 5% in an age group at {n}, {k}", g[list(sizes).index(n)])
        s20 = ndtri(.975)
        from scipy.optimize import brentq
        from scipy.stats import norm
        up = brentq(lambda m: norm.sf(s20 - m) + norm.cdf(-s20 - m) - .20, 0, 3)
        jobs = [(so, f"Made-up, 20% outside, {b} samples before, samples to recover, {nm}", up, 1., b, 500, 0., r, 31 * b + r, 2000) for b in (200, 500) for r, nm in ((1, "all"), (3, "restart"))]
        jobs += [(so, "stable", 0., 1., 1000, 0, 0., 3, 5, 2000), (so, "mixed", 0., 1., 500, 0, .20, 3, 6, 2000), (so, "mixed 5", 0., 1., 500, 0, .05, 3, 8, 2000)]
        m = dict(pool.map(made_up, jobs, chunksize=1))
    for k, v in m.items():
        if k.startswith("Made"):
            add(k, v, "samples")
    add("Made-up, no change, false alarms per 1,000 samples", m["stable"][1], "alarms")
    add("Made-up, 20% unhealthy, unhealthy flagged at 500, restart", m["mixed"][0]); add("Made-up, 5% unhealthy, unhealthy flagged at 500, restart", m["mixed 5"][0])
    b = brains(a.brainnet); print(b["people"])
    for i, p in enumerate(("rest of Guy's", "Hammersmith")):
        for r in ("never", "updated"):
            add(f"IXI, {p}, share outside, {r}", b[r][i])
    open(a.table, "w").write("what\tvalue\tunit\n" + "".join(f"{x}\t{v:.4g}\t{u}\n" for x, v, u in rows))
    print(open(a.table).read())


if __name__ == "__main__":
    main()
