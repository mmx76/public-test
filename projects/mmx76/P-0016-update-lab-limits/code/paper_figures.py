"""Figures of the manuscript, from summary tables only. Written by AI (Claude).

    python3 paper_figures.py --results <P-0016 results folder> --curves <folder curves.py wrote to> --figures <folder>
"""
import argparse, os
import numpy as np
import pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK, SOFT, GRID = "#191919", "#5f5f5f", "#e4e4e4"
NO, UP, ALL, WIN = "#7a7a7a", "#257de0", "#f47230", "#008a17"
plt.rcParams.update({"font.size": 9, "font.family": ["Liberation Sans", "DejaVu Sans"], "axes.edgecolor": SOFT, "axes.labelcolor": INK, "text.color": INK,
                     "xtick.color": SOFT, "ytick.color": SOFT, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
                     "grid.linewidth": .6, "axes.axisbelow": True})
NAMES = {"Alkaline phosphatase": "ALP"}


def lines(ax):
    ax.axhline(5, color=INK, lw=1, zorder=1); ax.axhline(10, color=INK, lw=1, ls=(0, (1, 2)), zorder=1)


def changes(ax, text=False):
    for x in (200, 700):
        ax.axvline(x, color=SOFT, lw=.8, ls=(0, (4, 3)), zorder=1)
    if text:
        top = ax.get_ylim()[1]
        ax.text(208, top * .985, "new laboratory\nand analyzer", fontsize=7.5, color=SOFT, va="top")
        ax.text(708, top * .985, "newer analyzer", fontsize=7.5, color=SOFT, va="top")


def save(fig, d, name):
    fig.savefig(os.path.join(d, name + ".png"), dpi=300, facecolor="white"); plt.close(fig)


def fig1(C, dst):
    t = pd.read_csv(os.path.join(C, "curves_by_test.tsv"), sep="\t")
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.6), sharey=True, layout="constrained")
    for ax, nm, col, title in zip(axs, ("never", "updated"), (NO, UP), ("(a) Never updated", "(b) Updated")):
        cols = [c for c in t if c.endswith(": " + nm)]
        ax.set(ylim=(0, 32), xlim=(0, 1200), xticks=[0, 200, 400, 700, 1000, 1200], xlabel="Healthy samples")
        lines(ax); changes(ax, True)
        for c in cols:
            ax.plot(t["sample"], 100 * t[c], color=col, lw=.9, alpha=.55, zorder=3)
        ax.plot(t["sample"], 100 * t[cols].mean(axis=1), color=INK, lw=2.4, zorder=4, label="Average of 19 tests")
        ax.set_title(title, loc="left", fontsize=10); ax.grid(axis="x", visible=False)
        if nm == "never":
            for c in cols:                                        # name the tests that are over 10% at the end of a cycle
                y = 100 * t[c].iloc[-1]
                if y > 10:
                    n = c.split(":")[0]; ax.text(1190, y + .35, NAMES.get(n, n), fontsize=7.5, color=SOFT, ha="right")
    axs[1].plot([], [], color=UP, lw=.9, alpha=.8, label="One blood test"); axs[1].legend(frameon=False, fontsize=8, loc="upper right", bbox_to_anchor=(1, .86))
    axs[0].set_ylabel("False positive rate (%)"); save(fig, dst, "fig1-after-a-change")


def fig2(C, dst):
    t = pd.read_csv(os.path.join(C, "curves_example.tsv"), sep="\t")
    fig, axs = plt.subplots(1, 4, figsize=(9, 2.9), sharex=True, sharey=True, layout="constrained")
    for ax, k, col, nm, p in zip(axs, ("fixed", "all", "window", "restart"), (NO, ALL, WIN, UP), ("Never updated", "All samples", "Last 79 samples", "Since the last change"), "abcd"):
        ax.fill_between(t["sample"], 100 * t[k + "_low"], 100 * t[k + "_high"], color=col, alpha=.22, lw=0); lines(ax); changes(ax)
        ax.plot(t["sample"], 100 * t[k], color=col, lw=2)
        ax.set(ylim=(0, 25), xlim=(0, 1200), xticks=[0, 200, 700, 1200]); ax.set_title(f"({p}) {nm}", loc="left", fontsize=9); ax.grid(axis="x", visible=False)
    axs[0].set_ylabel("False positive rate (%)"); fig.supxlabel("Healthy samples", fontsize=9); save(fig, dst, "fig2-one-test")


def fig3(R, C, dst):
    b = pd.read_csv(os.path.join(R, "nhanes_by_blood_test.tsv"), sep="\t").sort_values("never_unhealthy_flagged")
    s = pd.read_csv(os.path.join(C, "shares.tsv"), sep="\t")
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.4, 4.1), layout="constrained", width_ratios=(1.15, 1)); y = np.arange(len(b))
    ax.hlines(y, 100 * b.restart_unhealthy_flagged, 100 * b.never_unhealthy_flagged, color="#c9c9c9", lw=1.6, zorder=2)
    ax.scatter(100 * b.never_unhealthy_flagged, y, s=24, color=NO, zorder=3, label="Never updated"); ax.scatter(100 * b.restart_unhealthy_flagged, y, s=24, color=UP, zorder=3, label="Updated")
    ax.set(yticks=y, xlim=(0, 13), xlabel="Unhealthy people flagged (%)"); ax.set_yticklabels(b.blood_test, color=INK, fontsize=8); ax.grid(axis="y", visible=False)
    ax.set_title("(a) By blood test, 20% unhealthy", loc="left", fontsize=9.5); ax.legend(frameon=False, fontsize=8, loc="lower right")
    x = [0, 5, 10, 20, 50]; order = ["healthy", "contaminated_05", "contaminated_10", "contaminated_20", "contaminated_50"]
    g = lambda rule, col: 100 * s[s.rule == rule].set_index("stream").loc[order, col].to_numpy()
    for rule, col, nm in (("fixed", NO, "Never updated"), ("restart", UP, "Updated")):
        bx.plot(x, g(rule, "unhealthy_flagged"), color=col, lw=2, marker="o", ms=5, mec="white", mew=.7, label=f"{nm}: unhealthy people")
        bx.plot(x, g(rule, "healthy_flagged"), color=col, lw=1.6, ls=(0, (4, 2)), marker="o", ms=4.5, mfc="white", mec=col, label=f"{nm}: healthy people")
    bx.set(xticks=x, ylim=(0, 13), xlabel="Unhealthy people among the samples (%)", ylabel="People flagged (%)"); bx.axhline(5, color=INK, lw=1, zorder=1)
    bx.set_title("(b) Average of 19 tests", loc="left", fontsize=9.5); bx.legend(frameon=False, fontsize=8, loc="upper right"); save(fig, dst, "fig3-unhealthy-samples")


def fig4(R, dst):
    t = pd.read_csv(os.path.join(R, "simulated_streams_no_covariates.tsv"), sep="\t").set_index(["case", "method"]).recovery
    cases = [("change_15", "Values rise (15% outside),\nafter 200 samples"), ("change_20", "Values rise (20% outside),\nafter 200 samples"), ("change_20_late", "Values rise (20% outside),\nafter 500 samples"),
             ("change_40", "Values rise (40% outside),\nafter 200 samples"), ("spread_up", "Values spread out (20% outside),\nafter 200 samples")]
    fig, ax = plt.subplots(figsize=(6.6, 3.4), layout="constrained"); y = np.arange(len(cases))[::-1]
    v = {k: np.array([t[c, "conformal_" + k] for c, _ in cases]) for k in ("all", "window", "restart")}
    ax.hlines(y, np.minimum(v["window"], v["restart"]), v["all"], color="#c9c9c9", lw=1.6, zorder=2)
    for k, col, nm, mark in (("all", ALL, "All samples", "o"), ("window", WIN, "Last 79 samples", "s"), ("restart", UP, "Since the last change", "D")):
        ax.scatter(v[k], y, s=38, color=col, marker=mark, edgecolor="white", lw=.7, zorder=3, label=nm)
    for a, b in zip(v["all"], y):
        ax.text(a + 3, b, f"{a:.0f}", va="center", fontsize=8, color=SOFT)
    ax.set(yticks=y, xlim=(0, 146), ylim=(-.6, len(cases) - .4), xlabel="Healthy samples needed after the change"); ax.set_yticklabels([n for _, n in cases], color=INK, fontsize=8)
    ax.grid(axis="y", visible=False); fig.legend(*ax.get_legend_handles_labels(), frameon=False, fontsize=8, loc="outside upper center", ncols=3); save(fig, dst, "fig4-samples-after-a-change")


def figS1(C, dst):
    t = pd.read_csv(os.path.join(C, "curves_refit.tsv"), sep="\t")
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.3), layout="constrained")
    for ax, k, ttl, yl, top in zip(axs, ("rate", "age_gap"), ("(a) False positive rate", "(b) Distance from 5% in each age group"), ("False positive rate (%)", "Average distance (points)"), (22, 20)):
        if k == "rate":
            lines(ax)
        for m, col, nm in (("moved", UP, "Transferred interval moved"), ("refitted", ALL, "Interval refitted")):
            ax.plot(t.samples, 100 * t[f"{m}_{k}"], color=col, lw=2, label=nm)
        ax.set(xlabel="Healthy samples", ylabel=yl, xlim=(20, 500), ylim=(0, None), xticks=[20, 100, 200, 300, 400, 500]); ax.set_title(ttl, loc="left", fontsize=9.5)
    axs[1].legend(frameon=False, fontsize=8.5); save(fig, dst, "figS1-move-or-refit")


def figS2(R, dst):
    t = pd.read_csv(os.path.join(R, "ixi_blocks.tsv"), sep="\t"); x = np.append(t.first_person.to_numpy(), 338)
    fig, ax = plt.subplots(figsize=(6.4, 3.3), layout="constrained"); lines(ax)
    mid = (x[:-1] + x[1:]) / 2
    for k, col, nm in (("conformal_fixed", NO, "Never updated"), ("conformal_all", ALL, "All samples"), ("conformal_window", WIN, "Last 79 samples"), ("conformal_restart", UP, "Since the last change")):
        ax.plot(mid, 100 * t[k], color=col, lw=2, marker="o", ms=4, mec="white", mew=.6, label=nm)
    ax.axvline(157.5, color=SOFT, lw=.8, ls=(0, (4, 3))); ax.set(ylim=(0, 21), yticks=[0, 5, 10, 15, 20], xlabel="People, in order of scan date at each hospital", ylabel="Measurements outside (%)")
    ax.text(150, 20.4, "Guy's Hospital", ha="right", va="top", fontsize=8, color=SOFT); ax.text(165, 20.4, "Hammersmith Hospital", va="top", fontsize=8, color=SOFT)
    fig.legend(*ax.get_legend_handles_labels(), frameon=False, fontsize=8, loc="outside upper center", ncols=4); save(fig, dst, "figS2-brain-scans")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ("results", "curves", "figures"):
        ap.add_argument("--" + k, required=True)
    a = ap.parse_args(); os.makedirs(a.figures, exist_ok=True)
    figS2(a.results, a.figures); fig4(a.results, a.figures)
    fig1(a.curves, a.figures); fig2(a.curves, a.figures); fig3(a.results, a.curves, a.figures); figS1(a.curves, a.figures)
