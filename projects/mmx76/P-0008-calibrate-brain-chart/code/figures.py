"""Figures 1 to 3 of the results. Usage: python3 figures.py out_dir figures_dir [note]   (note is printed on each figure, e.g. "Made-up data")"""
import glob, os, sys, warnings
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from summarise import band, distance
from run import MAIN
from report import GLOBAL, TARGET, LIM, site_table
warnings.filterwarnings("ignore", category=RuntimeWarning)
INK, SOFT, GRID = "#191919", "#666666", "#e4e4e4"
ARMS = {"reform": ("ReForm", "#257de0", "o"), "plain": ("Plain refit", "#f47230", "s"), "adjusted": ("Adjusted refit", "#00b894", "^"), "eb": ("Empirical Bayes", "#6a4ce2", "D"), "loc": ("Location only", "#8a8a8a", "v")}
plt.rcParams.update({"font.size": 9, "font.family": "DejaVu Sans", "axes.edgecolor": SOFT, "axes.labelcolor": INK, "text.color": INK, "xtick.color": SOFT, "ytick.color": SOFT,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": .6, "axes.axisbelow": True, "svg.hashsalt": "p8"})

def limits(ax, horizontal=True, label=True):
    f = ax.axhline if horizontal else ax.axvline
    f(5, color=INK, lw=1, zorder=1); f(10, color=INK, lw=1, ls=(0, (4, 3)), zorder=1)

def save(fig, d, name, note):
    if note: fig.text(.995, .005, note, ha="right", va="bottom", color=SOFT, fontsize=8)
    fig.savefig(f"{d}/{name}.png", dpi=200, facecolor="white"); plt.close(fig)

def main(out, dst, note=""):
    os.makedirs(dst, exist_ok=True); t = pd.concat(pd.read_csv(f) for f in glob.glob(f"{out}/*.csv")); t = t[~t.measure.isin(GLOBAL)]; fams = sorted(t.family.unique(), reverse=True)
    u = {f: 100 * site_table(t[(t.family == f) & (t.arm == "unadjusted")], "total").iloc[:, 0].sort_values() for f in fams}
    # Figure 1: the uncalibrated chart, one dot per site
    fig, axs = plt.subplots(1, len(fams), figsize=(3.6 * len(fams), 4.6), sharex=True, squeeze=False, layout="constrained")
    for ax, f in zip(axs[0], fams):
        v = u[f]; y = np.arange(len(v)); ax.hlines(y, 5, v, color=GRID, lw=1.5, zorder=1); limits(ax, False)
        ax.scatter(v, y, s=26, color="#257de0", edgecolor="white", linewidth=.8, zorder=3); ax.set(yticks=[], xlabel="Healthy people flagged (%)", xlim=(0, max(20, 1.08 * max(x.max() for x in u.values()))), ylim=(-1, len(v) + 1.6)); ax.grid(axis="y", visible=False)
        ax.set_title(f"{f} chart: {(v > 100 * LIM).sum()} of {len(v)} sites above 10%", loc="left", fontsize=9.5); ax.text(4.8, len(v) + .3, "target", ha="right", fontsize=8, color=SOFT); ax.text(10.2, len(v) + .3, "limit", fontsize=8, color=SOFT)
    axs[0, 0].set_ylabel("Sites, sorted"); save(fig, dst, "figure1-uncalibrated", note)
    # Figure 2: average rate with the band of 90% of single calibration samples
    c = t[t.n.isin(MAIN)]; fig, axs = plt.subplots(len(fams), 5, figsize=(10, 2.5 * len(fams)), sharex=True, sharey=True, squeeze=False, layout="constrained")
    for i, f in enumerate(fams):
        w = 100 * site_table(c[c.family == f], "total").dropna(axis=0)
        for ax, (a, (nm, col, _)) in zip(axs[i], ARMS.items()):
            q = c[(c.family == f) & (c.arm == a) & c.beta_a.notna()]; B = []
            for n in MAIN:
                z = q[q.n == n]; B.append(band(*(z.pivot(index="site", columns="measure", values=k).to_numpy() for k in ("beta_a", "beta_b"))) if len(z) else (np.nan, np.nan))
            B = 100 * np.array(B); ax.fill_between(MAIN, B[:, 0], B[:, 1], color=col, alpha=.18, lw=0); limits(ax); ax.plot(MAIN, w.xs(a, axis=1, level="arm")[MAIN].mean(), color=col, lw=2)
            ax.set(ylim=(0, 40), xticks=[5, 20, 35, 50]); ax.set_title(nm, loc="left", fontsize=9.5) if i == 0 else None
        axs[i, 0].set_ylabel(f"{f} chart\nHealthy people flagged (%)")
    fig.supxlabel("Local controls", fontsize=9); axs[0, 2].text(50, 10.6, "limit 10%", ha="right", fontsize=8, color=SOFT); axs[0, 2].text(50, 2.2, "target 5%", ha="right", fontsize=8, color=SOFT); save(fig, dst, "figure2-controls", note)
    # Figure 3: distance from the target
    q = c[c.beta_a.notna()]; q = q.assign(d=100 * distance(q.beta_a.to_numpy(), q.beta_b.to_numpy(), TARGET)); fig, axs = plt.subplots(1, len(fams), figsize=(3.9 * len(fams), 3.9), sharey=True, squeeze=False, layout="constrained")
    for ax, f in zip(axs[0], fams):
        w = site_table(q[q.family == f], "d"); k = q[q.family == f].groupby("n").site.nunique()
        for a, (nm, col, mk) in ARMS.items(): ax.plot(MAIN, w.xs(a, axis=1, level="arm").mean().reindex(MAIN), color=col, lw=2, marker=mk, ms=5.5, mec="white", mew=.8, label=nm)
        ax.set(ylim=(0, 15), xticks=[5, 10, 20, 30, 40, 50], xlabel="Local controls"); ax.set_title(f"{f} chart", loc="left", fontsize=9.5)
        ax.text(0.99, .99, "Sites: " + ", ".join(f"{k.get(n, 0)} at {n}" for n in (5, 20, 50)), transform=ax.transAxes, ha="right", va="top", fontsize=8, color=SOFT)
    axs[0, 0].set_ylabel("Average distance from 5% (points)"); h, l = axs[0, 0].get_legend_handles_labels(); fig.legend(h, l, loc="outside upper left", ncols=5, frameon=False, fontsize=8.5, handlelength=1.6, columnspacing=1.2); save(fig, dst, "figure3-distance", note)

if __name__ == "__main__": main(*sys.argv[1:])
