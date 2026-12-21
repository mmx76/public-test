"""Independent re-derivation of the primary results in ../PLAN.md (primary settings only).

Written from the plan text (sections 2-5) alone, without reading ../code/. numpy only.
Primary: SliWin5 chart, truth ii, ages (M), p = 1%, tau = p/4,
(A) on MAE_fl, (B) at site point (0.25, 0.10), n_cal = 300, N_ref 500 vs 50,000.

Usage: python3 rederive.py [sanity|run|all]
"""
import math
import os
import sys
import time
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MASTER = int(open(os.path.join(HERE, "SEED.txt")).read().strip())

AGES = np.arange(45, 81, dtype=float)  # 36 integer ages / window centres
P = 0.01
TAU = P / 4
SMOOTH_SD = 2.12
HALF_W = 2.5
N_GRID = [50, 100, 200, 500, 1000, 2000, 5000, 50000]
REPS_A = {n: (200 if n == 50000 else 1000) for n in N_GRID}
K_SITES = 20
N_CAL = 300
TAU_A, TAU_B = 0.25, 0.10
NREF = [500, 50000]
REPS_B = 1000
REPS_B_RAISED = 5000
BATCH_B = 50
N_BOOT = 2000
CUT = 1.25
NPROC = 3

_erfc = np.frompyfunc(math.erfc, 1, 1)


def Phi(z):
    z = np.asarray(z, dtype=float)
    return (0.5 * _erfc(-z / math.sqrt(2.0))).astype(float)


def Phi_inv(p):
    """Standard normal quantile by bisection on math.erfc (to ~1e-15)."""
    lo, hi = -40.0, 40.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if 0.5 * math.erfc(-mid / math.sqrt(2.0)) < p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def rng_for(*key):
    return np.random.Generator(np.random.PCG64(np.random.SeedSequence(MASTER, spawn_key=key)))


# ---------------- truths ----------------
def sig(u):
    return 1.0 / (1.0 + np.exp(-u))


def mu_ii(x):
    t = x - 65.0
    return -70.0 * t * sig(t / 10.0) + 20.0 * t + 6000.0


def sd_ii(x):
    t = x - 65.0
    return 5.0 * t * sig(t / 10.0) + t + 200.0


def mu_i(x):
    return 5000.0 - 7.0 * x


def sd_i(x):
    return np.full_like(np.asarray(x, dtype=float), 300.0)


TRUTH = {"i": (mu_i, sd_i), "ii": (mu_ii, sd_ii)}


# ---------------- ages ----------------
def draw_ages(rng, n, design="M"):
    beta = 45.0 + 35.0 * rng.beta(2.6, 2.0, size=n)
    if design == "P":
        return beta
    uni = 45.0 + 35.0 * rng.random(size=n)
    pick = rng.random(size=n) < 0.10
    return np.where(pick, uni, beta)


def beta_weights():
    u = (AGES - 45.0) / 35.0
    d = u ** 1.6 * (1.0 - u) ** 1.0  # Beta(2.6, 2.0) density up to a constant; 0 at 45 and 80
    return d / d.sum()


def weights(design="M"):
    wb = beta_weights()
    if design == "P":
        return wb
    w = 0.9 * wb + 0.1 / 36.0
    return w / w.sum()


# ---------------- SliWin5 ----------------
_KER = np.exp(-((AGES[:, None] - AGES[None, :]) ** 2) / (2.0 * SMOOTH_SD ** 2))


def smooth(v):
    """v: (..., 36) window values with NaN where no value. Gaussian smoothing over
    centres, renormalized over centres that have a value."""
    valid = ~np.isnan(v)
    vz = np.where(valid, v, 0.0)
    num = vz @ _KER.T
    den = valid.astype(float) @ _KER.T
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(den > 0, num / den, np.nan)


def sliwin_sorted(xs_sorted, Y, p):
    """xs_sorted: (n,) ascending ages; Y: (R, n) outcomes in the same order.
    Returns (R, 36) smoothed curve at integer ages. searchsorted version."""
    R = Y.shape[0]
    v = np.full((R, 36), np.nan)
    for j, c in enumerate(AGES):
        lo = np.searchsorted(xs_sorted, c - HALF_W, side="left")
        hi = np.searchsorted(xs_sorted, c + HALF_W, side="right")
        if hi - lo >= 2:
            v[:, j] = np.quantile(Y[:, lo:hi], p, axis=1, method="linear")
    return smooth(v)


def sliwin_mask(x, y, p):
    """Second, independent version: unsorted data, boolean mask per window, one sample."""
    v = np.full(36, np.nan)
    for j, c in enumerate(AGES):
        m = np.abs(x - c) <= HALF_W
        if m.sum() >= 2:
            v[j] = np.quantile(y[m], p, method="linear")
    return smooth(v)


def interp_curve(Yf, x):
    """Yf: (R, 36) at integer ages; x: (R, m) ages in [45, 80]. Linear interpolation."""
    t = x - 45.0
    i = np.clip(np.floor(t).astype(int), 0, 34)
    f = t - i
    r = np.arange(Yf.shape[0])[:, None]
    return (1.0 - f) * Yf[r, i] + f * Yf[r, i + 1]


# ---------------- arm A ----------------
def armA_cell(args):
    n_idx, n, reps, truth, design, p, key0 = args
    mu, sd = TRUTH[truth]
    xs = np.sort(draw_ages(rng_for(key0, 0, n_idx), n, design))  # fixed across replicates
    m, s = mu(xs), sd(xs)
    mA, sA = mu(AGES), sd(AGES)
    rng = rng_for(key0, 1, n_idx)
    E2 = np.empty((reps, 36))
    bs = max(1, min(reps, 2_000_000 // n))
    for b0 in range(0, reps, bs):
        b1 = min(reps, b0 + bs)
        Y = m + s * rng.standard_normal((b1 - b0, n))
        Yf = sliwin_sorted(xs, Y, p)
        E2[b0:b1] = Phi((Yf - mA) / sA) - p
    nwin = np.array([np.sum(np.abs(xs - c) <= HALF_W) for c in AGES])
    return n, E2, nwin


def nstar(Ns, mae, tau):
    """First crossing from small N, log MAE interpolated in log N. Returns (value, label, later)."""
    Ns = np.asarray(Ns, float)
    mae = np.asarray(mae, float)
    below = mae <= tau
    if below[0]:
        lab = f"<= {int(Ns[0])}"
        val = None
        i0 = 0
    elif not below.any():
        return None, f"> {int(Ns[-1])}", []
    else:
        i = int(np.argmax(below))
        l0, l1 = math.log(Ns[i - 1]), math.log(Ns[i])
        m0, m1 = math.log(mae[i - 1]), math.log(mae[i])
        val = math.exp(l0 + (math.log(tau) - m0) * (l1 - l0) / (m1 - m0))
        lab = f"{val:.1f}"
        i0 = i
    later = [int(Ns[j]) for j in range(i0 + 1, len(Ns)) if (below[j] != below[j - 1])]
    return val, lab, later


# ---------------- arm B ----------------
def armB_batch(args):
    nref_idx, nref, b_idx, nb, key0 = args
    mu, sd = mu_ii, sd_ii
    per = nref // K_SITES
    ar = rng_for(key0, 0, nref_idx)  # reference ages, fixed across replicates for this N_ref
    xs = draw_ages(ar, nref, "M")
    site = np.repeat(np.arange(K_SITES), per)
    o = np.argsort(xs, kind="stable")
    xs, site = xs[o], site[o]
    m, s = mu(xs), sd(xs)
    mA, sA = mu(AGES), sd(AGES)
    w = weights("M")
    young = AGES <= 56
    old = AGES >= 69
    wy = np.where(young, w, 0.0); wy /= wy.sum()
    wo = np.where(old, w, 0.0); wo /= wo.sum()

    rng = rng_for(key0, 1, nref_idx, b_idx)
    aj = TAU_A * rng.standard_normal((nb, K_SITES))
    bj = TAU_B * rng.standard_normal((nb, K_SITES))
    Z = rng.standard_normal((nb, nref))
    Y = m + aj[:, site] * s + np.exp(bj[:, site]) * s * Z
    Yf = sliwin_sorted(xs, Y, P)
    del Y, Z
    a = TAU_A * rng.standard_normal(nb)
    b = TAU_B * rng.standard_normal(nb)
    xc = draw_ages(rng, nb * N_CAL, "M").reshape(nb, N_CAL)  # fresh controls' ages each replicate
    yc = mu(xc) + a[:, None] * sd(xc) + np.exp(b)[:, None] * sd(xc) * rng.standard_normal((nb, N_CAL))
    d = yc - interp_curve(Yf, xc)
    k = math.floor(P * (N_CAL + 1))
    dk = np.partition(d, k - 1, axis=1)[:, k - 1]
    Fx = Phi((Yf + dk[:, None] - mA - a[:, None] * sA) / (np.exp(b)[:, None] * sA))
    F0 = Phi((Yf - mA - a[:, None] * sA) / (np.exp(b)[:, None] * sA))
    return nref, b_idx, Fx @ wy, Fx @ wo, Fx @ w, F0 @ wy, F0 @ wo, F0 @ w


def width(v):
    lo, hi = np.percentile(v, [2.5, 97.5])
    return hi - lo


def boot_ratio(v500, v50k, rng, nboot=N_BOOT):
    r = np.empty(nboot)
    n1, n2 = len(v500), len(v50k)
    for i in range(nboot):
        r[i] = width(v500[rng.integers(0, n1, n1)]) / width(v50k[rng.integers(0, n2, n2)])
    return np.percentile(r, [2.5, 97.5])


# ---------------- helpers ----------------
def beta_cdf_int(x, a, b):
    """Regularized incomplete beta for integer a, b: P(Binom(a+b-1, x) >= a)."""
    n = a + b - 1
    x = np.asarray(x, float)
    s = np.zeros_like(x)
    for j in range(a):
        s += math.comb(n, j) * x ** j * (1 - x) ** (n - j)
    return 1.0 - s


def beta_ppf_int(q, a, b):
    lo, hi = 0.0, 1.0
    for _ in range(100):
        mid = 0.5 * (lo + hi)
        if beta_cdf_int(np.array([mid]), a, b)[0] < q:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def ks_vs_beta(v, a, b):
    v = np.sort(v)
    n = len(v)
    F = beta_cdf_int(v, a, b)
    return max(np.max(np.arange(1, n + 1) / n - F), np.max(F - np.arange(0, n) / n))


# ---------------- sanity checks ----------------
def sanity(out):
    pr = lambda *a: (print(*a), out.write(" ".join(str(x) for x in a) + "\n"))
    t0 = time.time()
    pr("=== SANITY CHECKS (seed streams with spawn_key starting 9, separate from the run) ===")
    xx = np.linspace(45, 80, 3501)
    pr(f"sigma_ii > 0 on [45,80]: {bool(np.all(sd_ii(xx) > 0))}; min {sd_ii(xx).min():.4f}")
    w = weights("M")
    pr("(M) third shares (45-56, 57-68, 69-80): "
       f"{w[AGES<=56].sum():.4f} {w[(AGES>=57)&(AGES<=68)].sum():.4f} {w[AGES>=69].sum():.4f} (plan: 0.170 0.489 0.341)")
    wp = weights("P")
    pr("(P) third shares: "
       f"{wp[AGES<=56].sum():.4f} {wp[(AGES>=57)&(AGES<=68)].sum():.4f} {wp[AGES>=69].sum():.4f} (plan: 0.152 0.507 0.341)")
    pr(f"(M) weight at 45 and 80: {w[0]:.6f} {w[-1]:.6f} (= 0.1/36 renormalized)")

    # 1. two SliWin5 implementations agree
    rng = rng_for(9, 1)
    maxdiff = 0.0
    for t in range(50):
        n = int(rng.choice([30, 50, 200, 1000, 5000]))
        x = draw_ages(rng, n, "M")
        y = mu_ii(x) + sd_ii(x) * rng.standard_normal(n)
        a = sliwin_mask(x, y, P)
        o = np.argsort(x)
        bcurve = sliwin_sorted(x[o], y[o][None, :], P)[0]
        dd = np.nanmax(np.abs(a - bcurve))
        assert np.array_equal(np.isnan(a), np.isnan(bcurve))
        maxdiff = max(maxdiff, dd)
    pr(f"SliWin5 searchsorted vs mask, 50 random samples: max |diff| = {maxdiff:.3e} (need <= 1e-12)")

    # 2. large-N SliWin5 on truth i, ages P, p = 5%: mid-range MAE
    for tr, pp in [("i", 0.05), ("i", 0.01), ("ii", 0.01)]:
        n, E2, _ = armA_cell((0, 50000, 50, tr, "P", pp, 90 + int(pp * 100) + (5 if tr == "ii" else 0)))
        mid = (AGES >= 55) & (AGES <= 75)
        mae_mid = np.mean(np.abs(E2[:, mid]))
        bias = E2.mean(0)
        pr(f"truth {tr}, ages P, p={pp}, N=50,000, 50 reps: mid-range (55-75) MAE = {100*mae_mid:.4f} pp"
           f"; bias at 45/65/80 = {100*bias[0]:+.3f} {100*bias[20]:+.3f} {100*bias[35]:+.3f} pp")
    pr("  (plan's sec 6 check: truth i, p=5%, mid-range MAE <= 0.2 pp)")

    # 3. conformal with the correct chart on truth ii, no site: FPR_cal ~ Beta(3, 298)
    zp = Phi_inv(P)
    qtrue = mu_ii(AGES) + zp * sd_ii(AGES)
    k = math.floor(P * (N_CAL + 1))
    pr(f"k = floor(p(n_cal+1)) = {k}; Beta({k},{N_CAL+1-k}) 2.5%/97.5%: "
       f"{100*beta_ppf_int(0.025,k,N_CAL+1-k):.4f}% {100*beta_ppf_int(0.975,k,N_CAL+1-k):.4f}% (plan: 0.207% to 2.387%)")
    for mode in ["discrete (integer ages with the (M) weights)", "continuous (M) ages, curve interpolated"]:
        rng = rng_for(9, 3, 0 if mode.startswith("d") else 1)
        R = 20000
        if mode.startswith("d"):
            xc = rng.choice(AGES, size=(R, N_CAL), p=w)
        else:
            xc = draw_ages(rng, R * N_CAL, "M").reshape(R, N_CAL)
        yc = mu_ii(xc) + sd_ii(xc) * rng.standard_normal((R, N_CAL))
        Yf = np.broadcast_to(qtrue, (R, 36))
        d = yc - interp_curve(np.ascontiguousarray(Yf), xc)
        dk = np.partition(d, k - 1, axis=1)[:, k - 1]
        F = Phi((qtrue[None, :] + dk[:, None] - mu_ii(AGES)) / sd_ii(AGES)) @ w
        ks = ks_vs_beta(F, k, N_CAL + 1 - k)
        pr(f"oracle conformal, {mode}, 20,000 draws: mean FPR {100*F.mean():.4f}% (theory {100*k/(N_CAL+1):.4f}%), "
           f"KS distance to Beta(3,298) = {ks:.4f} (sec 6 needs <= 0.02)")

    # 4. N* interpolation and edge rules on toy inputs
    Ns = [50, 100, 200, 500]
    pr("N* toy: ", nstar(Ns, [1, 0.5, 0.2, 0.1], 0.3), nstar(Ns, [0.1, 0.5, 0.2, 0.1], 0.3),
       nstar(Ns, [1, 1, 1, 1], 0.3), nstar(Ns, [1, 0.2, 0.4, 0.2], 0.3))
    pr(f"sanity runtime {time.time()-t0:.1f} s")


# ---------------- main run ----------------
def run(out):
    pr = lambda *a: (print(*a), out.write(" ".join(str(x) for x in a) + "\n"), out.flush())
    t0 = time.time()
    pr(f"=== RUN: master seed {MASTER}; numpy {np.__version__}; streams: SeedSequence(master, spawn_key=...) "
       "key (0,...) arm A, (2,...) arm B, (3,...) bootstrap, (4,...) arm B raise, (5,...) arm A extension ===")
    w = weights("M")

    # ---- arm A ----
    with Pool(NPROC) as pool:
        tasks = [(i, n, REPS_A[n], "ii", "M", P, 0) for i, n in enumerate(N_GRID)]
        res = pool.map(armA_cell, sorted(tasks, key=lambda t: -t[1] * t[2]))
    E2 = {n: e for n, e, _ in res}
    nwin = {n: nw for n, _, nw in res}
    binf = E2[50000].mean(0)
    rows = []
    for n in N_GRID:
        e = E2[n]
        a_fl = np.mean(np.abs(e - binf), axis=0)
        a_raw = np.mean(np.abs(e), axis=0)
        a_own = np.mean(np.abs(e - e.mean(0)), axis=0)
        rows.append((n, a_fl.mean(), a_fl @ w, a_raw.mean(), a_raw @ w, a_own.mean(), a_own @ w,
                     np.isnan(e).sum()))
    pr("\n--- Arm A: SliWin5, truth ii, ages (M), p = 1%, tau = 0.25 pp ---")
    pr("b_inf(x) (pp) at 45,47,50,55,60,65,70,75,78,80: " +
       " ".join(f"{100*binf[int(a-45)]:+.4f}" for a in [45, 47, 50, 55, 60, 65, 70, 75, 78, 80]))
    pr("people per window at age 45 / 80 (ages fixed per N): " +
       "; ".join(f"N={n}: {nwin[n][0]}/{nwin[n][-1]}" for n in N_GRID))
    pr(f"{'N':>6} {'reps':>5} {'MAEfl_eq':>12} {'MAEfl_part':>12} {'MAE_eq':>10} {'MAE_part':>10} "
       f"{'MAEown_eq':>10} {'MAEown_part':>11} NaNs   (all in percentage points)")
    for r in rows:
        pr(f"{r[0]:>6} {REPS_A[r[0]]:>5} {100*r[1]:>12.6f} {100*r[2]:>12.6f} {100*r[3]:>10.5f} {100*r[4]:>10.5f} "
           f"{100*r[5]:>10.5f} {100*r[6]:>11.5f} {r[7]}")
    mae_eq = [r[1] for r in rows]
    mae_pt = [r[2] for r in rows]
    neq = nstar(N_GRID, mae_eq, TAU)
    npt = nstar(N_GRID, mae_pt, TAU)
    pr(f"N*_eq = {neq[1]} (later crossings at grid N: {neq[2]})")
    pr(f"N*_part = {npt[1]} (later crossings at grid N: {npt[2]})")
    # edge rules (sec 5)
    ext_needed = neq[0] is not None and neq[0] <= 100 and npt[1].startswith("<=")
    if ext_needed:
        pr("Edge rule triggers grid extension to N = 20, 30 (not implemented in this run).")
    if neq[1].startswith(">") and npt[1].startswith(">"):
        A_holds, ratio = True, None
    elif neq[1].startswith(">"):
        A_holds, ratio = False, None
    elif npt[1].startswith(">"):
        A_holds, ratio = True, None
    elif neq[1].startswith("<=") and npt[1].startswith("<="):
        A_holds, ratio = True, None
    elif neq[1].startswith("<="):
        A_holds, ratio = True, None
    elif npt[1].startswith("<="):
        A_holds, ratio = False, None
    else:
        ratio = npt[0] / neq[0]
        A_holds = ratio >= 0.5
    pr(f"ratio N*_part / N*_eq = {ratio!r}; (A) {'HOLDS' if A_holds else 'FAILS'} (holds if ratio >= 0.5)")
    pr(f"arm A time {time.time()-t0:.1f} s")

    # ---- arm B ----
    t1 = time.time()
    store = {}

    def run_B(nreps, key0, start_batch=0):
        tasks = []
        for i, nref in enumerate(NREF):
            for bidx in range(start_batch, start_batch + nreps // BATCH_B):
                tasks.append((i, nref, bidx, BATCH_B, key0))
        with Pool(NPROC) as pool:
            res = pool.map(armB_batch, sorted(tasks, key=lambda t: -t[1]), chunksize=1)
        out_ = {nref: [] for nref in NREF}
        for r in sorted(res, key=lambda r: (r[0], r[1])):
            out_[r[0]].append(np.stack(r[2:], axis=1))
        return {k_: np.concatenate(v) for k_, v in out_.items()}

    def summarize(B, label, bootkey):
        pr(f"\n--- Arm B ({label}): SliWin5, truth ii, ages (M), p = 1%, (tau_a, tau_b) = (0.25, 0.10), "
           f"n_cal = 300, k = 3; replicates per arm {len(B[500])} ---")
        names = ["FPR_cal young", "FPR_cal old", "FPR_cal marginal", "FPR_0 young", "FPR_0 old", "FPR_0 marginal"]
        for nref in NREF:
            for c, nm in enumerate(names):
                v = B[nref][:, c]
                q = np.percentile(v, [2.5, 50, 97.5])
                pr(f"N_ref={nref:>6} {nm:<17}: 2.5% {100*q[0]:.5f}%  median {100*q[1]:.5f}%  97.5% {100*q[2]:.5f}%  "
                   f"width {100*(q[2]-q[0]):.5f} pp  mean {100*v.mean():.5f}%")
        for nref in NREF:
            pr(f"N_ref={nref}: KS of marginal FPR_cal vs Beta(3,298) = {ks_vs_beta(B[nref][:,2],3,298):.4f} "
               f"(theory exact only for discrete ages; descriptive)")
        rb = rng_for(*bootkey)
        res = {}
        for c, third in [(0, "young"), (1, "old")]:
            w5, w50 = width(B[500][:, c]), width(B[50000][:, c])
            ratio = w5 / w50
            ci = boot_ratio(B[500][:, c], B[50000][:, c], rb)
            res[third] = (ratio, ci, w5, w50)
            pr(f"width ratio {third:<5} = {ratio:.6f}  (width 500 = {100*w5:.6f} pp, width 50,000 = {100*w50:.6f} pp)"
               f"  95% bootstrap [{ci[0]:.6f}, {ci[1]:.6f}]")
        return res

    BB = run_B(REPS_B, 2)
    resB = summarize(BB, "1,000 replicates", (3, 0))
    pr(f"arm B time {time.time()-t1:.1f} s")

    def decide(res):
        if any(ci[0] > CUT for (_, ci, _, _) in res.values()):
            return "holds", True
        if all(ci[1] < CUT for (_, ci, _, _) in res.values()):
            return "fails", True
        return "undecided", False

    verdict, decided = decide(resB)
    pr(f"(B) at 1,000 replicates: {verdict}")
    close = False
    if not decided:
        t2 = time.time()
        pr("A deciding interval contains 1.25: raising both arms to 5,000 replicates (first 1,000 kept, "
           "4,000 more from new streams).")
        extra = run_B(REPS_B_RAISED - REPS_B, 4)
        BB = {k_: np.concatenate([BB[k_], extra[k_]]) for k_ in NREF}
        resB = summarize(BB, "5,000 replicates", (3, 1))
        verdict, decided = decide(resB)
        pr(f"raise time {time.time()-t2:.1f} s")
        if not decided:
            close = True
            verdict = "holds" if any(r[0] > CUT for r in resB.values()) else "fails"
            pr(f"(B) still undecided by interval; decided by point estimate: {verdict} (close call)")
    B_holds = verdict == "holds"
    pr(f"(B) {'HOLDS' if B_holds else 'FAILS'}{' (close call)' if close else ''}")
    pr("\n=== PRIMARY RESULT ===")
    pr(f"(A) {'holds' if A_holds else 'fails'}; (B) {'holds' if B_holds else 'fails'} -> C1 "
       f"{'not supported' if A_holds else 'supported'}, C2 {'not supported' if B_holds else 'supported'}")
    pr(f"total run time {time.time()-t0:.1f} s")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    path = os.path.join(HERE, "rederive_out.txt" if mode != "sanity" else "sanity_out.txt")
    with open(path, "w") as f:
        T = time.time()
        if mode in ("sanity", "all"):
            sanity(f)
        if mode in ("run", "all"):
            run(f)
        f.write(f"wall time {time.time()-T:.1f} s\n")
