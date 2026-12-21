"""Kill test for the pre-registration in ../PREREGISTRATION.md (frozen design, rev 3.1).

Simulation only: no data is read or written. numpy only. Rebuilt on 2026-12-21 from the plan text and
the validated chart functions in charts.py (imported unchanged); the first kill-test code was lost.

Usage (from this folder):
  python3 -I killtest.py validate                      # section 6 checks, plus checks of this file's own parts
  python3 -I killtest.py run SEED_AGES SEED_A SEED_B OUTDIR
Writes only summaries (text and small CSV tables) to OUTDIR.
"""
import csv, math, os, sys, time, zlib
from multiprocessing import Pool
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import charts as P  # noqa: E402  validated SliWin5, Lin, truths, E2, conformal FPR (section 6)

AGES = P.AGES
P_LIST = P.P_LIST
NGRID = list(P.NGRID)
MIX = 0.10                                    # ages (M): Beta(2.6, 2.0) mixed with 10% uniform on 45-80
THIRDS = {"young": AGES <= 56, "mid": (AGES >= 57) & (AGES <= 68), "old": AGES >= 69}
SITE_POINTS = ((0.25, 0.10), (0.50, 0.20))     # (tau_a, tau_b); the first decides
NCAL = (40, 120, 300)
K_SITES = 20
CUT_A, CUT_B = 0.5, 1.25
REPS_A, REPS_A_BIG, REPS_B, REPS_B_RAISE, NBOOT = 1000, 200, 1000, 5000, 2000


# ------------------------------------------------------------------ random streams
def stream(seed, *keys):
    """An independent generator per (seed, key...), so results do not depend on the order cells run in."""
    k = [zlib.crc32(str(x).encode()) for x in keys]
    return np.random.default_rng(np.random.SeedSequence([int(seed)] + k))


# ------------------------------------------------------------------ ages (section 2)
def draw_ages(rng, n, design):
    if design == "U":
        return rng.uniform(45, 80, n)
    x = 45 + 35 * rng.beta(2.6, 2.0, n)
    if design == "M":
        u = rng.random(n) < MIX
        x[u] = rng.uniform(45, 80, int(u.sum()))
    return x


def weights(design):
    """Participant weights over the 36 integer ages for the design in use; (D) uses (P)'s."""
    if design == "U":
        return P.age_weights("U")
    w = P.age_weights("P")
    if design == "M":
        w = (1 - MIX) * w + MIX / len(AGES)
    return w / w.sum()


# ------------------------------------------------------------------ charts (section 3)
def sliwin_multi(x, y, ps):
    """SliWin5 for several centiles at once; equal to P.sliwin_sorted for each p (checked in validate)."""
    o = np.argsort(x, kind="stable")
    xs, ys = x[o], y[o]
    lo = np.searchsorted(xs, AGES - 2.5, "left")
    hi = np.searchsorted(xs, AGES + 2.5, "right")
    vals = np.full((len(ps), len(AGES)), np.nan)
    for i in range(len(AGES)):
        if hi[i] - lo[i] >= 2:
            vals[:, i] = np.quantile(ys[lo[i]:hi[i]], ps, method="linear")
    return np.array([P.smooth(v) for v in vals])


def charts(kind, method, x, y, ps):
    if method == "sliwin":
        return sliwin_multi(x, y, ps)
    if method == "lin":
        return np.array([P.lin(x, y, p) for p in ps])
    mu, sd = P.truth(AGES, kind)                  # oracle: the true quantile curve
    return np.array([mu + P.zq(p) * sd for p in ps])


def Phi(z):
    return P.Phi(z)


# ------------------------------------------------------------------ arm A (section 4)
def arm_a_cell(args):
    kind, method, design, n, reps, seed_ages, seed_a = args
    r = stream(seed_a, "A", kind, method, design, n)
    fixed = None if design == "D" else draw_ages(stream(seed_ages, "ages", design, n), n, design)
    E = np.empty((reps, len(P_LIST), len(AGES)))
    mu_g, sd_g = P.truth(AGES, kind)
    for rep in range(reps):
        x = draw_ages(r, n, "P") if fixed is None else fixed
        m, s = P.truth(x, kind)
        y = m + s * r.standard_normal(n)
        C = charts(kind, method, x, y, P_LIST)
        for j, p in enumerate(P_LIST):
            E[rep, j] = Phi((C[j] - mu_g) / sd_g) - p
    return args[:4], E


def wmean(v, w):
    ok = np.isfinite(v)
    return float(np.sum(w[ok] * v[ok]) / w[ok].sum())


def nstar(ns, mae, tau):
    """Interpolated N* (section 4): first crossing of tau from small N, log MAE linear in log N.
    Returns (value, label, later): label '<=N0' or '>Nmax' at the edges, later = grid N where MAE rises above tau again."""
    later = [ns[i] for i in range(1, len(ns)) if mae[i] > tau and any(m <= tau for m in mae[:i])]
    if mae[0] <= tau:
        return float(ns[0]), f"<={ns[0]}", later
    for i in range(1, len(ns)):
        if mae[i] <= tau:
            l0, l1 = math.log(mae[i - 1]), math.log(mae[i])
            t = (math.log(tau) - l0) / (l1 - l0)
            return math.exp(math.log(ns[i - 1]) + t * (math.log(ns[i]) - math.log(ns[i - 1]))), None, later
    return math.inf, f">{ns[-1]}", later


def half_a(eq, part, ns):
    """Section 5's rule for (A). eq and part are nstar() results on the same grid. Returns (holds, ratio, note, extend)."""
    (se, le, _), (sp, lp, _) = eq, part
    lo, hi = f"<={ns[0]}", f">{ns[-1]}"
    if le == hi and lp == hi:
        return True, None, "both > grid", False
    if le == hi:
        return False, 0.0, "only N*_eq > grid", False
    if lp == hi:
        return True, math.inf, "only N*_part > grid", False
    if le == lo and lp == lo:
        return True, None, "both <= grid start", False
    if le == lo:
        return True, sp / se, "only N*_eq <= grid start: ratio above 1", False
    if lp == lo:
        if se <= 100 and ns[0] > 20:
            return None, None, "only N*_part <= 50 and N*_eq <= 100: extend grid to 20, 30", True
        sp = max(sp, 20.0)
        r = sp / se
        return r >= CUT_A, r, "N*_part set to 20 for the ratio" if lp == "<=20" else "", False
    r = sp / se
    return r >= CUT_A, r, "", False


# ------------------------------------------------------------------ arm B (section 4)
def arm_b_cell(args):
    kind, method, design, nref, (ta, tb), reps, seed_b, tag = args
    r = stream(seed_b, "B", tag, kind, method, design, nref, ta, tb)
    W = weights(design)
    masks = {"marg": np.ones(len(AGES), bool), **THIRDS}
    mu_g, sd_g = P.truth(AGES, kind)
    ps = (0.01, 0.05)
    # out[rep, p, slot, region]: slot 0 = no calibration, 1.. = n_cal in NCAL; region marg, young, mid, old
    out = np.full((reps, len(ps), 1 + len(NCAL), 4), np.nan)
    for rep in range(reps):
        if method == "oracle":
            C = charts(kind, "oracle", None, None, ps)
        else:
            per = nref // K_SITES
            xs, ys = [], []
            for _ in range(K_SITES):
                a_j, b_j = r.normal(0, ta), r.normal(0, tb)
                x = draw_ages(r, per, design)
                m, s = P.truth(x, kind)
                xs.append(x)
                ys.append(m + a_j * s + math.exp(b_j) * s * r.standard_normal(per))
            C = charts(kind, method, np.concatenate(xs), np.concatenate(ys), ps)
        a, b = r.normal(0, ta), r.normal(0, tb)
        xc = draw_ages(r, max(NCAL), design)           # n_cal = 40 and 120 use the first 40 and 120 of these
        m, s = P.truth(xc, kind)
        yc = m + a * s + math.exp(b) * s * r.standard_normal(len(xc))
        for j, p in enumerate(ps):
            curves = [C[j]]
            for n in NCAL:
                k = int(math.floor(p * (n + 1)))
                if k < 1:
                    curves.append(None)               # not calibratable: FPR reported as 0
                    continue
                d = np.sort(yc[:n] - np.interp(xc[:n], AGES, C[j]))
                curves.append(C[j] + d[k - 1])
            for slot, cv in enumerate(curves):
                if cv is None:
                    out[rep, j, slot, :] = 0.0
                    continue
                f = Phi((cv - mu_g - a * sd_g) / (math.exp(b) * sd_g))
                for q, msk in enumerate(masks.values()):
                    out[rep, j, slot, q] = float(np.sum(W[msk] * f[msk]) / W[msk].sum())
    return args[:5] + (tag,), out


def width(v):
    lo, hi = np.percentile(v, [2.5, 97.5])
    return hi - lo


def boot_ratio(a, b, rng, nb=NBOOT):
    rr = np.empty(nb)
    for i in range(nb):
        rr[i] = width(a[rng.integers(0, len(a), len(a))]) / width(b[rng.integers(0, len(b), len(b))])
    return np.percentile(rr, [2.5, 97.5])


# ------------------------------------------------------------------ validate
def validate():
    print("Section 6 checks (charts.py, unchanged):")
    P.validate()
    rng = np.random.default_rng(2026)
    worst = 0.0
    for _ in range(30):
        n = int(rng.integers(30, 4000))
        x = draw_ages(rng, n, "M")
        m, s = P.truth(x, "ii")
        y = rng.normal(m, s)
        C = sliwin_multi(x, y, P_LIST)
        for j, p in enumerate(P_LIST):
            ref = P.sliwin_sorted(x, y, p)
            assert np.array_equal(np.isfinite(ref), np.isfinite(C[j]))
            ok = np.isfinite(ref)
            worst = max(worst, float(np.max(np.abs(ref[ok] - C[j][ok]))) if ok.any() else 0.0)
    print(f"K1. sliwin_multi vs charts.sliwin_sorted, ages (M), 30 samples x 3 centiles: max abs diff {worst:.2e} (<= 1e-9): "
          f"{'PASS' if worst <= 1e-9 else 'FAIL'}")
    x = draw_ages(rng, 2_000_000, "M")
    emp = np.bincount(np.clip(np.rint(x).astype(int) - 45, 0, 35), minlength=36) / len(x)
    w = weights("M")
    # integer-age bins of continuous ages differ from density weights at the ends; compare away from them
    dev = float(np.max(np.abs(emp[2:-2] / emp[2:-2].sum() - w[2:-2] / w[2:-2].sum())))
    share = [round(float(w[m].sum()), 3) for m in THIRDS.values()]
    print(f"K2. ages (M): uniform share {np.mean(rng.random(200000) < MIX):.4f} (0.10); weights vs 2M draws, "
          f"ages 47-78, max abs diff {dev:.4f} (<= 0.002): {'PASS' if dev <= 0.002 else 'FAIL'}; third shares {share} "
          f"(plan: 0.170, 0.489, 0.341)")
    mu, sd = P.truth(AGES, "ii")
    true = mu + P.zq(0.01) * sd
    f = []
    for _ in range(20000):
        xc = draw_ages(rng, 300, "M")
        m, s = P.truth(xc, "ii")
        d = np.sort(rng.normal(m, s) - np.interp(xc, AGES, true))[2]
        f.append(float(np.sum(weights("M") * Phi((true + d - mu) / sd))))
    f = np.sort(f)
    grid = np.linspace(0, 0.05, 501)
    beta = np.array([sum(math.comb(300, j) * t ** j * (1 - t) ** (300 - j) for j in range(3, 301)) for t in grid])
    ks = float(np.max(np.abs(np.searchsorted(f, grid, "right") / len(f) - beta)))
    print(f"K3. oracle conformal FPR, ages (M), n_cal 300, p 1%: Kolmogorov distance to Beta(3, 298) {ks:.4f} (<= 0.02): "
          f"{'PASS' if ks <= 0.02 else 'FAIL'}")
    t = nstar([50, 100], [1.0, 0.5], 0.25)
    t2 = nstar([50, 100, 200], [1.0, 0.25, 0.3], 0.25)
    print(f"K4. N* rules: never below -> {t[1]}; crossing exactly at 100 -> {t2[0]:.0f}, later rise at {t2[2]}: "
          f"{'PASS' if t[1] == '>100' and abs(t2[0] - 100) < 1e-9 and t2[2] == [200] else 'FAIL'}")


# ------------------------------------------------------------------ run
A_CELLS = [("ii", "sliwin", "M"), ("ii", "sliwin", "P"), ("ii", "sliwin", "D"), ("ii", "sliwin", "U"),
           ("i", "lin", "M"), ("i", "lin", "P"), ("i", "sliwin", "M")]
B_CELLS = [("ii", "sliwin", "M", (500, 5000, 50000)), ("i", "lin", "M", (500, 5000, 50000)),
           ("ii", "oracle", "M", (0,)), ("i", "oracle", "M", (0,)), ("ii", "sliwin", "P", (500, 5000, 50000))]


def run(seed_ages, seed_a, seed_b, outdir):
    os.makedirs(outdir, exist_ok=True)
    t0 = time.time()
    log = open(os.path.join(outdir, "summary.txt"), "w")

    def say(s=""):
        print(s)
        log.write(s + "\n")
        log.flush()

    say(f"Kill test, frozen rev 3.1 design. Seeds: ages {seed_ages}, arm A {seed_a}, arm B {seed_b}. numpy {np.__version__}")
    jobs = [(k, m, d, n, REPS_A_BIG if n == 50000 else REPS_A, seed_ages, seed_a) for k, m, d in A_CELLS for n in NGRID]
    jobs_b = [(k, m, d, nr, sp, REPS_B, seed_b, "main") for k, m, d, nrs in B_CELLS for nr in nrs for sp in SITE_POINTS]
    with Pool(4) as pool:
        resA = dict(pool.map(arm_a_cell, jobs, chunksize=1))
        resB = dict(pool.map(arm_b_cell, jobs_b, chunksize=1))
        say(f"(simulations done in {time.time() - t0:.0f} s)")

        # ---------------- arm A tables
        rows_mae, rows_ns, verdict_a = [], [], {}
        for kind, method, design in A_CELLS:
            ns = list(NGRID)
            w_eq = np.full(len(AGES), 1 / len(AGES))
            w_pa = weights("P" if design == "D" else design)
            for j, p in enumerate(P_LIST):
                tau = p / 4
                b_inf = np.nanmean(resA[(kind, method, design, 50000)][:, j], 0)
                series = {key: [] for key in ("eq", "part", "eq_own", "part_own", "eq_fl", "part_fl")}
                for n in ns:
                    E = resA[(kind, method, design, n)][:, j]
                    own = np.nanmean(E, 0)
                    for nm, v in (("", np.nanmean(np.abs(E), 0)), ("_own", np.nanmean(np.abs(E - own), 0)),
                                  ("_fl", np.nanmean(np.abs(E - b_inf), 0))):
                        series["eq" + nm].append(wmean(v, w_eq))
                        series["part" + nm].append(wmean(v, w_pa))
                    G = E + p
                    rng47, rng65, rng78 = (np.nanpercentile(G[:, a - 45], [2.5, 97.5]) for a in (47, 65, 78))
                    rows_mae.append(dict(truth=kind, chart=method, ages=design, p=p, N=n,
                                         **{f"mae_{k}_pp": round(v[-1] * 100, 5) for k, v in series.items()},
                                         bias45_pp=round(own[0] * 100, 4), bias80_pp=round(own[-1] * 100, 4),
                                         sd45_pp=round(float(np.nanstd(E[:, 0])) * 100, 4),
                                         sd80_pp=round(float(np.nanstd(E[:, -1])) * 100, 4),
                                         **{f"G{a}_{q}": round(float(v) * 100, 4) for a, r_ in
                                            ((47, rng47), (65, rng65), (78, rng78)) for q, v in zip(("lo", "hi"), r_)}))
                for crit in ("fl", "", "_own"):
                    key_e, key_p = ("eq_fl", "part_fl") if crit == "fl" else ("eq" + crit, "part" + crit)
                    ne, npt = nstar(ns, series[key_e], tau), nstar(ns, series[key_p], tau)
                    holds, ratio, note, extend = half_a(ne, npt, ns)
                    if extend:
                        note += " (extension not run here: reported as undecided)"
                    rows_ns.append(dict(truth=kind, chart=method, ages=design, p=p,
                                        criterion={"fl": "MAE_fl (decides)", "": "MAE as defined",
                                                   "_own": "MAE, own bias removed"}[crit],
                                        Nstar_eq=ne[1] or round(ne[0]), Nstar_part=npt[1] or round(npt[0]),
                                        ratio=None if ratio is None else round(ratio, 4),
                                        A_holds=holds, note=note,
                                        later_rise_eq=ne[2], later_rise_part=npt[2]))
                    verdict_a[(kind, method, design, p, crit)] = (holds, ratio, ne, npt)

        # ---------------- arm B tables and the (B) rule
        regions = ("marg", "young", "mid", "old")
        rows_b = []
        for key, arr in resB.items():
            kind, method, design, nref, (ta, tb), tag = key
            for j, p in enumerate((0.01, 0.05)):
                for slot, lab in enumerate(["none"] + [str(n) for n in NCAL]):
                    for q, reg in enumerate(regions):
                        v = arr[:, j, slot, q]
                        lo, hi = np.percentile(v, [2.5, 97.5])
                        rows_b.append(dict(truth=kind, chart=method, ages=design, N_ref=nref, tau_a=ta, tau_b=tb,
                                           p=p, n_cal=lab, region=reg, lo_pct=round(lo * 100, 4),
                                           hi_pct=round(hi * 100, 4), width_pct=round((hi - lo) * 100, 4),
                                           median_pct=round(float(np.median(v)) * 100, 4), reps=len(v)))

        def b_ratio(kind, method, design, sp, arrs, tag):
            boot = stream(seed_b, "boot", tag, kind, method, design, sp)
            out = {}
            for q, reg in ((1, "young"), (3, "old")):
                a5, a50 = arrs[0][:, 0, 3, q], arrs[1][:, 0, 3, q]
                out[reg] = (width(a5) / width(a50), *boot_ratio(a5, a50, boot))
            return out

        def decide(rt):
            if any(lo > CUT_B for _, lo, _ in rt.values()):
                return True, False
            if all(hi < CUT_B for _, _, hi in rt.values()):
                return False, False
            return None, True

        ratios_b, verdict_b = {}, {}
        for kind, method, design, nrs in B_CELLS:
            if method == "oracle":
                continue
            for sp in SITE_POINTS:
                arrs = (resB[(kind, method, design, 500, sp, "main")], resB[(kind, method, design, 50000, sp, "main")])
                rt = b_ratio(kind, method, design, sp, arrs, "main")
                holds, unclear = decide(rt)
                note, reps = "", REPS_B
                primary = (kind, method, design, sp) == ("ii", "sliwin", "M", SITE_POINTS[0])
                if unclear and primary:
                    big = pool.map(arm_b_cell, [(kind, method, design, nr, sp, REPS_B_RAISE, seed_b, "raise")
                                                for nr in (500, 50000)])
                    arrs = tuple(a for _, a in big)
                    rt = b_ratio(kind, method, design, sp, arrs, "raise")
                    holds, unclear = decide(rt)
                    reps = REPS_B_RAISE
                    note = "raised to 5,000 replicates"
                if unclear:
                    holds = any(r > CUT_B for r, _, _ in rt.values())
                    note = (note + "; " if note else "") + "close call, decided by point estimates"
                ratios_b[(kind, method, design, sp)] = (rt, holds, note, reps)
                verdict_b[(kind, method, design, sp)] = holds

    def write_csv(name, rows):
        with open(os.path.join(outdir, name), "w", newline="") as fh:
            wr = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            wr.writeheader()
            wr.writerows(rows)

    write_csv("armA_mae.csv", rows_mae)
    write_csv("armA_nstar.csv", rows_ns)
    for pp in (0.01, 0.05):
        write_csv(f"armB_fpr_ranges_p{int(pp * 100):02d}.csv", [r for r in rows_b if r["p"] == pp])

    # ---------------- report
    hA, rA, ne, npt = verdict_a[("ii", "sliwin", "M", 0.01, "fl")]
    rt, hB, noteB, repsB = ratios_b[("ii", "sliwin", "M", SITE_POINTS[0])]
    say("")
    say("PRIMARY (SliWin5, truth ii, ages M, p = 1%, site point (0.25, 0.10), n_cal 300)")
    say(f"(A) N*_eq {ne[1] or f'{ne[0]:,.0f}'}, N*_part {npt[1] or f'{npt[0]:,.0f}'}, ratio "
        f"{'n/a' if rA is None else f'{rA:.3f}'}: (A) {'HOLDS' if hA else 'FAILS'} (holds if ratio >= 0.5)")
    say("(B) width ratio N_ref 500 / 50,000, end thirds: " + "; ".join(
        f"{reg} {r:.3f} [{lo:.3f}, {hi:.3f}]" for reg, (r, lo, hi) in rt.items())
        + f" ({repsB} replicates per arm{'; ' + noteB if noteB else ''}): (B) {'HOLDS' if hB else 'FAILS'} (holds if > 1.25)")
    say("KILL RULE: " + ("rebuttal DROPPED to a short note (both halves hold)" if hA and hB else
                         "paper PURSUED (" + ", ".join(h for h, ok in (("(A) fails", not hA), ("(B) fails", not hB)) if ok) + ")"))
    say("")
    say("Arm A, all cells (decision criterion MAE_fl; others in armA_nstar.csv):")
    for (kind, method, design, p, crit), (h, r, e_, p_) in verdict_a.items():
        if crit != "fl":
            continue
        say(f"  truth {kind:2s} {method:6s} ages {design} p {p:.2f}: N*_eq {e_[1] or f'{e_[0]:,.0f}':>8s}  "
            f"N*_part {p_[1] or f'{p_[0]:,.0f}':>8s}  ratio {'   n/a' if r is None else f'{r:6.3f}'}  (A) "
            f"{'undecided' if h is None else ('holds' if h else 'fails')}")
    say("")
    say("Arm B width ratios (p 1%, n_cal 300), each pair of arms bootstrapped separately:")
    for (kind, method, design, sp), (rt_, h, note, reps) in ratios_b.items():
        say(f"  truth {kind:2s} {method:6s} ages {design} site {sp}: " + "; ".join(
            f"{reg} {r:.3f} [{lo:.3f}, {hi:.3f}]" for reg, (r, lo, hi) in rt_.items())
            + f"  (B) {'holds' if h else 'fails'}{' (' + note + ')' if note else ''}")
    say("")
    say("Arm B context, p 1%, site (0.25, 0.10), 95% range of FPR (%) young / old third:")
    for row in rows_b:
        if (row["p"] == 0.01 and row["tau_a"] == 0.25 and row["ages"] == "M" and row["n_cal"] in ("none", "300")
                and row["region"] in ("young", "old")):
            say(f"  truth {row['truth']:2s} {row['chart']:6s} N_ref {row['N_ref']:6d} calib {row['n_cal']:4s} "
                f"{row['region']:5s} {row['lo_pct']:.3f}-{row['hi_pct']:.3f} (width {row['width_pct']:.3f}, "
                f"median {row['median_pct']:.3f})")
    say(f"\nTotal time {time.time() - t0:.0f} s")
    log.close()


if __name__ == "__main__":
    if sys.argv[1:2] == ["validate"]:
        validate()
    elif sys.argv[1:2] == ["run"] and len(sys.argv) == 6:
        run(int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5])
    else:
        sys.exit(__doc__)
