"""The figure in RESULTS.md, from the results tables. Usage: python3 figure.py tables_folder figure.svg"""
import sys
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
tab, out = sys.argv[1:3]; C = {"OpenBHB chart": "#257de0", "2022 charts": "#f47230"}; INK, SOFT, GRID = "#191919", "#666666", "#e7e7e7"
plt.rcParams.update({"font.size": 9, "font.family": "DejaVu Sans", "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": SOFT, "axes.edgecolor": GRID})
f = pd.read_csv(f"{tab}/false-positives-by-site.csv"); f = f[(f.measures == "all 101") & (f.method == "centiles, rank test")].groupby(["test", "chart", "cohort", "site"]).false_positives.first().groupby(["test", "chart", "cohort"]).mean()
order = f["outcome"].groupby("cohort").mean().sort_values().index; y = np.arange(len(order))
fig, ax = plt.subplots(1, 3, figsize=(10, 3.7), gridspec_kw=dict(width_ratios=[1, 1.35, 1.35], wspace=.32))
for a, t, h in ((ax[0], "groups", "A. Groups that differ in age"), (ax[1], "outcome", "B. An outcome that changes with age")):
    a.axvline(5, color=SOFT, lw=1); a.axvline(7.5, color=SOFT, lw=1, ls=(0, (4, 3)))
    for k, (c, col) in enumerate(C.items()): a.scatter(f[t, c].reindex(order), y + (.13 if k else -.13), s=42, color=col, edgecolor="white", lw=1, zorder=3, label=c)
    a.set_yticks(y, order if t == "groups" else [""] * len(order)); a.tick_params(length=0); a.set_xlim(0, 15 if t == "groups" else 35); a.set_ylim(-.6, len(order) - .1); a.set_title(h, loc="left", fontsize=9.5, color=INK); a.set_xlabel("False positives, %"); a.grid(axis="y", color=GRID, lw=.7); a.set_axisbelow(True)
    a.text(4.7 if t == "groups" else 4.5, len(order) - .32, "5%", ha="right", color=SOFT, fontsize=8); a.text(7.8 if t == "groups" else 8.1, len(order) - .32, "7.5%", color=SOFT, fontsize=8)
for l in ax[0].get_yticklabels(): l.set_color(INK)
r = pd.read_csv(f"{tab}/error-ratio-by-size.csv"); r = r[(r.ages == "all sites") & (r.per_group <= 100)]; sizes = sorted(r.per_group.unique()); a = ax[2]; a.axhline(1, color=SOFT, lw=1)
for k, (c, col) in enumerate(C.items()):
    q = r[r.chart == c].set_index("per_group").loc[sizes]; x = np.arange(len(sizes)) + (.09 if k else -.09); a.vlines(x, q.against_line_low, q.against_line_high, color=col, lw=2); a.scatter(x, q.against_line, s=42, color=col, edgecolor="white", lw=1, zorder=3)
a.set_xticks(range(len(sizes)), sizes); a.set_yscale("log"); a.set_yticks([.8, .9, 1, 1.1, 1.2, 1.3], ["0.8", "0.9", "1", "1.1", "1.2", "1.3"]); a.minorticks_off(); a.tick_params(length=0); a.grid(axis="y", color=GRID, lw=.7); a.set_axisbelow(True); a.set_xlabel("People per group"); a.set_ylabel("Squared error, chart / no chart"); a.set_title("C. Is a chart more accurate?", loc="left", fontsize=9.5, color=INK)
a.text(-.4, 1.32, "no chart is better", color=SOFT, fontsize=8); a.text(len(sizes) - .6, .805, "chart is better", color=SOFT, fontsize=8, ha="right")
for a in ax:
    for s in ("top", "right", "left"): a.spines[s].set_visible(False)
h, l = ax[0].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(.5, -.09)); plt.rcParams["svg.hashsalt"] = "1"; fig.savefig(out, dpi=170, bbox_inches="tight", facecolor="white", metadata={"Date": None} if out.endswith("svg") else None)
