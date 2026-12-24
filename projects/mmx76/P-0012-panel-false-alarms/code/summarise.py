"""The three hypotheses and every table in results/, from the files of run_panels.py, pools.py and everyone.py. Written by AI (Claude).
    python3 summarise.py brain_private blood_private out_dir results_dir [bootstrap samples]"""
import glob, os, pickle, sys
import numpy as np, pandas as pd
from multiprocessing import Pool
import decide as D, panel as P, panels as Q             # P-0012, locked
from betabin import fit                                 # P-0008
from scipy.stats import beta
from run_panels import STRICT, TAILS

NAMES = dict(usual="Ordinary flags", bonferroni="Bonferroni", bh="Benjamini-Hochberg", shared="Borrowed correlations", conformal="Conformal") | {"nudged correlations": "Nudged correlations", "nudged scores": "Nudged scores"}
first = lambda v: float(np.ravel(v)[0])


def load(out, panel, fam, n):
    r = [pickle.load(open(f, "rb")) for f in glob.glob(f"{out}/{panel}.{fam}.{n}.*.pkl")]; return sorted(r, key=lambda s: (-s["people"], s["site"]))


def site_mean(s, f):
    """Average over draws; draws at one site all score the same number of people."""
    return np.mean([f(e) for e in s["rows"]], 0)


def single_sets(S, method):
    """Spread of the real rate over single sets of local people, from the counts among the 20 others. Only sites with at least 60 people left,
    as in P-0008: at smaller sites the 20 are nearly the same people every time, so the counts vary too little."""
    x = np.array([round(first(e["alarm"][method]) * 20) for s in S if s["people"] - s["local"] >= 60 for e in s["rows"]])
    if not len(x) or x.max() == 0: return (0., 0., 0.) if len(x) else (np.nan,) * 3
    mu, k = fit(x, 20); a, b = mu * k, (1 - mu) * k; return beta.ppf(.05, a, b), beta.ppf(.95, a, b), beta.sf(.10, a, b)


def fair_steps(S):
    """H2's fair comparison: the first step at which each method's false alarm rate, averaged over sites, is at most 5%."""
    out = {}
    for m in ("shared", "conformal"):
        a = np.mean([site_mean(s, lambda e: np.ravel(e["alarm"][m])) for s in S], 0); ok = a <= P.ALPHA + 1e-12
        if not ok.any(): raise SystemExit(f"{m}: more steps needed")
        out[m] = int(ok.argmax()), a[0]
    return out


def h2_sites(S):
    st = fair_steps(S); c = lambda s, m, i: site_mean(s, lambda e: np.ravel(e["catch"][3., m]))[i]
    return st, np.array([[c(s, "shared", st["shared"][0]), c(s, "conformal", st["conformal"][0]), c(s, "shared", 0), c(s, "conformal", 0)] for s in S])


def _boot(a):
    z, cut, w, u, m, n = a; return Q.borrowed_minus_learned(z, cut, [x * m[y] for x, y in zip(w, u)], n=n).mean()


def h2_blood_width(X, z, n, reps):
    """Interval around zero change: people already adjusted to their round, sampling units redrawn within strata."""
    key = [[(i, a, b) for a, b in zip(s["stratum"], s["unit"])] for i, s in enumerate(X["sites"])]; units = sorted({k for r in key for k in r}); at = {k: j for j, k in enumerate(units)}
    u = [np.array([at[k] for k in r]) for r in key]; w = [s["weight"] for s in X["sites"]]; cut = [float(P.z_of(np.float64(P.ALPHA / X["ref"][s["part"]]["effective"]))) for s in X["sites"]]; ms = []
    D.survey_interval(lambda m: ms.append(m.copy()) or 0., [1000 * k[0] + k[1] for k in units], [k[2] for k in units], reps=reps)
    with Pool(4) as pool: b = pool.map(_boot, [(z, cut, w, u, m, n) for m in [np.ones(len(units), int)] + ms], chunksize=5)
    lo, hi = np.quantile(b[1:], [.025, .975]); return lo - b[0], hi - b[0], b[0]


def _h3(a):
    z, g, rel, unrel, reps, n = a; return Q.h3(z, g, rel, unrel, reps=reps, n=n)


def _edge(a):
    return Q.edge(*a[:2], n=a[2])


def main(fb, fl, out, res, reps=1000):
    np.seterr(all="ignore"); os.makedirs(res, exist_ok=True); X = {p: pickle.load(open(f"{f}/{p}.BCT.pkl", "rb")) for p, f in (("blood", fl), ("brain", fb))}; pool_ = {p: pickle.load(open(f"{f}/{p}.pool.pkl", "rb")) for p, f in (("blood", fl), ("brain", fb))}
    save = lambda rows, name: pd.DataFrame(rows).to_csv(f"{res}/{name}.tsv", sep="\t", index=False, float_format="%.5g"); H, alarms, sites, h2s = [], [], [], []
    for panel in ("blood", "brain"):
        for n in Q.SIZES:
            S = load(out, panel, "BCT", n); grp = [s["group"] for s in S]; ng = len(set(grp))
            for m in NAMES:
                a = np.array([first(site_mean(s, lambda e: np.ravel(e["alarm"][m]))) for s in S]); row = dict(panel=panel, local_people=n, method=NAMES[m], sites=len(S), groups=ng, false_alarms=a.mean(), lowest_site=a.min(), highest_site=a.max(), sites_above_10_percent=int((a > .1).sum()))
                lo, hi, over = single_sets(S, m); row |= dict(single_set_5th=lo, single_set_95th=hi, single_sets_above_10_percent=over)
                for t in (2., 3., 4.): row[f"caught_{t:.0f}_sd"] = np.mean([first(site_mean(s, lambda e: np.ravel(e["catch"][t, m]))) for s in S]) if (t, m) in S[0]["rows"][0]["catch"] else np.nan
                if panel == "brain":
                    big = [s for s in S if s["people"] >= 85]; row |= dict(false_alarms_9_largest=np.mean([first(site_mean(s, lambda e: np.ravel(e["alarm"][m]))) for s in big]), caught_3_sd_9_largest=np.mean([first(site_mean(s, lambda e: np.ravel(e["catch"][3., m]))) for s in big]))
                alarms.append(row)
            for s in S: sites.append(dict(panel=panel, local_people=n, site=s["site"], group=s["group"], people=s["people"]) | {f"alarms {NAMES[m]}": first(site_mean(s, lambda e: np.ravel(e["alarm"][m]))) for m in NAMES} | {f"caught {NAMES[m]}": first(site_mean(s, lambda e: np.ravel(e["catch"][3., m]))) for m in NAMES})
            # H1
            if panel == "blood":
                u = [(s["site"], k, v) for s in S for k, v in s["units"].items()]
                e, lo, hi = D.cluster_mean(np.array([v[0] / v[1] for _, _, v in u]), np.array([float(v[1]) for _, _, v in u]), [(r, k[0]) for r, k, _ in u], [k[1] for _, k, _ in u])
                H.append(dict(hypothesis="H1", panel=panel, local_people=n, estimate=e, low=lo, high=hi, line=.5, verdict=D.verdict(lo, hi, .5) if n == 39 else ""))
            else:
                e, lo, hi = D.group_mean([first(site_mean(s, lambda e: np.ravel(e["alarm"]["usual"]))) for s in S], grp); H.append(dict(hypothesis="H1", panel=panel, local_people=n, estimate=e, low=lo if ng >= 8 else np.nan, high=hi if ng >= 8 else np.nan, line=np.nan, verdict="no test"))
            # H2
            st, c = h2_sites(S); d = c[:, 0] - c[:, 1]
            if panel == "blood": w = h2_blood_width(X[panel], pool_[panel]["z"], n, reps); lo, hi = d.mean() + w[0], d.mean() + w[1]
            else: _, lo, hi = D.group_mean(d, grp) if ng >= 8 else (0, np.nan, np.nan); w = (0, 0, np.nan)
            H.append(dict(hypothesis="H2", panel=panel, local_people=n, estimate=d.mean(), low=lo, high=hi, line=0, borrowed_false_alarms_before=st["shared"][1], conformal_false_alarms_before=st["conformal"][1], borrowed_cutoff_raised=STRICT[st["shared"][0]] - 1, conformal_cutoff_raised=STRICT[st["conformal"][0]] - 1,
                          borrowed_caught=c[:, 0].mean(), learned_caught=c[:, 1].mean(), difference_before_fair_step=(c[:, 2] - c[:, 3]).mean(), quick_version=w[2]))
            for s, r in zip(S, c): h2s.append(dict(panel=panel, local_people=n, site=s["site"], group=s["group"], people=s["people"], borrowed=r[0], conformal=r[1], difference=r[0] - r[1], difference_before_fair_step=r[2] - r[3]))
    q = {h["panel"]: h for h in H if h["hypothesis"] == "H2" and h["local_people"] == 39}; v = D.h2((q["blood"]["low"], q["blood"]["high"]), (q["brain"]["low"], q["brain"]["high"]) if np.isfinite(q["brain"]["low"]) else (0, 0)); q["blood"]["verdict"] = v
    q["brain"]["verdict"] = "can only take away a supported"
    save(alarms, "methods"); save(sites, "by_site"); save(h2s, "h2_by_site")
    # H3 and the rule
    R = np.mean([r["R"] for r in X["brain"]["ref"].values()], 0); tight, loose = Q.related_sets(R, 6); sets = tight + loose
    share = np.array([P.effective_tests(R[np.ix_(s, s)], draws=200_000) / 6 for s in sets]); o = np.argsort(share, kind="stable"); cut = min(51, len(sets) // 8); rel, unrel = o[:cut], o[-cut:]; z = np.concatenate(pool_["brain"]["z"]); g = np.concatenate([[s["group"]] * len(s["ids"]) for s in X["brain"]["sites"]])
    distinct = lambda i: [i[k] for k in np.unique([sets[j].tolist() for j in i], axis=0, return_index=True)[1]]; pick = lambda i: [sets[j] for j in i]
    todo = [(z, g, pick(rel), pick(unrel), reps, n) for n in (39, 19, 59, 79)] + [(z, g, pick(distinct(rel)), pick(distinct(unrel)), min(reps, 200), 39)]
    with Pool(4) as pool: r = pool.map(_h3, todo, chunksize=1); e = pool.map(_edge, [(z, sets, n) for n in Q.SIZES], chunksize=1)
    for (e3, lo, hi), n, note in zip(r, (39, 19, 59, 79, 39), ("",) * 4 + ("each distinct panel once",)): H.append(dict(hypothesis="H3", panel="brain", local_people=n, estimate=e3, low=lo, high=hi, line=0, verdict=D.verdict(lo, hi, 0) if n == 39 and not note else "", note=note or f"mean edge {e[Q.SIZES.index(n)][rel].mean():.4f} related, {e[Q.SIZES.index(n)][unrel].mean():.4f} unrelated; share {share[rel].mean():.2f} and {share[unrel].mean():.2f}; distinct panels {len(distinct(rel))} and {len(distinct(unrel))}"))
    save(H, "hypotheses"); used = set(rel) | set(unrel)
    save([dict(first_test=X["brain"]["tests"][j % len(R)], kind="related" if j < len(tight) else "unrelated", tests=" ".join(X["brain"]["tests"][k] for k in sets[j]), share_of_separate_tests=share[j], in_h3="related" if j in set(rel) else "unrelated" if j in set(unrel) else "", **{f"conformal_minus_bonferroni_{n}": e[i][j] for i, n in enumerate(Q.SIZES)}) for j in range(len(sets))], "h3_panels")
    rule = []
    for n in Q.SIZES:
        for panel in ("blood", "brain"):
            S = load(out, panel, "BCT", n); d = np.mean([site_mean(s, lambda x: first(x["catch"][3., "conformal"]) - first(x["catch"][3., "bonferroni"])) for s in S]); sh = np.mean([X[panel]["ref"][k]["effective"] for k in X[panel]["ref"]]) / len(X[panel]["tests"]); rule.append(dict(panels=f"all {len(X[panel]['tests'])} {panel} tests", local_people=n, count=1, share=sh, choice=D.rule(sh, n), conformal_minus_bonferroni=d, right=int((D.rule(sh, n) == "conformal") == (d > 0))))
        k = Q.SIZES.index(n); ok = [(D.rule(share[j], n) == "conformal") == (e[k][j] > 0) for j in used]; rule.append(dict(panels="panels of 6 brain measures in H3", local_people=n, count=len(ok), right=int(np.sum(ok))))
    S = load(out, "blood", "BCT", 39); d = np.mean([site_mean(s, lambda x: x["six"]["conformal"] - x["six"]["bonferroni"]) for s in S], 0); sh = np.mean([s["six_share"] for s in S], 0) if len({len(s["six_share"]) for s in S}) == 1 else None
    per = [(D.rule(a, 39) == "conformal") == (b > 0) for s in S for a, b in zip(s["six_share"], site_mean(s, lambda x: x["six"]["conformal"] - x["six"]["bonferroni"]))]; rule.append(dict(panels="blood tests in sixes, each round's own panels", local_people=39, count=len(per), share=float(np.mean(sh)), conformal_minus_bonferroni=d.mean(), right=int(np.sum(per)))); save(rule, "rule")
    # several tests off, one side only, far tails, quick formulas
    rows, side, tails, quick = [], [], [], []
    for panel in ("blood", "brain"):
        S = load(out, panel, "BCT", 39)
        for k, m in S[0]["rows"][0]["several"]: v = np.mean([site_mean(s, lambda e: e["several"][k, m]) for s in S], 0); rows.append(dict(panel=panel, tests_pushed=k, method=NAMES[m], caught=v[0], share_of_flags_false=v[1], any_false_flag=v[2]))
        for sd, w in ((1, "high side only"), (-1, "low side only")):
            for m in list(NAMES)[:5]: side.append(dict(panel=panel, side=w, method=NAMES[m], false_alarms=np.mean([site_mean(s, lambda e: e["side", sd][0][m]) for s in S]), caught_3_sd=np.mean([site_mean(s, lambda e: e["side", sd][1][m]) for s in S])))
        for fam in ("BCT", "GG"):
            F = load(out, panel, fam, 39); v = np.array([site_mean(s, lambda e: e["tails"]) for s in F]); al = {f"any flag, {NAMES[m]}": np.mean([first(site_mean(s, lambda e: np.ravel(e["alarm"][m]))) for s in F]) for m in list(NAMES)[:5]}
            for i, t in enumerate(TAILS): tails.append(dict(panel=panel, chart=fam, beyond=t, share=v[:, i].mean(), ratio=v[:, i].mean() / t, highest_site=v[:, i].max()) | (al if i == 0 else {}))
        for part, r in X[panel]["ref"].items(): quick.append(dict(panel=panel, held_out=part, people_in_table=r["people"], tests=len(r["R"]), effective=r["effective"], share_of_separate_tests=r["effective"] / len(r["R"]), **r["quick"]) | (dict(typical_location=r["typical"][0], typical_scale=r["typical"][1]) if "typical" in r else {}))
        for f in ("nyholt", "li_ji", "galwey"): quick.append(dict(panel=panel, held_out=f"false alarms with {f}", effective=np.mean([site_mean(s, lambda e: e["quick"][f]) for s in S])))
    save(rows, "several_tests_off"); save(side, "one_side"); save(tails, "far_tails"); save(quick, "effective_tests")
    # before any adjustment
    rows = []
    for panel in ("blood", "brain"):
        for s, p in zip(X[panel]["sites"], pool_[panel]["p"]):
            if len(p) < 45: continue
            w = np.ones(len(p)) if s["weight"] is None else s["weight"]; low = p.min(1); av = lambda f: np.average(f, weights=w); ef = X[panel]["ref"][s["part"]]["effective"]
            rows.append(dict(panel=panel, site=s["name"], group=s["group"], people=len(p), single_tests_flagged=av((p < .05).mean(1)), **{"Ordinary flags": av(low < .05), "Bonferroni": av(low <= .05 / p.shape[1]), "Benjamini-Hochberg": av(P.benjamini_hochberg(p).any(1)), "Borrowed correlations": av(low <= .05 / ef)}))
    save(rows, "before_adjustment")
    if os.path.exists(f"{out}/everyone.pkl"):
        E = pickle.load(open(f"{out}/everyone.pkl", "rb")); save([dict(round=X["blood"]["sites"][i]["name"], method=m, mean=v[:, j].mean(), set_5th=np.quantile(v[:, j], .05), set_95th=np.quantile(v[:, j], .95), sets_above_10_percent=(v[:, j] > .1).mean()) for i, v in E.items() for j, m in enumerate(list(NAMES.values())[:4])], "blood_everyone")
    for p in X: pd.DataFrame(np.mean([r["R"] for r in X[p]["ref"].values()], 0), index=X[p]["tests"], columns=X[p]["tests"]).round(3).to_csv(f"{res}/correlations_{p}.tsv", sep="\t")
    print(pd.DataFrame(H).to_string())


if __name__ == "__main__":
    main(*sys.argv[1:5], *(int(a) for a in sys.argv[5:]))
