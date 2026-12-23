"""Results for the three hypotheses, the planned comparisons and the tables. Written by AI (Claude).

    python3 analyse.py --out <folder with nhanes/, sim/ and ixi.json> --tables <folder for summary tables>
"""
import argparse, glob, json, os, pickle
import numpy as np
import hypotheses as hyp, nhanes, simulate as sim

CHANGES = [200, 700]


class Runs:
    def __init__(self, folder, refit=False):
        self.d, tail = {}, "_refit" if refit else ""
        names = {}
        for f in glob.glob(os.path.join(folder, "*.pkl")):
            b = os.path.basename(f)[:-4]
            if b.endswith("_refit") != refit:
                continue
            b = b[:-6] if refit else b
            s = next(s for s in nhanes.STREAMS if b.endswith("_" + s))
            a, sex = b[:-len(s) - 1].rsplit("_", 1)
            names[a, sex, s] = f
        for k, f in names.items():
            self.d[k] = pickle.load(open(f, "rb"))
        self.analytes = sorted({k[0] for k in self.d})

    def curves(self, stream, kind, rule, what):
        """{analyte: [curve for women, curve for men]}"""
        return {a: [self.d[a, s, stream][kind, rule][what] for s in ("female", "male")] for a in self.analytes
                if all(self.d.get((a, s, stream)) for s in ("female", "male"))}


def flat(name, r):
    keep = {k: v for k, v in r.items() if not isinstance(v, (tuple, list))}
    for k in ("interval", "mean_interval"):
        keep[k + "_low"], keep[k + "_high"] = r[k]
    return dict(name=name, **keep)


def main_results(R):
    c = R.curves
    one = hyp.h1((c("timeline", "age", "restart", "average"), c("timeline", "age", "fixed", "average")), CHANGES)
    two = hyp.h2((c("healthy", "age", "restart", "doubled"), c("healthy", "age", "fixed", "doubled")))
    three = hyp.h3((c("contaminated_20", "age", "restart", "unwell_flagged"), c("contaminated_20", "age", "fixed", "unwell_flagged")))
    after, stable = (lambda x: np.mean(x[200:1200])), (lambda x: np.mean(x[1:501]))
    dist = lambda s, f: hyp.estimate(hyp.differences(c(s, "age", "restart", "distance"), c(s, "age", "fixed", "distance"), f))
    return dict(H1=one, H2=two, H3=three, H1_distance=dist("timeline", after), H2_distance=dist("healthy", stable),
                answer=hyp.answer(one, two, three))


def planned(R, F):
    c, out = R.curves, {}
    if F.d:
        g = next(v["grid"] for k, v in F.d.items() if k[2] == "healthy")
        ref, con = F.curves("healthy", "refit", "all", "average"), F.curves("healthy", "age_grid", "all", "average")
        out["samples needed, refitted minus conformal, with age"] = hyp.learning(ref, con, g)
        need = lambda x: {a: float(np.mean([hyp.samples_needed(q, g) for q in v])) for a, v in x.items()}
        out["_need"] = dict(refit=need(ref), conformal=need(con))
        gap = {k: F.curves("healthy", k, "all", "age_gap") for k in ("refit", "age_grid")}
        mean = {k: np.mean([np.mean(v, axis=0) for v in x.values()], axis=0) for k, x in gap.items()}
        avg = np.mean([np.mean(v, axis=0) for v in ref.values()], axis=0)
        out["_refit_on_age"] = dict(grid=g.tolist(), refit_gap=mean["refit"].tolist(), conformal_gap=mean["age_grid"].tolist(), refit_rate=avg.tolist())
    for kind in ("age", "sex"):
        t = f" ({'with age' if kind == 'age' else 'sex only'})"
        out["share of samples doubled after the change, restart minus all" + t] = hyp.forgetting(
            c("timeline", kind, "restart", "average"), c("timeline", kind, "all", "average"), CHANGES)
        out["distance from 5% at samples 401-500, restart minus last 79" + t] = hyp.cost_of_forgetting(
            c("healthy", kind, "restart", "distance"), c("healthy", kind, "window", "distance"))
        out["unhealthy flagged, learned with contamination minus without" + t] = hyp.contamination(
            c("contaminated_20", kind, "all", "unwell_flagged"), c("healthy", kind, "all", "unwell_flagged"))
    ok = [a for a in R.analytes if all(R.d[a, s, "healthy"]["age_groups_big_enough"] for s in ("female", "male"))]
    pick = lambda x: {a: x[a] for a in ok}
    out["age gap, with age minus sex only"] = hyp.age_gap(pick(c("healthy", "age", "all", "age_gap")), pick(c("healthy", "sex", "all", "age_gap")))
    return out


def write(path, rows):
    cols = list(dict.fromkeys(k for r in rows for k in r))
    f = lambda v: "" if v is None else f"{v:.5g}" if isinstance(v, (float, np.floating)) else str(v)
    open(path, "w").write("\t".join(cols) + "\n" + "\n".join("\t".join(f(r.get(k)) for k in cols) for r in rows) + "\n")


def by_test(R):
    rows, m = [], lambda x: float(np.mean(x))
    for a in R.analytes:
        r = dict(blood_test=a.replace("_", " "))
        for rule, nm in (("fixed", "never"), ("restart", "restart"), ("all", "all"), ("window", "last79")):
            t, h, u = (R.curves(s, "age", rule, w).get(a) for s, w in (("timeline", "average"), ("healthy", "doubled"), ("contaminated_20", "unwell_flagged")))
            if nm == "never":
                r.update(never_rate_2015=m([x[0] for x in t]), never_rate_2017=m([x[200] for x in t]), never_rate_2021=m([x[700] for x in t]))
            r[f"{nm}_share_doubled_after_change"] = m([hyp.share_above(x, 200) for x in t])
            r[f"{nm}_streams_doubled_stable"] = m([np.mean(x[1:501]) for x in h])
            r[f"{nm}_unhealthy_flagged"] = m([x[500] for x in u])
        rows.append(r)
    return rows


def refitted(R, F):
    """Refitted ranges with age against moved ones (section 9.2, item 3), averaged over blood tests and both sexes, in
    the streams and at the sample counts where limits were refitted. Then the same for sex-only ranges, at every sample."""
    rows = []
    for st in nhanes.REPS_REFIT:
        g = next((v["grid"] for k, v in F.d.items() if k[2] == st), None)
        if g is None:
            continue
        for kind, nm in (("age_grid", "moved"), ("refit", "refitted")):
            for rule in nhanes.REFIT_RULES:
                c = F.curves(st, kind, rule, "average")
                m = lambda f, what="average": float(np.mean([[f(x) for x in v] for v in F.curves(st, kind, rule, what).values()]))
                late = g >= (200 if st == "timeline" else 20)
                r = dict(stream=st, limits=nm, rule=rule, blood_tests=len(c), rate_at_end=m(lambda x: x[-1]),
                         share_of_counts_over_10=m(lambda x: np.mean(x[late][:-1] > sim.learn.TOO_HIGH)),
                         age_gap_at_end=m(lambda x: x[-1], "age_gap"))
                if st != "timeline":
                    r["unhealthy_flagged_at_end"] = m(lambda x: x[-1], "unwell_flagged")
                rows.append(dict(ranges="with age", **r))
        for pre, nm in (("", "moved"), ("refit_", "refitted")):
            for rule in nhanes.REFIT_RULES:
                m = lambda f, what="average": float(np.mean([[f(x) for x in v] for v in R.curves(st, "sex", pre + rule, what).values()]))
                late = 200 if st == "timeline" else 20
                r = dict(ranges="sex only", stream=st, limits=nm, rule=rule, blood_tests=len(R.analytes), rate_at_end=m(lambda x: x[-1]),
                         share_of_counts_over_10=m(lambda x: np.mean(x[late:-1] > sim.learn.TOO_HIGH)), age_gap_at_end=m(lambda x: x[-1], "age_gap"))
                if st != "timeline":
                    r["unhealthy_flagged_at_end"] = m(lambda x: x[-1], "unwell_flagged")
                rows.append(r)
    return rows


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--out", required=True); ap.add_argument("--tables")
    a = ap.parse_args()
    R, F = Runs(os.path.join(a.out, "nhanes")), Runs(os.path.join(a.out, "nhanes"), refit=True)
    main_r, plan = main_results(R), planned(R, F)
    for k, v in main_r.items():
        print(k, {x: (np.round(y, 4).tolist() if isinstance(y, (float, tuple)) else y) for x, y in v.items()})
    for k, v in plan.items():
        if not k.startswith("_"):
            print(k, {x: (np.round(y, 4).tolist() if isinstance(y, (float, tuple)) else y) for x, y in v.items()})
    json.dump(dict(main=main_r, planned=plan), open(os.path.join(a.out, "results.json"), "w"), indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))
    if a.tables:
        os.makedirs(a.tables, exist_ok=True)
        write(os.path.join(a.tables, "nhanes_hypotheses.tsv"), [flat(k, v) for k, v in main_r.items() if k != "answer"])
        write(os.path.join(a.tables, "nhanes_planned_comparisons.tsv"), [flat(k, v) for k, v in plan.items() if not k.startswith("_")])
        write(os.path.join(a.tables, "nhanes_by_blood_test.tsv"), by_test(R))
        write(os.path.join(a.tables, "nhanes_refitted.tsv"), refitted(R, F))


if __name__ == "__main__":
    main()
