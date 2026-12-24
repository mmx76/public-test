"""Named regions before and after calibration: the entorhinal cortex, and the hippocampus if it was run (amendment of 23 December 2026).
Usage: python3 regions_named.py people.csv results_dir out_dir [out_dir_hippocampus]"""
import glob, sys, warnings
import numpy as np, pandas as pd
from summarise import band, boot
from report import LIM
NAMED = "entorhinal|hippocampus"
warnings.filterwarnings("ignore", category=RuntimeWarning)

def main(people, res, *outs):
    fs = [f for o in outs for f in glob.glob(f"{o}/*.csv") if pd.Series([f]).str.contains(NAMED)[0] and not f.endswith(".more.csv")]
    if not fs: raise SystemExit("no output for the named regions")
    t = pd.concat(pd.read_csv(f, dtype={"site": str}) for f in fs); ten = set(t[t.n == 10].site)
    t = pd.concat([t, t[(t.n == 0) & t.site.isin(ten)].assign(arm="unadjusted, sites of the calibration test")]); grp = pd.read_csv(people, usecols=["site", "group"], dtype={"site": str}).drop_duplicates("site").set_index("site").group; rows = []
    for (fam, m, arm, n), q in t[t.n.isin([0, 5, 10, 20, 50])].groupby(["family", "measure", "arm", "n"]):
        q = q.set_index("site").sort_index(); r, lo, hi = (x[0] for x in boot(q.total.to_numpy()[:, None], grp[q.index].to_numpy())); b = q.dropna(subset=["beta_a"])
        lo90, hi90 = band(b.beta_a.to_numpy()[:, None], b.beta_b.to_numpy()[:, None]) if len(b) else (np.nan, np.nan)
        rows.append(dict(family=fam, measure=m, method=arm, controls=n, sites=len(q), rate=r, ci_low=lo, ci_high=hi, highest_site=q.total.max(), sites_above_10=int((q.total > LIM).sum()), band_low=lo90, band_high=hi90))
    d = pd.DataFrame(rows).sort_values(["family", "measure", "controls", "method"]); d.round(5).to_csv(f"{res}/named-regions.csv", index=False); print("named-regions", len(d)); return d

if __name__ == "__main__": main(*sys.argv[1:])
