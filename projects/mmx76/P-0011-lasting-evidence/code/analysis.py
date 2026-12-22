"""The registered analysis. Written by AI (Claude). See PREREGISTRATION.md, sections 5 to 7."""
import numpy as np
import shift as sh
from nhanes import CYCLES, EARLIER, LATER, EXPOSURES, OUTCOMES, OWN, pair

HALF, QUARTER, MIN_OUTCOMES = .50, .25, 5


def changes(d):
    """Old study, new study. Each change alters one thing and keeps the rest."""
    age, sex = (d["x"][:, d["names"].index(v)] for v in OWN)
    full = d["names"][1:]
    return {
        "time": (dict(cycles=EARLIER, use=OWN), dict(cycles=LATER, use=OWN)),
        "age group": (dict(who=age < 60, use=OWN), dict(who=age >= 60, use=OWN)),
        "sex": (dict(who=sex == 0, use=["age"]), dict(who=sex == 1, use=["age"])),
        "adjustment": (dict(use=OWN), dict(use=full)),
    }


def measure(table):
    """One row per pair and change, and one per pair for the ten cycles."""
    rows, series = [], []
    for y in OUTCOMES:
        for x in EXPOSURES:
            d = pair(table, y, x)
            for name, (old, new) in changes(d).items():
                t, V = sh.two(d, old, new)
                rows.append(dict(outcome=y, exposure=x, change=name, old=t[0], new=t[1], var_old=V[0, 0],
                                 var_new=V[1, 1], cov=V[0, 1], z_old=t[0] / V[0, 0] ** .5, z_new=t[1] / V[1, 1] ** .5))
            b, inf = zip(*(sh.effect(d, cycles=[c], use=OWN) for c in CYCLES))
            v = np.diag(sh.covariance(d, inf))
            B, i = sh.effect(d, use=OWN)
            near, far = sh.spread(np.array(b), v)
            series.append(dict(outcome=y, exposure=x, all=B, var_all=sh.covariance(d, [i])[0, 0], near=near, far=far,
                               **{f"b{c}": e for c, e in zip(CYCLES, b)}, **{f"v{c}": e for c, e in zip(CYCLES, v)},
                               **{f"df{c}": sh.freedom(d, d["cycle"] == c) for c in CYCLES}))
    return rows, series


def by_change(rows, change, exposure=None, swap=False, limit=sh.CLEAR):
    a, b = ("new", "old") if swap else ("old", "new")
    r = [q for q in rows if q["change"] == change and (exposure is None or q["exposure"] == exposure)
         and abs(q[a]) >= limit * q["var_" + a] ** .5]
    if len({q["outcome"] for q in r}) < MIN_OUTCOMES:
        return None
    theta = [[q[a], q[b]] for q in r]
    V = [[[q["var_" + a], q["cov"]], [q["cov"], q["var_" + b]]] for q in r]
    return sh.summarise(theta, V, [q["outcome"] for q in r])


def build_up(series, limit=sh.CLEAR):
    r = [q for q in series if abs(q["all"]) >= limit * q["var_all"] ** .5]
    if len({q["outcome"] for q in r}) < MIN_OUTCOMES:
        return None
    return dict(pairs=len(r), **sh.build_up([q["near"] for q in r], [q["far"] for q in r],
                                            np.array([q["all"] ** 2 for q in r]), [np.mean([q[f"v{c}"] for c in CYCLES]) for q in r],
                                            [q["outcome"] for q in r]))


def side(s):
    if s is None:
        return "untestable"
    return "at least half" if s["kept_low"] >= HALF else "under half" if s["kept_high"] < HALF else "unclear"


def decide(rows, series):
    by = {c: by_change(rows, c) for c in ("time", "age group", "sex", "adjustment")}
    word = {"untestable": "untestable", "unclear": "inconclusive"}
    out = {"H1 time": word.get(side(by["time"])) or ("supported" if side(by["time"]) == "at least half" else "contradicted")}
    for h, c in (("H2 age group", "age group"), ("H3 adjustment", "adjustment")):
        out[h] = word.get(side(by[c])) or ("supported" if side(by[c]) == "under half" else "contradicted")
    g = build_up(series)
    out["H4 build-up"] = "untestable" if g is None else "supported" if g["grows_low"] > 0 else \
        "contradicted" if g["short_of_drift_high"] < 0 else "inconclusive"
    tested = [s for s in by.values() if s]
    out["old evidence is not worth carrying here"] = bool(tested) and all(s["kept_high"] < QUARTER for s in tested)
    return out, by, g


def example(series, shares=(0, .25, .5, 1)):
    """What a team in 2009-2010 would have concluded about "no effect now": share of pairs whose evidence reaches 20.
    shares: allowance as a share of the average earlier estimate."""
    hit = {"this study alone": [], **{f"allowance {s:.0%}": [] for s in shares}, "largest allowance, share of effect": []}
    grid = np.linspace(0, 2, 201)
    for q in series:
        b, s = np.array([q[f"b{c}"] for c in CYCLES[:6]]), np.array([q[f"v{c}"] for c in CYCLES[:6]]) ** .5
        df = np.array([q[f"df{c}"] for c in CYCLES[:6]])
        now, old = sh.curve(b[5], 0, s[5], df[5]), abs(b[:5].mean())
        E = np.array([now * np.prod(sh.worst(b[:5], g * old, s[:5], df[:5])) for g in grid])
        hit["this study alone"].append(now >= 20)
        for k in shares:
            hit[f"allowance {k:.0%}"].append(E[np.argmin(abs(grid - k))] >= 20)
        hit["largest allowance, share of effect"].append(grid[E >= 20].max() if (E >= 20).any() else np.nan)
    return hit
