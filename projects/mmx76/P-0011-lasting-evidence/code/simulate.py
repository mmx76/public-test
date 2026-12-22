"""Checks the methods on made-up numbers, before any real data. Written by AI (Claude).

python3 simulate.py curves    are the evidence curves valid for a clustered, weighted, skewed survey?
python3 simulate.py kept      does the share of evidence kept come out right, and how often are the rules wrong?
python3 simulate.py drift     the same for change that builds up
"""
import os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")                       # one thread per process; the work is split over processes
from multiprocessing import Pool
import numpy as np
import shift as sh


def survey(rng, strata=15, people=130, skew=True):
    """One made-up cycle with no effect. Clusters differ in the exposure and in the outcome."""
    n = strata * 2 * people
    psu = np.repeat(np.arange(strata * 2), people)
    x = .35 * rng.standard_normal(strata * 2)[psu] + rng.standard_normal(n)
    noise = rng.gamma(1.5, 1, n) if skew else rng.standard_normal(n)
    y = .25 * rng.standard_normal(strata * 2)[psu] + noise * (1 + .3 * np.abs(x))
    w = np.exp(.7 * rng.standard_normal(n))
    age = rng.uniform(20, 80, n)
    return {"y": y, "x": np.column_stack([x, age]), "names": ["x", "age"], "w": w / w.sum(), "cycle": np.zeros(n, int),
            "stratum": psu // 2, "psu": psu % 2 + 1}


def one(job):
    seed, reps = job
    rng, out = np.random.default_rng([7, seed]), []
    for _ in range(reps):
        d = survey(rng)
        b, i = sh.effect(d, use=["age"])
        out.append((b, sh.covariance(d, [i])[0, 0] ** .5))
    return out


def curves(jobs=40, reps=250):
    with Pool() as pool:
        b, s = np.concatenate(pool.map(one, [(j, reps) for j in range(jobs)])).T
    g, z = 9., b / s
    normal = np.exp(-.5 * np.log1p(g) + z ** 2 / 2 * g / (1 + g))
    t = sh.curve(b, 0, s, 15)
    k = len(b) // 5 * 5
    print(f"{len(b)} made-up surveys with no effect. |b/s| > 1.96: {np.mean(abs(z) > 1.96):.1%}; beyond the 5% limit of t with 15 df: "
          f"{np.mean(abs(z) > 2.131):.1%}")
    for name, e in (("normal curve", normal), ("t curve, 15 df", t)):
        five = np.cumprod(e[:k].reshape(-1, 5), 1).max(1)
        print(f"  {name}: mean {e.mean():.2f}, reaches 20 {np.mean(e >= 20):.2%}, "
              f"five surveys multiplied ever reach 20 {np.mean(five >= 20):.2%} (limit 5%)")


SHIFTS = {
    "no shift": lambda r, n: np.zeros(n),
    "all shrink by 15%": lambda r, n: np.full(n, -.15),
    "all shrink by 29%": lambda r, n: np.full(n, -.29289),
    "all shrink by 50%": lambda r, n: np.full(n, -.5),
    "normal, SD 30%": lambda r, n: .3 * r.standard_normal(n),
    "normal, SD 60%": lambda r, n: .6 * r.standard_normal(n),
    "half none, half 60%": lambda r, n: np.where(r.random(n) < .5, 0, .6 * r.choice([-1, 1], n)),
}


def kept_one(job):
    name, seed, reps = job
    rng, out = np.random.default_rng([11, list(SHIFTS).index(name), seed]), []
    for _ in range(reps):
        outcome = np.repeat(np.arange(16), 3)
        z = rng.lognormal(np.log(6), .7, 48)                             # true old effect in standard errors
        g = SHIFTS[name](rng, 48)
        true = np.column_stack([z, z * (1 + g)])
        est = true + rng.standard_normal((48, 2))
        ok = abs(est[:, 0]) >= sh.CLEAR
        if len(set(outcome[ok])) < 5:
            continue
        s = sh.summarise(est[ok], np.repeat(np.eye(2)[None], ok.sum(), 0), outcome[ok], reps=200, seed=seed)
        out.append((s["kept"], s["kept_low"], s["kept_high"], s["kept_if_noise_ignored"], s["enough"]))
    return out


def kept(jobs=8, reps=10):
    big = np.random.default_rng(1)
    print(f"{jobs * reps} made-up sets of 48 pairs each. Kept: average share of evidence left")
    print(f"  {'true shifts':22} true  estimate  noise ignored  interval covers  called >= half  called < half  enough for 9 in 10")
    with Pool() as pool:
        got = pool.map(kept_one, [(n, j, reps) for n in SHIFTS for j in range(jobs)])
    for i, name in enumerate(SHIFTS):
        k, lo, hi, naive, enough = np.concatenate(got[i * jobs:(i + 1) * jobs]).T
        t = sh.kept(SHIFTS[name](big, 200_000)).mean()
        print(f"  {name:22} {t:4.0%}  {k.mean():6.0%}  {naive.mean():11.0%}  {np.mean((lo - .005 <= t) & (t <= hi + .005)):14.0%}"
              f"  {np.mean(lo >= .5):13.0%}  {np.mean(hi < .5):12.0%}  {np.median(enough):12.0%}")


def drift_one(job):
    middle, name, reps = job
    rng, got = np.random.default_rng([13, middle, len(name)]), []
    outcome = np.repeat(np.arange(16), 3)
    for r in range(reps):
        z = rng.lognormal(np.log(middle), .7, 48)[:, None]                 # overall effect in its own standard errors
        e = rng.standard_normal((48, 10))
        g = 0 * e if name[0] == "n" else .2 * e if name[0] == "c" else np.cumsum(e, 1) * (.08 if "8%" in name else .15)
        v = rng.chisquare(15, (48, 10)) / 15 * 10
        b = z * (1 + g - g.mean(1, keepdims=True)) + np.sqrt(10) * rng.standard_normal((48, 10))
        ok = abs(b.mean(1)) >= sh.CLEAR
        q = np.array([sh.spread(b[i], v[i]) for i in np.flatnonzero(ok)])
        s = sh.build_up(q[:, 0], q[:, 1], b[ok].mean(1) ** 2, v[ok].mean(1), outcome[ok], reps=500, seed=r)
        got.append("grows" if s["grows_low"] > 0 else "flat" if s["short_of_drift_high"] < 0 else "unclear")
    return [got.count(k) / reps for k in ("grows", "flat", "unclear")]


def drift(reps=400):
    print("Change between ten cycles. Share of made-up data sets called: grows / no build-up / unclear")
    names = ("nothing changes", "cycles differ, no build-up (SD 20%)", "drift, 8% per cycle", "drift, 15% per cycle")
    jobs = [(m, n, reps) for m in (6, 12) for n in names]
    with Pool() as pool:
        for (m, n, _), g in zip(jobs, pool.map(drift_one, jobs, 1)):
            print(f"  median effect {m:>2} standard errors: {n:38} " + " / ".join(f"{x:4.0%}" for x in g))


if __name__ == "__main__":
    {"curves": curves, "kept": kept, "drift": drift}[sys.argv[1]]()
