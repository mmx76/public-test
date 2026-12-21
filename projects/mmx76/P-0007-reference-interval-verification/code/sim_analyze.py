"""Tables and figures for the simulation grid. Regenerates everything from sim_results.csv.gz."""
from __future__ import annotations

import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import tt_core as T

D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "simulated", "full")
FIG = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures")
os.makedirs(FIG, exist_ok=True)
NS = [10, 20, 40, 80]
TESTS = ["T1", "E", "T3", "T4", "T8b", "T5b", "T2", "T8"]
LABEL = {"T1": "Conformal-PIT (T1)", "E": "Conformal e-process (T6)", "T3": "z-moment (T3)",
         "T4": "Classifier 2-sample (T4)", "T8b": "LRT, transport (T8b)", "T5b": "Binomial outside-count (T5b)",
         "T2": "Naive PIT AD (T2)", "T8": "LRT, age/sex only (T8)", "T5": "CLSI 20-rule (T5)"}
COLOR = {"T1": "#257de0", "E": "#f47230", "T3": "#00b894", "T4": "#f2a600", "T8b": "#ee7fac",
         "T5b": "#008a17", "T2": "#6a4ce2", "T8": "#ec4647"}

df = pd.read_csv(os.path.join(D, "sim_results.csv.gz"))
harm = pd.read_csv(os.path.join(D, "harm_truth.csv"))
# the shift label "null" is parsed as NaN by pandas
df["shift"] = df["shift"].fillna("null")
harm["shift"] = harm["shift"].fillna("null")


def rej(col):
    x = df[col]
    if col.startswith(("T5", "E_")):
        return x.astype(float)
    return (x <= T.ALPHA).astype(float)


long = []
for n in NS:
    for t in TESTS:
        col = f"E_{n}" if t == "E" else f"{t}_{n}"
        long.append(pd.DataFrame({"cov": df["cov"], "shift": df["shift"], "model": df["model"], "n": n,
                                  "test": t, "reject": rej(col)}))
long.append(pd.DataFrame({"cov": df["cov"], "shift": df["shift"], "model": df["model"], "n": 20,
                          "test": "T5", "reject": df["T5_20"].astype(float)}))
L = pd.concat(long)
R = L.groupby(["cov", "shift", "model", "n", "test"]).reject.agg(["mean", "count"]).reset_index()
R["mcse"] = np.sqrt(R["mean"] * (1 - R["mean"]) / R["count"])
R = R.merge(harm, on=["cov", "shift"])
R.to_csv(os.path.join(D, "rates_all_cells.csv"), index=False)

# ---- S1 size table
size = R[R["shift"] == "null"].pivot_table(index=["cov", "model", "n"], columns="test", values="mean")
size.to_csv(os.path.join(D, "S1_size.csv"))
print("S1 size\n", size.round(3).to_string())

# ---- S2 power over harmful cells (mean over harmful shifts), C0 and C1, by model
hp = R[R.harmful].groupby(["cov", "model", "n", "test"])["mean"].mean().unstack("test")
hp.to_csv(os.path.join(D, "S2_mean_power_harmful.csv"))
print("S2 mean power over harmful cells\n", hp.round(3).to_string())

# per-cell power
pc = R[R["shift"] != "null"].pivot_table(index=["cov", "model", "shift", "n"], columns="test", values="mean")
pc.to_csv(os.path.join(D, "S2_power_by_cell.csv"))

# size-adjusted power: threshold = empirical 5% quantile of p under the matching null cell
adj = []
for (cov, model), g in df.groupby(["cov", "model"]):
    g0 = g[g["shift"] == "null"]
    for n in NS:
        for t in ["T1", "T2", "T3", "T4", "T8", "T8b"]:
            thr = np.quantile(g0[f"{t}_{n}"], T.ALPHA)
            for sh, gs in g.groupby("shift"):
                adj.append(dict(cov=cov, model=model, n=n, test=t, shift=sh,
                                adj_power=np.mean(gs[f"{t}_{n}"] <= thr)))
A = pd.DataFrame(adj).merge(harm, on=["cov", "shift"])
ap = A[A.harmful].groupby(["cov", "model", "n", "test"]).adj_power.mean().unstack("test")
ap.to_csv(os.path.join(D, "S2b_size_adjusted_mean_power.csv"))
print("S2b size-adjusted mean power (harmful)\n", ap.round(3).to_string())

# ---- S3 n80
n80 = []
for (cov, model, sh, t), g in R[R.harmful].groupby(["cov", "model", "shift", "test"]):
    ok = g[g["mean"] >= 0.8].n
    n80.append(dict(cov=cov, model=model, shift=sh, test=t, n80=ok.min() if len(ok) else np.inf))
N80 = pd.DataFrame(n80).pivot_table(index=["cov", "model", "shift"], columns="test", values="n80")
N80.to_csv(os.path.join(D, "S3_n80.csv"))
print("S3 n80\n", N80.to_string())

# ---- S4 e-process anytime and stopping time
E = df.groupby(["cov", "model", "shift"]).agg(
    reject_by_200=("e_stop", lambda x: np.mean(np.isfinite(x))),
    median_stop=("e_stop", lambda x: np.median(x)),
    mean_stop_capped=("e_stop", lambda x: np.mean(np.minimum(x, 200)))).reset_index().merge(harm)
E.to_csv(os.path.join(D, "S4_eprocess.csv"), index=False)
print("S4 e-process\n", E.round(3).to_string())

# ---- S5 peeking
P = df[df.peek_first.notna()].groupby(["cov", "model", "shift"]).peek_first.apply(
    lambda x: np.mean(np.isfinite(x))).rename("T7_reject_by_200").reset_index()
P = P.merge(E[["cov", "model", "shift", "reject_by_200"]])
P.to_csv(os.path.join(D, "S5_peeking.csv"), index=False)
print("S5 peeking vs e-process\n", P.round(3).to_string())

# ---- Harm UCB among samples not rejected by T1 (and others)
U = []
for n in NS:
    for t in ["T1", "T3", "T4", "T8b"]:
        g = df[df[f"{t}_{n}"] > T.ALPHA].merge(harm, on=["cov", "shift"])
        g["true_harm"] = g[["pi_lo", "pi_hi"]].max(axis=1)
        for (h,), gg in g.groupby(["harmful"]):
            U.append(dict(n=n, test=t, harmful=h, n_pass=len(gg), ucb_median=gg[f"UCB_{n}"].median(),
                          ucb_q10=gg[f"UCB_{n}"].quantile(.1), ucb_q90=gg[f"UCB_{n}"].quantile(.9),
                          coverage=np.mean(gg[f"UCB_{n}"] >= gg.true_harm)))
    gg = df.merge(harm, on=["cov", "shift"])
    U.append(dict(n=n, test="all", harmful=None, n_pass=len(gg), ucb_median=gg[f"UCB_{n}"].median(),
                  coverage=np.mean(gg[f"UCB_{n}"] >= gg[["pi_lo", "pi_hi"]].max(axis=1))))
U = pd.DataFrame(U)
U.to_csv(os.path.join(D, "S6_harm_ucb.csv"), index=False)
print("S6 harm UCB\n", U.round(3).to_string())

# ---- Figures
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#888888", "axes.labelcolor": "#191919", "xtick.color": "#666666",
                     "ytick.color": "#666666"})
d_star, s_star = T.harm_doubling_alternatives()
shifts = ["loc0.25", "loc0.5", "scale1.25", "scale1.5", "skew", "contam"]
titles = {"loc0.25": "Location +0.25 SD", "loc0.5": "Location +0.5 SD", "scale1.25": "Scale ×1.25",
          "scale1.5": "Scale ×1.5", "skew": "Skew change", "contam": "10% contamination"}
main = ["T1", "E", "T3", "T4", "T8b", "T5b"]
for model in ["M1_shash", "M2_normal"]:
    fig, axes = plt.subplots(2, 3, figsize=(10, 6), sharey=True)
    for ax, sh in zip(axes.ravel(), shifts):
        g = R[(R["cov"] == "C0") & (R.model == model) & (R["shift"] == sh)]
        for t in main:
            gt = g[g.test == t].sort_values("n")
            ax.plot(gt.n, gt["mean"], "-o", color=COLOR[t], lw=2, ms=4, label=LABEL[t])
        c5 = g[g.test == "T5"]
        ax.plot(c5.n, c5["mean"], "s", color="#191919", ms=7, mfc="white", mew=1.5, label=LABEL["T5"])
        if sh.startswith("loc"):
            dd = float(sh[3:])
            nn = np.linspace(10, 80, 50)
            ax.plot(nn, T.oracle_power_location(nn, dd), "--", color="#999999", lw=1.2,
                    label="Oracle (Neyman–Pearson)")
        if sh.startswith("scale"):
            ss = float(sh[5:])
            nn = np.arange(10, 81)
            ax.plot(nn, T.oracle_power_scale(nn, ss), "--", color="#999999", lw=1.2,
                    label="Oracle (Neyman–Pearson)")
        h = harm[(harm["cov"] == "C0") & (harm["shift"] == sh)].iloc[0]
        ax.set_title(f"{titles[sh]}  (tail rates {h.pi_lo:.3f} / {h.pi_hi:.3f})", fontsize=9)
        ax.axhline(0.8, color="#dddddd", lw=0.8, zorder=0)
        ax.set_xscale("log", base=2)
        ax.set_xticks(NS)
        ax.set_xticklabels(NS)
        ax.set_ylim(0, 1.02)
    for ax in axes[:, 0]:
        ax.set_ylabel("Power at α = 0.05")
    for ax in axes[1]:
        ax.set_xlabel("Local controls (n)")
    hs, ls = axes[0, 0].get_legend_handles_labels()
    fig.legend(hs, ls, loc="lower center", ncol=4, frameon=False, fontsize=8)
    fig.suptitle(f"Power to detect harmful shift, chart {model.replace('_', ' ')}, no covariate shift", fontsize=10)
    fig.tight_layout(rect=(0, 0.08, 1, 0.97))
    fig.savefig(os.path.join(FIG, f"fig1_power_{model}.png"), dpi=200)
    plt.close(fig)

# size figure
fig, axes = plt.subplots(1, 4, figsize=(11, 3.2), sharey=True)
for ax, (cov, model) in zip(axes, [("C0", "M1_shash"), ("C0", "M2_normal"), ("C1", "M1_shash"),
                                   ("C1", "M2_normal")]):
    g = R[(R["shift"] == "null") & (R["cov"] == cov) & (R.model == model)]
    for t in TESTS:
        gt = g[g.test == t].sort_values("n")
        ax.plot(gt.n, gt["mean"], "-o", color=COLOR[t], lw=2, ms=4, label=LABEL[t])
    c5 = g[g.test == "T5"]
    ax.plot(c5.n, c5["mean"], "s", color="#191919", ms=7, mfc="white", mew=1.5, label=LABEL["T5"])
    ax.axhline(0.05, color="#999999", ls="--", lw=1)
    ax.set_xscale("log", base=2)
    ax.set_xticks(NS)
    ax.set_xticklabels(NS)
    ax.set_title(f"{'No covariate shift' if cov == 'C0' else 'Age shift'}, {model.split('_')[1]} chart", fontsize=9)
    ax.set_xlabel("Local controls (n)")
axes[0].set_ylabel("Type I error (no shift)")
axes[0].set_yscale("log")
axes[0].set_ylim(0.01, 1)
hs, ls = axes[0].get_legend_handles_labels()
fig.legend(hs, ls, loc="lower center", ncol=5, frameon=False, fontsize=8)
fig.tight_layout(rect=(0, 0.16, 1, 1))
fig.savefig(os.path.join(FIG, "fig2_size.png"), dpi=200)
plt.close(fig)

# oracle ceiling + UCB figure
fig, axes = plt.subplots(1, 2, figsize=(9, 3.4))
nn = np.arange(5, 301)
axes[0].plot(nn, T.oracle_power_location(nn, d_star), color="#257de0", lw=2, label=f"Location δ* = {d_star:.3f} SD")
axes[0].plot(nn, T.oracle_power_scale(nn, s_star), color="#f47230", lw=2, label=f"Scale s* = {s_star:.3f}")
axes[0].axhline(0.8, color="#cccccc", lw=0.8)
ns_ = T.n_star()
for v in (ns_["n_location"], ns_["n_scale"]):
    axes[0].axvline(v, color="#cccccc", lw=0.8, ls=":")
axes[0].set_xlabel("Local controls (n)")
axes[0].set_ylabel("Best possible power")
axes[0].set_title("Oracle ceiling for a doubled 2.5% tail", fontsize=9)
axes[0].legend(frameon=False, fontsize=8)
from scipy import stats as st
axes[1].plot(nn, st.beta.ppf(0.975, 1, nn), color="#257de0", lw=2, label="0 exceedances (best case)")
axes[1].plot(nn, st.beta.ppf(0.975, np.round(0.025 * nn) + 1, nn - np.round(0.025 * nn)), color="#f47230",
             lw=2, label="Exceedances expected under a perfect chart")
axes[1].axhline(0.05, color="#999999", ls="--", lw=1)
axes[1].axhline(0.025, color="#cccccc", lw=0.8)
axes[1].set_yscale("log")
axes[1].set_xlabel("Local controls (n)")
axes[1].set_ylabel("95% upper bound on tail FPR")
axes[1].set_title("What a passing site can certify", fontsize=9)
axes[1].legend(frameon=False, fontsize=8)
fig.tight_layout()
fig.savefig(os.path.join(FIG, "fig3_ceiling_and_ucb.png"), dpi=200)
plt.close(fig)
print("figures written to", FIG)
