"""Streams drawn from NHANES cycles (section 6.1). Written by AI (Claude).

Takes a table that is already built, for one analyte and one sex: a dict of arrays, one entry per person, with keys
    cycle, value, weight, age, group     (group: 'healthy' or 'unhealthy'; pregnant women left out; ages 20 to 79)
The table is built with the released code of the companion study P-0007, so the health rules are the same.
Reads no file by itself and runs nothing until this plan is merged.
"""
import numpy as np
import learn
from truth import Weighted

SEED, REPS = 20261223, 2000
REPS_REFIT = {"healthy": 500, "contaminated_20": 200, "timeline": 200}      # streams in which limits are refitted on age
MIN_PEOPLE, MIN_AGE_GROUP = 400, 100
AGES, EDGES = np.arange(20, 80), (20, 40, 60, 80)          # age groups 20-39, 40-59 and 60-79
TAUS = (.025, .975)
DECIMALS = 9                 # y - L and y - U are rounded, so that a value equal to a limit is not outside it (amendment)
STREAMS = {   # name: (borrowed from, [(cycle, samples)], share unhealthy)
    "healthy": ("2013-2014", [("2015-2016", 500)], 0),
    "contaminated_20": ("2013-2014", [("2015-2016", 500)], .20),
    "contaminated_05": ("2013-2014", [("2015-2016", 500)], .05),
    "contaminated_10": ("2013-2014", [("2015-2016", 500)], .10),
    "contaminated_50": ("2013-2014", [("2015-2016", 500)], .50),
    "timeline": ("2013-2014", [("2015-2016", 200), ("2017-2018", 500), ("2021-2023", 500)], 0),
}
RULES = {"fixed": {"rule": "fixed"}, "all": {"rule": "all"}, "window": {"rule": "window"},
         "restart": {"rule": "restart"}, "drop_all": {"rule": "all", "drop_flagged": True},
         "drop_window": {"rule": "window", "drop_flagged": True},
         "drop_restart": {"rule": "restart", "drop_flagged": True}}
REFIT_RULES = ("all", "window", "restart")
SAMPLE_QUANTILES = {"refit_" + r: {"rule": r, "how": "refit"} for r in REFIT_RULES}      # sex-only limits, refitted


class People:
    """One group in one cycle, taken as the whole population, with the shares outside any limits by age group."""
    def __init__(self, table, cycle, group):
        k = (table["cycle"] == cycle) & (table["group"] == group)
        self.y, self.age = np.asarray(table["value"][k], float), np.asarray(table["age"][k])
        self.w = np.asarray(table["weight"][k], float) / np.sum(table["weight"][k])
        self.groups = [np.ones(len(self.y), bool)] + [(self.age >= a) & (self.age < b) for a, b in zip(EDGES, EDGES[1:])]
        self.share = np.array([self.w[g].sum() for g in self.groups[1:]])

    def draw(self, rng, n):
        i = rng.choice(len(self.y), n, p=self.w)
        return self.y[i], self.age[i]

    def against(self, start):
        """Fix the starting limits, given at AGES. Then outside(c) looks up corrections (…, 2): all ages, then by group."""
        i = self.age - AGES[0]
        lo, hi = np.round(self.y - start[0][i], DECIMALS), np.round(self.y - start[1][i], DECIMALS)
        look = [(Weighted(lo[g], self.w[g]), Weighted(hi[g], self.w[g])) if g.any() else None for g in self.groups]
        nothing = lambda c: np.full(np.shape(c)[:-1], np.nan)
        return lambda c: np.stack([a.outside(c)[0] + b.outside(c)[1] if a else nothing(c)
                                   for a, b in (x or (None, None) for x in look)])

    def outside_fit(self, fit):
        """Shares outside limits fitted at AGES: fit is (2, ages). All ages, then by group."""
        i = self.age - AGES[0]
        out = (np.round(self.y - fit[0][i], DECIMALS) < 0) | (np.round(self.y - fit[1][i], DECIMALS) > 0)
        return np.array([self.w[g] @ out[g] / self.w[g].sum() if g.any() else np.nan for g in self.groups])


def starting_limits(source, kind):
    """The borrowed interval at AGES. 'sex': weighted percentiles. 'age': weighted quantile regression on age."""
    if kind == "sex":
        w = Weighted(source.y, source.w)
        return np.array([np.full(len(AGES), w.quantile(t)) for t in TAUS])
    X, G = learn.design_age(source.age), learn.design_age(AGES)
    return np.array([G @ learn.quantile_regression(X, source.y, t, source.w) for t in TAUS])


def big_enough(table, stream):
    """Enough healthy people in every cycle, and in every age group of every cycle."""
    source, parts, _ = STREAMS[stream]
    p = [People(table, c, "healthy") for c in [source] + [c for c, _ in parts]]
    return min(len(x.y) for x in p) >= MIN_PEOPLE, min(g.sum() for x in p for g in x.groups[1:]) >= MIN_AGE_GROUP


class Tally:
    def __init__(self):
        self.rate, self.by_age, self.ill, self.n = [], 0, 0, 0

    def add(self, well, ill):
        self.rate.append(well[0].copy()); self.by_age = self.by_age + well[1:]; self.n += 1
        if ill is not None:
            self.ill = self.ill + ill

    def result(self, ill_share=None):
        rate = np.array(self.rate)
        by_age = self.by_age / self.n
        out = dict(average=rate.mean(0), distance=np.abs(rate - .05).mean(0),
                   doubled=(rate > learn.TOO_HIGH).mean(0), band=np.quantile(rate, [.05, .95], axis=0),
                   by_age=by_age, age_gap=np.abs(by_age - .05).mean(0))
        if ill_share is not None:
            ill = self.ill / self.n
            out.update(unwell_flagged=ill[0], unwell_by_age=ill[1:],
                       unwell_beyond_healthy=np.nansum(ill_share[:, None] * (ill[1:] - by_age), axis=0))
        return out


def run(table, stream, reps=REPS, reps_refit=None, seed=SEED, rules=RULES, refit_rules=REFIT_RULES):
    """Returns {(kind of limits, rule): results by position}, or None if there are too few healthy people.
    ('refit', rule) and ('age_grid', rule) use the first reps_refit streams, at the sample counts in 'grid'."""
    if not big_enough(table, stream)[0]:
        return None
    reps_refit = REPS_REFIT.get(stream, 0) if reps_refit is None else reps_refit
    source, parts, share = STREAMS[stream]
    src = People(table, source, "healthy")
    well = [People(table, c, "healthy") for c, _ in parts]
    follow = bool(share) or stream == "healthy"            # to compare learning with and without contamination
    ill = [People(table, c, "unhealthy") for c, _ in parts] if follow else None
    size = [n for _, n in parts]
    n = sum(size)
    state = np.append(np.repeat(range(len(size)), size), len(size) - 1)     # state of the next person
    grid = np.unique(np.concatenate([[learn.MIN_N], np.arange(30, n + 1, 10)]))
    start = {k: starting_limits(src, k) for k in ("sex", "age")}
    looks = {k: ([p.against(start[k]) for p in well], [p.against(start[k]) for p in ill] if follow else None) for k in start}
    G, rng, tally = learn.design_age(AGES), np.random.default_rng(seed), {}

    def rates(dists, states, c):
        out = np.empty((4, len(c)))
        for i, d in enumerate(dists):
            out[:, states == i] = d(c[states == i])
        return out

    for rep in range(reps):
        y, age = (np.concatenate(x) for x in zip(*[p.draw(rng, m) for p, m in zip(well, size)]))
        if share:
            sick = rng.random(n) < share
            y2, age2 = (np.concatenate(x) for x in zip(*[p.draw(rng, m) for p, m in zip(ill, size)]))
            y, age = np.where(sick, y2, y), np.where(sick, age2, age)
        v, i = rng.random(n), age - AGES[0]
        for kind, (L, U) in start.items():
            lo, hi = np.round(y - L[i], DECIMALS), np.round(y - U[i], DECIMALS)
            score = np.round((y - L[i]) / (U[i] - L[i]), DECIMALS) if kind == "age" else y
            for rule, kw in {**rules, **(SAMPLE_QUANTILES if kind == "sex" else {})}.items():
                c, _, first = learn.run_stream(lo, hi, score, v, start=(0.0, 0.0), **kw)
                a, b = looks[kind]
                tally.setdefault((kind, rule), Tally()).add(rates(a, state, c), rates(b, state, c) if follow else None)
                if kind == "age" and rule in refit_rules and rep < reps_refit:
                    tally.setdefault(("age_grid", rule), Tally()).add(
                        rates(a, state[grid], c[grid]), rates(b, state[grid], c[grid]) if follow else None)
                    X = learn.design_age(age)
                    fits = [np.array([G @ learn.quantile_regression(X[first[t]:t], y[first[t]:t], q) for q in TAUS]) for t in grid]
                    f = lambda who: np.stack([who[state[t]].outside_fit(x) for t, x in zip(grid, fits)], axis=1)
                    tally.setdefault(("refit", rule), Tally()).add(f(well), f(ill) if follow else None)
    out = {k: t.result(ill[0].share if follow else None) for k, t in tally.items()}
    out["grid"] = grid
    if follow:             # limits taken from the true distribution of healthy people in the same cycle
        for kind in start:
            right = starting_limits(well[0], kind)
            out["correct", kind] = dict(healthy=well[0].outside_fit(right), unwell=ill[0].outside_fit(right))
    return out
