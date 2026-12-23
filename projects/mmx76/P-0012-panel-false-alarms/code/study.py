"""Runs the plan on the real data. Written by AI (Claude). Everything is read from and written to a private folder.
    python3 study.py people D            blood tests: healthy people of the four rounds (needs NHANES_DIR)
    python3 study.py prepare D FAM KIND  one adjusted-chart object per site, reference correlations and cutoffs
    python3 study.py run D FAM KIND N    every method at every site with N local people: healthy, and with tests pushed
    python3 study.py everyone D FAM N    blood tests: every healthy person of a round scored against each set of N local people
FAM is BCT or GG, KIND is blood or brain. report.py turns the output into tables. Runs can be stopped and started again."""
import os, pickle, sys, time
from multiprocessing import Pool
from pathlib import Path
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[1:1] = [os.environ.get("P0008", f"{HERE}/../../P-0008-calibrate-brain-chart/code"), f"{HERE}/../../P-0007-verify-reference-interval/code"]
import panel as P, panels as Q, real as R

SEED, DRAWS, NEW = 20261223, dict(blood=200, brain=100), 20
STEPS = np.arange(1, 1.6, .005)                 # fair comparison: cutoffs raised in steps of 0.5%
LEVELS = P.ALPHA * np.linspace(1, .02, 50)      # Bonferroni at stricter levels, for the matched estimate
TAILS = (.05, .01, .0026, .00025)
SHARES = (.01, .03, .1)                         # share of tests pushed at once


def save(x, f):
    with open(f"{f}.tmp", "wb") as h: pickle.dump(x, h)
    os.replace(f"{f}.tmp", f)


def load(f):
    with open(f, "rb") as h: return pickle.load(h)


def people(D):
    d, tests = R.blood_people(); d.to_csv(D / "blood_people.csv", index=False); (D / "blood_tests.txt").write_text("\n".join(tests) + "\n")
    print(d.groupby("round").size().to_string())


def cutoffs(C, seed=1):
    """Effective number of tests, and the borrowed cutoff as a two-sided and a one-sided p-value."""
    me = P.effective_tests(C); w, v = np.linalg.eigh(C); A = v * np.sqrt(np.clip(w, 0, None)); g = np.random.default_rng(seed)
    top = np.concatenate([(g.standard_normal((20_000, len(C))) @ A.T).max(1) for _ in range(20)])
    return dict(effective=me, c=P.ALPHA / me, one_sided=float(P.ndtr(-np.quantile(top, 1 - P.ALPHA))), nyholt=P.nyholt(C), li_ji=P.li_ji(C), galwey=P.galwey(C))


def prepare(D, fam, kind):
    tests = (D / ("blood_tests.txt" if kind == "blood" else "m204.txt")).read_text().split(); d = pd.read_csv(D / f"{kind}_people.csv").set_index("id")
    where, out = "round" if kind == "blood" else "fold", {}
    for part in sorted(d[where].unique()):
        ids, y, par, sd, unit = R.load_part(D / f"charts_{kind}", tests, fam, part); e = d.loc[ids]; weight = None
        if kind == "blood":                     # weights count as in the chart: rounds by their number of people
            weight = d.w / d.groupby("round").w.transform("mean")
        C = R.reference_correlations(D / f"charts_{kind}", tests, fam, part, weight); cut = cutoffs(C)
        for s in ([part] if kind == "blood" else sorted(e.site.unique())):
            k = np.arange(len(e)) if kind == "blood" else np.flatnonzero(e.site.to_numpy() == s)
            half = np.array([R.step(e[t].to_numpy()) / 2 / u for t, u in zip(tests, unit)]) if kind == "blood" else 0.
            chart = R.Fast(y[k], [tuple(a[k] for a in p) for p in par], sd, fam, half); f = e.iloc[k]
            out[s] = dict(site=s, part=part, chart=chart, C=C, cut=cut, tests=tests, z=chart.adjusted(), plain=chart.unadjusted(), n=len(k),
                          group=s if kind == "blood" else f.group.iloc[0], w=f.w.to_numpy() if kind == "blood" else None,
                          design=f[["stratum", "psu"]].to_numpy() if kind == "blood" else None)
            if kind == "blood":                 # panels of 6 blood tests, for the rule that picks a method
                six = sum(Q.related_sets(C, 6), []); me = [P.effective_tests(C[np.ix_(a, a)], draws=100_000) for a in six]
                out[s].update(sixes=six, sixes_effective=me, sixes_c=[P.ALPHA / e for e in me])
        print(part, len(e), "people, effective tests", round(cut["effective"], 1), flush=True)
    save(out, D / f"sites_{kind}_{fam}.pkl")


def who(site, n, draw, new=NEW):
    """The people of one draw: n local ones and up to `new` others. With sampling weights, in proportion to them, with replacement."""
    g = np.random.default_rng([SEED, n, draw]); N = site["n"]
    i = g.permutation(N)[:n + new] if site["w"] is None else g.choice(N, n + new, p=site["w"] / site["w"].sum())
    return i[:n], i[n:], g


def flags(p, zn, zl, c, mid):
    """Every method's flags for one table of p-values and z-scores (people, tests). mid: p-value cutoffs of the middle options."""
    return dict(usual=p < P.ALPHA, bonferroni=P.bonferroni(p), bh=P.benjamini_hochberg(p), shared=p <= c, conformal=P.conformal(zn, zl),
                **{m: p <= x for m, x in zip(Q.MIDDLE, mid)})


def several(f, c, mid, g, s=3.):
    """1, 3 and 10% of the tests pushed at once, each up or down by s SDs. Tests are adjusted one by one, so each keeps its value."""
    lo, hi = f.push.index(-s), f.push.index(s); Pn, m = f.zn.shape[1:]; two = lambda k: np.minimum(2 * np.minimum(*f.tail[k]), 1); out = {}
    p0, pl, ph = two(0), two(lo), two(hi)
    for share in SHARES:
        k = max(1, round(share * m)); H = np.argsort(g.random((Pn, m)), 1) < k; up = H & (g.random((Pn, m)) < .5); dn = H & ~up
        p = np.where(up, ph, np.where(dn, pl, p0)); zn = np.where(up, f.zn[hi], np.where(dn, f.zn[lo], f.zn[0]))
        zl = np.where(up[:, None], f.zl[hi], np.where(dn[:, None], f.zl[lo], f.zl[0]))
        for name, v in flags(p, np.abs(zn), np.abs(zl), c, mid).items():
            out[share, name] = [v[H].mean(), ((v & ~H).sum(1) / np.maximum(v.sum(1), 1)).mean(), (v & ~H).any(1).mean()]
    return out


def run_job(job):
    D, fam, kind, n, s, draws = job; f = D / f"run_{kind}_{fam}_{n}" / f"{s}_{draws[0]}.pkl"
    if f.exists(): return
    site = load(D / f"sites_{kind}_{fam}.pkl")[s] if s not in CACHE else CACHE[s]; CACHE[s] = site; ch, cut = site["chart"], site["cut"]
    main = n == 39 and fam == "BCT"; sizes = (3., 2., 4.) if main else (3.,); m = len(site["tests"]); full = [np.arange(m)]
    ref = P.Reference(site["C"], seed=n); W = [who(site, n, d) for d in draws]; off = ch.offsets([w[0] for w in W]); lz = ch.left_out([w[0] for w in W]); out = []
    for (local, new, g), o, l in zip(W, off, lz):
        x = R.Scored(ch, new, local, o, l, sizes); r = dict(people=len(new))
        a, r["catch"] = Q.one_draw(x, new, local, full, [cut["c"]], sizes=sizes, bonf_q=LEVELS, strict=STEPS, refs=[ref])
        r["alarm"] = {k: v.mean(-1)[0] for k, v in a.items()}
        p = x.p(x.Y[0], new, local); r["tails"] = [(p <= t).mean() for t in TAILS]
        mid = [2 * P.ndtr(-h(ref, l)) for h in (P.nudged_correlations, P.nudged_scores)]; r["several"] = several(x, cut["c"], mid, g)
        if main:
            for side in ("high", "low"):
                x.side = side; a, c = Q.one_draw(x, new, local, full, [cut["one_sided"]], sizes=(3.,)); r[side] = {k: (np.ravel(a[k].mean(-1))[0], np.ravel(c[3., k])[0]) for k in a}
            x.side = "both"
            if "sixes" in site:
                a, c = Q.one_draw(x, new, local, site["sixes"], site["sixes_c"], sizes=(3.,))
                r["sixes"] = {k: (a[k].reshape(len(a[k]), -1, len(new))[:, 0].mean(-1), np.reshape(c[3., k], (len(a[k]), -1))[:, 0]) for k in a}
        out.append(r)
    save(out, f)


CACHE = {}


def run(D, fam, kind, n, cores=4):
    sites = load(D / f"sites_{kind}_{fam}.pkl"); (D / f"run_{kind}_{fam}_{n}").mkdir(exist_ok=True); names = list(sites)
    use = [names[i] for i in Q.sites_for([sites[s]["n"] for s in names], n)]; B = DRAWS[kind]; k = 25
    jobs = [(D, fam, kind, n, s, range(b, min(b + k, B))) for s in use for b in range(0, B, k)]; t = time.time()
    with Pool(cores) as pool:
        for i, _ in enumerate(pool.imap_unordered(run_job, jobs, chunksize=1)):
            if i % 8 == 7: print(kind, fam, n, f"{i + 1}/{len(jobs)} {time.time() - t:.0f} s", flush=True)
    print("done", kind, fam, n, len(use), "sites", flush=True)


def everyone_job(job):
    D, fam, n, s, draws = job; f = D / f"everyone_{fam}_{n}" / f"{s}_{draws[0]}.pkl"
    if f.exists(): return
    site = load(D / f"sites_blood_{fam}.pkl")[s] if s not in CACHE else CACHE[s]; CACHE[s] = site; ch, c, N = site["chart"], site["cut"]["c"], site["n"]
    ref = P.Reference(site["C"], seed=n); L = [who(site, n, d)[0] for d in draws]; off = ch.offsets(L); lz = ch.left_out(L); new = np.arange(N); k = P.rank_needed(n)
    any_flag, seen, rates = np.zeros(N), np.zeros(N), []
    for local, o, l in zip(L, off, lz):
        up, lo = ch.tails(ch.x, new, o); p = np.minimum(2 * np.minimum(up, lo), 1); top = np.abs(P.z_of(p.min(1)))
        zn, zl = ch.signed([ch.x], new, local); zn, cut = np.abs(zn[0]).max(1), Q.kth(np.abs(zl[0]).max(2), k)
        w = site["w"].copy(); w[local] = 0; w /= w.sum(); mid = [2 * P.ndtr(-h(ref, l)) for h in (P.nudged_correlations, P.nudged_scores)]
        r = {m: w @ v.any(1) for m, v in dict(usual=p < P.ALPHA, bonferroni=P.bonferroni(p), bh=P.benjamini_hochberg(p), **{m: p <= x for m, x in zip(Q.MIDDLE, mid)}).items()}
        r["shared"] = np.array([w @ (top >= P.z_of(np.float64(c)) * a) for a in STEPS]); r["conformal"] = np.array([w @ (zn > cut * a) for a in STEPS])
        r["matched"] = np.array([w @ (p.min(1) <= q / p.shape[1]) for q in LEVELS]); rates.append(r)
        free = np.ones(N, bool); free[local] = False; any_flag += free & (p < P.ALPHA).any(1); seen += free
    save(dict(any_flag=any_flag, seen=seen, rates=rates), f)


def everyone(D, fam, n, cores=4):
    (D / f"everyone_{fam}_{n}").mkdir(exist_ok=True); sites = load(D / f"sites_blood_{fam}.pkl"); t = time.time()
    jobs = [(D, fam, n, s, range(b, b + 20)) for b in range(0, DRAWS["blood"], 20) for s in sites]
    with Pool(cores) as pool:
        for i, _ in enumerate(pool.imap_unordered(everyone_job, jobs, chunksize=1)):
            if i % 8 == 7: print("everyone", fam, n, f"{i + 1}/{len(jobs)} {time.time() - t:.0f} s", flush=True)


if __name__ == "__main__":
    what, D, rest = sys.argv[1], Path(sys.argv[2]), sys.argv[3:]
    if what == "people": people(D)
    if what == "prepare": prepare(D, *rest)
    if what == "run": run(D, rest[0], rest[1], int(rest[2]))
    if what == "everyone": everyone(D, rest[0], int(rest[1]))
