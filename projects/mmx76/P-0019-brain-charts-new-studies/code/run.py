"""All runs of the plan on the test studies. Each block of repeats is saved, so a stopped run picks up where it was.
Usage: python3 run.py data_folder out_folder stage[,stage...] [workers] [repeats]
data_folder: tests.csv (load_tests.py) and charts/ (fit_openbhb.R in charts/openbhb, grid2022.R in charts/c2022). out_folder gets rates by site and measure, never a row for a person.
Stages: main small sizes outcome_sizes sex spread curve ages mismatch chart_size bct original global4 (what each does is in JOBS)."""
import functools, os, sys, time, zlib
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ.setdefault(v, "1")
import numpy as np, pandas as pd
from multiprocessing import Pool
from engine import *
from measures import MAIN, GLOBAL3, GLOBAL4
from methods import run_batch
SEED, BLOCK, SMALLEST = 20261223, 125, 80; ALL = MAIN + GLOBAL3
CHARTS = {"openbhb": "openbhb/{}.GG.100", "2022": "c2022/{}.2022", "openbhb 10%": "openbhb/{}.GG.10", "openbhb 25%": "openbhb/{}.GG.25", "openbhb 50%": "openbhb/{}.GG.50", "openbhb BCT": "openbhb/{}.BCT.100", "2022 original": "c2022/{}.2022orig"}
BOTH = ("openbhb", "2022")

@functools.lru_cache(None)
def grid(f): return pd.read_csv(f)

def read_chart(root, name, age, male, measures):
    """A chart at these people's ages and sexes, from its grid (every 0.1 year), interpolated on the log scale."""
    L, G, nu, tau, prior, cols = [], [], [], [], [], []
    for j, m in enumerate(measures):
        f = f"{root}/charts/{CHARTS[name].format(m)}.csv"
        if not os.path.exists(f): continue
        t = grid(f); l, g = np.empty(len(age)), np.empty(len(age))
        for s in (0, 1):
            u, w = t[t.male.to_numpy() == s], male == s
            if len(u) == 0 or age.min() < u.age.min() - 1e-9 or age.max() > u.age.max() + 1e-9: raise SystemExit(f"{f}: ages {age.min()} to {age.max()} are outside the chart")
            l[w], g[w] = np.interp(age[w], u.age, np.log(u.mu)), np.interp(age[w], u.age, np.log(u.sigma))
        L.append(l); G.append(g); nu.append(t.nu.iloc[0]); tau.append(t.tau.iloc[0] if "tau" in t else np.nan); prior.append((t.sd_mu.iloc[0], t.sd_sigma.iloc[0])); cols.append(j)
        if t.nu.std() > 1e-6: raise SystemExit(f"{f}: the shape changes with age, which refit() does not allow")
    return Chart("BCT" if "BCT" in name else "GG", np.array(L).T, np.array(G).T, np.array(nu), np.array(tau), np.array(prior, float), cols)

@functools.lru_cache(None)
def limits(root):
    """The range of ages in both charts' own data: OpenBHB's is the narrower."""
    a = pd.read_csv(f"{root}/charts/openbhb_train.csv", usecols=["age"]).age; return a.min(), a.max()

@functools.lru_cache(None)
def sites(root):
    d = pd.read_csv(f"{root}/tests.csv", low_memory=False); lo, hi = limits(root); d = d[(d.age >= lo) & (d.age <= hi) & d.group.isin(["all", "control"])]; n = d.groupby("site").size(); return d[d.site.map(n) >= SMALLEST].reset_index(drop=True)

def residual_sd(ly, age, male, scan):
    """SD of each log measure given age (spline), sex and scanner, among everyone at the site."""
    S = Study(np.zeros((1, len(age))), age[None], male[None].astype(float), scan[None], True); Q, r = S.B["spl"]; e = ly - Q[0] @ (Q[0].T @ ly); return np.sqrt((e ** 2).sum(0) / (len(age) - r[0]))

def load_site(root, name, charts, measures, window=None):
    d = sites(root); d = d[(d.site == name) & d[measures].notna().all(axis=1)]
    if window: d = d[(d.age >= window[0]) & (d.age < window[1])]
    age, male, scan = d.age.to_numpy(float), d.male.to_numpy(int), pd.factorize(d.scanner, sort=True)[0]; ly = np.log(d[measures].to_numpy(float)); return dict(age=age, male=male, scan=scan, sd=residual_sd(ly, age, male, scan), raw_sd=ly.std(0, ddof=1), n=len(d)), {c: read_chart(root, c, age, male, measures) for c in charts}, ly

def design(kind, p, site, S, rng):
    """The made-up studies of one block: people, x and whether x is a group. None if the site is too small or its ages can't give the gap."""
    N = site["n"]
    if kind == "groups":
        n = min(p.get("n", 400), N)
        if p.get("n") and p["n"] > N and not p.get("upto"): return None
        by = None
        if "men" in p: by = (site["male"].astype(float), p["men"])
        h = halves(site["age"], n, p.get("gap", .5), S, rng, by); return None if h is None else (*h, True)
    if kind == "outcome":
        n = min(p.get("n", 400), N)
        if p.get("n") and p["n"] > N and not p.get("upto"): return None
        ix = np.argsort(rng.random((S, N)), 1)[:, :n]; return ix, .5 * standard(site["age"])[ix] + np.sqrt(.75) * rng.standard_normal((S, n)), False
    if kind == "tilted":
        h = tilted(site["age"], 15, 35, p["gap"], S, rng) if N >= 80 else None; return None if h is None else (*h, True)
    if kind == "narrower": return None if N < 2 * p["n"] else (*narrower(site["age"], p["n"], S, rng)[:2], True)

G, O = "groups", "outcome"
def JOBS(stage):
    """(label, kind, settings, charts, measures, options)"""
    b = dict(measures=ALL, charts=BOTH, extra=False, cent=True, shift=False, window=None); j = lambda label, kind, p, **k: (label, kind, p, {**b, **k})
    young, mid, old = (0, 23), (23, 60), (60, 200); W = {"under 23": young, "23 to 59": mid, "60 or older": old}
    return dict(
        main=[j("groups", G, dict(n=400, upto=1), extra=True, shift=True), j("outcome", O, dict(n=400, upto=1), extra=True)],                                      # H1, H2, section 7 (spread, checking the chart), section 8.1
        small=[j(f"small {n}", G, dict(n=2 * n), extra=True, shift=True) for n in (15, 25, 50)],                                                                   # H3
        sizes=[j(f"groups n{n} gap{g}", G, dict(n=n, gap=g)) for n in (50, 100, 200, 400) for g in (0, .25, .5, 1)],                                              # section 8.2
        outcome_sizes=[j(f"outcome n{n}", O, dict(n=n)) for n in (50, 100, 200, 400)],
        sex=[j(f"sex n{n}", G, dict(n=n, men=.3)) for n in (50, 100, 200, 400)],                                                                                  # patients' share of men 30 points higher, same ages on average
        spread=[j(f"narrower n{n}", "narrower", dict(n=n)) for n in (50, 100, 200)],                                                                             # patients half an SD older, ages half as spread out
        curve=[j(f"curve {n}{' ages 23 to 59' if w else ''}", G, dict(n=2 * n), cent=False, window=w) for n in (10, 15, 25, 50, 100, 200) for w in (None, mid)],    # section 7, second row
        ages=[j(f"{k} | {l}", kd, p, window=w) for k, w in W.items() for l, kd, p in (("groups", G, dict(n=400, upto=1)), ("outcome", O, dict(n=400, upto=1)))] + [j(f"{k} | small {n}", G, dict(n=2 * n), cent=False, window=w) for k, w in W.items() for n in (15, 25, 50)],
        mismatch=[j(f"mismatch gap{g}", "tilted", dict(gap=g)) for g in (0, 1, 2)],                                                                               # section 7, third row
        chart_size=[j(f"chart size | {l}", k, dict(n=400, upto=1), charts=tuple(CHARTS)[:1] + tuple(CHARTS)[2:5]) for l, k in (("groups", G), ("outcome", O))] + [j(f"chart size | small {n}", G, dict(n=2 * n), charts=tuple(CHARTS)[:1] + tuple(CHARTS)[2:5], cent=False) for n in (15, 25, 50)],
        bct=[j(f"BCT | {l}", k, dict(n=400, upto=1), charts=("openbhb BCT",)) for l, k in (("groups", G), ("outcome", O))] + [j(f"BCT | small {n}", G, dict(n=2 * n), charts=("openbhb BCT",), cent=False) for n in (15, 25, 50)],
        original=[j(f"original | {l}", k, dict(n=400, upto=1), charts=("2022 original",)) for l, k in (("groups", G), ("outcome", O))] + [j(f"original | small {n}", G, dict(n=2 * n), charts=("2022 original",), cent=False) for n in (15, 25, 50)],
        global4=[j(f"global | {l}", k, dict(n=400, upto=1), charts=("2022",), measures=GLOBAL4) for l, k in (("groups", G), ("outcome", O))] + [j(f"global | small {n}", G, dict(n=2 * n), charts=("2022",), measures=GLOBAL4) for n in (15, 25, 50)])[stage]

def one(a):
    root, out, site_name, (label, kind, p, k), block, S = a; f = f"{out}/{label}.{site_name}.{block}.csv".replace(" | ", "_").replace(" ", "_")
    if os.path.exists(f): return f, 0.
    t0 = time.time()
    w, a = k["window"] or (0, 999), sites(root); a = a.age[(a.site == site_name) & a[k["measures"]].notna().all(axis=1)]
    if ((a >= w[0]) & (a < w[1])).sum() < SMALLEST: return f, 0.
    site, charts, ly = load_site(root, site_name, k["charts"], k["measures"], k["window"])
    rng = np.random.default_rng([SEED, zlib.crc32(f"{label}|{site_name}".replace("chart size | ", "").replace("BCT | ", "").replace("original | ", "").replace("global | ", "").encode()), block])      # the same made-up studies for every chart and measure
    d = design(kind, p, site, S, rng)
    if d is None: return f, 0.
    idx, x, group = d; n = idx.shape[1]; step = max(2, int(6000 // n)); res = {}; got = 0; shift = np.random.default_rng([SEED, 1, block]); delta = power_shift(int(x[0].sum()), int(n - x[0].sum())) if k["shift"] and group else None
    for i in range(0, S, step):
        s = slice(i, min(S, i + step)); w = s.stop - s.start
        for key, v in run_batch(site, charts, ly, idx[s], x[s], group, delta=delta, extra=k["extra"], cent=k["cent"], shift_rng=shift).items(): res[key] = [w * y + z for y, z in zip(v, res.get(key, (0., 0., 0.)))]
    m = k["measures"]; rows = [pd.DataFrame(dict(chart=c, effect=e, method=q, measure=m, rejected=v[0] / S, sq_error=v[1] / S, error=v[2] / S)) for (c, e, q), v in res.items()]
    z = standard(site["age"]); gap = np.nan if not group else ((z[idx] * x).sum(1) / x.sum(1) - (z[idx] * (1 - x)).sum(1) / (1 - x).sum(1)).mean()
    t = pd.concat(rows); t = t[t.rejected.notna()]; t = t.merge(pd.DataFrame(dict(measure=m, ratio_raw=(site["sd"] / site["raw_sd"]) ** 2)), on="measure"); t.insert(0, "repeats", S); t.insert(0, "gap", gap); t.insert(0, "people", n); t.insert(0, "site", site_name); t.insert(0, "run", label)
    t.to_csv(f + ".tmp", index=False); os.replace(f + ".tmp", f); return f, time.time() - t0

if __name__ == "__main__":
    root, out, stages = sys.argv[1:4]; workers = int(sys.argv[4]) if len(sys.argv) > 4 else os.cpu_count(); R = int(sys.argv[5]) if len(sys.argv) > 5 else 1000; os.makedirs(out, exist_ok=True); s = sites(root).groupby("site").size().sort_values(ascending=False)
    B = max(1, R // BLOCK); S = R // B
    for stage in stages.split(","):
        jobs = [(root, out, n, j, b, S) for b in range(B) for j in JOBS(stage) for n in s.index]; t0 = time.time()
        with Pool(workers) as p:
            for i, (f, t) in enumerate(p.imap_unordered(one, jobs), 1):
                if t > 0 and i % 20 == 0: print(stage, i, "/", len(jobs), f"{time.time() - t0:.0f} s", flush=True)
        print(stage, "done", f"{time.time() - t0:.0f} s", flush=True)
