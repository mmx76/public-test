"""Figures of the P-0007 manuscript, from summary results only. Usage: python paper_figures.py results_dir figures_dir"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import verify_bounds as vb

INK, SOFT, GRID, REST = "#191919", "#5f5f5f", "#e4e4e4", "#a3a3a3"
BLUE, ORANGE, PURPLE = "#257de0", "#f47230", "#6b3fa0"
plt.rcParams.update({"font.size": 9, "font.family": ["Liberation Sans", "DejaVu Sans"], "axes.edgecolor": SOFT, "axes.labelcolor": INK, "text.color": INK,
                     "xtick.color": SOFT, "ytick.color": SOFT, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
                     "grid.linewidth": .6, "axes.axisbelow": True})


def load(res):
    a = pd.read_csv(f"{res}/nhanes_transfers.tsv", sep="\t")
    b = pd.read_csv(f"{res}/openbhb_transfers.tsv", sep="\t", dtype={"site": str})
    return a, b[b.family == "BCT"]


def fig1(a, b, dst):
    P = np.round(np.arange(.075, .2501, .005), 4)
    lo, hi = vb.mixture_bounds(9000, 1, 19)
    fixed = [vb.first_n(lambda n: vb.np_power(n, p), .8) for p in P]
    named = [vb.sprt_exact(p, .2)[0] for p in P]
    free = [vb.summary(*vb.walk(p, lo, hi, 9000))["mean"] for p in P]
    fig, ax = plt.subplots(figsize=(6.4, 4.1), layout="constrained")
    ax.axhspan(20, 40, color="#ececec", lw=0, zorder=0)
    ax.text(7.35, 28, "usual check: 20 to 40 people", va="center", fontsize=8.5, color=SOFT)
    for y, c, ls, nm in ((free, PURPLE, "-", "One at a time, FPR not named (average)"), (fixed, BLUE, "-", "Fixed number, FPR named"), (named, ORANGE, (0, (5, 2)), "One at a time, FPR named (average)")):
        ax.plot(100 * P, y, color=c, lw=2, ls=ls, label=nm)
    ax.scatter([10], [164], s=46, color=BLUE, edgecolor="white", linewidth=1.5, zorder=5)
    ax.annotate("164 people to tell 10% from 5%", (10, 164), (12.2, 400), fontsize=8.5, color=INK, arrowprops=dict(arrowstyle="-", color=SOFT, lw=.8))
    for d, y, nm in ((a, 8.2, "Blood tests (11)"), (b, 6.2, "Brain charts (9)")):
        x = 100 * d.total[d.cls == "doubled"]
        ax.scatter(x, [y] * len(x), marker="|", s=70, color=INK, lw=1.3)
        ax.text(9.9, y, nm, ha="right", va="center", fontsize=8.5, color=SOFT)
    ax.set(yscale="log", ylim=(5.2, 1100), xlim=(7.2, 25.2), xlabel="Healthy individuals outside the interval at the new setting, FPR (%)", ylabel="Healthy individuals needed")
    ax.set_yticks([10, 20, 40, 100, 200, 500, 1000]); ax.set_yticklabels(["10", "20", "40", "100", "200", "500", "1,000"]); ax.minorticks_off(); ax.set_xticks([7.5, 10, 12.5, 15, 17.5, 20, 22.5, 25]); ax.set_xticklabels(["7.5", "10", "12.5", "15", "17.5", "20", "22.5", "25"])
    ax.legend(frameon=False, fontsize=8.5, loc="upper right"); fig.savefig(f"{dst}/fig1-people-needed.png", dpi=300, facecolor="white"); plt.close(fig)


def fig2(a, b, dst):
    G = [("Blood tests,\nsame laboratory", a[a.transfer == "T1"]), ("Blood tests, new\nlaboratory and analyzer", a[a.transfer == "T2"]), ("Blood tests,\nnewer analyzer", a[a.transfer == "T3"]), ("Brain charts,\nnew site", b)]
    fig, ax = plt.subplots(figsize=(6.4, 3.9), layout="constrained"); g = np.random.default_rng(3)
    ax.axhline(5, color=INK, lw=1, zorder=1); ax.axhline(10, color=INK, lw=1, ls=(0, (1, 2)), zorder=1)
    for i, (nm, d) in enumerate(G):
        for bad, c, z in ((False, REST, 3), (True, BLUE, 4)):
            v = 100 * d.total[(d.cls == "doubled") == bad]
            ax.scatter(i + g.uniform(-.24, .24, len(v)), v, s=30, color=c, edgecolor="white", linewidth=.8, zorder=z, label=("Doubled" if bad else "Not doubled") if i == 0 else None)
        ax.text(i, 26.3, f"{(d.cls == 'doubled').sum()} of {len(d)}", ha="center", fontsize=9.5)
    ax.text(3.47, 5.25, "target", ha="right", va="bottom", fontsize=8, color=SOFT); ax.text(3.47, 10.25, "double", ha="right", va="bottom", fontsize=8, color=SOFT)
    ax.set(ylim=(0, 28), xlim=(-.5, 3.5), xticks=range(4), ylabel="False positive rate at the new setting (%)"); ax.set_xticklabels([x[0] for x in G], color=INK); ax.grid(axis="x", visible=False)
    ax.legend(frameon=False, fontsize=8.5, loc="upper left", bbox_to_anchor=(0, .9)); fig.savefig(f"{dst}/fig2-transfers.png", dpi=300, facecolor="white"); plt.close(fig)


if __name__ == "__main__":
    res, dst = sys.argv[1:3]
    os.makedirs(dst, exist_ok=True)
    a, b = load(res)
    fig1(a, b, dst)
    fig2(a, b, dst)
