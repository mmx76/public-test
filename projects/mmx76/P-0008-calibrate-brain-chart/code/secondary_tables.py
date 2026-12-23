"""Tables for the secondary analyses. Usage: python3 secondary_tables.py secondary_dir out_more_dir people.csv tables_dir"""
import glob, sys
import numpy as np, pandas as pd
from summarise import boot, answer, distance
from run import MAIN
from report import GLOBAL
from secondary import LEVELS
sec, more, people, dst = sys.argv[1:5]; rd = lambda d: (lambda t: t[~t.measure.isin(GLOBAL)])(pd.concat(pd.read_csv(f) for f in glob.glob(f"{d}/*.csv"))); s = rd(sec); s["site"] = s.site.astype(str)
grp = pd.read_csv(people, usecols=["site", "group"], dtype={"site": str}).drop_duplicates("site").set_index("site").group
def summ(x):
    w = x.groupby("site")[["total", "lower", "upper", "width"]].mean(); g = grp.reindex(w.index).fillna("simulated").to_numpy(); m, lo, hi = boot(w.to_numpy(), g); return pd.Series(dict(sites=len(w), rate=m[0], ci_low=lo[0], ci_high=hi[0], lower_tail=m[1], upper_tail=m[2], width=m[3]))
# 90% and 99% intervals
rows = []; ans = []
for al, lim in LEVELS.items():
    for a in (f"level_{1 - al:.2f}",) + (("simulated_0.99",) if al == .01 else ()):
        x = s[s.analysis == a].copy(); x["d"] = distance(x.beta_a.to_numpy(), x.beta_b.to_numpy(), al); full = x.groupby("site").N.first()
        for (fam, arm), z in x.groupby(["family", "arm"]):
            cur = {}
            for n, q in z.groupby("n"):
                if a.startswith("simulated"): r = pd.Series(dict(sites=np.nan, rate=q.total.mean(), ci_low=np.nan, ci_high=np.nan, lower_tail=q.lower.mean(), upper_tail=q.upper.mean(), width=q.width.mean()))
                else: r = summ(q)
                rows.append(dict(interval=f"{1 - al:.0%}", data="simulated" if a.startswith("sim") else "OpenBHB", family=fam, method=arm, controls=n, **r, distance=q.groupby("site").d.mean().mean())); cur[n] = r.rate
            ns = sorted(cur) if a.startswith("sim") else MAIN; ans.append(dict(interval=f"{1 - al:.0%}", data=a, family=fam, method=arm, limit=lim, answer=answer(ns, [cur[n] for n in ns], lim) or f"more than {ns[-1]}"))
pd.DataFrame(rows).round(5).to_csv(f"{dst}/other-intervals.csv", index=False); A = pd.DataFrame(ans); A.to_csv(f"{dst}/other-intervals-answers.csv", index=False); print(A.pivot_table(index=["interval", "data", "family"], columns="method", values="answer", aggfunc="first").to_string())
# controls of a different age, 30 controls
x = s[s.analysis.isin(["young_to_old", "old_to_young", "random_1", "random_2"])]; w = x.groupby(["family", "arm", "site", "analysis"]).total.mean().unstack("analysis"); w["random"] = w[["random_1", "random_2"]].mean(axis=1); w["different"] = w[["young_to_old", "old_to_young"]].mean(axis=1); rows = []
for (fam, arm), v in w.groupby(level=[0, 1]):
    v = v.droplevel([0, 1]); c = np.stack([v.young_to_old, v.old_to_young, v.random, v.different - v.random], 1); m, lo, hi = boot(c, grp[v.index].to_numpy()); rows.append(dict(family=fam, method=arm, sites=len(v), young_controls_tested_on_old=m[0], old_controls_tested_on_young=m[1], random_halves=m[2], difference=m[3], diff_low=lo[3], diff_high=hi[3], worst_site=v[["young_to_old", "old_to_young"]].max().max()))
P = pd.DataFrame(rows).round(4); P.to_csv(f"{dst}/different-age.csv", index=False); print(P.to_string())
# three and four parameters
if more != "-":
    m = rd(more); m["site"] = m.site.astype(str); m["distance"] = distance(m.beta_a.to_numpy(), m.beta_b.to_numpy()); rows = [dict(family=f, method=a, controls=n, **summ(q), distance=q.groupby("site").distance.mean().mean()) for (f, a, n), q in m.groupby(["family", "arm", "n"])]
    R = pd.DataFrame(rows).round(5); R.to_csv(f"{dst}/three-and-four-parameters.csv", index=False); print(R[R.controls.isin([5, 10, 12, 15, 20, 30, 50])].pivot_table(index="controls", columns=["family", "method"], values=["rate", "distance"]).round(3).to_string())
