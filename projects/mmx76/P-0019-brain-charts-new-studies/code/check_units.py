"""Are the test studies and the charts in the same units and the same definition of each measure? Prints only the measures whose median is more than 25% from the chart's, by site.
Usage: python3 check_units.py data_folder"""
import sys, warnings
import numpy as np, pandas as pd
from run import sites, read_chart, ALL
from measures import GLOBAL4, MAIN
root = sys.argv[1]; d = sites(root)
for s, g in d.groupby("site"):
    for c, ms in (("openbhb", ALL), ("2022", ALL + GLOBAL4)):
        ms = [m for m in ms if g[m].notna().all()]; ch = read_chart(root, c, g.age.to_numpy(float), g.male.to_numpy(int), ms); r = np.exp(np.median(np.log(g[ms].to_numpy(float)) - ch.lmu, 0)); bad = np.abs(np.log(r)) > np.log(1.25)
        print(s, c, "| typical distance", f"{100 * np.median(np.abs(r - 1)):.0f}%", "| off by over 25%:", {ms[j]: round(float(r[j]), 2) for j in np.where(bad)[0]})
