"""Checks on tiny made-up inputs. Run: python3 test_code.py (a few seconds)."""
import numpy as np
import pandas as pd
import analyse as A
import nhanes as N
import updating as U
from made_up import CASES, table


def slow(rule, v, sick, found, start, returned, chosen):
    """One stream, written the plain way."""
    limit, kept = start, []
    for a in range(0, len(v), U.BLOCK):
        new = []
        for i in range(a, min(a + U.BLOCK, len(v))):
            flag = v[i] > limit
            keep = True
            if rule == "truth" and sick[i]: keep = False
            if rule == "unflagged" and flag: keep = False
            if rule.startswith("follow-up"):
                if flag and not returned[i]: keep = False
                elif (flag or (rule.endswith("random") and chosen[i])) and found[i]: keep = False
            if keep: new.append(v[i])
        kept += new
        k = int(np.ceil((1 - U.ALPHA) * (len(kept) + 1) - 1e-9))
        if rule != "never" and k <= len(kept): limit = sorted(kept)[k - 1]
    return limit


rng = np.random.default_rng(3)
S, P = 30, 400
v = rng.normal(size=(S, P)); sick = rng.random((S, P)) < .2; v = v + 2 * sick
found = sick & (rng.random((S, P)) < .7); ret = rng.random((S, P)) < .7; cho = rng.random((S, P)) < .05
for r in U.RULES:
    got = U.run(r, v, sick, found, 1.5, ret, cho, (P,))[P][0]
    assert np.allclose(got, [slow(r, v[i], sick[i], found[i], 1.5, ret[i], cho[i]) for i in range(S)]), r

at = U.run("follow-up", v, sick, found, 1.5, None, cho, (100, P))
assert (at[100][1] < at[P][1]).all()   # tests are counted up to each checkpoint

# weighted limit and shares against plain counting
x, w = rng.normal(size=500), rng.random(500)
L = U.weighted_limit(x, w)
assert w[x > L].sum() / w.sum() <= U.ALPHA < w[x >= L].sum() / w.sum()
assert np.allclose(U.flagged_share(np.array([L, 0.]), x, w), [w[x > c].sum() / w.sum() for c in (L, 0.)])
# ties: people exactly on the limit are not flagged
assert U.flagged_share(np.array([1.]), np.array([0., 1., 1., 2.]), np.ones(4))[0] == .25

# the bootstrap keeps each stratum's total number of units and is right on average
t = table(rng, **CASES["iron-like, first test strong"])
b = np.mean([A.survey_weights(t, rng) for _ in range(400)], 0)
assert abs((b / t["weight"]).mean() - 1) < .05

assert [A.verdict(*z, .2) for z in ((.3, .5), (.05, .1), (.1, .3))] == ["supported", "contradicted", "inconclusive"]

# knowing everyone's truth gives the right rate, and in a survey with no disease nothing is lost
e = A.one_estimate(t, t["weight"], rng, 500)
assert abs(e["truth", 1000]["well"] - .025) < .004, e["truth", 1000]
r = A.analyse(table(rng, share=.005), 1, draws=20, streams=20)
assert r["H1"] != "supported" and r["H2"] == "untestable"

# NHANES rules, on rows worked out by hand
base = dict(RIDAGEYR=40., RIDEXPRG=np.nan, RIAGENDR=2., SDMVSTRA=1., SDMVPSU=1.)
d = pd.DataFrame([{**base, "DIQ010": q, "DIQ050": 2., "DID070": np.nan, "LBXGH": h, "LBXGLU": g, "LBXGLT": o, "WTSOG2YR": 1.}
                  for q, h, g, o in ((2, 5.4, 95, 100), (2, 6.0, 126, 150), (3, 6.1, 110, 200), (1, 8., 200, 300), (2, 6.6, 100, 120), (2, 5., np.nan, 90))])
p = N.people(d, "E", "diabetes")
assert p["sick"].tolist() == [False, True, True, False] and p["found"].tolist() == [False, True, False, False]
assert N.people(d, "E", "diabetes", a1c_counts=True)["sick"].tolist() == [False, True, True, True]
one = d.iloc[[0]].assign(LBXGLU=125.)
assert [bool(N.people(one, k, "diabetes")["found"].iloc[0]) for k in "DEI"] == [True, False, False]   # 125 is 126.1 on the next machine
assert len(N.people(one.assign(WTSOG2YR=5.4e-79), "E", "diabetes")) == 0
d = pd.DataFrame([{**base, "RIAGENDR": s, "RIDAGEYR": a, "RIDEXPRG": pr, "LBXHGB": 12., "LBXFER": f, "WTMEC2YR": 1.}
                  for s, a, pr, f in ((2, 30, 2, 10), (2, 30, 1, 10), (1, 30, 2, 10), (2, 50, 2, 10), (2, 49, 2, 40), (2, 25, 2, 14.9))])
assert N.people(d, "F", "iron")["sick"].tolist() == [True, False, True]
assert N.people(d, "E", "iron")["sick"].tolist() == [True, False, False]   # 14.9 on the older machine is 16.2 on the E170
p = N.people(d, "F", "iron", sick_below=41)
assert p["sick"].all() and p["found"].tolist() == [True, False, True]
z = N.table([("D", d)], [("F", d)], "iron")
assert np.all(np.abs(z["value"] + 12) <= .05) and z["period"].tolist() == [0] * 3 + [1] * 3
print("all checks passed")
