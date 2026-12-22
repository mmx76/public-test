"""Checks on made-up data only. Usage: python test_simulated.py"""
import numpy as np
import pandas as pd

import nhanes_data as nd
import run_nhanes as rn
import transfers as tr
import verify_bounds as vb

rng = np.random.default_rng(1)

# 1. exact walk against brute-force simulation, for the any-rate check
low5, high5, low10 = vb.any_rate_bounds(1500)
for p in (.05, .10, .20):
    ex = vb.summary(*vb.walk(p, low10, high5, 1500))
    s = np.cumsum(rng.random((4000, 1500)) < p, axis=1)
    n = np.arange(1, 1501)
    hit = (s >= high5[1:]) | (s <= low10[1:])
    N = np.where(hit.any(1), hit.argmax(1) + 1, 1500)
    up = np.take_along_axis(s >= high5[1:], (N - 1)[:, None], 1)[:, 0]
    assert abs(N.mean() - ex["mean"]) < 4 * N.std() / 63 and abs(up.mean() - ex["p_high"]) < .03, (p, N.mean(), ex)

# 2. two-step rule against simulation
for p in (.05, .10, .20):
    a, b = rng.binomial(20, p, 200000), rng.binomial(20, p, 200000)
    rej = (a >= 5) | (((a == 3) | (a == 4)) & (b >= 3))
    assert abs(rej.mean() - vb.clsi(p)[0]) < .005

# 3. unbiased two-sided test: exact level, and power lowest at 5%
for n in (40, 120, 211):
    assert abs(vb.umpu_power(n, .05) - .05) < 1e-9
    assert all(vb.umpu_power(n, q) >= .05 - 1e-9 for q in (.03, .045, .055, .08))
    assert vb.umpu_power(n, .10) <= vb.np_power(n, .10) + 1e-12

# 4. Korn-Graubard interval covers a known rate in clustered, weighted samples
cover, R = 0, 600
for _ in range(R):
    st, ps = np.repeat(np.arange(15), 80), np.tile(np.repeat([1, 2], 40), 15)
    rate = np.clip(.10 + rng.normal(0, .02, (15, 2)), 0, 1)
    y, w = rng.random(1200) < rate[st, ps - 1], rng.lognormal(0, .5, 1200)
    _, lo, hi, _ = tr.korn_graubard(y, w, st, ps)
    cover += lo <= .10 <= hi
print("Korn-Graubard coverage", cover / R)
assert cover / R > .93

# 5. the whole NHANES pipeline on made-up cycles: T1 unchanged, T2 shifted for half the analytes, T3 unchanged
def fake(shifted):
    d = pd.DataFrame(dict(SEQN=np.arange(2400), sex=np.repeat(["male", "female"], 1200), stratum=np.tile(np.arange(15), 160),
                          psu=rng.integers(1, 3, 2400), w=rng.lognormal(0, .5, 2400)))
    for j, c in enumerate(nd.ANALYTES.values()):
        d[c] = rng.normal(100 + (12 if shifted and j % 2 else 0), 10, 2400).round(1)
    return d
S = {"2013-2014": fake(0), "2015-2016": fake(0), "2017-2018": fake(1), "2021-2023": fake(1)}
t = rn.table(S)
print(t.groupby("transfer").total.describe()[["mean", "min", "max"]].round(3).to_string())
print(t.groupby(["transfer", "cls"]).size().unstack(fill_value=0).to_string())
print("H1", tr.median_need(t, "analyte", B=2000)); print("H2", tr.analyzer_change(t))
assert len(t) == 114 and t[t.transfer != "T2"].total.mean() < .06 and tr.analyzer_change(t)["result"] == "supported"
print("all checks passed")
