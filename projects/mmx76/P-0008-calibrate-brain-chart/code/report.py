"""Main results of the plan: part 1, the answer for each method, the band, the distance from the target, and H1 to H5.
Usage: python3 report.py out_dir people.csv"""
import glob, sys
import numpy as np, pandas as pd
from summarise import boot, answer, band, distance
from run import MAIN
GLOBAL = {"mean_thickness", "total_area", "total_volume"}; TARGET, LIM = .05, .10

def site_table(t, col):
    """sites x n x arm, averaged over measures."""
    return t.groupby(["site", "n", "arm"])[col].mean().unstack(["n", "arm"])

def verdict(sup, con): return "supported" if all(sup) else "contradicted" if all(con) else "inconclusive"

def main(out, people, B=10000):
    t = pd.concat(pd.read_csv(f) for f in glob.glob(f"{out}/*.csv")); t = t[~t.measure.isin(GLOBAL)]
    grp = pd.read_csv(people).drop_duplicates("site").set_index("site").group; H = {k: ([], []) for k in ("H1", "H2", "H3", "H4", "H5")}
    def add(h, s, c): H[h][0].append(bool(s)); H[h][1].append(bool(c))
    for fam, f in t.groupby("family"):
        u = site_table(f[f.arm == "unadjusted"], "total"); m, lo, hi = boot(u.to_numpy(), grp[u.index].to_numpy(), B)
        v = u.to_numpy()[:, 0]; print(f"\n{fam}: uncalibrated, {len(v)} sites: mean {m[0]:.3f} ({lo[0]:.3f} to {hi[0]:.3f}), median {np.median(v):.3f}, "
              f"IQR {np.percentile(v, 25):.3f} to {np.percentile(v, 75):.3f}, P90 {np.percentile(v, 90):.3f}, worst {v.max():.3f}, above {LIM}: {(v > LIM).sum()}")
        add("H1", lo[0] > LIM, hi[0] <= LIM)
        c = f[(f.arm != "unadjusted") & f.n.isin(MAIN)]; w = site_table(c, "total").dropna(axis=0); g = grp[w.index].to_numpy()
        m, lo, hi = (pd.Series(x, index=w.columns) for x in boot(w.to_numpy(), g, B)); print(f"  calibrated, {len(w)} sites")
        for arm in c.arm.unique():
            r = m.xs(arm, level="arm").reindex(MAIN); q = c[(c.arm == arm) & (c.n == 10) & c.beta_a.notna()]
            A, Bb = (q.pivot(index="site", columns="measure", values=x).to_numpy() for x in ("beta_a", "beta_b"))
            print("  ", arm.ljust(9), np.round(r.to_numpy(), 3), "answer", answer(MAIN, r) or f"more than {MAIN[-1]}", "band at 10", np.round(band(A, Bb), 3))
        add("H2", hi[5, "adjusted"] <= LIM, lo[5, "adjusted"] > LIM); add("H3", lo[5, "plain"] > LIM, hi[5, "plain"] <= LIM)
        l = lo.xs("loc", level="arm").reindex(MAIN); h = hi.xs("loc", level="arm").reindex(MAIN); add("H4", (l > TARGET).all(), (h <= TARGET).any())
        # distance from the target: sites with at least 60 people left to test; the same sites for both methods at each n
        q = c[c.beta_a.notna()]; q = q.assign(dist=distance(q.beta_a.to_numpy(), q.beta_b.to_numpy(), TARGET))
        for n in MAIN:
            v = site_table(q[q.n == n], "dist")[n]; b = boot(v.to_numpy(), grp[v.index].to_numpy(), B)
            print(f"  distance at {n}, {len(v)} sites:", "  ".join(f"{a} {100 * x:.1f} ({100 * y:.1f} to {100 * z:.1f})" for a, x, y, z in zip(v.columns, *b)))
            d = lambda one, two: boot((v[one] - v[two]).to_numpy()[:, None], grp[v.index].to_numpy(), B)
            if n == 10: _, l, h = d("eb", "adjusted"); add("H5", h[0] < 0 and hi[10, "eb"] <= LIM, l[0] > 0 or lo[10, "eb"] > LIM)
    print(); [print(k, verdict(*v)) for k, v in H.items()]

if __name__ == "__main__": main(*sys.argv[1:3])
