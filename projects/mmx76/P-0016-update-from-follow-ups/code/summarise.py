"""Tables and figures for the results page, from the output of nhanes.py.

Usage: python3 summarise.py <folder with the downloads> <output of nhanes.py>
Also runs one comparison that the plan did not name (never updating against learning from follow-ups).
"""
import json
import pathlib
import sys
import matplotlib
matplotlib.use("svg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from analyse import one_estimate, survey_weights
from nhanes import EARLY, FILES, LATER, SEED, load, table
from updating import weighted_limit

OUT = pathlib.Path(__file__).resolve().parent.parent / "results"
NAMES = {"never": "Never update", "everyone": "Learn from everyone", "unflagged": "Leave out everyone flagged",
         "follow-up": "Learn from follow-ups", "follow-up + random": "Follow-ups plus a random few", "truth": "Know the truth"}
TITLES = {"diabetes": "Diabetes", "iron": "Iron deficiency"}
INK, MUTED, GRID, GRAY, BLUE = "#1f1f1e", "#5f5e5a", "#e4e3df", "#b4b2a9", "#2a78d6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED,
                     "ytick.color": INK, "axes.edgecolor": GRID, "svg.fonttype": "path", "svg.hashsalt": "P-0016", "axes.spines.top": False,
                     "axes.spines.right": False, "axes.spines.left": False})


def save(fig, name):
    fig.savefig(OUT / name, facecolor="white", bbox_inches="tight", metadata={"Date": None})


def tables(rows):
    est, pred = [], []
    for r in rows:
        for key, e in r["estimates"].items():
            rule, _, at = key.partition(" at ")
            est.append([r["test"], r["period"], r["variant"], NAMES[rule], int(at or 1000), 100 * e["sick"], *(100 * np.array(e["sick_band"])),
                        100 * e["well"], *(100 * np.array(e["well_band"])), e["tests"]])
        if "loss" in r:
            c = r["people_and_sick"]
            pred.append([r["test"], r["period"], r["variant"], *c["period 0"], *c["period 1"],
                         *(100 * np.array(r["loss"] + r["recovery"] + r["gap"])), r.get("H1", ""), r.get("H2", "")])
    est = pd.DataFrame(est, columns="test period variant rule people sick_flagged sick_low90 sick_high90 healthy_flagged healthy_low90 healthy_high90 tests_per_100".split())
    pred = pd.DataFrame(pred, columns="test period variant people_2005 sick_2005 people_later sick_later loss loss_low loss_high recovery recovery_low recovery_high gap gap_low gap_high H1 H2".split())
    for d, n in ((est, "estimates.tsv"), (pred, "loss_and_recovery.tsv")):
        d.iloc[:, d.columns.get_indexer(d.select_dtypes("number").columns)] = d.select_dtypes("number").round(2)
        d.to_csv(OUT / n, sep="\t", index=False, float_format="%.2f", lineterminator="\n")
    return est, pred


def extra(folder):
    """Borrowed and correct limits, the share of people who are sick, and never updating minus follow-ups (not in the plan)."""
    rows = {}
    for test, files in FILES.items():
        t = table([(EARLY, load(folder, EARLY, files))], [(k, load(folder, k, files)) for k in LATER[test]], test)
        new, w, rng = t["period"] == 1, t["weight"], np.random.default_rng(SEED)
        limit = [abs(weighted_limit(t["value"][m], w[m])) for m in ((~new & ~t["sick"]), (new & ~t["sick"]))]
        def difference(weight, streams):
            e = one_estimate(t, weight, rng, streams, ("never", "follow-up"))
            return [100 * (e["never", 1000][k] - e["follow-up", 1000][k]) for k in ("sick", "well")]
        boot = np.quantile([difference(survey_weights(t, rng), 200) for _ in range(1000)], [.025, .975], axis=0)
        point = difference(w, 2000)
        rows[test] = dict(borrowed_limit=limit[0], correct_limit_2007_2010=limit[1], sick_per_1000=1000 * w[new & t["sick"]].sum() / w[new].sum(),
                          confirmed_share_of_sick=100 * w[new & t["found"]].sum() / w[new & t["sick"]].sum(),
                          never_minus_follow_ups_sick=point[0], sick_low=boot[0, 0], sick_high=boot[1, 0],
                          never_minus_follow_ups_healthy=point[1], healthy_low=boot[0, 1], healthy_high=boot[1, 1])
    d = pd.DataFrame(rows)
    d.round(2).to_csv(OUT / "extra.tsv", sep="\t", index_label="quantity", float_format="%.2f", lineterminator="\n")
    return d


def figure1(est, more):
    """Out of 1,000 people: sick people found and false alarms."""
    order = ["Know the truth", "Learn from follow-ups", "Learn from everyone", "Leave out everyone flagged", "Never update"]
    fig, axes = plt.subplots(2, 2, figsize=(7.2, 6.2), sharey=True, gridspec_kw=dict(hspace=.5, wspace=.12))
    rows = []
    for a, test in zip(axes, TITLES):
        sick = more.loc["sick_per_1000", test]
        e = est[(est.test == test) & (est.period == "main") & (est.variant == "plan") & (est.people == 1000)].set_index("rule").loc[order]
        found, alarms = e.sick_flagged / 100 * sick, e.healthy_flagged / 100 * (1000 - sick)
        rows += [[test, r, round(sick), round(found[r]), round(alarms[r])] for r in order]
        for ax, x, what in ((a[0], found, f"Sick people flagged, of {sick:.0f}"), (a[1], alarms, "Healthy people flagged")):
            ax.barh(range(5), x, color=[GRAY, BLUE, GRAY, GRAY, GRAY], height=.62)
            ax.axvline(x.iloc[0], color=MUTED, lw=1, ls=(0, (3, 3)))
            for i, v in enumerate(x):
                ax.text(v + x.max() * .025, i, f"{v:.0f}", va="center", color=INK, bbox=dict(fc="white", ec="none", pad=1))
            ax.set(xlim=(0, x.max() * 1.15), xticks=[], yticks=range(5), yticklabels=["Correct limit"] + order[1:])
            ax.set_title(what, loc="left", fontsize=10.5, color=MUTED)
            ax.spines["bottom"].set_visible(False)
            ax.tick_params(length=0)
        a[0].text(-.72, 1.17, TITLES[test], transform=a[0].transAxes, fontsize=12.5, fontweight="bold")
    axes[0, 0].invert_yaxis()
    save(fig, "figure1.svg")
    pd.DataFrame(rows, columns="test rule sick_people sick_flagged healthy_flagged".split()).to_csv(OUT / "per_1000_people.tsv", sep="\t", index=False, lineterminator="\n")


def figure2(pred):
    """The two predictions, with their lines."""
    p = pred[(pred.period == "main") & (pred.variant == "plan")].set_index("test")
    fig, axes = plt.subplots(2, 1, figsize=(7.2, 3.9), gridspec_kw=dict(height_ratios=[2, 1], hspace=1.05))
    for ax, k, line, tests, title in ((axes[0], "loss", 20, list(TITLES), "Prediction 1. Loss from learning from everyone"),
                                      (axes[1], "recovery", 50, ["diabetes"], "Prediction 2. Share of the loss won back by follow-ups")):
        for i, t in enumerate(tests):
            r = p.loc[t]
            ax.plot([r[k + "_low"], r[k + "_high"]], [i, i], color=BLUE, lw=2, solid_capstyle="round")
            ax.plot(r[k], i, "o", color=BLUE, ms=9)
            ax.text(r[k], i - .3, f"{r[k]:.0f}%", ha="center", va="bottom")
        ax.axvline(line, color=INK, lw=1.2, ls=(0, (4, 3)))
        ax.text(line - 1.2, -.72, f"line: {line}%", ha="right", va="center", color=MUTED, fontsize=10)
        ax.set(xlim=(0, 100), ylim=(len(tests) - .5, -1), yticks=range(len(tests)), yticklabels=[TITLES[t] for t in tests], xticks=range(0, 101, 20),
               xticklabels=[f"{x}%" for x in range(0, 101, 20)])
        ax.grid(axis="x", color=GRID, lw=.8)
        ax.set_axisbelow(True)
        ax.tick_params(length=0)
        ax.set_title(title, loc="left", fontsize=11.5)
    save(fig, "figure2.svg")


def figure3(est):
    """Healthy and sick people flagged as people arrive."""
    fig, axes = plt.subplots(2, 2, figsize=(7.2, 6.4), sharex=True, gridspec_kw=dict(hspace=.3, wspace=.25))
    styles = {"Learn from follow-ups": (BLUE, "-", 2.4), "Know the truth": (INK, (0, (4, 2)), 1.6), "Learn from everyone": ("#eb6834", "-", 2),
              "Leave out everyone flagged": ("#1baf7a", "-", 2), "Never update": (GRAY, "-", 2)}
    for j, test in enumerate(TITLES):
        e = est[(est.test == test) & (est.period == "main") & (est.variant == "plan")]
        start = e[e.rule == "Never update"].iloc[0]
        for i, (k, what) in enumerate((("sick_flagged", "Sick people flagged"), ("healthy_flagged", "Healthy people flagged"))):
            ax = axes[i, j]
            for rule, (c, ls, lw) in styles.items():
                d = e[e.rule == rule].sort_values("people")
                ax.plot([0, *d.people], [start[k], *d[k]], color=c, ls=ls, lw=lw, marker="o", ms=4, label=rule.replace("Know the truth", "Correct limit"))
            ax.set_ylim(0, None)
            ax.yaxis.set_major_formatter(lambda v, _: f"{v:.0f}%")
            ax.grid(axis="y", color=GRID, lw=.8)
            ax.tick_params(length=0, axis="both")
            ax.set_title(f"{TITLES[test]}: {what.lower()}", loc="left", fontsize=10)
            if i:
                ax.set_xlabel("People who have arrived")
    axes[0, 0].legend(loc="lower left", bbox_to_anchor=(0, 1.12), ncol=2, frameon=False, fontsize=10)
    save(fig, "figure3.svg")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    est, pred = tables([json.loads(x) for x in open(sys.argv[2])])
    more = extra(sys.argv[1])
    print(more.round(2).to_string())
    figure1(est, more)
    figure2(pred)
    figure3(est)
