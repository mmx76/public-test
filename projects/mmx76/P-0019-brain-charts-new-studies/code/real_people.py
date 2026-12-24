"""Sections 8.7 and 8.8, illustrations with no known truth: RBC's p-factor, people with schizophrenia (CNP) and with left temporal lobe epilepsy (IDEAS).
Every method, for each of the 101 measures. Usage: python3 real_people.py data_folder tables_folder"""
import os, sys
import numpy as np, pandas as pd
from scipy import stats
from engine import *
from run import read_chart, limits, residual_sd, BOTH, SMALLEST
from measures import MAIN
from report import COHORT

def fdr(p):
    p = np.asarray(p); o = np.argsort(p); q = p[o] * len(p) / np.arange(1, len(p) + 1); r = np.empty(len(p)); r[o] = np.minimum.accumulate(q[::-1])[::-1]; return r

def methods(d, x, group, ctl, charts):
    """(chart, method) -> (estimate, p) for one sample; estimates are SDs of the measure for groups and correlations for an outcome."""
    age, male, scan = d.age.to_numpy(float), d.male.to_numpy(int), pd.factorize(d.scanner, sort=True)[0]; ly = np.log(d[MAIN].to_numpy(float))[None]; n = len(d); idx = np.arange(n)[None]; st = Study(x[None], age[None], male[None].astype(float), scan[None], group); sd = residual_sd(ly[0][ctl], age[ctl], male[ctl], scan[ctl]); o = {}
    def part(Y, t): b, p = st.lm(Y, t); k = n - st.B[t][1][0] - 1; tt = stats.t.isf(p / 2, k) * np.sign(b); return (tt / np.sqrt(tt ** 2 + k))[0], p[0]      # partial correlation
    def size(Y, t, s):
        if not group: return part(Y, t)
        b, p = st.lm(Y, t); return b[0] / s, p[0]
    for t in ("lin", "spl"): o["no chart", f"none|{t}"] = size(ly, t, sd)
    for c, ch in charts.items():
        z = ch.z(ly, idx, offsets(ch, ly, idx, ctl[None], scan)); K = ranks(z); D = ly - ch.lmu[idx]; r = st.raw(z); n1 = x.sum(); cor = lambda V: np.array([np.corrcoef(stats.rankdata(x) if V is K else x, V[0, :, j])[0, 1] for j in range(V.shape[2])])
        o[c, "centile|rank"] = (2 * ((K[0] * x[:, None]).sum(0) - n1 * (n1 + 1) / 2) / (n1 * (n - n1)) - 1 if group else cor(K), st.ranktest(K)[0])                      # rank-biserial or Spearman correlation
        o[c, "z|plain"] = (r[0][0] if group else cor(z), r[1][0]); q = st.plain(D); o[c, "chart|none"] = (q[0][0] / sd if group else part(D, "none")[0], q[1][0])
        for t in ("lin", "spl"): o[c, f"chart|{t}"] = size(D, t, sd); o[c, f"crank|{t}"] = size(K / n, t, 1.); o[c, f"z|{t}"] = size(z, t, 1.)
    return o

if __name__ == "__main__":
    root, tab = sys.argv[1:3]; os.makedirs(tab, exist_ok=True); d = pd.read_csv(f"{root}/tests.csv", low_memory=False); lo, hi = limits(root); d = d[(d.age >= lo) & (d.age <= hi)]; rows, own, out = [], [], []
    get = lambda s: {c: read_chart(root, c, s.age.to_numpy(float), s.male.to_numpy(int), MAIN) for c in BOTH}
    # the p-factor, within each site, then combined with inverse-variance weights (Fisher's z, variance 1 / (n - 3))
    e = d[d.pfactor.notna() & d.site.isin(COHORT)]; e = e[e.site.map(e.groupby("site").size()) >= SMALLEST]
    for s, g in e.groupby("site"):
        x = g.pfactor.to_numpy(float); a, b = x[g.male == 1], x[g.male == 0]; own.append(dict(site=s, people=len(g), youngest=round(g.age.min(), 1), oldest=round(g.age.max(), 1), r_age=np.corrcoef(x, g.age)[0, 1], p_age=stats.pearsonr(x, g.age)[1], men_minus_women_sd=(a.mean() - b.mean()) / x.std(), p_sex=stats.ttest_ind(a, b).pvalue))
        for (c, m), (r, p) in methods(g, x, False, np.ones(len(g), bool), get(g)).items(): rows.append(pd.DataFrame(dict(site=s, cohort=COHORT[s], n=len(g), chart=c, method=m, measure=MAIN, r=r, p=p)))
    t = pd.concat(rows); t["w"] = t.n - 3; t["wf"] = t.w * np.arctanh(t.r)
    def pool(keys): a = t.groupby(keys + ["chart", "method", "measure"], sort=False)[["w", "wf"]].sum().reset_index(); a["r"] = np.tanh(a.wf / a.w); a["p"] = 2 * stats.norm.sf(np.abs(a.wf / np.sqrt(a.w))); a["q"] = a.groupby(keys + ["chart", "method"]).p.transform(lambda p: fdr(p.to_numpy())); return a.drop(columns=["w", "wf"])
    al = pool([]).assign(cohort="all"); pf = pd.concat([al, pool(["cohort"])]); pf["type"] = pf.measure.str[:2].map({"CT": "thickness", "SA": "area", "GV": "volume"}); al.to_csv(f"{tab}/pfactor-by-measure.csv", index=False, float_format="%.4g"); own = pd.DataFrame(own); own.to_csv(f"{tab}/pfactor-age-sex.csv", index=False, float_format="%.4g")
    pf.assign(found=pf.q < .05).groupby(["cohort", "chart", "method", "type"], sort=False).agg(measures=("found", "size"), found=("found", "sum"), median_r=("r", "median")).reset_index().to_csv(f"{tab}/pfactor-counts.csv", index=False, float_format="%.4f")
    print(own.round(3).to_string()); print(al.assign(found=al.q < .05).groupby(["chart", "method"], sort=False).found.sum().to_string())
    for lab, ct, groups in (("schizophrenia", "CNP", ["schizophrenia"]), ("left temporal lobe epilepsy with hippocampal sclerosis", "IDEAS", ["left temporal, sclerosis"]), ("left temporal lobe epilepsy, all", "IDEAS", ["left temporal, sclerosis", "left temporal, other"])):
        g = d[(d.site == ct) & d.group.isin(["control"] + groups)]; x = (g.group != "control").to_numpy(float)
        for (c, m), (est, p) in methods(g, x, True, x == 0, get(g)).items(): out.append(pd.DataFrame(dict(comparison=lab, patients=int(x.sum()), controls=int((1 - x).sum()), older_by_years=g.age[x == 1].mean() - g.age[x == 0].mean(), chart=c, method=m, measure=MAIN, estimate=est, p=p, q=fdr(p))))
    o = pd.concat(out); o.to_csv(f"{tab}/patients-by-measure.csv", index=False, float_format="%.4g"); s = o.assign(found=o.q < .05).groupby(["comparison", "patients", "controls", "older_by_years", "chart", "method"], sort=False).agg(found=("found", "sum"), median_estimate=("estimate", "median")).reset_index(); s.to_csv(f"{tab}/patients-counts.csv", index=False, float_format="%.3f"); print(s.round(3).to_string())
