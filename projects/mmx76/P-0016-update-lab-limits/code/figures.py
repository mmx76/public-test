"""Figures of the article, and the averaged curves behind them. Written by AI (Claude).

    python3 figures.py --out <run folder with nhanes/ and sim/> --tables <results folder> --figures <folder for PNG files>
Only averages over streams are used. Points along the average curves are saved as figure_curves.tsv.
"""
import argparse, os
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import analyse

INK, SOFT, GRID = "#191919", "#5f5f5f", "#e4e4e4"
NEVER, UPDATE, ALL, NEW = "#f47230", "#257de0", "#00b894", "#ee7fac"
plt.rcParams.update({"font.size": 9, "font.family": ["Liberation Sans", "DejaVu Sans"], "axes.edgecolor": SOFT, "axes.labelcolor": INK,
                     "text.color": INK, "xtick.color": SOFT, "ytick.color": SOFT, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": .6, "axes.axisbelow": True})
KEEP = []


def keep(figure, line, x, y):
    KEEP.extend((figure, line, a, b) for a, b in zip(x, y))


def limits(ax):
    ax.axhline(5, color=INK, lw=1, zorder=1); ax.axhline(10, color=INK, lw=1, ls=(0, (1, 2)), zorder=1)


def save(fig, folder, name):
    fig.savefig(os.path.join(folder, name + ".png"), dpi=300, facecolor="white"); plt.close(fig)


def by_test(R, stream, rule, what):
    return {a: 100 * np.mean(v, axis=0) for a, v in R.curves(stream, "age", rule, what).items()}


def fig1(R, folder):
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.6), sharey=True, layout="constrained"); fig.get_layout_engine().set(wspace=.06)
    for ax, rule, col, title in ((axs[0], "fixed", NEVER, "(a) Borrowed interval, never updated"), (axs[1], "restart", UPDATE, "(b) Borrowed interval, updated")):
        c = by_test(R, "timeline", rule, "average"); n = len(next(iter(c.values()))); x = np.arange(n)
        for v in c.values():
            ax.plot(x, v, color=col, lw=.8, alpha=.45)
        m = np.mean(list(c.values()), axis=0); ax.plot(x, m, color=col, lw=2.8)
        for i in (200, 700):
            ax.axvline(i, color=SOFT, lw=.8, ls=(0, (4, 3)))
        limits(ax); ax.set(ylim=(0, 32), xlim=(0, 1200), xticks=[0, 200, 700, 1200], xlabel="Healthy samples so far")
        ax.set_title(title, loc="left", fontsize=10); ax.grid(axis="x", visible=False)
        for i, t in ((100, "2015-16"), (450, "2017-18:\nnew laboratory\nand analyzer"), (950, "2021-23:\nnewer analyzer")):
            ax.text(i, 31.5, t, ha="center", va="top", fontsize=7.5, color=SOFT, bbox=dict(fc="white", ec="none", pad=1))
        name = "never updated" if rule == "fixed" else "updated"
        keep("1", f"{name}, average of the 19 blood tests", x[::20], m[::20])
    axs[0].set_ylabel("False positive rate (%)")
    save(fig, folder, "fig1-analyzer-change")


def fig2(R, out, folder):
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.4, 3.5), layout="constrained"); S = [0, 5, 10, 20, 50]
    one = lambda s, rule: np.mean([v[500] for v in by_test(R, "healthy" if s == 0 else f"contaminated_{s:02d}", rule, "unwell_flagged").values()])
    nev, upd = [one(s, "fixed") for s in S], [one(s, "restart") for s in S]
    z = lambda s: np.load(os.path.join(out, "sim", f"contaminated_{s:02d}_no_covariates.npz"))
    un, uu = [100 * z(s)["fixed/unwell_flagged"][500] for s in S[1:]], [100 * z(s)["conformal_restart/unwell_flagged"][500] for s in S[1:]]
    for a, x, n, u, top, t, lab in ((ax, S, nev, upd, 10, "(a) Real blood tests, average of 19", "a"), (bx, S[1:], un, uu, 60, "(b) Simulated, values shifted by 2 SD", "b")):
        a.plot(x, n, color=NEVER, lw=2.2, marker="o", ms=6, mec="white"); a.plot(x, u, color=UPDATE, lw=2.2, marker="o", ms=6, mec="white")
        a.set(ylim=(0, top), xlim=(-2, 53), xticks=x, xlabel="Samples from unhealthy people (%)"); a.set_title(t, loc="left", fontsize=10)
        keep("2" + lab, "never updated", x, n); keep("2" + lab, "updated", x, u)
    ax.text(50, nev[-1] + .3, "never updated", ha="right", va="bottom"); ax.text(50, upd[-1] - .35, "updated", ha="right", va="top")
    bx.text(50, un[-1] + 1.5, "never updated", ha="right", va="bottom"); bx.text(50, uu[-1] + 2, "updated", ha="right", va="bottom")
    ax.set_ylabel("Unhealthy people flagged (%)")
    save(fig, folder, "fig2-unhealthy-mixed-in")


def fig3(F, out, folder):
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.4, 3.5), sharey=True, layout="constrained"); fig.get_layout_engine().set(wspace=.06)
    g = next(v["grid"] for k, v in F.d.items() if k[2] == "healthy")
    for kind, col, nm in (("refit", NEW, "new interval"), ("age_grid", UPDATE, "adjusted borrowed interval")):
        m = 100 * np.mean([np.mean(v, axis=0) for v in F.curves("healthy", kind, "all", "average").values()], axis=0)
        ax.plot(g, m, color=col, lw=2.2); keep("3a", nm, g, m)
    limits(ax); ax.set(xlim=(0, 300), ylim=(0, 30), xticks=[20, 60, 100, 200, 300], xlabel="Healthy local samples", ylabel="False positive rate (%)")
    ax.set_title("(a) Adjusting or starting over, blood tests", loc="left", fontsize=10)
    ax.text(66, 11.6, "new interval", va="bottom"); ax.text(300, 3.4, "adjusted borrowed interval", ha="right", va="top")
    z = np.load(os.path.join(out, "sim", "change_20_late_no_covariates.npz")); x = np.arange(0, 201)
    for k, col, ls, nm in (("fixed", NEVER, "-", "never updated"), ("conformal_all", ALL, "-", "keep all samples"), ("conformal_window", SOFT, (0, (4, 2)), "keep the last 79"), ("conformal_restart", UPDATE, "-", "start afresh at an alarm")):
        v = 100 * z[k + "/average"][500:701]; bx.plot(x, v, color=col, lw=2.2, ls=ls, label=nm); keep("3b", nm, x[::10], v[::10])
    limits(bx); bx.set(xlim=(0, 200), xticks=range(0, 201, 50), xlabel="Samples since the change"); bx.set_title("(b) Which samples to keep, simulated", loc="left", fontsize=10)
    bx.legend(frameon=False, fontsize=8.5, loc="upper right")
    save(fig, folder, "fig3-how-to-update")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k in ("out", "tables", "figures"):
        ap.add_argument("--" + k, required=True)
    a = ap.parse_args(); os.makedirs(a.figures, exist_ok=True)
    R, F = analyse.Runs(os.path.join(a.out, "nhanes")), analyse.Runs(os.path.join(a.out, "nhanes"), refit=True)
    fig1(R, a.figures); fig2(R, a.out, a.figures); fig3(F, a.out, a.figures)
    open(os.path.join(a.tables, "figure_curves.tsv"), "w").write("figure\tline\tsamples_or_percent_unhealthy\trate_percent\n" + "".join(f"{f}\t{l}\t{x}\t{y:.3f}\n" for f, l, x, y in KEEP))
