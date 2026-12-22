"""Summary tables of the results, by site, method and measure (no one's data). Usage: python3 tables.py out_dir people.csv site_counts.csv tables_dir"""
import glob, os, sys, warnings
import numpy as np, pandas as pd
from summarise import boot, band, distance, answer
from run import MAIN, EXTRA
from report import GLOBAL, TARGET, LIM, site_table
warnings.filterwarnings("ignore", category=RuntimeWarning)

def main(out, people, counts, dst, B=10000):
    os.makedirs(dst, exist_ok=True); t = pd.concat(pd.read_csv(f) for f in glob.glob(f"{out}/*.csv")); t["site"] = t.site.astype(str); cnt = pd.read_csv(counts, dtype={"site": str}).set_index("site")
    grp = pd.read_csv(people, usecols=["site", "group"], dtype={"site": str}).drop_duplicates("site").set_index("site").group; t["type"] = np.where(t.measure.isin(GLOBAL), "global", t.measure.str.rsplit("_", n=1).str[1]); r = t[t.type != "global"]
    save = lambda d, n: (d.round(5).to_csv(f"{dst}/{n}.csv", index=False), print(n, len(d)))
    u = r[r.arm == "unadjusted"]
    # part 1: sites, then the summary over sites for all measures, each type, and each global measure
    s = u.groupby(["family", "site"])[["total", "lower", "upper"]].mean().reset_index(); s["people"] = s.site.map(cnt.people); s["studies"] = s.site.map(cnt.studies); save(s.sort_values(["family", "total"], ascending=[False, False])[["family", "site", "studies", "people", "total", "lower", "upper"]], "uncalibrated-by-site"); rows = []
    for (fam, k), g in pd.concat([u.assign(set="all regions"), u.assign(set=u.type), t[(t.arm == "unadjusted") & (t.type == "global")].assign(set=lambda x: x.measure)]).groupby(["family", "set"]):
        v = g.groupby("site").total.mean(); m, lo, hi = (x[0] for x in boot(v.to_numpy()[:, None], grp[v.index].to_numpy(), B)); L = [v[grp[v.index].to_numpy() != z].mean() for z in grp[v.index].unique()]
        rows.append(dict(family=fam, measures=k, sites=len(v), mean=m, ci_low=lo, ci_high=hi, median=v.median(), q25=v.quantile(.25), q75=v.quantile(.75), p90=v.quantile(.9), worst=v.max(), sites_above_10=(v > LIM).sum(), one_group_out_min=min(L), one_group_out_max=max(L)))
    save(pd.DataFrame(rows), "uncalibrated-summary"); save(u.groupby(["family", "type", "measure"]).total.agg(["mean", "median", "max"]).reset_index(), "uncalibrated-by-measure")
    # part 2
    rows = []; ans = []
    for sel, ns in (("main", MAIN), ("larger sizes", EXTRA)):
        for (fam, ms), c in pd.concat([r.assign(set="all regions"), r.assign(set=r.type), t[t.type == "global"].assign(set=lambda x: x.measure)]).query("n > 0").groupby(["family", "set"]):
            for n in ns:
                q = c[c.n == n]
                if sel == "larger sizes" and ms != "all regions": continue
                for arm, z in q.groupby("arm"):
                    w = z.groupby("site")[["total", "lower", "upper", "width", "shift_lower", "shift_upper"]].mean(); g = grp[w.index].to_numpy(); m, lo, hi = boot(w.to_numpy(), g, B); L = [w.total[g != x].mean() for x in np.unique(g)] if len(np.unique(g)) > 1 else [np.nan]
                    d = dict(family=fam, measures=ms, method=arm, controls=n, sites=len(w), groups=len(np.unique(g)), rate=m[0], ci_low=lo[0], ci_high=hi[0], lower_tail=m[1], upper_tail=m[2], width=m[3], move_lower=m[4], move_upper=m[5], sites_at_most_10=(w.total <= LIM).sum(), worst_site=w.total.max(), one_group_out_min=min(L), one_group_out_max=max(L))
                    if ms == "all regions":
                        b = z[z.beta_a.notna()]
                        if len(b):
                            A, Bb = (b.pivot(index="site", columns="measure", values=x).to_numpy() for x in ("beta_a", "beta_b")); d["band_low"], d["band_high"] = band(A, Bb); v = b.assign(d=distance(b.beta_a.to_numpy(), b.beta_b.to_numpy(), TARGET)).groupby("site").d.mean()
                            m2, l2, h2 = (x[0] for x in boot(v.to_numpy()[:, None], grp[v.index].to_numpy(), B)); d.update(distance=m2, distance_low=l2, distance_high=h2, distance_sites=len(v))
                    rows.append(d)
    p = pd.DataFrame(rows); G = p.measures.isin(GLOBAL); A = p.measures == "all regions"
    for x, nm in ((p[A], ""), (p[~A & ~G].dropna(axis=1, how="all"), "-and-type"), (p[G].dropna(axis=1, how="all"), "-global")): save(x, "controls-by-method" + nm)
    for (fam, ms, arm), g in p[p.controls.isin(MAIN)].groupby(["family", "measures", "method"]):
        g = g.set_index("controls").reindex(MAIN); f = lambda x: answer(MAIN, x) or "more than 50"; ans.append(dict(family=fam, measures=ms, method=arm, answer=f(g.rate), answer_at_ci_low=f(g.ci_low), answer_at_ci_high=f(g.ci_high)))
    save(pd.DataFrame(ans), "answers"); w = r[r.n.isin([5, 10, 20, 50])].groupby(["family", "arm", "n", "site"]).total.mean().unstack("site").reset_index(); save(w, "controls-by-site")
if __name__ == "__main__": main(*sys.argv[1:])
