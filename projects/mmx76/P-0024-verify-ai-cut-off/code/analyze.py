"""The pre-registered analysis. Usage: python analyze.py MDF.csv results_dir   (run only after the plan is merged)"""
import json
import pathlib
import sys

import numpy as np
import pandas as pd

import checks
import load
import replay as R

P0, P1, CAP, LAG, WIDE, LINE = .10, .20, 300, 300, 2.75, .10
ORDERS = 20           # people seen on the same day are put in random order, this many times
SEED = 20261224


def wrong(call, truth):
    "share of runs that end in the wrong call: short when the promise holds, close when it is clearly broken"
    return (call == (1 if truth == P0 else -1)).astype(float)


def jitter(s, rng):
    "the scores as ranks, with people who share a score put in random order"
    s = np.asarray(s, float); r = np.empty(len(s)); r[np.lexsort((rng.random(len(s)), s))] = np.arange(len(s)); return r


def interval(y):
    m, se = y.mean(), R.long_run_se(y, LAG)
    return dict(estimate=m, low=max(m - WIDE * se, 0), high=m + WIDE * se)


def main_test(date, scores, orders=ORDERS, seed=SEED, shuffle=False):
    """Wrong calls and people with TB used, for each check, averaged over versions, both cut-offs and the orders within a day.

    A run with no call after CAP people with TB is not a wrong call. Also: wrong calls at each cut-off, and the share with no call.
    """
    n, c = checks.fixed(P0, P1); sizes, b, _ = checks.looks(P0, P1)
    kinds = {"one by one": lambda x: R.replay(x, P0, P1, CAP), "four looks": lambda x: R.replay_looks(x, b, sizes, CAP),
             "fixed": lambda x: R.replay_looks(x, [(c, c - 1)], [n], CAP)}
    W, N, at, none, rng = {k: [] for k in kinds}, {k: [] for k in kinds}, {P0: [], P1: []}, [], np.random.default_rng(seed)
    for _ in range(orders):
        o = rng.permutation(len(date)) if shuffle else R.day_order(date, rng)
        for s in scores.values():
            s = jitter(s, rng)[o]
            for truth in (P0, P1):
                x = R.cut_off(s, truth)
                for k, f in kinds.items():
                    call, used = f(x); W[k].append(wrong(call, truth)); N[k].append(used)
                    if k == "one by one": none.append((call == 0).mean()); at[truth].append(W[k][-1])
    return {k: np.mean(v, 0) for k, v in W.items()}, {k: np.mean(v, 0) for k, v in N.items()}, {k: np.mean(v, 0) for k, v in at.items()}, float(np.mean(none))


def verdict(i):
    return "supported" if i["high"] < LINE else "contradicted" if i["low"] > LINE else "inconclusive"


def size_table(date, scores, truths=(.05, .10, .15, .20, .30), orders=ORDERS):
    "one by one, for cut-offs with a known share missed: how runs end and how many people with TB they use"
    rng, rows = np.random.default_rng(SEED + 1), []
    for t in truths:
        calls, used = [], []
        for _ in range(orders):
            o = R.day_order(date, rng)
            for s in scores.values():
                a, u = R.replay(R.cut_off(jitter(s, rng)[o], t), P0, P1, CAP); calls.append(a); used.append(u)
        calls, used = np.concatenate(calls), np.concatenate(used)
        exact = checks.summary(*checks.one_by_one(t, P0, P1))
        rows.append(dict(missed=t, short=(calls == 1).mean(), close=(calls == -1).mean(), no_call=(calls == 0).mean(), mean=used.mean(),
                         median=np.median(used), p90=np.quantile(used, .9), calculated_short=exact["short"], calculated_mean=exact["mean"]))
    return pd.DataFrame(rows)


def people_and_days(d, names, truths=(P0, P1), orders=ORDERS):
    "everyone who has to be tested, and the days that pass, until the bet on people with TB ends (medians)"
    rng, rows = np.random.default_rng(SEED + 2), []
    for t in truths:
        for v in names:
            people, days = [], []
            for _ in range(orders):
                e = d.iloc[R.day_order(d.date, rng)]; at = np.flatnonzero(e.tb.to_numpy() == 1); day = e.date.to_numpy()
                call, used = R.replay(R.cut_off(jitter(e[v].to_numpy()[at], rng), t), P0, P1, CAP)
                s = np.arange(len(call)); end = at[s + used - 1]; first = np.where(s == 0, 0, at[s - 1] + 1)
                people.append(end - first + 1); days.append((day[end] - day[first]) / np.timedelta64(1, "D"))
            rows.append(dict(ai=v, missed=t, people=np.median(people), days=np.median(days)))
    return pd.DataFrame(rows)


def by_quarter(d, names):
    "share of people with TB missed in each quarter at the cut-off that misses 10% overall"
    t = d[d.tb == 1]; q = t.date.dt.to_period("Q").astype(str); rng = np.random.default_rng(SEED + 5)
    return pd.DataFrame({v: pd.Series(R.cut_off(jitter(t[v], rng), P0), index=t.index).groupby(q).mean() for v in names}).assign(n=q.value_counts())


def false_alarms(d, names, p0=.30, p1=.40, cap=600, orders=ORDERS):
    "the second promise, among people without TB: at most 30% flagged"
    t = d[d.tb == 0]; rng, rows = np.random.default_rng(SEED + 3), []
    for truth in (p0, p1):
        for v in names:
            r = [R.replay(R.cut_off(-jitter(t[v], rng)[R.day_order(t.date, rng)], truth), p0, p1, cap) for _ in range(orders)]   # the highest scores are flagged
            call, used = np.concatenate([c for c, _ in r]), np.concatenate([u for _, u in r])
            rows.append(dict(ai=v, flagged=truth, short=(call == 1).mean(), close=(call == -1).mean(), no_call=(call == 0).mean(), mean=used.mean()))
    return pd.DataFrame(rows)


def update(d, pairs=(("CAD4TB 6", "CAD4TB 7"), ("qXR 2", "qXR 3")), orders=ORDERS):
    "worked example: the old version's cut-off, which missed 10%, kept after a software update"
    t, n0, rng, rows = d[d.tb == 1], d[d.tb == 0], np.random.default_rng(SEED + 4), []
    for old, new in pairs:
        cut = np.sort(t[old].to_numpy(float))[round(P0 * len(t))]; x = (t[new].to_numpy(float) < cut).astype(int)
        r = [R.replay(x[R.day_order(t.date, rng)], P0, P1, CAP) for _ in range(orders)]
        call, used = np.concatenate([c for c, _ in r]), np.concatenate([u for _, u in r])
        rows.append(dict(kept_from=old, used_on=new, cut_off=cut, missed=x.mean(), flagged_without_tb_before=(n0[old] >= cut).mean(),
                         flagged_without_tb_after=(n0[new] >= cut).mean(), short=(call == 1).mean(), close=(call == -1).mean(), mean=used.mean()))
    return pd.DataFrame(rows)


def run(d, out, first=None, orders=ORDERS):
    "d has one record per person; first is the same with the earliest record kept where a person's records differ"
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True); names = list(load.AI.values())
    t = d[d.tb == 1]; scores = {v: t[v].to_numpy() for v in names}
    W, N, at, none = main_test(t.date, scores, orders); RW, RN, _, _ = main_test(t.date, scores, orders, SEED + 9, shuffle=True)
    main = {k: interval(W[k]) for k in W}; main["one by one"]["verdict"] = verdict(main["one by one"])
    gap = W["one by one"] - W["fixed"]; m, w = gap.mean(), WIDE * R.long_run_se(gap, LAG)
    again = {v: interval(main_test(t.date, {v: scores[v]}, orders)[0]["one by one"]) for v in names}
    if first is not None:
        f = first[first.tb == 1]; again["earliest record kept"] = interval(main_test(f.date, {v: f[v].to_numpy() for v in names}, orders)[0]["one by one"])
    res = dict(wrong_calls=main, wrong_calls_at_each_cut_off={f"{k:.0%} missed": interval(v) for k, v in at.items()}, repeats_of_h1=again,
               wrong_calls_random_order={k: v.mean() for k, v in RW.items()}, no_call=none, one_by_one_minus_fixed=dict(estimate=m, low=m - w, high=m + w),
               patients_with_tb={k: interval(v) for k, v in N.items()}, patients_random_order={k: v.mean() for k, v in RN.items()})
    (out / "main.json").write_text(json.dumps(res, indent=1, default=float))
    for name, f in dict(sizes=size_table(t.date, scores, orders=orders), people=people_and_days(d, names, orders=orders),
                        quarters=by_quarter(d, names).rename_axis("quarter").reset_index(), false_alarms=false_alarms(d, names, orders=orders),
                        update=update(d, orders=orders)).items():
        f.to_csv(out / f"{name}.tsv", sep="\t", index=False, float_format="%.4g")
    return res


if __name__ == "__main__":
    data, log = load.load(sys.argv[1]); print(json.dumps(log, indent=1))
    print(json.dumps(run(data, sys.argv[2], load.load(sys.argv[1], "first")[0]), indent=1, default=float))
