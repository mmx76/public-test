"""Figures of the P-0007 manuscript, from summary results only.

Usage: python paper_figures.py results_dir figures_dir     (run beside verify_bounds.py of the P-0007 project, or with it on PYTHONPATH)
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import binom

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
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.6, 3.7), layout="constrained", width_ratios=(1.25, 1))
    ax.axhspan(20, 40, color="#ececec", lw=0, zorder=0)
    ax.text(7.4, 28, "20-person procedure", va="center", fontsize=8, color=SOFT)
    for y, c, ls, nm in ((free, PURPLE, "-", "Sequential, FPR not specified"), (fixed, BLUE, "-", "Fixed size, FPR specified"), (named, ORANGE, (0, (5, 2)), "Sequential, FPR specified")):
        ax.plot(100 * P, y, color=c, lw=2, ls=ls, label=nm)
    ax.scatter([10], [164], s=42, color=BLUE, edgecolor="white", linewidth=1.5, zorder=5)
    ax.annotate("n = 164", (10, 164), (11.6, 330), fontsize=8.5, color=INK, arrowprops=dict(arrowstyle="-", color=SOFT, lw=.8))
    for d, y, nm in ((a, 7.6, "Blood tests"), (b, 5.4, "Brain charts")):
        x = 100 * d.total[d.cls == "doubled"]
        ax.scatter(x, [y] * len(x), marker="|", s=60, color=INK, lw=1.2)
        ax.text(10.35, y, nm, ha="right", va="center", fontsize=7.5, color=SOFT)
    ax.set(yscale="log", ylim=(4.4, 1500), xlim=(7.1, 25.4), xlabel="FPR at the new setting (%)", ylabel="Healthy individuals required")
    ax.set_yticks([10, 20, 40, 100, 200, 500, 1000]); ax.set_yticklabels(["10", "20", "40", "100", "200", "500", "1,000"]); ax.minorticks_off(); ax.set_xticks([7.5, 10, 15, 20, 25]); ax.set_xticklabels(["7.5", "10", "15", "20", "25"])
    ax.legend(frameon=False, fontsize=8, loc="upper right"); ax.set_title("(a) Required sample size", loc="left", fontsize=10)
    Q = np.arange(0, .3001, .0025)
    for y, c, ls, nm in (([1 - vb.clsi(q, 2)[0] for q in Q], INK, "-", "20-person procedure, two rounds"), ([1 - vb.clsi(q, 1)[0] for q in Q], REST, (0, (5, 2)), "20-person procedure, one round"),
                         ([1 - vb.np_power(164, q if q != .05 else .0501) if q > .05 else 1 - upper(164, q) for q in Q], BLUE, "-", "Best fixed-size procedure, n = 164")):
        bx.plot(100 * Q, 100 * np.array(y), color=c, lw=2, ls=ls, label=nm)
    bx.vlines(5, 0, 104, color=INK, lw=1, zorder=1); bx.vlines(10, 0, 104, color=INK, lw=1, ls=(0, (1, 2)), zorder=1)
    bx.set(ylim=(0, 139), xlim=(0, 30.4), xlabel="FPR at the new setting (%)", ylabel="Interval accepted (%)"); bx.set_yticks([0, 20, 40, 60, 80, 100])
    bx.legend(frameon=False, fontsize=8, loc="upper right"); bx.set_title("(b) Probability of acceptance", loc="left", fontsize=10)
    fig.savefig(f"{dst}/fig1-people-needed.png", dpi=300, facecolor="white"); plt.close(fig)


def upper(n, p, p0=.05, alpha=.05):
    """Chance that the best procedure for rates above 5% rejects when the true rate is at or below 5%."""
    k = np.arange(n + 1); c = k[binom.sf(k, n, p0) <= alpha][0]
    return binom.sf(c, n, p) + (alpha - binom.sf(c, n, p0)) / binom.pmf(c, n, p0) * binom.pmf(c, n, p)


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
