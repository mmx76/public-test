"""Every results table of the plan from run.py's and which_part.py's output. Usage: python3 tables.py data_folder out_folder part_folder tables_folder
Averages and intervals as in report.py. Rates are in percent. None of the tables has a row for a person."""
import glob, os, sys
from multiprocessing import Pool
import numpy as np, pandas as pd
from report import *
root, out, part, tab = sys.argv[1:5]; os.makedirs(tab, exist_ok=True)
TYPE = {"thickness": [m for m in MAIN if m[:3] == "CT_"], "area": [m for m in MAIN if m[:3] == "SA_"], "volume": [m for m in MAIN if m[:3] == "GV_"]}
CN = {**NAMES, "no chart": "no chart", "openbhb 10%": "OpenBHB, a tenth", "openbhb 25%": "OpenBHB, a quarter", "openbhb 50%": "OpenBHB, half", "openbhb BCT": "OpenBHB, Box-Cox t", "2022 original": "2022 charts, original release"}
def save(rows, name): d = pd.DataFrame(rows); d.to_csv(f"{tab}/{name}.csv", index=False, float_format="%.4g"); print(name, len(d)); return d
have = lambda p: bool(glob.glob(f"{out}/{p}*.csv"))
def ci(v, scale=100, f=lambda x: x): m, lo, hi, n = interval(v); return dict(estimate=scale * f(m), low=scale * f(lo), high=scale * f(hi), cohorts=n)
exp = lambda v: ci(v, 1, np.exp)
def curve(prefix, name, runs_methods):                           # rates over a set of runs
    t = load(out, prefix); rows = []
    for run in t.run.unique():
        for c, m in runs_methods:
            r = rate(t, run, c, m)
            if len(r): q = t[(t.run == run) & (t.effect == "null")]; rows.append(dict(run=run, people=int(q.people.median()), gap=q.groupby("site").gap.first().mean(), chart=CN[c], method=LABEL[m], **ci(r)))
    return save(rows, name)
ALLM = [(c, m) for c in NAMES for m in ("centile|rank", "z|plain", "centile|plain", "chart|none", "chart|lin", "chart|spl", "centile|lin", "centile|spl", "crank|lin", "crank|spl", "z|lin", "z|spl")] + [("no chart", "none|lin"), ("no chart", "none|spl")]
def scored(prefix, charts, measures, keep=None):                 # H1 to H3 again for another chart, sample or measure
    t = load(out, prefix); t["run"] = t.run.str.split(" | ", regex=False).str[-1]; rows = []
    for c in charts:
        for run in ("groups", "outcome"):
            for m in ("centile|rank", "z|plain", "chart|none", "chart|spl"): rows.append(dict(chart=CN[c], what=f"{run}: false positives, {LABEL[m]}", **ci(rate(t, run, c, m, measures=measures))))
        for a, l in (("none|lin", "line"), ("none|spl", "spline")): rows.append(dict(chart=CN[c], what=f"small studies: chart alone, error ratio against a {l}", **exp(log_ratio(t, SMALL, c, "chart|none", a, measures))))
    return rows
def main():
    T = pd.concat([load(out, "groups."), load(out, "outcome."), load(out, "small_")]); v = verdicts(T); v.to_csv(f"{tab}/verdicts.csv", index=False, float_format="%.4g")
    rows = []                                                        # all methods: false positives, effects found, H3's ratio
    for (c, m), _ in T.groupby(["chart", "method"], sort=False):
        if m.startswith("check"): continue
        for k, ms in {"all 101": MAIN, **TYPE, "global (3)": GLOBAL3}.items():
            r = dict(chart=CN[c], method=LABEL[m], measures=k)
            for run in ("groups", "outcome", "small 15", "small 25", "small 50"): q = ci(rate(T, run, c, m, measures=ms)); r |= {f"{run}: false positives": q["estimate"], f"{run}: low": q["low"], f"{run}: high": q["high"]}
            for run in ("groups", "small 15", "small 25", "small 50"):
                for e in ("everyone", "a few"): r[f"{run}: found, {e}"] = ci(rate(T, run, c, m, e, ms))["estimate"]
            for a, l in (("none|lin", "line"), ("none|spl", "spline")):
                if m.split("|")[0] in ("chart", "z", "none", "z_raw", "z_pen") and "robust" not in m: q = exp(log_ratio(T, SMALL, c, m, a, ms)); r |= {f"error ratio against a {l}": q["estimate"], f"ratio {l}: low": q["low"], f"ratio {l}: high": q["high"]}
            rows.append(r)
    save(rows, "all-methods")
    rows = []                                                        # by site
    for run in ("groups", "outcome"):
        q = T[(T.run == run) & (T.effect == "null") & T.method.isin(["centile|rank", "z|plain", "chart|none", "chart|lin", "chart|spl", "none|lin", "none|spl"])]
        for k, ms in {"all 101": MAIN, **TYPE}.items():
            for (co, s, c, m), g in q[q.measure.isin(ms)].groupby(["cohort", "site", "chart", "method"], sort=False): rows.append(dict(cohort=co, site=s, test=run, people=g.people.iloc[0], chart=CN[c], method=LABEL[m], measures=k, false_positives=100 * g.rejected.mean()))
    save(rows, "false-positives-by-site"); rows = []
    for c in NAMES:
        for n in SMALL:
            for a, l in (("none|lin", "line"), ("none|spl", "spline")):
                for (co, s), x in log_ratio(T, [n], c, "chart|none", a, combine=False).items(): rows.append(dict(cohort=co, site=s, chart=NAMES[c], per_group=int(n.split()[1]), against=l, error_ratio=np.exp(x)))
    save(rows, "error-ratio-by-site"); rows = []
    for d in sorted(T.cohort.unique()):                              # each cohort left out, and the two the 2022 regional charts haven't seen
        x = verdicts(T, (d,)); x.insert(0, "left_out", d); rows.append(x)
    pd.concat(rows).to_csv(f"{tab}/leave-one-cohort-out.csv", index=False, float_format="%.4g")
    rows = []                                                        # H3's ratio in raw SDs, and by type of measure
    for c in NAMES:
        for a, l in (("none|lin", "line"), ("none|spl", "spline")): rows.append(dict(chart=NAMES[c], against=l, what="all 101, raw SDs", **exp(log_ratio(T, SMALL, c, "chart|none", a, raw=True)))); rows += [dict(chart=NAMES[c], against=l, what=k, **exp(log_ratio(T, SMALL, c, "chart|none", a, ms))) for k, ms in {"all 101": MAIN, **TYPE, "global (3)": GLOBAL3}.items()] + [dict(chart=NAMES[c], against=l, what=f"{n.split()[1]} per group", **exp(log_ratio(T, [n], c, "chart|none", a))) for n in SMALL]
    save(rows, "error-ratio-sensitivity"); rows = []
    for run in ("groups", "outcome"):                                # the worst region and the worst 5% of regions (added: not in the plan)
        for c, m in [(c, m) for c in NAMES for m in ("centile|rank", "z|plain", "chart|none", "chart|spl")] + [("no chart", "none|lin"), ("no chart", "none|spl")]:
            q = T[(T.run == run) & (T.effect == "null") & (T.chart == c) & (T.method == m) & T.measure.isin(MAIN)]; w = q.groupby(["measure", "cohort"]).rejected.mean().groupby("measure").mean().sort_values(); rows.append(dict(test=run, chart=CN[c], method=LABEL[m], average=100 * w.mean(), median=100 * w.median(), worst_5_of_101=100 * w.iloc[-5:].mean(), worst=100 * w.iloc[-1], worst_measure=w.index[-1], measures_above_7_5=int((w > LINE).sum())))
    save(rows, "worst-regions"); rows = []
    for run in ("groups", "outcome"):                                # section 7: spread, and checking the chart first
        for c in NAMES:
            p, r1, r2 = (T[(T.run == run) & (T.chart == c) & (T.method == f"check: {k}") & T.measure.isin(MAIN)].groupby(["cohort", "site"]).rejected.mean() for k in ("share passing", "passing and rejected", "passing and rejected, z")); g = lambda s: s.groupby("cohort").mean()
            rows += [dict(test=run, chart=NAMES[c], what="share of studies and measures that pass the check", **ci(g(p))), dict(test=run, chart=NAMES[c], what="centiles, false positives where the check passed", **ci(g(r1 / p))), dict(test=run, chart=NAMES[c], what="z-scores, false positives where the check passed", **ci(g(r2 / p)))]
    save(rows, "checking-the-chart-first")
def sizes():
    for p, n in (("groups_n", "size-and-age-gap"), ("outcome_n", "outcome-by-size"), ("sex_n", "groups-that-differ-in-sex"), ("narrower", "ages-half-as-spread-out")):
        if have(p): curve(p, n, ALLM)
def small():
    t = load(out, "curve"); rows = []; wide = ["NKI", "DLBS"]          # H3's ratio by size, over all, narrow and wide ages
    for run in t.run.unique():
        n = int(run.split()[1]); w = "ages 23 to 59 only" if "ages" in run else None
        for lab, keep in ((w, None),) if w else (("all sites", None), ("wide ages (NKI, DLBS)", wide), ("narrower ages (the other six cohorts)", [c for c in t.cohort.unique() if c not in wide])):
            q = t if keep is None else t[t.cohort.isin(keep)]
            for c in NAMES:
                r = {l: log_ratio(q, [run], c, "chart|none", a) for a, l in (("none|lin", "line"), ("none|spl", "spline"))}
                if len(r["line"]): rows.append(dict(ages=lab, per_group=n, chart=NAMES[c], cohorts=len(r["line"])) | {f"against_{l}{s}": e for l, x in r.items() for s, e in zip(("", "_low", "_high"), (lambda i: np.exp(i[:3]))(interval(x)))} | dict(false_positives_chart_alone=100 * rate(q, run, c, "chart|none").mean(), false_positives_line=100 * rate(q, run, "no chart", "none|lin").mean()))
    save(rows, "error-ratio-by-size"); t = load(out, "mismatch"); rows = []
    for run in t.run.unique():
        for c, m in [(c, m) for c in NAMES for m in ("z|plain", "chart|none", "chart|lin", "chart|spl", "z|lin", "z|spl")] + [("no chart", "none|lin"), ("no chart", "none|spl")]:
            q = t[(t.run == run) & (t.chart == c) & (t.method == m) & (t.effect == "null") & t.measure.isin(MAIN)]; e = q.groupby(["cohort", "site"]).sq_error.mean().groupby("cohort").mean(); rows.append(dict(age_gap_sd=run.split("gap")[1], cohorts=len(e), chart=CN[c], method=LABEL[m], typical_error_sd=np.sqrt(e.mean()), false_positives=100 * rate(t, run, c, m).mean()))
    save(rows, "badly-matched-controls")
def other():
    save(scored("chart_size", ["openbhb 10%", "openbhb 25%", "openbhb 50%", "openbhb"], MAIN), "chart-size")
    if have("BCT"): save(scored("BCT", ["openbhb BCT"], MAIN), "box-cox-t-chart")
    if have("original"): save(scored("original", ["2022 original"], TYPE["volume"]), "original-2022-release-volume")
    if have("global"): save([r | dict(measure=m) for m in GLOBAL4 for r in scored("global", ["2022"], [m])], "global-volumes-2022")
def ages():
    rows = []
    for a in [a for a in ("under_23", "23_to_59", "60_or_older") if have(a)]: rows += [dict(ages=a.replace("_", " "), **r) for r in scored(a, list(NAMES), MAIN)]
    if rows: save(rows, "by-age")
def parts():
    fs = glob.glob(f"{part}/*.csv")
    if fs:
        p = pd.concat([pd.read_csv(f, dtype={"truth": str}) for f in fs]); p["cohort"] = p.site.map(COHORT); g = p.groupby(["truth", "kind", "wrong", "method", "cohort", "site"], sort=False).rejected.mean().groupby(["truth", "kind", "wrong", "method", "cohort"], sort=False).mean().groupby(["truth", "kind", "wrong", "method"], sort=False).mean(); save([dict(people_follow=CN[a], test=b, wrong_part=c, method=LABEL[m], false_positives=100 * x) for (a, b, c, m), x in g.items()], "which-part-is-wrong")
if __name__ == "__main__":
    with Pool(4) as p: [q.get() for q in [p.apply_async(f) for f in (main, other, ages, small, sizes, parts)]]
