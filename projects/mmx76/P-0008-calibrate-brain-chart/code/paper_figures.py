"""Figures of the P-0008 manuscript and its supplement, from summary results only.
Usage: python3 paper_figures.py out_dir out_more_dir results_dir figures_dir"""
import glob, os, sys, warnings
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from summarise import band, distance
from run import MAIN
from report import GLOBAL, site_table
warnings.filterwarnings("ignore", category=RuntimeWarning)
INK, SOFT, GRID = "#191919", "#5f5f5f", "#e4e4e4"; ML, SH, RF, NO = "#f47230", "#257de0", "#008a17", "#7a7a7a"
A = {"plain": ("MLE", ML, (0, (4, 2)), "white"), "adjusted": ("MLE + prediction", ML, "-", ML), "ebplain": ("Shrinkage", SH, (0, (4, 2)), "white"), "eb": ("Shrinkage + prediction", SH, "-", SH), "reform": ("ReForm", RF, "-", RF)}
plt.rcParams.update({"font.size": 9, "font.family": ["Liberation Sans", "DejaVu Sans"], "axes.edgecolor": SOFT, "axes.labelcolor": INK, "text.color": INK, "xtick.color": SOFT, "ytick.color": SOFT, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True, "grid.color": GRID, "grid.linewidth": .6, "axes.axisbelow": True})
def lines(ax): ax.axhline(5, color=INK, lw=1, zorder=1); ax.axhline(10, color=INK, lw=1, ls=(0, (1, 2)), zorder=1)
def save(fig, d, name): fig.savefig(f"{d}/{name}.png", dpi=300, facecolor="white"); plt.close(fig)
def load(d): t = pd.concat(pd.read_csv(f) for f in glob.glob(f"{d}/*.csv")); return t[~t.measure.isin(GLOBAL)]

def fig1(t, dst):
    fig, axs = plt.subplots(1, 2, figsize=(6.9, 3.3), sharey=True, layout="constrained"); g = np.random.default_rng(1)
    for ax, f, p in zip(axs, ("GG", "BCT"), "ab"):
        u = t[(t.family == f) & (t.arm == "unadjusted")]; u = u.assign(kind=u.measure.str.extract(r"_([a-z]+)$")[0]); lines(ax)
        for i, k in enumerate((None, "thickness", "area", "volume")):
            v = 100 * (u if k is None else u[u.kind == k]).groupby("site").total.mean(); ax.scatter(i + g.uniform(-.2, .2, len(v)), v, s=20, color=SH if k is None else NO, alpha=.75, edgecolor="white", linewidth=.6, zorder=3)
            ax.plot([i - .32, i + .32], [v.mean()] * 2, color=INK, lw=2.4, zorder=4); ax.text(i + .35, v.mean(), f"{v.mean():.1f}", va="center", fontsize=8.5)
        ax.set(xticks=range(4), ylim=(0, 26), xlim=(-.5, 3.7)); ax.set_xticklabels(["All 204", "Thickness", "Area", "Volume"], color=INK); ax.set_title(f"({p}) {f} charts", loc="left", fontsize=10); ax.grid(axis="x", visible=False)
    axs[0].set_ylabel("False positive rate at a new site (%)"); save(fig, dst, "fig1-unadjusted")

def fig2(t, dst, f, name):
    c = t[(t.family == f) & t.n.isin(MAIN)]; w = 100 * site_table(c, "total").dropna(axis=0); fig, axs = plt.subplots(1, 5, figsize=(9, 2.9), sharex=True, sharey=True, layout="constrained")
    for ax, (a, (nm, col, ls, _)), p in zip(axs, A.items(), "abcde"):
        q = c[(c.arm == a) & c.beta_a.notna()]; B = 100 * np.array([band(*(q[q.n == n].pivot(index="site", columns="measure", values=k).to_numpy() for k in ("beta_a", "beta_b"))) for n in MAIN])
        ax.fill_between(MAIN, B[:, 0], B[:, 1], color=col, alpha=.2, lw=0); lines(ax); ax.plot(MAIN, w.xs(a, axis=1, level="arm")[MAIN].mean(), color=col, lw=2.2, marker="o", ms=4, mec="white", mew=.6)
        ax.set(ylim=(0, 40), xticks=[5, 20, 35, 50]); ax.set_title(f"({p}) {nm}", loc="left", fontsize=9)
    axs[0].set_ylabel("False positive rate (%)"); fig.supxlabel("Local controls", fontsize=9); axs[4].text(50, 10.5, "double the target", ha="right", fontsize=7.5, color=SOFT); axs[4].text(50, .6, "target 5%: solid line", ha="right", fontsize=7.5, color=SOFT); save(fig, dst, name)

def fig3(t, res, dst, f, name):
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.4, 3.5), layout="constrained"); q = t[(t.family == f) & t.n.isin(MAIN) & t.beta_a.notna()]; q = q.assign(d=100 * distance(q.beta_a.to_numpy(), q.beta_b.to_numpy())); w = site_table(q, "d")
    for a, (nm, col, ls, face) in A.items(): ax.plot(MAIN, w.xs(a, axis=1, level="arm").mean().reindex(MAIN), color=col, lw=2, ls=ls, marker="o", ms=5, mfc=face, mec=col, mew=1.2, label=nm)
    ax.set(ylim=(0, 15), xticks=[5, 10, 20, 30, 40, 50], xlabel="Local controls", ylabel="Average distance from 5% (points)"); ax.set_title("(a) How far one sample lands from the target", loc="left", fontsize=9.5); ax.legend(frameon=False, fontsize=8.5)
    s = pd.read_csv(f"{res}/empirical-bayes-unusual-sites.csv"); s = s[s.family == f]; x = np.arange(len(s)); lines(bx)
    for a, k in (("adjusted", "adjusted_10"), ("eb", "eb_10")): nm, col, ls, face = A[a]; bx.plot(x, 100 * s[k], color=col, lw=2, marker="o", ms=6, mec="white", mew=.8, label=nm)
    bx.set(xticks=x, ylim=(0, 15), ylabel="False positive rate (%)", xlabel="Site's spread against the chart's training sites (SD)"); bx.set_xticklabels(["below −2", "−2 to −1", "−1 to 1", "1 to 2", "above 2"], color=INK, fontsize=8)
    bx.set_title("(b) With 10 controls, by how unusual the site is", loc="left", fontsize=9.5); bx.legend(frameon=False, fontsize=8.5, loc="upper left"); save(fig, dst, name)

def figS(t, more, dst, name):
    fig, axs = plt.subplots(1, 2, figsize=(7.4, 3.4), sharey=True, layout="constrained"); R = [("loc", "1: location", "#257de0"), ("plain", "2: and scale (MLE)", ML), ("three", "3: and skewness", "#ee7fac"), ("four", "4: and tail weight", "#7a7a7a")]
    for ax, f, p in zip(axs, ("GG", "BCT"), "ab"):
        lines(ax)
        for a, nm, col in R:
            q = (more if a in ("three", "four") else t); q = q[(q.family == f) & (q.arm == a) & q.n.isin(MAIN)]
            if len(q): ax.plot(MAIN, 100 * q.groupby(["n", "site"]).total.mean().groupby("n").mean().reindex(MAIN), color=col, lw=2, marker="o", ms=4.5, mec="white", mew=.7, label=nm)
        ax.set(ylim=(0, 24), xticks=[5, 10, 20, 30, 40, 50], xlabel="Local controls"); ax.set_title(f"({p}) {f} charts", loc="left", fontsize=10)
    axs[0].set_ylabel("False positive rate (%)"); axs[1].legend(frameon=False, fontsize=8.5, title="Parameters re-estimated", title_fontsize=8.5); save(fig, dst, name)

def figA(res, dst, name):
    T = [("ebplain", "Lifespan charts' code (2022)"), ("plain", "gamlss2charts"), ("reform", "ReForm"), ("eb", "This study, combined")]
    q = pd.read_csv(f"{res}/controls-by-method.csv"); q = q[(q.family == "GG") & (q.measures == "all regions")]; fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.4, 3.5), layout="constrained"); lines(ax); lines(bx); N = [5, 10, 20, 30, 50]
    for i, (a, nm) in enumerate(T):
        _, col, ls, face = A[a]; w = q[q.method == a].set_index("controls"); m = w.loc[[n for n in MAIN if n in w.index]]; ax.plot(m.index, 100 * m.rate, color=col, lw=2, ls=ls, marker="o", ms=5, mfc=face, mec=col, mew=1.2, label=nm)
        x = np.arange(len(N)) + (i - 1.5) * .19; v = 100 * w.loc[N]; bx.vlines(x, v.band_low, v.band_high, color=col, lw=2, ls=ls if ls == "-" else (0, (2, 1))); bx.scatter(x, v.rate, s=26, facecolor=face, edgecolor=col, linewidth=1.2, zorder=3)
    ax.set(ylim=(0, 40), xticks=[5, 10, 20, 30, 40, 50], xlabel="Local controls", ylabel="False positive rate (%)"); ax.set_title("(a) Average", loc="left", fontsize=9.5); ax.legend(frameon=False, fontsize=8.5)
    bx.set(ylim=(0, 70), xticks=range(len(N)), xlabel="Local controls", ylabel="False positive rate (%)"); bx.set_xticklabels(N); bx.grid(axis="x", visible=False); bx.set_title("(b) Range of single calibration samples", loc="left", fontsize=9.5); save(fig, dst, name)

if __name__ == "__main__":
    out, more, res, dst = sys.argv[1:5]; os.makedirs(dst, exist_ok=True); t = load(out); m = load(more)
    fig1(t, dst); fig2(t, dst, "GG", "fig2-calibration-size"); fig3(t, res, dst, "GG", "fig3-one-sample"); fig2(t, dst, "BCT", "figS1-calibration-size-bct"); fig3(t, res, dst, "BCT", "figS2-one-sample-bct"); figS(t, m, dst, "figS3-parameters"); figA(res, dst, "figA1-existing-tools")
