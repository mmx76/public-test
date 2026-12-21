"""Monte Carlo intervals for the simulated powers of the transportability manuscript.

Usage (from this folder):  python3 mc_check.py   (numpy, pandas, scipy, scikit-learn; under a minute on two cores)
Writes ../simulated/per_fit.csv, ../simulated/mc_intervals.csv and ../simulated/mc_check_out.txt.
Simulation only; no data are read. Plan and pre-stated checks: ../AUDIT.md.
"""
import os, sys
import numpy as np, pandas as pd
from multiprocessing import Pool
from scipy.stats import binom

CODE = os.path.dirname(os.path.abspath(__file__))
HERE = os.path.join(CODE, "..", "simulated")  # outputs go beside the committed simulation results
sys.path.insert(0, CODE)
import sim_run as S  # noqa: E402
import tt_core as T  # noqa: E402

FRESH_SEED = 458            # drawn once and logged before the run, 2026-12-16
SHOW = ["null", "loc0.25", "loc0.5", "scale1.25", "scale1.5", "skew", "contam", "scale0.8"]  # scale0.8 appended 2026-12-17 (R4.1 Other 3); earlier rows unchanged
NS = [10, 20, 40, 80]
R_SITES = 40


# --- copied verbatim from make_figures.py (kept separate so this script needs no plotting) ---
def crit(n, tau=0.025, alpha=0.05):
    return next(c for c in range(n + 2) if binom.sf(c - 1, n, tau) <= alpha / 2)


def binom_power(n, p_lo, p_hi):
    c = crit(n)
    if c > n:
        return 0.0
    keep = sum(binom.pmf(a, n, p_lo) * binom.cdf(c - 1, n - a, p_hi / (1 - p_lo)) for a in range(c))
    return 1 - keep


def clsi2(p):
    a1 = binom.cdf(2, 20, p); mid = binom.pmf(3, 20, p) + binom.pmf(4, 20, p)
    return 1 - (a1 + mid * binom.cdf(2, 20, p)), 20 + 20 * mid
# ------------------------------------------------------------------------------------------------------


def one(rd):
    # Source fit exactly as sim_relabel.one / sim_run.one_draw
    rng = np.random.default_rng([S.BASE_SEED, rd])
    a, s = S.draw_x(rng, S.N_TRAIN + S.M_CAL, "C0")
    y = S.mu_fn(a, s) + S.sd_fn(a) * S.std_eps(rng, len(a))
    tr = slice(0, S.N_TRAIN)
    ch = T.Chart("shash").fit(a[tr], s[tr], y[tr])
    # Tail rates: same Monte Carlo stream as sim_relabel (C0 cells come first, so the C1 cells can be skipped)
    mc = np.random.default_rng([S.BASE_SEED, 4242, rd])
    rates = {}
    for sh in S.SHIFTS:
        A, M = S.draw_x(mc, 200_000, "C0")
        Y = S.mu_fn(A, M) + S.sd_fn(A) * S.shifted_eps(mc, len(A), A, sh)
        u = ch.pit(A, M, Y)
        rates[sh] = (np.mean(u < 0.025), np.mean(u > 0.975))
    # Fresh z-score replicates
    fr = np.random.default_rng([FRESH_SEED, rd])
    rows = []
    for sh in SHOW:
        plo, phi = rates[sh]
        rec = dict(draw=rd, shift=sh, pi_lo=plo, pi_hi=phi)
        for n in (20, 40, 80):
            rec[f"bin{n}"] = binom_power(n, plo, phi)
        rec["clsi"], rec["clsi_EN"] = clsi2(plo + phi)
        rej = np.zeros((R_SITES, len(NS)))
        for r in range(R_SITES):
            A, M = S.draw_x(fr, max(NS), "C0")
            Y = S.mu_fn(A, M) + S.sd_fn(A) * S.shifted_eps(fr, len(A), A, sh)
            u = ch.pit(A, M, Y)
            for j, n in enumerate(NS):
                rej[r, j] = T.t3_zmoment(u[:n]) <= T.ALPHA
        for j, n in enumerate(NS):
            rec[f"z{n}"] = rej[:, j].mean()
        rows.append(rec)
    print(f"fit {rd} done", flush=True)
    return rows


def wilson(p, n, z=1.96):
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return c - h, c + h


def main():
    with Pool(int(os.environ.get("PROCS", 2))) as p:
        res = p.map(one, range(50), chunksize=1)
    D = pd.DataFrame([r for x in res for r in x])
    D.to_csv(os.path.join(HERE, "per_fit.csv"), index=False)  # simulation output, no participant data
    rep = pd.read_csv(os.path.join(HERE, "results_simulation.csv")).set_index("shift")
    boot = np.random.default_rng([FRESH_SEED, 7])
    idx = boot.integers(0, 50, (2000, 50))
    out, lines = [], []
    for sh in SHOW:
        g = D[D["shift"] == sh].sort_values("draw")
        plo, phi = g.pi_lo.mean(), g.pi_hi.mean()
        r = rep.loc[sh] if sh in rep.index else None
        if r is not None:
            lines.append(f"{sh}: pi_lo {plo:.7f} vs reported {r.pi_lo:.7f} (diff {plo - r.pi_lo:.1e}); "
                         f"pi_hi {phi:.7f} vs {r.pi_hi:.7f} (diff {phi - r.pi_hi:.1e})")
        for n in (20, 40, 80, "clsi"):
            col = f"bin{n}" if n != "clsi" else "clsi"
            v = g[col].to_numpy(); m = v.mean(); se = v.std(ddof=1) / np.sqrt(50)
            at_mean = binom_power(n, plo, phi) if n != "clsi" else clsi2(plo + phi)[0]
            rv = (r[col] if col in r.index else r["clsi_power"]) if r is not None else np.nan
            out.append(dict(shift=sh, test="binomial" if n != "clsi" else "CLSI", n=n if n != "clsi" else "two-stage",
                            reported=rv, power_at_mean_rates=at_mean, mean_over_fits=m, mc_lo=m - 1.96 * se,
                            mc_hi=m + 1.96 * se, flag_gt_0p01=abs(m - at_mean) > 0.01))
        for n in NS:
            v = g[f"z{n}"].to_numpy()          # per-fit rejection share over 40 sites
            m = v.mean(); bs = v[idx].mean(axis=1); se = bs.std(ddof=1)
            rv = r[f"z{n}"] if (r is not None and f"z{n}" in r.index) else np.nan
            wl, wh = wilson(rv, 2000) if np.isfinite(rv) else (np.nan, np.nan)
            se_bin = np.sqrt(m * (1 - m) / 2000) if 0 < m < 1 else np.nan
            ok = abs(rv - m) <= 3 * np.sqrt(2) * se if np.isfinite(rv) else None
            out.append(dict(shift=sh, test="z-score", n=n, reported=rv, fresh=m, fresh_lo=np.quantile(bs, 0.025),
                            fresh_hi=np.quantile(bs, 0.975), cluster_se=se,
                            reported_lo=rv - 1.96 * se if np.isfinite(rv) else np.nan,
                            reported_hi=rv + 1.96 * se if np.isfinite(rv) else np.nan,
                            wilson_lo=wl, wilson_hi=wh,
                            design_effect=(se / se_bin) ** 2 if se_bin and se_bin > 0 else np.nan,
                            within_3se=ok))
    O = pd.DataFrame(out)
    O.to_csv(os.path.join(HERE, "mc_intervals.csv"), index=False)
    with open(os.path.join(HERE, "mc_check_out.txt"), "w") as f:
        f.write("Step 1: tail rates reproduced\n" + "\n".join(lines) + "\n\n")
        pd.set_option("display.width", 250)
        f.write("Steps 2-4\n" + O.round(4).to_string(index=False) + "\n")
    print(open(os.path.join(HERE, "mc_check_out.txt")).read())


if __name__ == "__main__":
    main()
