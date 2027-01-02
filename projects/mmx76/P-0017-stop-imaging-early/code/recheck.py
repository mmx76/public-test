"""Independent second calculation for P-0017, written from the plan and its amendment only.
Usage: python3 recheck.py test, or python3 recheck.py run WORK
Prints and writes summaries only."""
import sys, os, json, glob, time
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np, pandas as pd
from scipy import stats
from multiprocessing import Pool

ROOT = os.path.join(sys.argv[2] if len(sys.argv) > 2 else ".", "")      # scans.tsv, vol/, meta/, abide/ and abide_p0001.csv
OUT = ROOT + "recheck.json"
MEAS = ["hippocampus", "amygdala", "thalamus", "caudate", "putamen", "pallidum", "accumbens",
        "lateral ventricle", "cortex", "white matter"]
SMALL = ["ds003653", "ds007694", "ds004466", "ds005234", "ds003568", "ds002862", "ds004837"]
SEED = 90210
DELTA, TAU = 0.5, 0.5

# ---------------------------------------------------------------- likelihood ratios
# t = Z/S, S^2 = chi2_nu/nu.  f(t; nu, mu)/f(t; nu, 0) = exp(-mu^2/2) E[exp(y U)],
# U ~ chi with nu+1 df, y = mu t / sqrt(t^2 + nu).  G(k, y) = log E[exp(y U_k)] is tabulated.
KMAX, YMAX, H = 720, 8.0, 0.02
YG = np.arange(-YMAX, YMAX + H / 2, H)
_G = _D = None

def tables():
    global _G, _D
    if _G is not None:
        return
    _G = np.zeros((KMAX + 1, len(YG))); _D = np.zeros_like(_G)
    for k in range(2, KMAX + 1):
        c = np.sqrt(k - 1)
        u = np.linspace(max(1e-9, c - 14), c + 18, 900)
        lw = (k - 1) * np.log(u) - u * u / 2
        lw = lw - lw.max(); w = np.exp(lw); w /= w.sum()
        # centre the exponent at c to avoid overflow
        e = np.exp(np.outer(YG, u - c)) * w
        m = e.sum(1)
        _G[k] = np.log(m) + YG * c
        _D[k] = (e * u).sum(1) / m

def G(k, y):
    pos = (y + YMAX) / H
    i = np.clip(pos.astype(int), 0, len(YG) - 2)
    s = pos - i
    a, b, da, db = _G[k, i], _G[k, i + 1], _D[k, i] * H, _D[k, i + 1] * H
    return ((1 + 2 * s) * (1 - s) ** 2 * a + s * (1 - s) ** 2 * da + s * s * (3 - 2 * s) * b + s * s * (s - 1) * db)

def scores(t, nu, S):
    """t, nu (int), S = residual sum of squares of the group column (1/v).  Log scores."""
    mu = DELTA * np.sqrt(S)
    y = mu * t / np.sqrt(t * t + nu)
    lup = -mu * mu / 2 + G(nu + 1, y)        # log f(t;+)/f(t;0)
    ldn = -mu * mu / 2 + G(nu + 1, -y)
    r = 1.0 / (1.0 + TAU ** 2 * S)            # v/(v+tau^2)
    ldiff = 0.5 * np.log(r) + (nu + 1) / 2 * (np.log1p(t * t / nu) - np.log1p(r * t * t / nu))
    lw = np.logaddexp(lup, ldn) - np.log(2)
    return ldiff, -lup, -ldn, lw

# ---------------------------------------------------------------- sequential regression
def seq_t(X, Y, g, m):
    """X (B,n,q) nuisance columns, Y (B,n,M), g (B,n), m (B,n) mask.
    Returns t (B,n,M), nu (B,n), S (B,n), ok (B,n), final d (B,M), final p (B,M)."""
    B, n, q = X.shape
    m = m.astype(float)
    # centre and scale the continuous things within each study: changes nothing but rounding
    W = np.concatenate([X, g[:, :, None]], 2) * m[:, :, None]
    Y = Y * m[:, :, None]
    Q = q + 1
    A = np.empty((B, n, Q, Q)); C = np.empty((B, n, Q, Y.shape[2]))
    for i in range(Q):
        for j in range(i, Q):
            A[:, :, i, j] = np.cumsum(W[:, :, i] * W[:, :, j], 1); A[:, :, j, i] = A[:, :, i, j]
        C[:, :, i, :] = np.cumsum(W[:, :, i, None] * Y, 1)
    yy = np.cumsum(Y * Y, 1)
    N = np.cumsum(m, 1)
    rank = np.zeros((B, n), int)
    for i in range(q):
        d = A[:, :, i, i].copy(); use = d > 1e-7
        inv = np.where(use, 1 / np.where(use, d, 1), 0.0); rank += use
        row = A[:, :, i, i + 1:].copy(); rc = C[:, :, i, :].copy()
        f = row * inv[:, :, None]
        A[:, :, i + 1:, i + 1:] -= f[:, :, :, None] * row[:, :, None, :]
        C[:, :, i + 1:, :] -= f[:, :, :, None] * rc[:, :, None, :]
        yy -= rc * rc * inv[:, :, None]
    S = A[:, :, q, q]
    ident = S > 1e-7
    nu = (N - rank - 1).astype(int)
    ok = ident & (nu >= 3)
    S1 = np.where(ok, S, 1.0); nu1 = np.where(ok, nu, 3)
    num = C[:, :, q, :]
    rss = np.maximum(yy - num ** 2 / S1[:, :, None], 1e-300)
    t = np.where(ok[:, :, None], num / np.sqrt(S1)[:, :, None] / np.sqrt(rss / nu1[:, :, None]), 0.0)
    dfin = t[:, -1] / np.sqrt(S1[:, -1])[:, None]
    p = 2 * stats.t.sf(np.abs(t[:, -1]), nu1[:, -1][:, None])
    return t, nu1, S1, ok, dfin, p

def first(hit):
    """first True along axis 1, 1-based; big number if never"""
    a = hit.argmax(1) + 1
    return np.where(hit.any(1), a, 10 ** 6)

def replay(X, Y, g, m, want=("e",)):
    t, nu, S, ok, d, p = seq_t(X, Y, g, m)
    k = ok[:, :, None]
    ld, lu, ldn, lw = scores(t, nu[:, :, None], S[:, :, None])
    out = {"d": d, "p": p}
    a = first(k & (ld >= np.log(20)))
    b = np.maximum(first(k & (lu >= np.log(5))), first(k & (ldn >= np.log(5))))
    out["say"] = np.where((a <= b) & (a < 10 ** 6), 1, np.where(b < 10 ** 6, -1, 0))
    out["at"] = np.minimum(a, b)
    if "w" in want:
        a = first(k & (lw >= np.log(16))); b = first(k & (lw <= np.log(0.2 / 0.95)))
        b2 = first(k & (lw <= np.log(0.21)))
        out["wsay"] = np.where((a <= b) & (a < 10 ** 6), 1, np.where(b < 10 ** 6, -1, 0))
        out["wat"] = np.minimum(a, b)
        out["wsay21"] = np.where((a <= b2) & (a < 10 ** 6), 1, np.where(b2 < 10 ** 6, -1, 0))
        out["wat21"] = np.minimum(a, b2)
    if "h" in want:
        ph = 2 * stats.t.sf(np.abs(t[:, 63]), nu[:, 63][:, None])
        out["half"] = ph > 0.33
    return out

def wrong(r):
    return ((r["say"] == 1) & (r["p"] >= 0.05)) | ((r["say"] == -1) & (np.abs(r["d"]) >= 0.5))

# ---------------------------------------------------------------- data as plain arrays
class Data:
    """cov: age, sex, head; site: int codes; g: dict name -> 0/1; drop: covariate left out"""
    def __init__(s, age, sex, head, site, Y, groups):
        z = lambda v: (v - v.mean()) / (v.std() if v.std() > 0 else 1)
        s.cov = {"age": z(np.asarray(age, float)), "sex": np.asarray(sex, float), "head": z(np.asarray(head, float))}
        s.site = np.asarray(site, int)
        Y = np.asarray(Y, float); s.Y = (Y - Y.mean(0)) / Y.std(0)
        s.g = {k: np.asarray(v, int) for k, v in groups.items()}
        s.n = len(s.site)

def covs(comp):
    return ["age", "sex", "head"] if comp not in ("age", "sex") else [c for c in ("age", "sex", "head") if c != comp]

def batch(D, comp, rows):
    """rows: list of index arrays (scan order).  Pads and builds design arrays."""
    n = max(len(r) for r in rows); B = len(rows)
    idx = np.zeros((B, n), int); m = np.zeros((B, n), bool)
    for i, r in enumerate(rows):
        idx[i, :len(r)] = r; m[i, :len(r)] = True
    loc = np.zeros((B, n), int); ns = 1
    for i, r in enumerate(rows):
        u, c = np.unique(D.site[r], return_inverse=True); loc[i, :len(r)] = c; ns = max(ns, len(u))
    X = np.zeros((B, n, ns + 0))
    np.put_along_axis(X, loc[:, :, None], 1.0, 2)
    X = np.concatenate([X] + [D.cov[c][idx][:, :, None] for c in covs(comp)], 2)
    return X, D.Y[idx], D.g[comp][idx].astype(float), m

def run(D, comp, rows, want=("e",), size=12000):
    parts = []; i = 0
    while i < len(rows):
        j, tot = i, 0
        while j < len(rows) and (tot == 0 or tot + len(rows[j]) <= size):
            tot += len(rows[j]); j += 1
        parts.append(replay(*batch(D, comp, rows[i:j]), want)); i = j
    return {k: np.concatenate([q[k] for q in parts]) for k in parts[0]}

def whole(D, comp, idx=None):
    """group difference in residual SD, ordinary least squares on all rows"""
    idx = np.arange(D.n) if idx is None else idx
    u, c = np.unique(D.site[idx], return_inverse=True)
    X = np.column_stack([np.eye(len(u))[c]] + [D.cov[k][idx] for k in covs(comp)] + [D.g[comp][idx]])
    b, _, rk, _ = np.linalg.lstsq(X, D.Y[idx], rcond=None)
    e = D.Y[idx] - X @ b
    return b[-1] / np.sqrt((e ** 2).sum(0) / (len(idx) - rk))

# ---------------------------------------------------------------- drawing studies
def distinct(rng, pool, k):
    """k different people from a list that may hold repeats"""
    q = rng.permutation(pool)
    _, i = np.unique(q, return_index=True)
    return q[np.sort(i)][:k]

def draw_h1(D, comp, rng, pool, sitelist):
    g = D.g[comp]
    if sitelist is not None:                       # ABIDE: add random sites until 64 a group
        order = rng.permutation(sitelist); _, i = np.unique(order, return_index=True)
        order = order[np.sort(i)]
        here = np.zeros(0, int)
        for s in order:
            here = np.concatenate([here, pool[s]])
            u = np.unique(here)
            if (g[u] == 1).sum() >= 64 and (g[u] == 0).sum() >= 64: break
        else: raise RuntimeError("not enough people")
        pl = here
    else: pl = pool
    r = np.concatenate([distinct(rng, pl[g[pl] == 1], 64), distinct(rng, pl[g[pl] == 0], 64)])
    assert len(r) == 128
    return rng.permutation(r)

def boot_people(D, rng, sites):
    """sites=True: resample sites, then people within each drawn copy.  Otherwise people."""
    if not sites: return rng.integers(0, D.n, D.n), None
    us = np.unique(D.site); sl = rng.choice(us, len(us)); pool = {}
    for s in sl:
        w = np.flatnonzero(D.site == s)
        pool[s] = np.concatenate([pool.get(s, np.zeros(0, int)), rng.choice(w, len(w))])
    return pool, sl

def base_people(D, sites):
    if not sites: return np.arange(D.n), None
    us = np.unique(D.site); return {s: np.flatnonzero(D.site == s) for s in us}, us

DS = {}     # filled before forking: name -> Data
H1C = [("abide", "autism"), ("pan", "age"), ("pan", "sex")]

def h1_once(rng, nst, boot, want=("e",)):
    """returns arrays (3,10): share caught per method, and whole-dataset difference"""
    res = {k: np.full((3, 10), np.nan) for k in ("e", "w", "w21", "h", "d", "ediff")}
    pp = {}
    for c, (dn, comp) in enumerate(H1C):
        if dn not in DS: continue
        D = DS[dn]; st = dn == "abide"
        if dn not in pp: pp[dn] = boot_people(D, rng, st) if boot else base_people(D, st)
        pool, sl = pp[dn]
        allp = np.concatenate(list(pool.values())) if st else pool
        res["d"][c] = whole(D, comp, allp)
        r = run(D, comp, [draw_h1(D, comp, rng, pool, sl) for _ in range(nst)], want)
        res["e"][c] = ((r["say"] == -1) & (r["at"] <= 127)).mean(0)
        res["ediff"][c] = (r["say"] == 1).mean(0)
        if "w" in want:
            res["w"][c] = ((r["wsay"] == -1) & (r["wat"] <= 127)).mean(0)
            res["w21"][c] = ((r["wsay21"] == -1) & (r["wat21"] <= 127)).mean(0)
            res["h"][c] = r["half"].mean(0)
    return res

def draw_sites(D, comp, dn, rng, pool, sl):
    """one site-by-site study: people in site order (random within site)"""
    if dn == "abide":
        o = rng.permutation(sl); _, i = np.unique(o, return_index=True); o = o[np.sort(i)][:6]
        return np.concatenate([rng.permutation(np.unique(pool[s])) for s in o])
    o = rng.permutation(np.unique(D.site)); k = [distinct(rng, pool[D.site[pool] == s], 100) for s in o]
    assert min(map(len, k)) == 100
    return np.concatenate(k)

def h2_site_once(rng, nst, nsh, boot):
    """(3,10,2): mean wrong calls site by site, and shuffled"""
    res = np.full((3, 10, 2), np.nan); se = np.full(3, np.nan); pp = {}
    for c, (dn, comp) in enumerate(H1C):
        if dn not in DS: continue
        D = DS[dn]; st = dn == "abide"
        if dn not in pp: pp[dn] = boot_people(D, rng, st) if boot else base_people(D, st)
        pool, sl = pp[dn]; rows = []
        for _ in range(nst):
            r = draw_sites(D, comp, dn, rng, pool, sl)
            rows += [r] + [rng.permutation(r) for _ in range(nsh)]
        w = wrong(run(D, comp, rows)).reshape(nst, nsh + 1, 10).astype(float)
        res[c, :, 0] = w[:, 0].mean(0); res[c, :, 1] = w[:, 1:].mean((0, 1))
        se[c] = (w[:, 0].mean(1) - w[:, 1:].mean((1, 2))).std(ddof=1) / np.sqrt(nst)
    return res, se

def _j1(a): return h1_once(np.random.default_rng([SEED, 1, a[0]]), a[1], True)
def _j2(a): return h2_site_once(np.random.default_rng([SEED, 2, a[0]]), a[1], a[2], True)[0]
def _real(a):
    """one real study: wrong calls (1+B, comps, 10), row 0 real order"""
    key, B = a
    if key[0] == "pan":
        D = DS["pan"]; r = np.arange(D.n)[key[1]::9]; comps = ["age", "sex"]
    else:
        D = DS[key[1]]; r = np.arange(D.n); comps = ["group"]
    rng = np.random.default_rng([SEED, 3, abs(hash_(key))])
    rows = [r] + [rng.permutation(r) for _ in range(B)]
    out, say = [], []
    for c in comps:
        q = run(D, c, rows); out.append(wrong(q)); say.append(q["say"][0])
    return key, len(r), np.stack(out, 1), np.stack(say)
def hash_(key): return key[1] if key[0] == "pan" else int(key[1][2:])

# ---------------------------------------------------------------- reading the real files
def keep_rule(df, qcmin):
    """quality first, then 5 scaled MADs from the site median in any of the ten measures"""
    good = (qcmin >= 0.65) & np.isfinite(df[MEAS]).all(axis=1) & np.isfinite(df["head"]) & (df["head"] > 0)
    d = df[good]
    med = d.groupby("site")[MEAS].transform("median")
    dev = (d[MEAS] - med).abs()
    mad = 1.4826 * dev.groupby(d["site"]).transform("median")
    out = (dev > 5 * mad).any(axis=1)
    k = pd.Series(False, index=df.index); k[d.index[~out]] = True
    return k, int((~good).sum()), int(out.sum())

def load():
    info = {}
    sc = pd.read_csv(ROOT + "scans.tsv", sep="\t").sort_values(["dataset", "arrival", "first_time", "file"])
    nm = {"hippocampus": "hippocampus", "amygdala": "amygdala", "thalamus": "thalamus", "caudate": "caudate",
          "putamen": "putamen", "pallidum": "pallidum", "accumbens": "accumbens area",
          "lateral ventricle": "lateral ventricle", "cortex": "cerebral cortex", "white matter": "cerebral white matter"}
    cols = {"ds003653": ("age", "UD", ["HC"]), "ds007694": ("age", "HS", ["LS"]), "ds004466": ("age", "syn", ["control"]),
            "ds005234": ("age", "asd", ["td"]), "ds003568": ("participant_age", "MDD", ["HV"])}
    for ds, s in sc.groupby("dataset", sort=False):
        s = s.reset_index(drop=True); rec = []; fails = 0
        for p in s.person:
            try:
                v = pd.read_csv(f"{ROOT}vol/vol_{ds}__{p}.csv"); q = pd.read_csv(f"{ROOT}vol/qc_{ds}__{p}.csv")
                assert len(v) == 1 and len(q) == 1
                v, q = v.iloc[0], q.iloc[0]
                r = {k: float(v["left " + n]) + float(v["right " + n]) for k, n in nm.items()}
                r["lateral ventricle"] = np.log(r["lateral ventricle"]); r["head"] = float(v["total intracranial"])
                r["qc"] = q.drop("subject").astype(float).min(skipna=False)
            except (FileNotFoundError, AssertionError, pd.errors.EmptyDataError):
                r = {k: np.nan for k in MEAS + ["head", "qc"]}; fails += 1
            rec.append(r)
        df = pd.concat([s[["person"]], pd.DataFrame(rec)], axis=1)
        if ds == "ds004837":
            t = pd.read_csv(ROOT + "meta/ds004837/derivatives/participants.csv", encoding="utf-8-sig")
            t = pd.DataFrame({"person": "sub-" + t.RECID.astype(str) + "A", "age": t.AGE, "sex": t.SEX,
                              "group": t.SUBTYPE2.str.strip().map({"HC": 0, "FESZ": 1, "FEAFF": 1})})
        else:
            t = pd.read_csv(f"{ROOT}meta/{ds}/participants.tsv", sep="\t").rename(columns={"participant_id": "person", "participant_age": "age"})
            if ds == "ds002862": t["group"] = t.group.map({"TD": 0, "DL": 1, "SpD": 1})
            elif ds != "ds007522": t["group"] = t.group.map({cols[ds][1]: 1, cols[ds][2][0]: 0})
        if "site" not in t: t["site"] = "one"
        t["person"] = t.person.astype(str); 
        t["sex"] = t.sex.str.upper().str[0].map({"M": 1.0, "F": 0.0})
        df = df.merge(t[["person", "age", "sex", "site"] + (["group"] if "group" in t else [])], on="person", how="left", validate="1:1")
        el = df.sex.notna() & df.age.notna() & df.site.notna()
        if ds != "ds007522": el &= df.group.notna()
        d = df[el].reset_index(drop=True)
        k, nq, no = keep_rule(d, d.qc)
        ka, _, _ = keep_rule(df, df.qc); alt = int((ka & el).sum())
        info[ds] = {"scans": len(df), "failed": fails, "not eligible": int((~el).sum()), "quality": nq,
                    "outliers": no, "kept": int(k.sum()), "kept if ineligible people count in the median": alt}
        d = d[k].reset_index(drop=True)
        if ds == "ds007522":
            info[ds]["65 and over"] = int((d.age >= 65).sum()); info[ds]["men"] = int(d.sex.sum())
            info[ds]["per site"] = d.site.value_counts().to_dict()
            DS["pan"] = Data(d.age, d.sex, d["head"], pd.factorize(d.site)[0], d[MEAS],
                             {"age": d.age >= 65, "sex": d.sex})
        else:
            info[ds]["groups"] = [int(d.group.sum()), int((1 - d.group).sum())]
            if min(info[ds]["groups"]) < 15: info[ds]["dropped"] = True; continue
            DS[ds] = Data(d.age, d.sex, d["head"], np.zeros(len(d), int), d[MEAS], {"group": d.group})
    # ABIDE
    a = pd.read_csv(ROOT + "abide_p0001.csv"); rec = {}; dup = 0
    kk = [(s, r) for r in ("Hippocampus", "Amygdala", "Caudate") for s in ("Left", "Right")]
    for rel, fo in (("ABIDE I", "abide1"), ("ABIDE II", "abide2")):
        for f in sorted(glob.glob(f"{ROOT}abide/{fo}/*aseg.stats")):
            v, h = {}, {}
            for ln in open(f):
                if ln.startswith("# Measure"):
                    q = [x.strip() for x in ln[9:].split(",")]; h[q[1]] = float(q[-2])
                elif not ln.startswith("#") and ln.strip():
                    q = ln.split(); v[q[4]] = float(q[3])
            try:
                key = (rel,) + tuple(round(v[f"{s}-{r}"], 1) for s, r in kk)
                two = lambda n: v["Left-" + n] + v["Right-" + n]
                r = {"hippocampus": two("Hippocampus"), "amygdala": two("Amygdala"), "thalamus": two("Thalamus-Proper"),
                     "caudate": two("Caudate"), "putamen": two("Putamen"), "pallidum": two("Pallidum"),
                     "accumbens": two("Accumbens-area"), "lateral ventricle": np.log(two("Lateral-Ventricle")),
                     "cortex": h["CortexVol"], "white matter": h.get("CerebralWhiteMatterVol", h.get("CorticalWhiteMatterVol")),
                     "head": h.get("eTIV", h.get("ICV"))}
            except KeyError: continue
            if key in rec and rec[key] != r: dup += 1
            rec[key] = r
    keys = [(q[0],) + tuple(round(x, 1) for x in q[1:]) for q in
            a[["release"] + [f"{s}_{r}_Volume_mm3" for s, r in kk]].itertuples(index=False)]
    hit = [rec.get(k) for k in keys]
    b = pd.concat([a[["age", "sex", "site", "case", "IntraCranialVol"]], pd.DataFrame([h or {} for h in hit])], axis=1)
    k, nq, no = keep_rule(b, pd.Series(1.0, index=b.index))
    info["abide"] = {"people": len(a), "matched": int(sum(h is not None for h in hit)), "table rows sharing a key": len(keys) - len(set(keys)),
                     "ambiguous files": dup, "head size agrees": int((abs(b["head"] - b.IntraCranialVol) < 1).sum()), "outliers": no,
                     "kept": int(k.sum())}
    b = b[k]; info["abide"]["groups"] = [int(b.case.sum()), int((1 - b.case).sum())]; info["abide"]["sites"] = b.site.nunique()
    DS["abide"] = Data(b.age, b.sex == "Male", b["head"], pd.factorize(b.site)[0], b[MEAS], {"autism": b.case})
    return info

# ---------------------------------------------------------------- everything
def ci(est, bs): s = float(np.std(bs, ddof=1)); return [round(float(est - 1.96 * s), 2), round(float(est + 1.96 * s), 2)]
def verdict(c, line, above): 
    lo, hi = c
    if lo > line: return "supported" if above else "contradicted"
    if hi < line: return "contradicted" if above else "supported"
    return "inconclusive"

def main(info, nst=1000, b1=500, n1=200, real=1000, ns=1000, sh=20, b2=500, nb=30, bsh=10, out=OUT, proc=2):
    tables(); T0 = time.time(); R = {"people": info}
    say = lambda *a: print(f"[{time.time()-T0:6.0f}s]", *a, flush=True)
    nm = [f"{d}:{c}" for d, c in H1C]
    h = h1_once(np.random.default_rng([SEED, 0]), nst, False, ("e", "w", "h"))
    doomed = np.abs(h["d"]) < 0.5
    R["whole dataset difference, SD"] = {nm[c]: dict(zip(MEAS, h["d"][c].round(3).tolist())) for c in range(3)}
    R["not doomed"] = [f"{nm[c]} {MEAS[m]}" for c, m in zip(*np.where(~doomed))]
    mean = lambda a, D, rows: float(100 * a[rows][D[rows]].mean())
    al, ab = [0, 1, 2], [0]
    H = R["H1"] = {"doomed comparisons": int(doomed.sum())}
    for k, lab in (("e", "e-values"), ("w", "Wald, limits 16 and .2/.95"), ("w21", "Wald, limits 16 and 0.21"), ("h", "halfway")):
        H[lab] = {"all": round(mean(h[k], doomed, al), 2)}
        for c in range(3): H[lab][nm[c]] = round(mean(h[k], doomed, [c]), 2)
    H["e-values, each comparison and measure, %"] = {nm[c]: dict(zip(MEAS, (100 * h["e"][c]).round(1).tolist())) for c in range(3)}
    say("H1 points", json.dumps(H)); json.dump(R, open(out, "w"), indent=1)
    # H2 real order, exact part and shuffles
    keys = [("small", s) for s in SMALL if s in DS] + [("pan", i) for i in range(9)]
    with Pool(proc) as P: rr = P.map(_real, [(k, real) for k in keys], chunksize=1)
    def summ(sel):
        w = np.concatenate([q[2] for q in sel], 1).mean(2) * 100          # (1+B, comparisons)
        av = w.mean(1); e = av[0] - av[1:].mean(); s = np.concatenate([q[3] for q in sel], 0)
        c = ci(e, av[1:])
        return {"comparisons": w.shape[1], "wrong in real order, count of measures": int(round(w[0].sum() / 10)),
                "wrong per 100, real order": round(float(av[0]), 3), "wrong per 100, shuffled": round(float(av[1:].mean()), 3),
                "extra": round(float(e), 3), "interval": c, "p": round(float((1 + (av[1:] >= av[0] - 1e-9).sum()) / (1 + real)), 4),
                "real order says difference/nothing/no answer": [int((s == 1).sum()), int((s == -1).sum()), int((s == 0).sum())],
                "verdict": verdict(c, 5, False)}
    R["H2 real order"] = {"with": summ(rr), "without PAN": summ(rr[:-9]),
                          "study sizes": {"-".join(map(str, q[0])): q[1] for q in rr},
                          "wrong in real order by study": {"-".join(map(str, q[0])): q[2][0].sum(1).tolist() for q in rr}}
    say("H2 real", json.dumps(R["H2 real order"])); json.dump(R, open(out, "w"), indent=1)
    s, se = h2_site_once(np.random.default_rng([SEED, 9]), ns, sh, False)
    x = 100 * (s[:, :, 0] - s[:, :, 1]).mean(1)
    S = R["H2 site by site"] = {"extra": {"all": round(float(x.mean()), 3), **{nm[c]: round(float(x[c]), 3) for c in range(3)}},
        "simulation SE": {nm[c]: round(100 * float(se[c]), 2) for c in range(3)},
        "wrong per 100, site order": {nm[c]: round(100 * float(s[c, :, 0].mean()), 2) for c in range(3)},
        "wrong per 100, shuffled": {nm[c]: round(100 * float(s[c, :, 1].mean()), 2) for c in range(3)}}
    say("H2 site points", json.dumps(S)); json.dump(R, open(out, "w"), indent=1)
    with Pool(proc) as P:
        bs = P.map(_j1, [(i, n1) for i in range(b1)], chunksize=2)
        E = np.stack([q["e"] for q in bs]); Db = np.abs(np.stack([q["d"] for q in bs])) < 0.5
        for lab, rows in (("all", al), ("abide:autism", [0]), ("pan:age", [1]), ("pan:sex", [2])):
            est = mean(h["e"], doomed, rows)
            v1 = [mean(E[i], Db[i], rows) for i in range(b1)]; v2 = [mean(E[i], doomed, rows) for i in range(b1)]
            H.setdefault("interval", {})[lab] = ci(est, v1); H.setdefault("interval, doomed set held fixed", {})[lab] = ci(est, v2)
            H.setdefault("bootstrap mean", {})[lab] = round(float(np.mean(v1)), 2)
        H["bootstrap samples, studies"] = [b1, n1]
        H["verdict with"] = verdict(H["interval"]["all"], 50, True); H["verdict without PAN"] = verdict(H["interval"]["abide:autism"], 50, True)
        say("H1 boot", json.dumps(H["interval"])); json.dump(R, open(out, "w"), indent=1)
        bs = np.stack(P.map(_j2, [(i, nb, bsh) for i in range(b2)], chunksize=2))
    xb = 100 * (bs[..., 0] - bs[..., 1]).mean(2)
    S["interval"] = {"all": ci(x.mean(), xb.mean(1)), **{nm[c]: ci(x[c], xb[:, c]) for c in range(3)}}
    S["bootstrap mean"] = {"all": round(float(xb.mean()), 2), **{nm[c]: round(float(xb[:, c].mean()), 2) for c in range(3)}}
    S["bootstrap samples, studies, shuffles"] = [b2, nb, bsh]
    S["verdict with"] = verdict(S["interval"]["all"], 5, False); S["verdict without PAN"] = verdict(S["interval"]["abide:autism"], 5, False)
    def both(a, b):
        return "contradicted" if "contradicted" in (a, b) else "supported" if a == b == "supported" else "inconclusive"
    R["H2 verdict"] = {"with": both(R["H2 real order"]["with"]["verdict"], S["verdict with"]),
                       "without PAN": both(R["H2 real order"]["without PAN"]["verdict"], S["verdict without PAN"])}
    json.dump(R, open(out, "w"), indent=1); say("done", json.dumps(S), json.dumps(R["H2 verdict"]))

# ---------------------------------------------------------------- made-up people
def fake(rng, n, sites, d=0.2, siteshift=0.0):
    site = rng.integers(0, sites, n); age = rng.normal(60, 8, n); sex = rng.integers(0, 2, n); head = rng.normal(0, 1, n)
    g = rng.integers(0, 2, n)
    eff = d + siteshift * rng.normal(0, 1, sites)[site]
    Y = rng.normal(0, 1, (n, 10)) + (eff * g + 0.5 * site + 0.03 * age + 0.4 * sex + 0.3 * head)[:, None]
    return age, sex, head, site, Y, g

def test():
    tables(); rng = np.random.default_rng(1)
    # 1 noncentral t ratio against scipy
    nu = rng.integers(3, 400, 3000); S = rng.uniform(1, 1, 3000) * np.minimum((nu + 2) / 4, 100); mu = .5 * np.sqrt(S)
    t = rng.standard_t(nu) + rng.choice([-1, 0, 1], 3000) * mu
    ld, lu, ldn, lw = scores(t, nu, S)
    q = nu < 120
    e = np.abs(-lu - np.log(stats.nct.pdf(t, np.minimum(nu, 120), mu)) + stats.t.logpdf(t, nu))[q]
    print("nct log ratio, gap to scipy, df<120", np.nanquantile(e, [.5, .99, 1]))
    # large df: I_{k+2} = y I_{k+1} + k I_k for y > 0, with I_k = int u^(k-1) exp(yu - u^2/2) du
    from scipy.special import gammaln
    y = np.array([0.013, .5, 1.7, 3.3, 6.1]); l1 = .5 * np.log(2 * np.pi) + y * y / 2 + stats.norm.logcdf(y); l2 = np.log1p(y * np.exp(l1)); mx = 0
    for k in range(1, KMAX - 1):
        l1, l2 = l2, np.logaddexp(np.log(y) + l2, np.log(k) + l1)
        mx = max(mx, np.abs(l2 - ((k / 2) * np.log(2) + gammaln((k + 2) / 2)) - G(np.full(5, k + 2), y)).max())
    print("table against recurrence up to k=720, max gap", mx)
    # mixture score by numerical integration over the prior
    gap = 0
    for i in range(40):
        z = np.linspace(-4, 4, 4001); w = stats.norm.pdf(z, 0, .5); w /= w.sum(); m2 = z * np.sqrt(S[i])
        y = m2 * t[i] / np.sqrt(t[i] ** 2 + nu[i])
        if np.abs(y).max() > YMAX: z = z[np.abs(y) < YMAX]; w = w[np.abs(y) < YMAX]; m2 = m2[np.abs(y) < YMAX]; y = y[np.abs(y) < YMAX]
        gap = max(gap, abs(np.log((w * np.exp(-m2 ** 2 / 2 + G(np.full(len(y), nu[i] + 1), y))).sum()) - ld[i]))
    print("mixture score, max gap to integration", gap)
    # 2 sequential t against plain least squares, with unseen sites, constant sex, padding
    a = fake(rng, 300, 5); D = Data(a[0], a[1], a[2], a[3], a[4], {"group": a[5]}); bad = 0; cnt = 0
    o = np.argsort(D.site, kind="stable")[::3]; o2 = rng.permutation(300)[:60]
    X, Y, g, m = batch(D, "group", [o, o2]); tt, nn, SS, ok, dd, pp = seq_t(X, Y, g, m)
    for b, r in enumerate((o, o2)):
        for n in list(range(3, 40)) + [len(r)]:
            ii = r[:n]; Z = np.column_stack([np.eye(5)[D.site[ii]], D.cov["age"][ii], D.cov["sex"][ii], D.cov["head"][ii]])
            W = np.column_stack([Z, D.g["group"][ii]]); r0 = np.linalg.matrix_rank(Z); r1 = np.linalg.matrix_rank(W)
            good = r1 > r0 and n - r1 >= 3
            assert good == ok[b, n - 1], (b, n)
            if good:
                P = np.linalg.pinv(W.T @ W); be = P @ W.T @ D.Y[ii]; s2 = ((D.Y[ii] - W @ be) ** 2).sum(0) / (n - r1)
                bad = max(bad, np.abs(be[-1] / np.sqrt(s2 * P[-1, -1]) - tt[b, n - 1]).max()); cnt += 1
        assert np.allclose(dd[b], whole(D, "group", r)), "d"
    print("sequential t against least squares, max gap", bad, "checked", cnt)
    # 3 the plan's section 4 table and any-time errors
    for d in (0, .2, .3, .5):
        n = 128; B = 3000; X = np.ones((B, n, 1)); g = np.argsort(rng.random((B, n)), 1) % 2.; q = []
        for c in range(0, B, 500):
            Y = rng.normal(0, 1, (500, n, 1)) + d * g[c:c + 500, :, None]; q.append(replay(X[:500], Y, g[c:c + 500], np.ones((500, n)), ("w", "h")))
        q = {k: np.concatenate([z[k] for z in q]) for k in q[0]}
        print(d, "e: scans %.0f nothing %.0f%% diff %.0f%%" % (np.minimum(q["at"], n).mean(), 100 * (q["say"] == -1).mean(), 100 * (q["say"] == 1).mean()),
              "wald: %.0f %.0f %.0f" % (np.minimum(q["wat"], n).mean(), 100 * (q["wsay"] == -1).mean(), 100 * (q["wsay"] == 1).mean()), "half %.0f" % (100 * q["half"].mean()))
    # 4 whole pipeline on made-up datasets
    a = fake(rng, 1100, 4, .1); DS["pan"] = Data(a[0], a[1], a[2], a[3], a[4], {"age": a[0] >= 65, "sex": a[1]})
    a = fake(rng, 1250, 24, .2, .1); DS["abide"] = Data(*a[:5], {"autism": a[5]})
    for s in SMALL: a = fake(rng, 70, 1, .3); DS[s] = Data(*a[:5], {"group": a[5]})
    main({}, 100, 6, 50, 50, 20, 5, 6, 10, 5, out="/tmp/recheck_fake.json")

if __name__ == "__main__":
    if sys.argv[1] == "test": test()
    else:
        info = load(); print(json.dumps(info, indent=1), flush=True)
        if sys.argv[1] == "run": main(info)
