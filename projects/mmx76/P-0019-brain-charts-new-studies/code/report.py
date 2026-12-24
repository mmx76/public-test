"""The plan's averages, intervals and verdicts from run.py's output. Usage: python3 report.py out_folder tables_folder
Rates: averaged over measures within a site, over the sites of a cohort, then over cohorts with equal weight; 95% t interval over cohorts."""
import glob, os, sys
import numpy as np, pandas as pd
from scipy import stats
from measures import MAIN, GLOBAL3, GLOBAL4
COHORT = {"BHRC-1": "BHRC", "BHRC-2": "BHRC", "Colornest": "CCNP", "HBNsiteCBIC": "HBN", "HBNsiteRU": "HBN", "HBNsiteSI": "HBN", "NKI": "NKI", "PNC1": "PNC", "CNP": "CNP", "DLBS": "DLBS", "IDEAS": "IDEAS"}
LABEL = {"centile|rank": "centiles, rank test", "z|plain": "z-scores, regular test", "centile|plain": "raw centiles, regular test", "centile_raw|rank": "centiles not adjusted to the site, rank test", "z_raw|plain": "z-scores not adjusted to the site", "centile_pen|rank": "centiles with the 2022 code's penalty, rank test", "z_pen|plain": "z-scores with the 2022 code's penalty",
         "chart|none": "chart alone", "chart|lin": "chart with linear local adjustments", "chart|spl": "chart with non-linear local adjustments", "none|lin": "no chart, straight line", "none|spl": "no chart, spline", "centile|lin": "centiles with age (line) and sex", "centile|spl": "centiles with age (spline) and sex",
         "crank|lin": "ranks of centiles with age (line) and sex", "crank|spl": "ranks of centiles with age (spline) and sex", "z|lin": "z-scores with age (line) and sex", "z|spl": "z-scores with age (spline) and sex", "chart|spl|robust": "chart with non-linear local adjustments, robust standard errors", "chart/spread|spl": "same, divided by the chart's spread"}
LINE = .075; NAMES = {"openbhb": "OpenBHB chart", "2022": "2022 charts"}

def load(out, prefix=""):
    fs = sorted(glob.glob(f"{out}/{prefix}*.csv")); t = pd.concat([pd.read_csv(f, dtype={"chart": str}, keep_default_na=False, na_values=[""]) for f in fs], ignore_index=True); k = ["run", "site", "chart", "effect", "method", "measure"]
    for c in ("rejected", "sq_error", "error", "gap"): t[c] = t[c] * t.repeats
    g = t.groupby(k, sort=False).agg(repeats=("repeats", "sum"), people=("people", "first"), gap=("gap", "sum"), rejected=("rejected", "sum"), sq_error=("sq_error", lambda v: v.sum(min_count=1)), error=("error", lambda v: v.sum(min_count=1)), ratio_raw=("ratio_raw", "first")).reset_index()
    for c in ("rejected", "sq_error", "error", "gap"): g[c] = g[c] / g.repeats
    g["cohort"] = g.site.map(lambda s: COHORT.get(s, s)); return g

def interval(v):
    v = np.asarray(v, float); v = v[np.isfinite(v)]
    if len(v) < 2: return (v.mean() if len(v) else np.nan), np.nan, np.nan, len(v)
    h = stats.t.ppf(.975, len(v) - 1) * v.std(ddof=1) / np.sqrt(len(v)); return v.mean(), v.mean() - h, v.mean() + h, len(v)

def by_cohort(t, value="rejected", measures=MAIN): return t[t.measure.isin(measures)].groupby(["cohort", "site"])[value].mean().groupby("cohort").mean()

_index = {}
def pick(t, run, chart, method, effect="null"):
    """The rows of one run, chart, method and effect (looked up, because the tables ask thousands of times)."""
    if id(t) not in _index: _index[id(t)] = (t, t.groupby(["run", "chart", "method", "effect"], sort=False).indices)
    return t.take(_index[id(t)][1].get((run, chart, method, effect), np.array([], int)))

def rate(t, run, chart, method, effect="null", measures=MAIN): return by_cohort(pick(t, run, chart, method, effect), measures=measures)

def rate_verdict(lo, hi): return "supported" if lo > LINE else "contradicted" if hi <= LINE else "inconclusive"

def log_ratio(t, runs, chart, method, against, measures=MAIN, raw=False, combine=True):
    """log of (mean squared error of a method / of no chart), by site and size, averaged over sizes, then sites, then given by cohort."""
    get = lambda c, m, ms: (lambda q: q[q.measure.isin(ms)])(pd.concat([pick(t, r, c, m) for r in runs])).assign(v=lambda q: q.sq_error * (q.ratio_raw if raw else 1))
    a = get(chart, method, measures); b = get("no chart", against, a.measure.unique()); f = lambda x: x.groupby(["cohort", "site", "run"]).v.mean(); r = np.log(f(a) / f(b)); r = r.groupby(["cohort", "site"]).mean(); return r.groupby("cohort").mean() if combine else r

SMALL = ("small 15", "small 25", "small 50")
def h3(t, chart, runs=SMALL, method="chart|none", measures=MAIN, raw=False, drop=()):
    o = {}
    for a in ("none|lin", "none|spl"): r = log_ratio(t, runs, chart, method, a, measures, raw).drop(list(drop), errors="ignore"); m, lo, hi, n = interval(r); o[a] = (np.exp(m), np.exp(lo), np.exp(hi), n)
    L, S = o["none|lin"], o["none|spl"]; v = "supported" if L[2] < 1 and S[2] < 1 else "contradicted" if L[1] > 1 and S[1] > 1 else "inconclusive"; return o, v

def joint(v): return v[0] if v[0] == v[1] else "depends on the chart"
pc = lambda x: "" if not np.isfinite(x) else f"{100 * x:.1f}"

def verdicts(t, drop=()):
    rows = []
    for h, run in (("H1 groups", "groups"), ("H2 outcome", "outcome")):
        for score, m in (("centiles, rank test", "centile|rank"), ("z-scores, regular test", "z|plain")):
            vs = []
            for c in NAMES: e, lo, hi, n = interval(rate(t, run, c, m).drop(list(drop), errors="ignore")); v = rate_verdict(lo, hi); vs.append(v); rows.append(dict(hypothesis=h, score=score, chart=NAMES[c], estimate=e, low=lo, high=hi, cohorts=n, verdict=v))
            rows.append(dict(hypothesis=h, score=score, chart="both", verdict=joint(vs)))
    vs = []
    for c in NAMES:
        o, v = h3(t, c, drop=drop); vs.append(v)
        for a, (e, lo, hi, n) in o.items(): rows.append(dict(hypothesis="H3 chart alone or no chart", score={"none|lin": "against a straight line", "none|spl": "against a spline"}[a], chart=NAMES[c], estimate=e, low=lo, high=hi, cohorts=n, verdict=v))
    rows.append(dict(hypothesis="H3 chart alone or no chart", score="both comparisons", chart="both", verdict=joint(vs))); return pd.DataFrame(rows)

if __name__ == "__main__":
    out, tab = sys.argv[1:3]; os.makedirs(tab, exist_ok=True); t = load(out, "groups."); t = pd.concat([t, load(out, "outcome."), load(out, "small_")]); v = verdicts(t); v.to_csv(f"{tab}/verdicts.csv", index=False, float_format="%.4f"); print(v.round(3).to_string())
