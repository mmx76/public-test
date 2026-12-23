"""Turns the output of study.py into the plan's verdicts and tables. Written by AI (Claude).
    python3 report.py verdicts D [N]     H1 to H3 with N local people (39 unless given; other sizes are secondary)
    python3 report.py tables D out       summary tables for every section 6 estimate that the runs cover"""
import json, sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
import study as T                               # sets the path to P-0008's code
import decide as X, panel as P, panels as Q

NAMES = dict(usual="ordinary flags", bonferroni="Bonferroni", bh="BH", shared="borrowed correlations", conformal="conformal", **{m: m for m in Q.MIDDLE})
METHODS = list(NAMES)


def draws(D, kind, fam, n):
    out = {}
    for f in sorted((D / f"run_{kind}_{fam}_{n}").glob("*.pkl"), key=lambda f: (f.stem.rsplit("_", 1)[0], int(f.stem.rsplit("_", 1)[1]))):
        out.setdefault(f.stem.rsplit("_", 1)[0], []).extend(T.load(f))
    return out


def everyone(D, fam, n):
    out = {}
    for f in sorted((D / f"everyone_{fam}_{n}").glob("*.pkl")):
        r = T.load(f); o = out.setdefault(f.stem.rsplit("_", 1)[0], dict(any_flag=0, seen=0, rates=[])); o["any_flag"] = o["any_flag"] + r["any_flag"]; o["seen"] = o["seen"] + r["seen"]; o["rates"] += r["rates"]
    return out


def first(v):
    """The step a method starts from: unchanged cutoffs."""
    return float(np.ravel(v)[0])


def site_rates(D, kind, fam, n):
    """Mean false alarm rate of every method at every site, with all steps for borrowed correlations and conformal."""
    if kind == "blood":
        return {s: {m: np.mean([r[m] for r in o["rates"]], 0) for m in METHODS + ["matched"]} for s, o in everyone(D, fam, n).items()}
    return {s: {m: np.mean([r["alarm"][m] for r in v], 0) for m in METHODS} | {"matched": np.mean([r["alarm"]["bonferroni"] for r in v], 0)} for s, v in draws(D, kind, fam, n).items()}


def site_catches(D, kind, fam, n, s=3.):
    return {k: {m: np.mean([np.ravel(r["catch"][s, m]) for r in v], 0) for m in METHODS} for k, v in draws(D, kind, fam, n).items()}


def fair_step(rates, m):
    """Position of the first step at which the method's false alarm rate, averaged over sites, is at most 5%."""
    v = np.mean([r[m] for r in rates.values()], 0); ok = v <= P.ALPHA
    assert ok.any(), f"{m}: no step reaches 5%"
    return int(np.argmax(ok)), float(np.ravel(v)[0])


def h1(D, fam, n):
    S, E = T.load(D / f"sites_blood_{fam}.pkl"), everyone(D, fam, n); x, w, st, un = [], [], [], []
    for r, e in E.items():
        x.append(e["any_flag"] / e["seen"]); w.append(S[r]["w"]); st += [(r, a) for a in S[r]["design"][:, 0]]; un += list(S[r]["design"][:, 1])
    est, lo, hi = X.cluster_mean(np.concatenate(x), np.concatenate(w), st, un)
    return dict(estimate=est, interval=[lo, hi], verdict=X.verdict(lo, hi, .5), by_round={r: float(np.average(a, weights=b)) for r, a, b in zip(E, x, w)})


def _rep(a):
    m, zs, cuts, ws, idx, n = a
    return Q.borrowed_minus_learned(zs, cuts, [w * m[i] for w, i in zip(ws, idx)], n=n, draws=1000, seed=1).mean()


def h2(D, fam, n, reps=1000):
    out = {}
    for kind in ("blood", "brain"):
        rate, got, S = site_rates(D, kind, fam, n), site_catches(D, kind, fam, n), T.load(D / f"sites_{kind}_{fam}.pkl")
        (a, ra), (b, rb) = fair_step(rate, "shared"), fair_step(rate, "conformal"); d = {s: float(g["shared"][a] - g["conformal"][b]) for s, g in got.items()}
        r = dict(raise_borrowed=float(T.STEPS[a] - 1), raise_conformal=float(T.STEPS[b] - 1), false_alarms_borrowed=ra, false_alarms_conformal=rb,
                 caught_borrowed=float(np.mean([g["shared"][a] for g in got.values()])), caught_conformal=float(np.mean([g["conformal"][b] for g in got.values()])), by_site=d,
                 unadjusted_difference=float(np.mean([g["shared"][0] - g["conformal"][0] for g in got.values()])))
        if kind == "blood":
            R = list(got); zs, ws = [S[s]["z"] for s in R], [S[s]["w"] for s in R]; cuts = [float(P.z_of(np.float64(S[s]["cut"]["c"]))) for s in R]
            keys = [(s, *k) for s in R for k in sorted({tuple(q) for q in S[s]["design"]})]; pos = {k: i for i, k in enumerate(keys)}
            idx = [np.array([pos[(s, *q)] for q in S[s]["design"]]) for s in R]; one = _rep((np.ones(len(keys)), zs, cuts, ws, idx, n))
            jobs = []; X.survey_interval(lambda m: jobs.append(m.copy()) or 0., [f"{k[0]}|{k[1]}" for k in keys], [k[2] for k in keys], reps=reps)
            with Pool(4) as pool: v = np.array(pool.map(_rep, [(m, zs, cuts, ws, idx, n) for m in jobs], chunksize=10))
            est = np.mean(list(d.values())); r.update(estimate=float(est), interval=[float(q) for q in est + np.quantile(v, [.025, .975]) - one], everyone_adjusted=float(one))
        else:
            real = {str(k): v for k, v in S.items()}
            est, lo, hi = X.group_mean(list(d.values()), [real[s]["group"] for s in d]); r.update(estimate=float(est), interval=[float(lo), float(hi)], groups=len({real[s]["group"] for s in d}))
        out[kind] = r
    out["verdict"] = X.h2(out["blood"]["interval"], out["brain"]["interval"])
    out["recommended"] = max(out["blood"]["false_alarms_borrowed"], out["brain"]["false_alarms_borrowed"]) <= .1
    return out


def _effective(a):
    return P.effective_tests(a, draws=400_000)


def h3_panels(D, fam):
    f = D / f"h3_panels_{fam}.pkl"
    if f.exists(): return T.load(f)
    S = T.load(D / f"sites_brain_{fam}.pkl"); C = np.mean(list({s["part"]: s["C"] for s in S.values()}.values()), 0)
    sets = sum(Q.related_sets(C, 6), [])
    with Pool(4) as pool: me = np.array(pool.map(_effective, [C[np.ix_(k, k)] for k in sets], chunksize=8)) / 6
    o = np.argsort(me, kind="stable"); q = len(C) // 4; out = dict(related=[sets[i] for i in o[:q]], unrelated=[sets[i] for i in o[-q:]], share_related=me[o[:q]], share_unrelated=me[o[-q:]])
    T.save(out, f); return out


def h3(D, fam, n, reps=1000):
    S, K = T.load(D / f"sites_brain_{fam}.pkl"), h3_panels(D, fam); z = np.concatenate([s["z"] for s in S.values()]); g = np.concatenate([[s["group"]] * s["n"] for s in S.values()])
    est, lo, hi = Q.h3(z, g, K["related"], K["unrelated"], reps=reps, n=n); e = Q.edge(z, K["related"] + K["unrelated"], n=n); q = len(K["related"])
    return dict(estimate=float(est), interval=[float(lo), float(hi)], verdict=X.verdict(lo, hi, 0), people=len(z), groups=len(set(g)), edge_related=float(e[:q].mean()), edge_unrelated=float(e[q:].mean()),
                share_related=[float(v) for v in (K["share_related"].min(), K["share_related"].max())], share_unrelated=[float(v) for v in (K["share_unrelated"].min(), K["share_unrelated"].max())],
                distinct=[len({tuple(k) for k in K[a]}) for a in ("related", "unrelated")])


def verdicts(D, n=39, fam="BCT"):
    out = {}
    for name, f in (("H1", h1), ("H2", h2), ("H3", h3)):
        out[name] = f(D, fam, n); print(name, json.dumps(out[name], default=float), flush=True)
    (D / f"verdicts_{fam}_{n}.json").write_text(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    if sys.argv[1] == "verdicts":
        verdicts(Path(sys.argv[2]), *[int(a) if a.isdigit() else a for a in sys.argv[3:]])
