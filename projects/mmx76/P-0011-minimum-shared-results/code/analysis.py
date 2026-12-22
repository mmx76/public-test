"""The registered analysis. Written by AI (Claude). See PREREGISTRATION.md, sections 6 to 8."""
import numpy as np
import shared as sh
from nhanes import EARLIER, LATER, EXPOSURES, TESTS, pair

QUESTIONS = ("same", "adjusted", "older", "log")
OLDER = 60
DETECTABLE = sh.CRIT + sh.Z(sh.POWER)          # 3.24: later cycles together have 90% power for effects this clear
STUDIES, SIZE, SIZES, REPS, SEED = 5, 200, (100, 200, 500), 2000, 20261222


def use(names, question):
    """Positions of outcome, exposure and covariates in the model that a question asks for."""
    return list(range(len(names))) if question == "adjusted" else [0, 1, 2, 3]


def ask(a, w, question):
    """The people and the outcome scale that a question is about."""
    if question == "older":
        k = a[:, 2] >= OLDER
        return a[k], w[k]
    if question == "log":
        a = a.copy()
        a[:, 0] = np.log(a[:, 0])
    return a, w


def raw_answer(data, cycles, names, question):
    """Raw data pooled over cycles, each with its own intercept: coefficient, SE, v."""
    m = [sh.moments(*ask(*data[c], question)) for c in cycles]
    return sh.pool_moments([x[0] for x in m], np.stack([x[2] for x in m]), use(names, question))


def shared_estimate(data, cycles, names):
    """The published kind of result: age and sex only, everyone, original scale."""
    f = [sh.fit(x[0], x[2], use(names, "same")) for x in (sh.moments(*data[c]) for c in cycles)]
    b, se = (np.array([x[i] for x in f]) for i in (0, 1))
    return sh.pool_estimates(b, se, np.array([len(data[c][0]) for c in cycles]))


def truth(data, cycles, names, question):
    """Later cycles: coefficient, v assumed by the usual test, v that holds with unequal spread, and z."""
    b, _, v = raw_answer(data, cycles, names, question)
    k = use(names, question)
    N = sum(len(ask(*data[c], question)[0]) for c in cycles)
    bread, meat, neff = 0, 0, 0
    parts = []
    for c in cycles:
        a, w = ask(*data[c], question)
        s = len(a) / N * w / w.sum()                          # weights that sum to the cycle's share of people
        a = a[:, k] - (w @ a[:, k]) / w.sum()
        parts.append((a, s))
        bread = bread + (a[:, 1:] * s[:, None]).T @ a[:, 1:]
        neff += w.sum() ** 2 / (w @ w)
    inv = np.linalg.inv(bread)
    xy = sum((a[:, 1:] * s[:, None]).T @ a[:, 0] for a, s in parts)
    beta = inv @ xy
    for a, s in parts:
        e = a[:, 0] - a[:, 1:] @ beta
        meat = meat + (a[:, 1:] * (s * e ** 2)[:, None]).T @ a[:, 1:]
    v_robust = (inv @ meat @ inv)[0, 0]
    return dict(beta=b, v=v, v_robust=v_robust, z=b / np.sqrt(v_robust / neff), n=N)


def part_a(table, swap=False):
    """Enough earlier data that only what was left out matters. One row per blood test, exposure and question."""
    early, late = (LATER, EARLIER) if swap else (EARLIER, LATER)
    rows = []
    for test in TESTS:
        for exposure in EXPOSURES:
            names, data = pair(table, test, exposure)
            est = shared_estimate(data, early, names)
            for q in QUESTIONS:
                t, r = truth(data, late, names, q), raw_answer(data, early, names, q)
                row = dict(test=test, exposure=exposure, question=q, z_later=t["z"], n_later=t["n"],
                           eligible=abs(t["z"]) >= DETECTABLE)
                for level, (b, _, v) in (("estimate", est), ("raw", r)):
                    n = sh.plan(b, v)
                    m = sh.miss(n, t["beta"], t["v"], t["v_robust"])
                    row |= {f"n_{level}": n, f"miss_{level}": float(m if b * t["beta"] > 0 else 1.)}
                row["need"] = sh.plan(t["beta"], t["v"])
                rows.append(row)
    return rows


# --- part B: small studies, some of them never shared ---------------------------------------------------------------
class Source:
    """One earlier cycle as a population to draw studies from."""
    def __init__(self, a, w, names):
        self.a, self.p = a, w / w.sum()
        self.x = a[:, 1:]
        self.fitted, self.resid = {}, {}
        for q in ("same", "adjusted"):                         # everything but the exposure explains the outcome
            C = np.column_stack([np.ones(len(a)), a[:, use(names, q)[2:]]])
            g = np.linalg.solve((C * w[:, None]).T @ C, (C * w[:, None]).T @ a[:, 0])
            self.fitted[q], self.resid[q] = C @ g, a[:, 0] - C @ g

    def draw(self, rng, shape, null=None):
        """With null = a question, the outcome keeps its link to that question's covariates and loses the exposure."""
        i = rng.choice(len(self.p), shape, p=self.p)
        y = self.a[i, 0] if null is None else self.fitted[null][i] + self.resid[null][rng.choice(len(self.p), shape, p=self.p)]
        return np.concatenate([y[..., None], self.x[i]], -1)


def answers(cov, n, names, question):
    """z for 'is there an effect?' from each way of sharing. cov: (streams, studies, variables, variables)."""
    b, se, v = sh.fit(n, cov, use(names, "same"))
    z = b / se
    shown = abs(z) > sh.CRIT
    out, plans = {}, {}
    for who, keep in (("all", np.ones_like(shown)), ("significant", shown)):
        for level, (B, S, V) in (("estimate", sh.pool_estimates(b, se, n, keep)),
                                 ("raw", sh.pool_moments(n, cov, use(names, question), keep))):
            out[level, who], plans[level, who] = np.nan_to_num(B / S), sh.plan(B, V)
    out["verdict", "all"] = sh.votes((z > sh.CRIT).sum(1), (z < -sh.CRIT).sum(1), (~shown).sum(1))
    return out, plans


def part_b(table, size=SIZE, reps=REPS, seed=SEED, tests=TESTS, chunk=250):
    """Five earlier studies of `size` people, one from each earlier cycle. Shares called 'already answered'."""
    rows = []
    for test in tests:
        i = list(TESTS).index(test)
        for j, exposure in enumerate(EXPOSURES):
            names, data = pair(table, test, exposure)
            src = [Source(*data[c], names) for c in EARLIER]
            for k, q in enumerate(("same", "adjusted")):
                t = truth(data, LATER, names, q)
                for null in (True, False):
                    rng = np.random.default_rng([seed, size, i, j, k, null])
                    hit, missed, got = {}, {}, {}
                    for _ in range(reps // chunk):
                        x = np.stack([s.draw(rng, (chunk, size), q if null else None) for s in src], 1)
                        z, n = answers(sh.moments(x)[2], size, names, q)
                        for key, value in z.items():
                            hit[key] = hit.get(key, 0) + (abs(value) > sh.CRIT).sum() / reps
                        if not null:
                            for key, m in n.items():
                                ok = np.isfinite(m)
                                missed[key] = missed.get(key, 0) + sh.miss(m[ok], t["beta"], t["v"], t["v_robust"]).sum()
                                got[key] = got.get(key, 0) + ok.sum()
                    for key in hit:
                        rows.append(dict(test=test, exposure=exposure, question=q, null=null, size=size, level=key[0],
                                         shared_by=key[1], answered=hit[key], eligible=abs(t["z"]) >= DETECTABLE,
                                         miss_next=missed[key] / got[key] if got.get(key) else np.nan))
    return rows


# --- decisions ------------------------------------------------------------------------------------------------------
def average(rows, column, **where):
    r = [x for x in rows if all(x[k] == v for k, v in where.items())]
    if len({x["test"] for x in r}) < 5:
        return None
    return sh.bootstrap_mean([x[column] for x in r], [x["test"] for x in r])


def decide(a, b):
    """H1 to H4 from the rows of part A and part B (main size)."""
    A = {(q, l): average(a, f"miss_{l}", question=q, eligible=True) for q in QUESTIONS for l in ("estimate", "raw")}
    B = {(l, w): average(b, "answered", question="adjusted", null=True, level=l, shared_by=w)
         for l, w in (("estimate", "all"), ("raw", "all"), ("raw", "significant"), ("estimate", "significant"))}
    side = lambda x, limit: "untestable" if x is None else "above" if x[1] > limit else "within" if x[2] <= limit else "unclear"
    words = {"above": "contradicted", "within": "supported"}
    e, r = side(A["adjusted", "estimate"], .2), side(A["adjusted", "raw"], .2)
    out = {"H1": "supported" if (e, r) == ("above", "within") else "contradicted" if e == "within" else
           "untestable" if "untestable" in (e, r) else "inconclusive"}
    for q in ("older", "log"):
        s = side(A[q, "estimate"], .2)
        out["H2 " + q] = words.get(s, "untestable" if s == "untestable" else "inconclusive")
    out["H3"] = {"above": "supported", "within": "contradicted"}.get(side(B["estimate", "all"], .1), "inconclusive")
    key = lambda x: (x["test"], x["exposure"])
    get = lambda l, w: {key(x): x["answered"] for x in b if x["question"] == "adjusted" and x["null"]
                        and (x["level"], x["shared_by"]) == (l, w)}
    few, many = get("raw", "significant"), get("estimate", "all")
    d = sh.bootstrap_mean([few[k] - many[k] for k in few], [k[0] for k in few])
    out["H4"] = "supported" if d[1] > 0 else "contradicted" if d[2] < 0 else "inconclusive"
    return out, A, B, d
