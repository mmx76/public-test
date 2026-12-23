"""Figures of the worst region and of the named regions, from summary tables only. Usage: python3 regions_figure.py results_dir figures_dir [note]"""
import os, sys
import numpy as np, pandas as pd
from matplotlib.lines import Line2D
from matplotlib.patches import Patch
from paper_figures import A, INK, NO, SOFT, lines, plt
from run import MAIN

def named(res, dst):
    """Entorhinal cortex and hippocampus at the same 10 sites before and after calibration: average (dot) and highest site (end of the line)."""
    t = pd.read_csv(f"{res}/named-regions.csv"); t = t[t.family == "GG"]; ms = [f"{h}_{m}" for m in ("entorhinal_thickness", "entorhinal_area", "entorhinal_volume", "hippocampus_cat12") for h in ("lh", "rh")]
    nm = [f"{b}, {h}" for b in ("Entorhinal thickness", "Entorhinal area", "Entorhinal volume", "Hippocampal volume") for h in ("left", "right")]; y = np.arange(len(ms))[::-1]
    fig, axs = plt.subplots(1, 3, figsize=(9, 3.2), sharex=True, sharey=True, layout="constrained")
    for ax, (a, n, ti, c), l in zip(axs, (("unadjusted, sites of the calibration test", 0, "Not calibrated", NO), ("plain", 10, "MLE, 10 controls", A["plain"][1]), ("eb", 10, "Shrinkage + prediction, 10 controls", A["eb"][1])), "abc"):
        q = 100 * t[(t.method == a) & (t.controls == n)].set_index("measure").loc[ms, ["rate", "highest_site"]]; ax.axvline(5, color=INK, lw=1, zorder=1); ax.axvline(10, color=INK, lw=1, ls=(0, (1, 2)), zorder=1)
        ax.hlines(y, q.rate, q.highest_site, color=c, lw=2, alpha=.55); ax.scatter(q.highest_site, y, marker="|", s=50, color=c); ax.scatter(q.rate, y, s=38, color=c, edgecolor="white", linewidth=.7, zorder=3)
        top = max(16, *axs[0].get_xlim(), 1.05 * q.highest_site.max()) if l != 'a' else max(16, 1.05 * q.highest_site.max()); ax.set(xlim=(0, top), yticks=y); ax.set_yticklabels(nm, color=INK); ax.set_title(f"({l}) {ti}", loc="left", fontsize=9.5); ax.grid(axis="y", visible=False)
    axs[1].set_xlabel("False positive rate (%): average over sites (dot) and highest site (end of line)"); fig.savefig(f"{dst}/fig5-named-regions.png", dpi=300, facecolor="white"); plt.close(fig)

def main(res, dst, note=""):
    p = pd.read_csv(f"{res}/worst-region.csv"); os.makedirs(dst, exist_ok=True)
    for fam, name in (("GG", "fig4-worst-region"), ("BCT", "figS4-worst-region-bct")):
        q = p[p.family == fam]
        if not len(q): continue
        fig, axs = plt.subplots(1, 5, figsize=(9, 3.1), sharex=True, sharey=True, layout="constrained")
        for ax, (a, (nm, col, _, _)), l in zip(axs, A.items(), "abcde"):
            w = 100 * q[q.method == a].set_index("controls").reindex(MAIN).select_dtypes("number"); lines(ax)
            if "worst_by_luck" in w: ax.fill_between(MAIN, w.worst_by_luck_low, w.worst_by_luck_high, color=SOFT, alpha=.4, lw=0, label="Worst region by luck alone")
            ax.plot(MAIN, w.worst, color=col, lw=2.2, marker="o", ms=4.5, mec="white", mew=.6, label="Worst region"); ax.plot(MAIN, w.worst_5pct, color=col, lw=1.3, ls=(0, (4, 2)), label="Worst 5% of regions"); ax.plot(MAIN, w.average, color=INK, lw=1.4, ls=(0, (1, 1.5)), label="Average region")
            ax.set(ylim=(0, 20), xticks=[5, 20, 35, 50], yticks=[0, 5, 10, 15, 20]); ax.set_title(f"({l}) {nm}", loc="left", fontsize=9)
        axs[0].set_ylabel("False positive rate (%)"); axs[2].set_xlabel("Local controls" + (f"   [{note}]" if note else ""))
        key = [Line2D([], [], color=SOFT, lw=2.2, marker="o", ms=4.5, mec="white", label="Worst region"), Line2D([], [], color=SOFT, lw=1.6, ls=(0, (4, 2)), label="Worst 5% of regions"), Line2D([], [], color=INK, lw=1.4, ls=(0, (1, 1.5)), label="Average region"), Patch(color=SOFT, alpha=.4, lw=0, label="Worst region by luck alone")]
        fig.legend(handles=key, loc="outside lower center", ncols=4, frameon=False, fontsize=8)
        fig.savefig(f"{dst}/{name}.png", dpi=300, facecolor="white"); plt.close(fig)

    if os.path.exists(f"{res}/named-regions.csv"): named(res, dst)

if __name__ == "__main__": main(*sys.argv[1:4])
