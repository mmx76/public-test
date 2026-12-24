"""How much of each centile still changes with age and sex at each site, after the chart is adjusted to everyone there: the share of the z-score's variation that a straight line
for age (and, separately, age as a spline with sex) explains, less what chance alone would give. Usage: python3 leftover_age.py data_folder tables_folder     (a description; it helps read H1 to H3)"""
import sys
import numpy as np, pandas as pd
from engine import *
from run import sites, load_site, BOTH
from measures import MAIN
from report import COHORT, NAMES
root, tab = sys.argv[1:3]; rows = []
for s in sites(root).site.unique():
    site, charts, ly = load_site(root, s, BOTH, MAIN); n = site["n"]; idx = np.arange(n)[None]; st = Study(np.zeros((1, n)), site["age"][None], site["male"][None].astype(float), site["scan"][None], False)
    for c, ch in charts.items():
        z = ch.z(ly[None], idx, offsets(ch, ly[None], idx, np.ones((1, n), bool), site["scan"]))[0]; z = z - z.mean(0); a = standard(site["age"]); r2 = (a @ z) ** 2 / n / (z ** 2).sum(0); line = 1 - (1 - r2) * (n - 1) / (n - 2); Q, r = st.B["spl"]; e = z - Q[0] @ (Q[0].T @ z); k = len(np.unique(site["scan"])); full = 1 - (e ** 2).sum(0) / (n - r[0]) / ((z ** 2).sum(0) / (n - k))
        rows.append(pd.DataFrame(dict(cohort=COHORT[s], site=s, chart=NAMES[c], measure=MAIN, line=100 * line, full=100 * full)))
t = pd.concat(rows); t["type"] = t.measure.str[:2].map({"CT": "thickness", "SA": "area", "GV": "volume"}); g = pd.concat([t.assign(type="all 101"), t]).groupby(["chart", "type", "cohort", "site"], sort=False)[["line", "full"]].mean().reset_index().rename(columns=dict(line="percent_left_to_age_line", full="percent_left_to_age_spline_and_sex")); g.to_csv(f"{tab}/leftover-age.csv", index=False, float_format="%.3g")
print(g[g.type == "all 101"].pivot_table(index=["cohort", "site"], columns="chart", values=["percent_left_to_age_line", "percent_left_to_age_spline_and_sex"]).round(1).to_string()); print(g.groupby(["chart", "type"])[["percent_left_to_age_line", "percent_left_to_age_spline_and_sex"]].mean().round(1))
