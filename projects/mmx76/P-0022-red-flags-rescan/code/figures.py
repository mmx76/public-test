"""The figures of RESULTS.md, from results/main.tsv. Usage: figures.py RESULTS_FOLDER"""
import csv, pathlib, sys
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

out = pathlib.Path(sys.argv[1]); rows = {(r["analysis"], r["group"]): r for r in csv.DictReader(open(out / "main.tsv"), delimiter="\t")}
INK, SOFT, GRID, EMPTY = "#191919", "#666666", "#e4e4e4", "#dcdcdc"
SAME, OTHER = "#2a78d6", "#eb6834"
plt.rcParams |= {"font.family": "DejaVu Sans", "font.size": 11, "text.color": INK, "axes.labelcolor": SOFT, "xtick.color": SOFT, "ytick.color": INK, "axes.edgecolor": GRID, "svg.hashsalt": "P-0022", "svg.fonttype": "path"}
def get(a, g): return [float(rows[a, g][c]) * 100 for c in ("share", "low", "high")]
def save(fig, name): fig.savefig(out / name, facecolor="white", metadata={"Date": None}); plt.close(fig)
def bare(ax):
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.tick_params(length=0)

# 1: out of 100 red flags
fig, axes = plt.subplots(1, 2, figsize=(7.2, 4.1))
for ax, g, title, c in zip(axes, ("same scanner", "other scanner"), ("Same scanner", "Another scanner"), (SAME, OTHER)):
    k = round(get("main", g)[0])
    for i in range(100): ax.scatter(i % 10, -(i // 10), s=88, color=c if i < k else EMPTY, linewidths=0)
    ax.set_title(title, fontsize=12.5, fontweight="bold", loc="left", pad=24, x=.03); ax.text(-.35, .75, f"{k} are still there, {100 - k} are gone", fontsize=11, color=SOFT)
    ax.set_xlim(-.7, 9.7); ax.set_ylim(-9.7, .9); ax.set_aspect("equal"); ax.axis("off")
fig.subplots_adjust(.02, .02, .98, .86, wspace=.08); save(fig, "figure-1.svg")

# 2: the two tests and the five pairings
lines = [("main", "same scanner", "Same scanner (78 people)", SAME, True), ("2 by pairing", "Prisma B twice", "Prisma B twice (45)", SAME, False), ("2 by pairing", "Cima.X twice", "Cima.X twice (33)", SAME, False), None,
         ("main", "other scanner", "Another scanner (121 people)", OTHER, True), ("2 by pairing", "Prisma A and Prisma B", "Prisma A and Prisma B (38)", OTHER, False), ("2 by pairing", "Prisma A and Cima.X", "Prisma A and Cima.X (34)", OTHER, False), ("2 by pairing", "Prisma B and Vida", "Prisma B and Vida (49)", OTHER, False)]
fig, ax = plt.subplots(figsize=(7.2, 4.2)); ticks = []
for i, l in enumerate(lines):
    if l is None: continue
    a, g, label, c, bold = l; p, lo, hi = get(a, g); ticks.append((-i, label, bold))
    ax.plot([lo, hi], [-i, -i], color=c, lw=3.2 if bold else 2, solid_capstyle="round"); ax.scatter(p, -i, s=110 if bold else 55, color=c, edgecolor="white", linewidth=1.5, zorder=3)
    ax.text(83, -i, f"{p:.0f}%", va="center", ha="right", fontweight="bold" if bold else "normal")
ax.axvline(200 / 3, color=INK, lw=1.2, ls=(0, (4, 3))); ax.text(200 / 3, .72, "two in three", ha="center", va="bottom", fontsize=10.5)
ax.set_yticks([t[0] for t in ticks], [t[1] for t in ticks]); [t.set_fontweight("bold") for t, k in zip(ax.get_yticklabels(), ticks) if k[2]]
ax.set_xlim(20, 84); ax.set_ylim(-7.6, .6); ax.set_xticks(range(20, 81, 10), [f"{x}%" for x in range(20, 81, 10)]); ax.grid(axis="x", color=GRID, lw=.8); ax.set_axisbelow(True); ax.set_xlabel("Red flags still there at the other scan"); bare(ax)
fig.tight_layout(); save(fig, "figure-2.svg")

# 3: how far outside
fig, ax = plt.subplots(figsize=(7.2, 3.7))
for g, c, dx, label in (("same scanner", SAME, -.09, "Same scanner"), ("other scanner", OTHER, .09, "Another scanner")):
    for i, s in enumerate(("under 2.5", "2.5 to 3", "above 3")):
        p, lo, hi = get("4 score " + s, g); ax.plot([i + dx] * 2, [lo, hi], color=c, lw=2.4, solid_capstyle="round"); ax.scatter(i + dx, p, s=80, color=c, edgecolor="white", linewidth=1.5, zorder=3, label=label if i == 0 else None)
        ax.text(i + dx + (-.07 if dx < 0 else .07), p, f"{p:.0f}%", va="center", ha="right" if dx < 0 else "left")
ax.axhline(200 / 3, color=INK, lw=1.2, ls=(0, (4, 3))); ax.text(-.47, 200 / 3 + 1.3, "two in three", ha="left", fontsize=10.5)
ax.set_xticks(range(3), ["Just outside\n(under 2.5 SD)", "Further out\n(2.5 to 3 SD)", "Far out\n(over 3 SD)"]); ax.tick_params(axis="x", colors=INK); ax.tick_params(axis="y", colors=SOFT); ax.set_xlim(-.5, 2.6); ax.set_ylim(20, 100); ax.set_yticks(range(20, 101, 20), [f"{x}%" for x in range(20, 101, 20)])
ax.grid(axis="y", color=GRID, lw=.8); ax.set_axisbelow(True); ax.set_ylabel("Red flags still there"); ax.legend(frameon=False, loc="upper left", handletextpad=.2); bare(ax)
fig.tight_layout(); save(fig, "figure-3.svg")
