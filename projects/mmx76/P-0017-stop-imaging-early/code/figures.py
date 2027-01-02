"""The figures and summary tables of RESULTS.md. Usage: python3 figures.py MAIN_OUT WITHOUT_PAN_OUT RESULTS_DIR"""
import json, sys
import numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt, matplotlib.ticker

main, nopan, res = sys.argv[1:4]
INK, SOFT, GRID = "#0b0b0b", "#52514e", "#e4e3df"; COLOR = {"every scan": "#257de0", "wald": "#f47230", "halfway": "#00b894"}
NAME = {"every scan": "E-values, after every scan", "wald": "Wald's test, after every scan", "halfway": "One check halfway"}
plt.rcParams.update({"font.size": 10, "font.family": "DejaVu Sans", "axes.edgecolor": SOFT, "axes.labelcolor": INK, "xtick.color": SOFT, "ytick.color": SOFT, "axes.spines.top": False, "axes.spines.right": False, "svg.hashsalt": "17"})
h = json.load(open(f"{main}/h1.json")); z = np.load(f"{main}/h1_calls.npz"); S = json.load(open(f"{main}/summary.json")); N = json.load(open(f"{nopan}/summary.json"))

# Figure 2: share of doomed studies stopped for nothing by each scan, every doomed comparison counted equally
f, ax = plt.subplots(figsize=(6.4, 3.9), layout="constrained"); t = np.arange(1, 129); rows = {}
for m in NAME:
    y = []
    for n, v in h.items():
        w = np.abs(np.array(v["d"])) < .5; c, u = z[f"{n}|{m}|call"][:, w], z[f"{n}|{m}|scans"][:, w]
        y.append(np.array([((c == -1) & (u <= k)).mean(0) for k in t]))
    y = np.concatenate(y, 1).mean(1) * 100; rows[m] = y; ax.plot(t, y, color=COLOR[m], lw=2, label=NAME[m], drawstyle="steps-post" if m == "halfway" else "default")
ax.set(xlim=(0, 130), ylim=(0, 100), xlabel="Scans done", ylabel="Doomed studies stopped (%)", xticks=[0, 16, 32, 48, 64, 80, 96, 112, 128]); ax.grid(axis="y", color=GRID, lw=.8); ax.set_axisbelow(True)
ax.legend(frameon=False, loc="upper left", labelcolor=INK); f.savefig(f"{res}/figure2.svg", metadata={"Date": None})

# Figure 1: both predictions
f, (a, b) = plt.subplots(1, 2, figsize=(8.6, 3.3), layout="constrained")
def dots(ax, rows, line, xlabel, xlim, line_text):
    for i, (label, e, lo, hi, solid) in enumerate(rows[::-1]):
        ax.plot([lo, hi], [i, i], color=COLOR["every scan"], lw=2, solid_capstyle="round"); ax.plot(e, i, "o", ms=8, color=COLOR["every scan"], mfc=COLOR["every scan"] if solid else "white", mew=2)
    ax.axvline(line, color=SOFT, lw=1, ls=(0, (4, 3))); ax.text(line, len(rows) - .38, line_text, ha="center", va="bottom", color=SOFT, fontsize=9)
    ax.set(yticks=range(len(rows)), xlabel=xlabel, xlim=xlim, ylim=(-.5, len(rows) - .4)); ax.set_yticklabels([r[0] for r in rows[::-1]], color=INK); ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False); ax.grid(axis="x", color=GRID, lw=.8); ax.set_axisbelow(True)
p = lambda v: [100 * x for x in v]; H, Z = S["H1 every scan"], S["H2 every scan"]; Y = {"older or younger": "Older or younger", "men or women": "Men or women", "autism": "Autism or not"}
dots(a, [("All together", *p([H["caught"], H["low"], H["high"]]), True)] + [(Y[k], *p(v), False) for k, v in H["by_comparison"].items()], 50, "Doomed studies caught before 128 scans (%)", (0, 100), "50% line")
R, T = Z["real order"], Z["site by site"]; r2 = [("Real order", *p([R["extra"], R["low"], R["high"]]), True), ("Site by site", *p([T["extra"], T["low"], T["high"]]), True)] + [(Y[k], *p(v), False) for k, v in T["by_comparison"].items()]
lo, hi = min(-3, min(r[2] for r in r2) - 1), max(8, max(r[3] for r in r2) + 1); dots(b, r2, 5, "Extra wrong calls per 100 studies", (lo, hi), "line at 5")
b.xaxis.set_major_locator(matplotlib.ticker.MaxNLocator(8, integer=True)); f.savefig(f"{res}/figure1.svg", metadata={"Date": None})

with open(f"{res}/main.tsv", "w") as o:
    o.write("dataset choice\tmethod\tnumber\testimate\tlow\thigh\tline\tverdict\n"); q = lambda *x: o.write("\t".join(f"{100 * v:.2f}" if isinstance(v, float) else str(v) for v in x) + "\n")
    for tag, s in (("with Precision Aging Network", S), ("without", N)):
        for k, v in s.items():
            m = k[3:]
            if k.startswith("H1"):
                q(tag, m, "doomed studies caught, %", v["caught"], v["low"], v["high"], 50, v["verdict"])
                for n, (e, l, u) in v["by_comparison"].items():
                    q(tag, m, f"doomed studies caught, {n} ({v['doomed'][n]} of 10 measures doomed), %", e, l, u, 50, "")
            else:
                for n in ("real order", "site by site", "real order, day"):
                    q(tag, m, f"extra wrong calls per 100, {n}", v[n]["extra"], v[n]["low"], v[n]["high"], 5, v["verdict"] if n != "real order, day" else "")
                    if "p" in v[n]:
                        o.write(f"{tag}\t{m}\tpermutation p, {n}\t{v[n]['p']:.3f}\t\t\t\t\n"); q(tag, m, f"wrong calls per 100, {n}", v[n]["wrong"], "", "", "", ""); q(tag, m, f"wrong calls per 100 when shuffled, {n}", v[n]["wrong_shuffled"], "", "", "", "")
                for n, (e, l, u) in v["site by site"]["by_comparison"].items():
                    q(tag, m, f"extra wrong calls per 100, site by site, {n}", e, l, u, 5, "")
np.savetxt(f"{res}/figure2.tsv", np.column_stack([t] + list(rows.values())), "%.2f", "\t", header="scans done\t" + "\t".join(NAME[m] for m in rows), comments="")

# Each comparison and measure alone, and the estimates in section 6
from run_p0017 import METHODS
from tables import MEASURES
import shutil
X = json.load(open(f"{main}/extra.json"))
with open(f"{res}/by_measure.tsv", "w") as o:
    o.write("comparison\tmeasure\tdifference in the whole dataset, SD\tp\tdoomed\t" + "\t".join(f"says nothing before 128 scans, {NAME[m]}, %" for m in METHODS) + "\tsays difference by 128 scans, e-values, %\testimated difference when stopped for one, SD\n")
    for n, v in h.items():
        for j, k in enumerate(MEASURES):
            s = X[n]["stopped for a difference"][j]
            o.write(f"{n}\t{k}\t{v['d'][j]:.2f}\t{v['p'][j]:.3f}\t{'yes' if abs(v['d'][j]) < .5 else 'no'}\t" + "\t".join(f"{100 * v['caught'][m][j]:.1f}" for m in METHODS) + f"\t{100 * s:.1f}\t" + (f"{X[n]['estimate when stopped'][j]:.2f}" if s >= .05 else "") + "\n")
shutil.copy(f"{main}/scans_and_misses.tsv", f"{res}/scans_and_misses.tsv")
with open(f"{res}/other_estimates.tsv", "w") as o:
    o.write("estimate\tcomparison\tvalue\n"); w = lambda *x: o.write("\t".join(f"{v:.2f}" if isinstance(v, float) else str(v) for v in x) + "\n"); D = X["other settings, share of doomed studies caught"]
    for n in h:
        big = np.abs(np.array(h[n]["d"])) >= .5; two = X[n]["200 scans"]
        for m in METHODS:
            w(f"says difference when group labels are shuffled, {NAME[m]}, %", n, 100 * float(np.mean(X[n]["difference with shuffled labels"][m])))
        for lab, u in (("0.5 SD or more", big), ("below 0.5 SD", ~big)):
            if u.any():
                for k, t in (("difference", "says difference by 200 scans"), ("nothing", "says nothing by 200 scans"), ("no_answer", "no answer at 200 scans"), ("no_answer_at_128", "no answer at 128 scans")):
                    w(f"{t}, whole dataset {lab}, %", n, 100 * float(np.array(two[k])[u].mean()))
        x = X[n]["spread, first group over the other"]; w("spread of the first group over the other, smallest measure", n, float(min(x))); w("spread of the first group over the other, largest measure", n, float(max(x)))
        for q, c in X[n].get("cortex", {}).items():
            for k, v in c.items():
                w(f"68 cortical regions, at most {q} scans: {k}", n, float(v))
    for k, v in D.items():
        w(f"doomed studies caught, {k}, %", f"{v['doomed']} doomed comparisons", 100 * v["caught"])
    if "left or right hand" in X:
        w("doomed studies caught, %", "left or right hand", 100 * float(np.mean(X["left or right hand"]["caught"]))); w("largest difference in the whole dataset, SD", "left or right hand", float(np.abs(X["left or right hand"]["d"]).max()))
