"""Figures 1 and 2 of the reference-interval verification manuscript, from the committed simulation outputs.
Usage (from this folder): python3 make_figures.py   -> ../figures/fig-bound.png, ../figures/fig-power.png
Count-based tests (binomial exceedance test, CLSI two-stage rule) are computed exactly from tail rates;
the z-score test uses mc_check.py's fresh replicates (../simulated/mc_intervals.csv). No data are read.
Ported from the authors' private repository; the applied section's figure was removed with that section."""
import os, shutil
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import binom, beta

HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.join(HERE, "..", "simulated")
FIG = os.path.join(HERE, "..", "figures"); os.makedirs(FIG, exist_ok=True)
plt.rcParams.update({"font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#888888", "xtick.color": "#666666", "ytick.color": "#666666"})
COL = {"bin": "#008a17", "clsi": "#191919", "z": "#257de0"}
LAB = {"bin": "Binomial exceedance test", "clsi": "CLSI two-stage rule", "z": "z-score test"}


def crit(n, tau=0.025, alpha=0.05):
    """Per-tail critical count: smallest c with P(Bin(n, tau) >= c) <= alpha/2 (Bonferroni over the two tails)."""
    return next(c for c in range(n + 2) if binom.sf(c - 1, n, tau) <= alpha / 2)


def binom_power(n, p_lo, p_hi):
    """Exact rejection probability of the per-tail binomial exceedance test: reject if either tail count >= c."""
    c = crit(n)
    if c > n:
        return 0.0
    # P(K_lo < c and K_hi < c) under the trinomial (p_lo, p_hi, rest)
    keep = sum(binom.pmf(a, n, p_lo) * binom.cdf(c - 1, n - a, p_hi / (1 - p_lo)) for a in range(c))
    return 1 - keep


def clsi2(p):
    """Reject probability and expected sample size of the CLSI EP28 two-stage rule."""
    a1 = binom.cdf(2, 20, p); mid = binom.pmf(3, 20, p) + binom.pmf(4, 20, p)
    return 1 - (a1 + mid * binom.cdf(2, 20, p)), 20 + 20 * mid


def cp_upper(k, n, a=0.025):
    return 1.0 if k >= n else beta.ppf(1 - a, k + 1, n - k)


def cp_lower(k, n, a=0.025):
    return 0.0 if k <= 0 else beta.ppf(a, k, n - k + 1)


# ---------------------------------------------------------------------------------------------
# Theory: detection bound (Theorem 1), confirmation (Proposition 1) and Table 1
# ---------------------------------------------------------------------------------------------
from scipy.stats import norm, chi2


def np_power(n, p0, p1, alpha=0.05):
    """Power at p1 of the most powerful (randomized) level-alpha test of Bin(n, p0) against Bin(n, p1).
    p1 > p0: reject for large counts (detection). p1 < p0: reject for small counts (confirmation of one tail)."""
    if p1 > p0:
        c = next(c for c in range(n + 2) if binom.sf(c - 1, n, p0) <= alpha)  # reject if K >= c
        g = (alpha - binom.sf(c - 1, n, p0)) / binom.pmf(c - 1, n, p0) if c >= 1 else 0.0
        return binom.sf(c - 1, n, p1) + g * binom.pmf(c - 1, n, p1)
    ks = [k for k in range(n + 1) if binom.cdf(k, n, p0) <= alpha]
    c = ks[-1] if ks else -1  # reject if K <= c
    g = (alpha - (binom.cdf(c, n, p0) if c >= 0 else 0.0)) / binom.pmf(c + 1, n, p0)
    return (binom.cdf(c, n, p1) if c >= 0 else 0.0) + g * binom.pmf(c + 1, n, p1)


def kmax_confirm(n, h, conf=0.95):
    """Largest count whose one-sided Clopper-Pearson upper bound (level conf) is below h; -1 if none."""
    k = -1
    while k + 1 < n and cp_upper(k + 1, n, 1 - conf) < h:
        k += 1
    return k


def p_confirm(n, tau, h, tails=2, conf=0.95):
    """Probability that a correctly transferred interval (each tail rate tau) is confirmed: every
    one-sided Clopper-Pearson upper bound below h (intersection-union test, no multiplicity correction)."""
    k = kmax_confirm(n, h, conf)
    if k < 0:
        return 0.0
    if tails == 1:
        return binom.cdf(k, n, tau)
    return sum(binom.pmf(a, n, tau) * binom.cdf(k, n - a, tau / (1 - tau)) for a in range(k + 1))


def first_and_stays(f, n_lo, n_hi, target=0.8):
    vals = {n: f(n) for n in range(n_lo, n_hi + 1)}
    first = next(n for n in vals if vals[n] >= target)
    stays = next(n for n in vals if all(vals[m] >= target for m in vals if m >= n))
    return first, stays


def gauss_loc_n(tau, h, alpha=0.05, power=0.8):
    d = norm.ppf(1 - tau) - norm.ppf(1 - h)
    return int(np.ceil(((norm.ppf(1 - alpha) + norm.ppf(power)) / d) ** 2))


TAB = os.path.join(SIM, "results_thresholds.csv")
if not os.path.exists(TAB) or os.environ.get("RECOMPUTE_TABLE"):
    rows = []
    for tau, h in [(0.01, 0.02), (0.01, 0.03), (0.025, 0.0375), (0.025, 0.05), (0.025, 0.075), (0.05, 0.10), (0.05, 0.15)]:
        det = next(n for n in range(5, 5000) if np_power(n, tau, h) >= 0.8)
        n_hi = int(det * 2.2) + 300
        c1 = first_and_stays(lambda n: p_confirm(n, tau, h, 1), 10, n_hi)
        c2 = first_and_stays(lambda n: p_confirm(n, tau, h, 2), 10, n_hi)
        floor1 = next(n for n in range(5, 5000) if np_power(n, h, tau) >= 0.8)
        rows.append(dict(tau=tau, h=h, detection=det, pow20=np_power(20, tau, h), pow40=np_power(40, tau, h),
                         pow100=np_power(100, tau, h), confirm_any_1tail=floor1,
                         confirm_1tail_first=c1[0], confirm_1tail_stays=c1[1],
                         confirm_2tail_first=c2[0], confirm_2tail_stays=c2[1], gauss_location=gauss_loc_n(tau, h)))
    pd.DataFrame(rows).to_csv(TAB, index=False)
print(pd.read_csv(TAB).round(3).to_string(index=False))

# Figure 1: detection bound and confirmation probability, tau = 2.5%, h = 5%
TAU, HT = 0.025, 0.05
ns = np.unique(np.round(np.geomspace(10, 1000, 160)).astype(int))
nall = np.arange(10, 1001)
s_star = norm.ppf(1 - TAU) / norm.ppf(1 - HT)
fig, axs = plt.subplots(1, 2, figsize=(7.2, 3.0), constrained_layout=True)
ax = axs[0]
ax.plot(ns, [np_power(n, TAU, HT) for n in ns], color=COL["bin"], lw=2, label="Hardest unacceptable transfer")
ax.plot(ns, norm.cdf(np.sqrt(ns) * (norm.ppf(1 - TAU) - norm.ppf(1 - HT)) - norm.ppf(0.95)), "--", color=COL["z"], lw=1.5,
        label="Normal location shift")
ax.plot(ns, chi2.sf(chi2.ppf(0.95, ns) / s_star ** 2, ns), ":", color=COL["z"], lw=1.5, label="Normal scale increase")
ax.axvline(336, color="#888888", lw=0.8, ls=":"); ax.text(336 * 1.05, 0.05, "336", color="#555555", fontsize=8)
ax.set_ylabel("Best possible power"); ax.set_title("a  Detection", loc="left", fontweight="bold")
ax = axs[1]
ax.plot(nall, [p_confirm(n, TAU, HT, 2) for n in nall], color=COL["bin"], lw=1.2, label="Both tails, 95% bounds")
ax.plot(nall, [p_confirm(n, TAU, HT, 1) for n in nall], "--", color=COL["bin"], lw=1.2, label="One tail, 95% bound")
ax.plot(ns, [np_power(n, HT, TAU) for n in ns], ":", color=COL["clsi"], lw=1.5, label="One tail, best possible test")
ax.set_ylabel("Probability of confirming"); ax.set_title("b  Confirmation of a correct transfer", loc="left", fontweight="bold")
for ax in axs:
    ax.set_xscale("log"); ax.set_xlim(10, 1000); ax.set_ylim(0, 1)
    ax.axhline(0.8, color="#bbbbbb", lw=0.8); ax.set_xlabel("Local reference individuals")
    ax.legend(frameon=False, fontsize=7, loc="upper left" if ax is axs[1] else "lower right")
fig.savefig(f"{FIG}/fig-bound.png", dpi=300); plt.close(fig)

# Figure 2: power by shift, correctly specified reference, no covariate shift
# Drawn from committed files only.
# Tail rates from results_simulation.csv (reproduced exactly by mc_check.py); count-based tests exact;
# z-score test from mc_check.py's committed fresh replicates (seed 458, 2,000 sites per point), with
# 95% cluster-bootstrap intervals over the 50 fits. The original thread's z-score cells (results_simulation.csv
# z20-z80) lie within 3 standard errors of these (mc_check.py).
S = pd.read_csv(os.path.join(SIM, "results_simulation.csv"))
M = pd.read_csv(os.path.join(SIM, "mc_intervals.csv"), keep_default_na=False, na_values=[""])
M = M[M.test == "z-score"].copy(); M["n"] = M.n.astype(int)
shifts = ["loc0.25", "loc0.5", "scale1.25", "scale1.5", "skew", "contam"]
titles = {"loc0.25": "Location +0.25 SD", "loc0.5": "Location +0.5 SD", "scale1.25": "Scale ×1.25",
          "scale1.5": "Scale ×1.5", "skew": "Skewness change", "contam": "10% contamination"}
NS = [10, 20, 40, 80]
fig, axes = plt.subplots(2, 3, figsize=(10, 6), sharey=True)
for k, (ax, sh) in enumerate(zip(axes.ravel(), shifts)):
    h = S[S["shift"] == sh].iloc[0]; p = h.pi_lo + h.pi_hi
    ax.plot(NS, [binom_power(n, h.pi_lo, h.pi_hi) for n in NS], "-o", color=COL["bin"], lw=2, ms=4, label=LAB["bin"])
    g = M[M["shift"] == sh].sort_values("n")
    ax.errorbar(g.n, g.fresh, yerr=[g.fresh - g.fresh_lo, g.fresh_hi - g.fresh], fmt="-o", color=COL["z"],
                lw=2, ms=4, capsize=2, label=LAB["z"])
    pw, en = clsi2(p)
    ax.plot([en], [pw], "s", color=COL["clsi"], ms=7, mfc="white", mew=1.5, label=LAB["clsi"])
    ax.set_title(f"({'abcdef'[k]}) {titles[sh]}: {100*h.pi_lo:.1f}% below, {100*h.pi_hi:.1f}% above", fontsize=9)
    ax.axhline(0.8, color="#dddddd", lw=0.8, zorder=0)
    ax.set_xscale("log", base=2); ax.set_xticks([10, 20, 40, 80]); ax.set_xticklabels([10, 20, 40, 80])
    ax.set_ylim(0, 1.02)
for ax in axes[:, 0]:
    ax.set_ylabel("Probability of rejecting the interval")
for ax in axes[1]:
    ax.set_xlabel("Local reference individuals (n)")
hs, ls = axes[0, 0].get_legend_handles_labels()
fig.legend(hs, ls, loc="lower center", ncol=3, frameon=False, fontsize=8)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(f"{FIG}/fig-power.png", dpi=300); plt.close(fig)
print("Figure 2 drawn from committed files (results_simulation.csv, mc_intervals.csv)")

print(pd.read_csv(os.path.join(SIM, "results_simulation.csv")).round(3).to_string(index=False))
print("size of binomial test under correct transfer:", {n: round(binom_power(n, 0.025, 0.025), 3) for n in [10, 20, 40, 80]})
