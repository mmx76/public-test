"""Power of the binomial test, the CLSI rule and the z-score test, by type of shift (Figure 2).

Usage (from this folder): python3 power_by_shift.py   (under a minute on four cores; simulation only, no data)
Writes ../simulated/per_fit.csv (one row per fitted chart and shift) and ../simulated/power_by_shift.csv.
Count-based tests are exact given each fitted interval's tail rates; the z-score test uses 40 simulated sites per fit.
"""
import os, sys
import numpy as np, pandas as pd
from multiprocessing import Pool
from scipy.stats import binom

HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.join(HERE, "..", "simulated")
sys.path.insert(0, HERE)
import sim_run as S  # noqa: E402
import tt_core as T  # noqa: E402

SEED = 458
SHOW = ["null", "loc0.25", "loc0.5", "scale1.25", "scale1.5", "skew", "contam", "scale0.8"]
NS = [10, 20, 40, 80]
SITES = 40


def crit(n, tau=0.025, alpha=0.05):
    """Smallest c with P(Bin(n, tau) >= c) <= alpha/2 (Bonferroni over the two tails)."""
    return next(c for c in range(n + 2) if binom.sf(c - 1, n, tau) <= alpha / 2)


def binom_power(n, p_lo, p_hi):
    """Exact probability that either tail count reaches crit(n)."""
    c = crit(n)
    if c > n:
        return 0.0
    return 1 - sum(binom.pmf(a, n, p_lo) * binom.cdf(c - 1, n - a, p_hi / (1 - p_lo)) for a in range(c))


def clsi(p):
    """Rejection probability and mean sample size of the CLSI two-stage rule when a share p falls outside."""
    mid = binom.pmf(3, 20, p) + binom.pmf(4, 20, p)
    return 1 - (binom.cdf(2, 20, p) + mid * binom.cdf(2, 20, p)), 20 + 20 * mid


def one(rd):
    # The same 50 fits as sim_run.one_draw
    rng = np.random.default_rng([S.BASE_SEED, rd])
    a, s = S.draw_x(rng, S.N_TRAIN + S.M_CAL, "C0")
    y = S.mu_fn(a, s) + S.sd_fn(a) * S.std_eps(rng, len(a))
    tr = slice(0, S.N_TRAIN)
    chart = T.Chart("shash").fit(a[tr], s[tr], y[tr])
    mc = np.random.default_rng([S.BASE_SEED, 4242, rd])
    rates = {}
    for sh in S.SHIFTS:
        A, M = S.draw_x(mc, 200_000, "C0")
        u = chart.pit(A, M, S.mu_fn(A, M) + S.sd_fn(A) * S.shifted_eps(mc, len(A), A, sh))
        rates[sh] = (np.mean(u < 0.025), np.mean(u > 0.975))
    fr = np.random.default_rng([SEED, rd])
    rows = []
    for sh in SHOW:
        plo, phi = rates[sh]
        rec = dict(draw=rd, shift=sh, pi_lo=plo, pi_hi=phi, **{f"bin{n}": binom_power(n, plo, phi) for n in NS})
        rec["clsi"], rec["clsi_mean_n"] = clsi(plo + phi)
        rej = np.zeros((SITES, len(NS)))
        for r in range(SITES):
            A, M = S.draw_x(fr, max(NS), "C0")
            u = chart.pit(A, M, S.mu_fn(A, M) + S.sd_fn(A) * S.shifted_eps(fr, len(A), A, sh))
            rej[r] = [T.t3_zmoment(u[:n]) <= T.ALPHA for n in NS]
        rec.update({f"z{n}": rej[:, j].mean() for j, n in enumerate(NS)})
        rows.append(rec)
    return rows


def main():
    with Pool(int(os.environ.get("PROCS", 4))) as p:
        D = pd.DataFrame([r for x in p.map(one, range(50), chunksize=1) for r in x])
    D.round(7).to_csv(os.path.join(SIM, "per_fit.csv"), index=False)
    idx = np.random.default_rng([SEED, 7]).integers(0, 50, (2000, 50))  # bootstrap over the 50 fits
    out = []
    for sh in SHOW:
        g = D[D["shift"] == sh].sort_values("draw")
        for test, n in [("binomial", n) for n in NS] + [("CLSI two-stage", 20)] + [("z-score", n) for n in NS]:
            v = g[{"binomial": f"bin{n}", "CLSI two-stage": "clsi", "z-score": f"z{n}"}[test]].to_numpy()
            b = v[idx].mean(axis=1)
            out.append(dict(shift=sh, below=g.pi_lo.mean(), above=g.pi_hi.mean(), test=test, n=n,
                            mean_n=g.clsi_mean_n.mean() if test.startswith("CLSI") else n, power=v.mean(),
                            lo=np.quantile(b, 0.025), hi=np.quantile(b, 0.975)))
    O = pd.DataFrame(out).round(5)
    O.to_csv(os.path.join(SIM, "power_by_shift.csv"), index=False)
    print(O.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
