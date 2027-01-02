"""The plan's two predictions and its estimates, on the tables made by tables.py. See PREREGISTRATION.md, sections 3 to 6.

Usage: python3 run_p0017.py TABLES.npz OUT_DIR STEP [--boot FIRST LAST] [--draws N] [--without-pan]
STEP: h1, h2real, h2sites, summary, extra. `h1` and `h2sites` with --boot run bootstrap samples FIRST to LAST-1 and add one line for each,
so a stopped run can go on. Every random number comes from SEED and the step, so any line can be made again on its own.
Uses the plan's everyscan.py unchanged. Only summaries are written.
"""
import argparse, json, os, sys
import numpy as np
import everyscan as ev
from everyscan import paths, decide, ending, wrong, halfway, design, shuffles, pick, verdict_h1, verdict_h2, order_p_value

SEED, PLANNED, MEASURES = 17, 128, 10
METHODS = ("every scan", "wald", "halfway")


def rng_for(*key):
    return np.random.default_rng([SEED, *key])


def load(file, without_pan=False, machine=False):
    """Three group comparisons from the large datasets, and the small studies. People are in order of arrival."""
    z = np.load(file); g = lambda n, k: z[f"{n}/{k}"]
    pan = {k: g("pan", k) for k in ("Y", "age", "sex", "head", "site", "day", "cortex", "right")}
    more = lambda n: [v for v in (g(n, "fast"), g(n, "third")) if v.std() > 0] if machine else []
    pan["contrasts"] = {"older or younger": (pan["age"] >= 65, np.column_stack([pan["sex"], pan["head"]] + more("pan"))),
                        "men or women": (pan["sex"] == 1, np.column_stack([std(pan["age"]), pan["head"]] + more("pan")))}
    a = {k: g("abide", k) for k in ("Y", "age", "sex", "head", "site", "group")}
    a["contrasts"] = {"autism": (a["group"], np.column_stack([std(a["age"]), a["sex"], a["head"]]))}
    small = {}
    for ds in z["small"]:
        c = [std(g(ds, "age")), g(ds, "sex"), g(ds, "head")] + more(ds)
        small[str(ds)] = dict(Y=g(ds, "Y"), group=g(ds, "group"), day=g(ds, "day"), cov=np.column_stack([v for v in c if v.std() > 0]))
    return (None if without_pan else pan), a, small


def std(x):
    return (x - x.mean()) / x.std()


def draw_equal(g, pool, k, rng, w=None):
    return rng.permutation(np.r_[pick(pool[g[pool]], k, rng, w), pick(pool[~g[pool]], k, rng, w)])


def draw_autism(a, k, rng, w=None):
    """k people a group, from as few randomly chosen sites as give that many."""
    g, has = a["group"], np.ones(len(a["group"])) if w is None else w
    o = rng.permutation(np.unique(a["site"][has > 0]))
    for j in range(1, len(o) + 1):
        pool = np.flatnonzero(np.isin(a["site"], o[:j]) & (has > 0))
        if min(g[pool].sum(), (~g[pool]).sum()) >= k:
            return draw_equal(g, pool, k, rng, w)
    raise ValueError("too few people")


def boot_weights(site, rng, sites_too):
    """How often each person is drawn: people within site, and for ABIDE the sites as well."""
    u = np.unique(site); w = np.zeros(len(site))
    for s in (rng.choice(u, len(u)) if sites_too else u):
        m = np.flatnonzero(site == s); np.add.at(w, rng.choice(m, len(m)), 1)
    return w


def studies(data, name, n, draws, rng, w=None):
    """Drawn studies of n people, half in each group. Returns the people (draws, n), all rows of the design, and the measures."""
    g, cov = data["contrasts"][name]; X = design(g, cov, data["site"])
    one = (lambda: draw_autism(data, n // 2, rng, w)) if name == "autism" else (lambda: draw_equal(g, np.arange(len(g)), n // 2, rng, w))
    return np.array([one() for _ in range(draws)]), X, data["Y"]


def whole(X, Y, w=None):
    i = np.arange(len(X)) if w is None else np.repeat(np.arange(len(X)), w.astype(int))
    return ending(Y[i], X[i])


def in_parts(i, size=250):
    return [i[k:k + size] for k in range(0, len(i), size)]


def all_calls(Y, X, i):
    out = {m: ([], []) for m in METHODS}
    for j in in_parts(i):
        r = decide(paths(Y[j], X[j])); r["halfway"] = halfway(Y[j], X[j], i.shape[1])
        for m in METHODS:
            out[m][0].append(r[m][0]); out[m][1].append(r[m][1])
    return {m: tuple(np.concatenate(v) for v in t) for m, t in out.items()}


def large(pan, a):
    return ([(pan, "older or younger"), (pan, "men or women")] if pan else []) + [(a, "autism")]


def h1(pan, a, draws, boot=None):
    """Share of doomed studies stopped for 'nothing that matters' before the last planned scan, for each comparison and measure."""
    res = {}
    r = rng_for(1, 0 if boot is None else boot + 1)
    wp = None if boot is None or pan is None else boot_weights(pan["site"], r, False)
    wa = None if boot is None else boot_weights(a["site"], r, True)
    for data, name in large(pan, a):
        w = wa if data is a else wp
        i, X, Y = studies(data, name, PLANNED, draws, r, w); p, d = whole(X, Y, w); c = all_calls(Y, X, i)
        res[name] = dict(d=d, p=p, caught={m: ((c[m][0] == -1) & (c[m][1] < PLANNED)).mean(0) for m in METHODS}, calls=c)
    return res


def caught(res, m, names=None):
    x = np.concatenate([res[n]["caught"][m][np.abs(res[n]["d"]) < ev.D_MIN] for n in (names or res)])
    return x.mean() if len(x) else np.nan


def extra_wrong(Y, X, rng, k):
    """Share of the ten measures with a wrong call: in the given order (first), then in k shuffles. Rows: e-values, Wald."""
    n = len(X); idx = np.r_[np.arange(n)[None], shuffles(n, k, rng)]; p, d = ending(Y, X); out = []
    for j in in_parts(idx):
        r = decide(paths(Y[j], X[j])); out.append([wrong(r[m][0], p, d).mean(1) for m in METHODS[:2]])
    return np.concatenate(out, 1)


def real_studies(pan, small, day=False):
    """The studies with a real order: nine dealt from the large one, each used for age and for sex, and the small ones."""
    out = []
    if pan:
        n = len(pan["site"])
        for j in range(9):
            i = np.arange(j, n, 9)
            for name, (g, cov) in pan["contrasts"].items():
                c = np.column_stack([cov[i], std(pan["day"][i])]) if day else cov[i]
                out.append((f"PAN {j + 1}, {name}", pan["Y"][i], design(g[i], c, pan["site"][i])))
    for ds, s in small.items():
        c = np.column_stack([s["cov"], std(s["day"])]) if day else s["cov"]
        out.append((ds, s["Y"], design(s["group"], c, np.zeros(len(c)))))
    return out


def h2real(pan, small, k, day=False):
    r = rng_for(2, int(day)); S = real_studies(pan, small, day)
    return [s[0] for s in S], np.array([extra_wrong(s[1], s[2], r, k) for s in S])       # study, method, order


def h2sites(pan, a, draws, k=20, boot=None):
    """Each site finishes before the next. Extra wrong calls against shuffles of the same people, for each comparison and method."""
    r = rng_for(3, 0 if boot is None else boot + 1); out = {}
    wp = None if boot is None or pan is None else boot_weights(pan["site"], r, False)
    wa = None if boot is None else boot_weights(a["site"], r, True)
    for data, name in large(pan, a):
        g, cov = data["contrasts"][name]; e = []
        for _ in range(draws):
            if data is a:                    # everyone at six sites; in a bootstrap sample, everyone who was drawn, once each
                has = np.ones(len(g), bool) if wa is None else wa > 0
                i = np.concatenate([r.permutation(np.flatnonzero((a["site"] == s) & has)) for s in r.choice(np.unique(a["site"][has]), 6, False)])
            else:
                i = np.concatenate([pick(np.flatnonzero(pan["site"] == s), 100, r, wp) for s in r.permutation(4)])
                i = np.concatenate([r.permutation(i[j:j + 100]) for j in range(0, 400, 100)])
            w = extra_wrong(data["Y"][i], design(g[i], cov[i], data["site"][i]), r, k); e.append(np.r_[w[:, 0], w[:, 1:].mean(1)])
        out[name] = np.mean(e, 0)            # wrong in site order (e-values, Wald), wrong when shuffled (e-values, Wald)
    return out


def interval(estimate, x):
    """95% interval: the estimate and 1.96 times the spread of the bootstrap samples on either side."""
    h = 1.96 * np.nanstd(np.asarray(x, float), ddof=1); return estimate - h, estimate + h


def interval_with(estimate, x):
    return estimate, *interval(estimate, x)


def lines(f):
    return [json.loads(l) for l in open(f)] if os.path.exists(f) else []


# ---- section 6: estimates without a test ----

def stops(Y, X, i):
    """For each drawn study and measure: the e-value call, scans used, and the estimated difference when it stopped."""
    C, U, D = [], [], []
    for j in in_parts(i):
        c, u = decide(paths(Y[j], X[j]))["every scan"]; T, G, _ = ev.t_path(Y[j], X[j])
        e = T * np.sqrt(G)[..., None]; C.append(c); U.append(u); D.append(np.take_along_axis(e, u[:, None] - 1, 1)[:, 0])
    return np.concatenate(C), np.concatenate(U), np.concatenate(D)


def scans_and_misses(z, whole_):
    """Table rows: comparison group (all, or by the difference in the whole dataset), method, scans used, and each call."""
    out = []; names = list(whole_)
    d = np.concatenate([whole_[n]["d"] for n in names]); p = np.concatenate([whole_[n]["p"] for n in names])
    kinds = {"all": d == d, "doomed (below 0.5 SD)": np.abs(d) < .5, "0.5 SD or more": np.abs(d) >= .5, "real but below 0.5 SD (p < 0.05)": (np.abs(d) < .5) & (p < .05)}
    for m in METHODS:
        c, u = (np.concatenate([z[f"{n}|{m}|{k}"] for n in names], 1) for k in ("call", "scans"))
        for k, w in kinds.items():
            if w.any():
                out.append([k, int(w.sum()), m, u[:, w].mean(), PLANNED - u[:, w].mean()] + [(c[:, w] == v).mean() for v in (1, -1, 0)]
                           + [((c[:, w] == -1) & (u[:, w] <= q)).mean() for q in (32, 64, 96)] + [np.median(u[:, w][c[:, w] == -1]) if (c[:, w] == -1).any() else np.nan])
    return out


def extra(pan, a, small, draws):
    """Everything in section 6 that isn't already in h1.json, h1_calls.npz, h2real_day.npz or h2sites.json."""
    out = {}
    for data, name in large(pan, a):
        r = rng_for(6, len(out)); o = {}; i, X, Y = studies(data, name, PLANNED, draws, r); p, d = whole(X, Y)
        # 'difference' when group labels are shuffled among the people of each drawn study
        L = X[i].copy(); L[..., 0] = np.take_along_axis(L[..., 0], shuffles(PLANNED, draws, r), 1); f = {m: [] for m in METHODS}
        for j in in_parts(np.arange(draws)):
            c = decide(paths(Y[i[j]], L[j])); c["halfway"] = halfway(Y[i[j]], L[j], PLANNED)
            for m in METHODS:
                f[m].append((c[m][0] == 1).mean(0))
        o["difference with shuffled labels"] = {m: np.mean(v, 0) for m, v in f.items()}
        c, u, e = stops(Y, X, i); w = c == 1             # size of the difference when stopped for one, against the whole dataset
        o["stopped for a difference"] = w.mean(0); o["estimate when stopped"] = np.array([np.mean(e[w[:, j], j] * np.sign(d[j])) if w[:, j].any() else np.nan for j in range(len(d))]); o["whole dataset"] = np.abs(d)
        i2, X, Y = studies(data, name, 200, draws // 2, r); c, u, _ = stops(Y, X, i2)
        o["200 scans"] = dict(difference=(c == 1).mean(0), nothing=(c == -1).mean(0), no_answer=(c == 0).mean(0), no_answer_at_128=((c == 0) | (u > PLANNED)).mean(0), scans=u.mean(0))
        g, _ = data["contrasts"][name]; R = Y - X @ np.linalg.lstsq(X, Y, rcond=None)[0]; o["spread, first group over the other"] = R[g].std(0) / R[~g].std(0)
        if data is pan:                                   # 68 cortical regions
            Z = pan["cortex"]; pz, dz = whole(X, Z); S = []
            for n, q in ((PLANNED, 100), (300, 40)):
                k, X, _ = studies(pan, name, n, q, r)
                for j in in_parts(k, 20):
                    c, u = decide(paths(Z[j], X[j]))["every scan"]
                    for cc, uu in zip(c, u):
                        t = uu[cc != 0].min() if (cc != 0).any() else n; big = np.abs(dz) >= .5
                        S.append([n, n if (cc == 0).any() else uu.max(), t, ((uu > t) | (cc == 0)).sum(), ((uu > t) | (cc == 0))[big].sum(), big.sum(), (cc == 0).sum()])
            S = np.array(S, float); o["cortex"] = {str(n): dict(zip(("scans until every region has an answer", "scans at the first answer", "regions without an answer then", "of the regions at 0.5 SD or more", "regions at 0.5 SD or more", "regions without an answer at the end"), S[S[:, 0] == n, 1:].mean(0))) for n in (PLANNED, 300)}
        out[name] = o
    base = dict(D_MIN=ev.D_MIN, E_NOTHING=ev.E_NOTHING); out["other settings, share of doomed studies caught"] = {}
    for label, new in (("as planned", {}), ("0.3 SD", dict(D_MIN=.3)), ("0.8 SD", dict(D_MIN=.8)), ("limit of 10 for nothing", dict(E_NOTHING=10.))):
        for k, v in {**base, **new}.items():
            setattr(ev, k, v)
        r = h1(pan, a, draws); out["other settings, share of doomed studies caught"][label] = dict(caught=caught(r, "every scan"), doomed=int(sum((np.abs(v["d"]) < ev.D_MIN).sum() for v in r.values())))
    for k, v in base.items():
        setattr(ev, k, v)
    if pan:                                               # left- against right-handed people
        w = np.isfinite(pan["right"]); q = {k: pan[k][w] for k in ("Y", "site")}; g = pan["right"][w] == 1
        q["contrasts"] = {"left or right hand": (g, np.column_stack([std(pan["age"][w]), pan["sex"][w], pan["head"][w]]))}
        i, X, Y = studies(q, "left or right hand", PLANNED, draws, rng_for(7)); p, d = whole(X, Y); c = all_calls(Y, X, i)["every scan"]
        out["left or right hand"] = dict(d=d, p=p, caught=((c[0] == -1) & (c[1] < PLANNED)).mean(0), scans=c[1].mean(0))
    return out


def summary(out):
    """Verdicts and main numbers from the finished steps."""
    f = lambda n: f"{out}/{n}"; R = {}
    h = json.load(open(f("h1.json"))); B = sorted((r for n in os.listdir(out) if n.startswith("h1_boot_") for r in lines(f(n))), key=lambda r: r["boot"])
    for m in METHODS:
        x = caught(as_arrays(h), m); q = interval(x, [caught(as_arrays(b["res"]), m) for b in B])
        R[f"H1 {m}"] = dict(caught=x, low=q[0], high=q[1], verdict=verdict_h1(*q), boots=len(B), by_comparison={n: list(interval_with(caught(as_arrays(h), m, [n]), [caught(as_arrays(b["res"]), m, [n]) for b in B])) for n in h},
                            doomed={n: int((np.abs(np.array(v["d"])) < ev.D_MIN).sum()) for n, v in h.items()})
    s = json.load(open(f("h2sites.json"))); B = sorted((r for n in os.listdir(out) if n.startswith("h2sites_boot_") for r in lines(f(n))), key=lambda r: r["boot"])
    for j, m in enumerate(METHODS[:2]):
        o = {}
        for tag in ("", "_day"):
            w = np.load(f(f"h2real{tag}.npz"))["wrong"][:, j].mean(0); sh = w[1:]; e = w[0] - sh.mean()   # the average over studies, counted equally
            o["real order" + tag.replace("_", ", ")] = dict(extra=e, low=e - 1.96 * sh.std(), high=e + 1.96 * sh.std(), wrong=w[0], wrong_shuffled=sh.mean(), p=order_p_value(w[0], sh))
        d = lambda r: np.mean([v[j] - v[2 + j] for v in r.values()]); q = interval(d(s), [d(b["res"]) for b in B])
        o["site by site"] = dict(extra=d(s), low=q[0], high=q[1], boots=len(B), by_comparison={n: list(interval_with(v[j] - v[2 + j], [b["res"][n][j] - b["res"][n][2 + j] for b in B])) for n, v in s.items()}, wrong_shuffled=np.mean([v[2 + j] for v in s.values()]))
        o["verdict"] = verdict_h2((o["real order"]["low"], o["real order"]["high"]), q); R[f"H2 {m}"] = o
    return R


def as_arrays_p(res):
    return {n: dict(d=np.array(v["d"]), p=np.array(v["p"])) for n, v in res.items()}


def as_arrays(res):
    return {n: dict(d=np.array(v["d"]), caught={m: np.array(x) for m, x in v["caught"].items()}) for n, v in res.items()}


def main():
    p = argparse.ArgumentParser(); p.add_argument("tables"); p.add_argument("out"); p.add_argument("step"); p.add_argument("--boot", type=int, nargs=2)
    p.add_argument("--draws", type=int); p.add_argument("--without-pan", action="store_true"); p.add_argument("--machine", action="store_true", help="processor type in the model"); a_ = p.parse_args()
    pan, a, small = load(a_.tables, a_.without_pan, a_.machine); os.makedirs(a_.out, exist_ok=True); F = lambda n: f"{a_.out}/{n}"
    J = lambda o: json.dumps(o, default=lambda v: np.asarray(v).round(6).tolist())
    if a_.step in ("h1", "h2sites") and a_.boot:
        name = F(f"{a_.step}_boot_{a_.boot[0]}.jsonl"); done = {r["boot"] for r in lines(name)}
        for b in range(*a_.boot):
            if b in done:
                continue
            if a_.step == "h1":
                r = h1(pan, a, a_.draws, b)
                o = {n: dict(d=v["d"], caught={m: v["caught"][m] for m in METHODS}) for n, v in r.items()}
            else:
                o = h2sites(pan, a, a_.draws, 10, b)
            open(name, "a").write(J(dict(boot=b, draws=a_.draws, res=o)) + "\n")
    elif a_.step == "h1":
        r = h1(pan, a, a_.draws or 1000); np.savez(F("h1_calls.npz"), **{f"{n}|{m}|{k}": v["calls"][m][j] for n, v in r.items() for m in METHODS for j, k in enumerate(("call", "scans"))})
        open(F("h1.json"), "w").write(J({n: dict(d=v["d"], p=v["p"], caught=v["caught"]) for n, v in r.items()}))
    elif a_.step == "h2real":
        for day in (False, True):
            n, w = h2real(pan, small, a_.draws or 1000, day); np.savez(F(f"h2real{'_day' * day}.npz"), names=n, wrong=w)
    elif a_.step == "extra":
        open(F("extra.json"), "w").write(J(extra(pan, a, small, a_.draws or 1000)))
    elif a_.step == "summary":
        open(F("summary.json"), "w").write(J(summary(a_.out))); rows = scans_and_misses(np.load(F("h1_calls.npz")), as_arrays_p(json.load(open(F("h1.json")))))
        open(F("scans_and_misses.tsv"), "w").write("difference in the whole dataset\tcomparisons\tmethod\tscans used\tscans saved\tsays difference\tsays nothing\tno answer\tnothing by 32\tnothing by 64\tnothing by 96\tmedian scan of nothing\n"
                                                     + "".join("\t".join(f"{v:.3f}" if isinstance(v, float) else str(v) for v in r) + "\n" for r in rows))
        print(open(F("summary.json")).read())
    elif a_.step == "h2sites":
        open(F("h2sites.json"), "w").write(J(h2sites(pan, a, a_.draws or 300)))


if __name__ == "__main__":
    main()
