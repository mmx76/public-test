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
from matplotlib.lines import Line2D
from scipy.stats import binom

import sequential
import verify_bounds as vb

INK, SOFT, GRID, REST = "#191919", "#5f5f5f", "#e4e4e4", "#a3a3a3"
BLUE, ORANGE, PURPLE = "#257de0", "#f47230", "#6b3fa0"
plt.rcParams.update({"font.size": 9, "font.family": ["Liberation Sans", "DejaVu Sans"], "axes.edgecolor": SOFT, "axes.labelcolor": INK, "text.color": INK,
                     "xtick.color": SOFT, "ytick.color": SOFT, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
                     "grid.linewidth": .6, "axes.axisbelow": True})
LONG = {"ALT": "Alanine aminotransferase", "AST": "Aspartate aminotransferase", "LDH": "Lactate dehydrogenase", "GGT": "Gamma-glutamyl transferase"}
SHADE = {"doubled": BLUE, "halved": ORANGE}
DOT = (0, (1, 2))


def load(res):
    a = pd.read_csv(f"{res}/nhanes_transfers.tsv", sep="\t")
    b = pd.read_csv(f"{res}/openbhb_transfers.tsv", sep="\t", dtype={"site": str})
    return a, b[b.family == "BCT"], pd.read_csv(f"{res}/sequential.tsv", sep="\t")


def save(fig, dst, name):
    fig.savefig(f"{dst}/{name}.png", dpi=300, facecolor="white"); plt.close(fig)


def upper(n, p, p0=.05, alpha=.05):
    """Chance that the best procedure for rates above 5% rejects when the true rate is at or below 5%."""
    k = np.arange(n + 1); c = k[binom.sf(k, n, p0) <= alpha][0]
    return binom.sf(c, n, p) + (alpha - binom.sf(c, n, p0)) / binom.pmf(c, n, p0) * binom.pmf(c, n, p)


def key(color, label, marker="o", size=6, **kw):
    return Line2D([], [], color=color, marker=marker, ls="none", ms=size, mec="white", mew=.6, label=label, **kw)


def fig1(dst):
    """People tested by the fixed, sequential and CLSI procedures, and the power that this gives."""
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.6, 4.3), layout="constrained", width_ratios=(1.25, 1))
    rates = (.10, .125, .15, .20)
    for i, p in enumerate(rates):
        y = len(rates) - 1 - i
        if i % 2 == 0:
            ax.axhspan(y - .5, y + .5, color="#f6f6f6", lw=0, zorder=0)
        n = vb.first_n(lambda n: vb.np_power(n, p), .8); r, stop, *_ = sequential.sprt(p); c = np.cumsum(stop); power, mean = vb.clsi(p, 2)
        for dy, v, span, col, pw in ((.26, n, None, BLUE, vb.np_power(n, p)), (0, r["mean"], [np.searchsorted(c, q) for q in (.1, .9)], ORANGE, r["p_high"]), (-.26, mean, (20, 40), INK, power)):
            if span:
                ax.plot(span, [y + dy] * 2, color=col, lw=1.6, alpha=.6, zorder=2, solid_capstyle="butt")
            ax.scatter([v], [y + dy], s=44, color="white" if col == INK else col, edgecolor=INK if col == INK else "white", linewidth=1.6 if col == INK else .8, zorder=3)
            for x, t in ((1.13, f"{v:.0f}"), (1.29, f"{100 * pw:.0f}%")):
                ax.text(x, y + dy, t, transform=ax.get_yaxis_transform(), ha="right", va="center", fontsize=8.5, color=INK, fontweight="bold" if "%" in t and pw < .795 else "normal")
    for x, t in ((1.13, "People"), (1.29, "Power")):
        ax.text(x, 3.62, t, transform=ax.get_yaxis_transform(), ha="right", va="bottom", fontsize=8.5, color=SOFT)
    ax.set(xlim=(0, 200), ylim=(-.5, 3.6), xlabel="Healthy individuals tested", ylabel="FPR to be detected"); ax.set_xticks([0, 20, 40, 80, 120, 160, 200])
    ax.set_yticks(range(4)); ax.set_yticklabels([f"{100 * p:g}%" for p in rates][::-1], color=INK); ax.tick_params(axis="y", length=0); ax.grid(axis="y", visible=False); ax.set_title("(a) Sample size", loc="left", fontsize=10)
    Q = np.arange(0, .3001, .0025); _, _, low, high = sequential.sprt(.10); seq = [vb.walk(q, low, high, len(low) - 1)[0].sum() for q in Q]
    for y, c, ls, nm in (([vb.np_power(164, q) if q > .0501 else upper(164, q) for q in Q], BLUE, "-", "Fixed, n = 164"), (seq, ORANGE, (0, (4, 2.5)), "Sequential"),
                         ([vb.clsi(q, 1)[0] for q in Q], REST, (0, (5, 2)), "CLSI, one round"), ([vb.clsi(q, 2)[0] for q in Q], INK, "-", "CLSI, two rounds")):
        bx.plot(100 * Q, 100 * np.array(y), color=c, lw=2, ls=ls, label=nm)
    bx.axvline(5, color=INK, lw=1, zorder=1); bx.axvline(10, color=INK, lw=1, ls=DOT, zorder=1); bx.axhline(80, color=INK, lw=1, ls=DOT, zorder=1); bx.text(29.8, 78.5, "80% power", fontsize=8, color=SOFT, ha="right", va="top")
    bx.set(ylim=(0, 102), xlim=(0, 30.4), xlabel="FPR at the new setting (%)", ylabel="Interval rejected (%)"); bx.set_yticks([0, 20, 40, 60, 80, 100])
    bx.legend(frameon=True, framealpha=1, edgecolor="white", fontsize=7.5, loc="lower right", borderpad=.2, handlelength=1.6, labelspacing=.35); bx.set_title("(b) Probability of rejecting the interval", loc="left", fontsize=10)
    fig.legend(handles=[key(BLUE, "Fixed size", size=7), key(ORANGE, "Sequential (average, and middle 80% of runs)", size=7), Line2D([], [], color=INK, marker="o", ls="none", ms=6.5, mfc="white", mew=1.6, label="CLSI 20-person procedure (average, and range)")],
               loc="outside lower center", ncols=3, frameon=False, fontsize=8.5, handletextpad=.2, columnspacing=1.4)
    save(fig, dst, "fig1-sample-size")


def figs1(dst):
    """Sample size against the FPR at the new setting, on both sides of 5%."""
    sides = (np.round(np.arange(.005, .0351, .0025), 4), np.round(np.arange(.07, .2501, .005), 4))
    lo, hi = vb.mixture_bounds(9000, 1, 19)
    fig, ax = plt.subplots(figsize=(5.2, 3.8), layout="constrained")
    ax.axhspan(20, 40, color="#ececec", lw=0, zorder=0); ax.text(5.5, 28, "CLSI 20-person procedure", va="center", fontsize=8, color=SOFT)
    for i, P in enumerate(sides):
        fixed = [vb.first_n(lambda n: vb.np_power(n, p), .8) for p in P]
        named = [vb.sprt_exact(p, .2)[0] for p in P]
        free = [vb.summary(*vb.walk(p, lo, hi, 9000))["mean"] for p in P]
        for y, c, ls, nm in ((free, PURPLE, "-", "Sequential, FPR not specified"), (fixed, BLUE, "-", "Fixed size, FPR specified"), (named, ORANGE, (0, (5, 2)), "Sequential, FPR specified")):
            ax.plot(100 * P, y, color=c, lw=2, ls=ls, label=nm if i else None)
    ax.axvline(5, color=INK, lw=1, zorder=1)
    ax.set(yscale="log", ylim=(8, 5200), xlim=(0, 25.4), xlabel="FPR at the new setting (%)", ylabel="Healthy individuals required")
    ax.set_yticks([10, 20, 40, 100, 200, 500, 1000]); ax.set_yticklabels(["10", "20", "40", "100", "200", "500", "1,000"]); ax.minorticks_off(); ax.set_xticks([0, 5, 10, 15, 20, 25])
    ax.legend(frameon=False, fontsize=8, loc="upper right")
    save(fig, dst, "figS1-all-rates")


def whisker(ax, y, r, marker="o", size=30):
    c = SHADE.get(r.cls, REST)
    ax.plot([100 * r.total_lo, 100 * r.total_hi], [y, y], color=c, lw=1.3, alpha=.75, zorder=2, solid_capstyle="butt")
    ax.scatter([100 * r.total], [y], s=size, marker=marker, color=c, edgecolor="white", linewidth=.6, zorder=3)


def guides(ax):
    ax.axvline(5, color=INK, lw=1, zorder=1); ax.axvline(10, color=INK, lw=1, ls=DOT, zorder=1); ax.grid(axis="y", visible=False)


def fig2(a, dst):
    """Every transferred blood test interval, with its confidence interval."""
    order = a[a.transfer == "T2"].groupby("analyte").total.mean().sort_values().index
    fig, axes = plt.subplots(1, 3, figsize=(7.6, 6.6), layout="constrained", sharex=True, sharey=True)
    for ax, t, nm in zip(axes, ("T1", "T2", "T3"), ("(a) Same laboratory", "(b) New laboratory and\nanalyzer make", "(c) Same laboratory,\nnewer analyzer")):
        d = a[a.transfer == t]; guides(ax)
        for i in range(0, len(order), 2):
            ax.axhspan(i - .5, i + .5, color="#f6f6f6", lw=0, zorder=0)
        for r in d.itertuples():
            whisker(ax, order.get_loc(r.analyte) + (.19 if r.sex == "female" else -.19), r, "o" if r.sex == "female" else "D", 28 if r.sex == "female" else 20)
        ax.set_title(nm, loc="left", fontsize=10); ax.set(xlim=(0, 33), ylim=(-.6, len(order) - .4)); ax.set_xticks([0, 5, 10, 20, 30]); ax.tick_params(axis="y", length=0)
    axes[0].set_yticks(range(len(order))); axes[0].set_yticklabels([LONG.get(x, x) for x in order], color=INK)
    axes[1].set_xlabel("False positive rate at the new setting (%)")
    fig.legend(handles=[key(SOFT, "Women"), key(SOFT, "Men", "D", 5), key(BLUE, "Doubled", "s"), key(ORANGE, "Halved", "s"), key(REST, "Neither", "s")], loc="outside lower center", ncols=5, frameon=False, fontsize=8.5, handletextpad=.2)
    save(fig, dst, "fig2-blood-tests")


def fig3(b, dst):
    """Every transferred brain chart interval, with its confidence interval."""
    n = b.groupby("site").n.first(); order = sorted(n.index, key=lambda s: b[b.site == s].total.mean())
    fig, axes = plt.subplots(1, 3, figsize=(7.6, 3), layout="constrained", sharex=True, sharey=True)
    for ax, m, nm in zip(axes, ("cortical_gmv", "mean_thickness", None), ("(a) Cortical gray matter volume", "(b) Mean cortical thickness", "(c) Right entorhinal thickness")):
        d = b[b.measure == m] if m else b[~b.measure.isin(["cortical_gmv", "mean_thickness"])]
        assert len(d) == 7; guides(ax)
        for i in range(0, len(order), 2):
            ax.axhspan(i - .5, i + .5, color="#f6f6f6", lw=0, zorder=0)
        for r in d.itertuples():
            whisker(ax, order.index(r.site), r, "o", 36)
        ax.set_title(nm, loc="left", fontsize=9.5); ax.set(xlim=(0, 40), ylim=(-.6, 6.6)); ax.set_xticks([0, 5, 10, 20, 30, 40]); ax.tick_params(axis="y", length=0)
    axes[0].set_yticks(range(7)); axes[0].set_yticklabels([f"Site {s} (n = {n[s]})" for s in order], color=INK)
    axes[1].set_xlabel("False positive rate at the new site (%)")
    fig.legend(handles=[key(BLUE, "Doubled"), key(REST, "Not doubled")], loc="outside lower center", ncols=2, frameon=False, fontsize=8.5, handletextpad=.2)
    save(fig, dst, "fig3-brain-charts")


def strip(ax, y, v, c, avg, fmt, unit=""):
    """A row of dots with its middle marked and written at the right."""
    v = np.sort(np.asarray(v, float)); off = np.resize([0, .07, -.07], len(v))
    ax.scatter(v, y + off, s=24, color=c, edgecolor="white", linewidth=.6, alpha=.9, zorder=3)
    m = avg(v); ax.plot([m, m], [y - .17, y + .17], color=INK, lw=2, zorder=4, solid_capstyle="butt")
    ax.text(1.02, y, fmt.format(m) + unit, transform=ax.get_yaxis_transform(), va="center", fontsize=8.5, color=INK)


def fig4(a, b, s, dst):
    """What verification of the doubled intervals takes."""
    A, B = a[a.cls == "doubled"], b[b.cls == "doubled"]
    s1, s2 = s[s.data == "blood tests"], s[(s.data == "brain charts") & (s.family == "BCT")]
    n95 = lambda d: [vb.first_n(lambda n: vb.np_power(n, p), .95) for p in d.total]
    rows = (("Fixed size,\nFPR specified", s1.fixed_named, s2.fixed_named), ("Fixed size, FPR\nspecified, 95% power", n95(A), n95(B)), ("Fixed size,\nFPR not specified", s1.fixed_not_named, s2.fixed_not_named),
            ("Sequential,\nFPR specified", s1.one_by_one_named_mean, s2.one_by_one_named_mean), ("Sequential,\nFPR not specified", s1.one_by_one_not_named_mean, s2.one_by_one_not_named_mean))
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.6, 4), layout="constrained", width_ratios=(1.25, 1))
    ax.axvspan(20, 40, color="#ececec", lw=0, zorder=0); ax.text(28.3, 4.52, "20-person\nprocedure", ha="center", va="bottom", fontsize=7.5, color=SOFT, linespacing=.95)
    for i, (nm, x, y) in enumerate(rows):
        strip(ax, 4 - i + .2, x, BLUE, np.median, "{:.0f}"); strip(ax, 4 - i - .2, y, ORANGE, np.median, "{:.0f}")
    ax.set(xscale="log", xlim=(6.5, 330), ylim=(-.5, 5), xlabel="Healthy individuals required"); ax.set_xticks([10, 20, 40, 100, 200]); ax.set_xticklabels(["10", "20", "40", "100", "200"]); ax.minorticks_off()
    ax.set_yticks(range(5)); ax.set_yticklabels([r[0] for r in rows][::-1], color=INK); ax.set_title("(a) Required sample size", loc="left", fontsize=10)
    rows = (("Best fixed size,\nn = 164", lambda p: vb.np_power(164, p)), ("20-person,\none round", lambda p: vb.clsi(p, 1)[0]), ("20-person,\ntwo rounds", lambda p: vb.clsi(p, 2)[0]))
    for i, (nm, f) in enumerate(rows):
        strip(bx, 2 - i + .2, [100 * f(p) for p in A.total], BLUE, np.mean, "{:.0f}", "%"); strip(bx, 2 - i - .2, [100 * f(p) for p in B.total], ORANGE, np.mean, "{:.0f}", "%")
    bx.axvline(80, color=INK, lw=1, ls=DOT, zorder=1); bx.text(79, 2.5, "80% power", ha="right", va="bottom", fontsize=8, color=SOFT)
    bx.set(xlim=(0, 102), ylim=(-.5, 2.75), xlabel="Interval rejected (%)"); bx.set_yticks(range(3)); bx.set_yticklabels([r[0] for r in rows][::-1], color=INK); bx.set_title("(b) Probability of rejecting the interval", loc="left", fontsize=10)
    for x in (ax, bx):
        x.grid(axis="y", visible=False); x.tick_params(axis="y", length=0)
    fig.legend(handles=[key(BLUE, "Blood tests"), key(ORANGE, "Brain charts"), Line2D([], [], color=INK, marker="|", ls="none", ms=10, mew=2, label="Median (a) or mean (b)")], loc="outside lower center", ncols=3, frameon=False, fontsize=8.5, handletextpad=.2)
    save(fig, dst, "fig4-doubled-intervals")


def figs2(a, b, dst):
    """The two ends of every interval."""
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.7), layout="constrained", sharey=True)
    for ax, d, nm in zip(axes, (a, b), ("(a) Blood tests", "(b) Brain charts")):
        one = d.tail_doubled.astype(bool) & (d.cls != "doubled")
        for m, c, z in ((~one & (d.cls != "doubled"), REST, 2), (d.cls == "doubled", BLUE, 3), (one, ORANGE, 4)):
            ax.scatter(100 * d.below[m], 100 * d.above[m], s=30, color=c, edgecolor="white", linewidth=.6, zorder=z, clip_on=False)
        for f in (ax.axvline, ax.axhline):
            f(2.5, color=INK, lw=1, zorder=1); f(5, color=INK, lw=1, ls=DOT, zorder=1)
        ax.set(xlim=(0, 25), ylim=(0, 25), xlabel="Below the interval (%)"); ax.set_title(nm, loc="left", fontsize=10)
    axes[0].set_ylabel("Above the interval (%)")
    fig.legend(handles=[key(BLUE, "Total doubled"), key(ORANGE, "Only one end doubled"), key(REST, "Neither")], loc="outside lower center", ncols=3, frameon=False, fontsize=8.5, handletextpad=.2)
    save(fig, dst, "figS2-two-ends"); return [int((d.tail_doubled.astype(bool) & (d.cls != "doubled")).sum()) for d in (a, b)]


if __name__ == "__main__":
    res, dst = sys.argv[1:3]
    os.makedirs(dst, exist_ok=True)
    a, b, s = load(res)
    fig1(dst); figs1(dst); fig2(a, dst); fig3(b, dst); fig4(a, b, s, dst); print("one end only:", figs2(a, b, dst))
