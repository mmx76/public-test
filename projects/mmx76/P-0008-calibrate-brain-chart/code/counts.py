"""People per site after every sample rule, before any chart is fitted (plan, section 3). Reads ages, sites and folds only.
Usage: python3 counts.py people.csv site_counts.csv"""
import sys
import numpy as np, pandas as pd
d = pd.read_csv(sys.argv[1], usecols=["id", "study", "site", "group", "fold", "age", "sex"]); out = []
for k, te in d.groupby("fold"):
    tr = d[d.fold != k]; lo, hi = np.quantile(tr.age, [.01, .99]); keep = te[te.age.between(lo, hi)]
    print(f"fold {k}: {tr.shape[0]} people and {tr.site.nunique()} sites to fit, {len(te)} held out, ages kept {lo:.1f} to {hi:.1f}, {len(te) - len(keep)} outside; groups: {', '.join(sorted(te.group.unique()))}")
    n = keep.groupby("site").agg(people=("id", "size"), age_min=("age", "min"), age_max=("age", "max")); a = te.groupby("site").agg(studies=("study", lambda s: "+".join(sorted(set(s)))), group=("group", "first"), before_age_rule=("id", "size"))
    out.append(a.join(n).assign(fold=k))
t = pd.concat(out); t["people"] = t.people.fillna(0).astype(int); t = t.sort_values("people", ascending=False); t[["age_min", "age_max"]] = t[["age_min", "age_max"]].round(0)
t.reset_index()[["site", "studies", "group", "fold", "before_age_rule", "people"]].to_csv(sys.argv[2], index=False)
print(t[t.people >= 60].to_string())
for n in (20, 70, 80, 100, 110, 140, 219): s = t[t.people >= n]; print(f"at least {n}: {len(s)} sites, {s.group.nunique()} groups")
print("total", int(t.people.sum()), "of", len(d), "; 60+ left to test at n:", {n: int((t.people >= n + 60)[t.people >= 70].sum()) for n in (5, 8, 10, 12, 15, 20, 25, 30, 40, 50)})
