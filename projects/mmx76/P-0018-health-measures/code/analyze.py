"""The registered analysis, from the downloaded files to summary tables.

Run: python3 analyze.py DATA_FOLDER RESULTS_FOLDER     (OPENBLAS_NUM_THREADS=1 keeps the four workers out of each other's way)
Section numbers are the plan's. Nothing with a row per person is written.
"""
import sys
from itertools import combinations, product
from pathlib import Path

import numpy as np
import pandas as pd

import compare
from compare import COLUMNS, Table, comparisons
from model import LARGE, PERSON, PRICE, SMALL, people_for, study, weighted_c
from survey import BASE, BLOOD, EXAM, NOT_SHRUNK, QUESTIONS, deaths, link, people

SEED = 1801
EARLY, LATE, LATER = (1999, 2001, 2003), (2005, 2007), (2009, 2011, 2013)
Q, E, B = "questions", "exam", "blood"
SETS = [c for r in range(4) for c in combinations((Q, E, B), r)]
CURVE = [60, 80, 100, 150, 220, 330, 500, 750, 1100, 1700, 2500, 4000]
BUDGETS = (50_000, SMALL, 200_000, 400_000, 700_000, LARGE)
RANGE = {"person": (100, PERSON, 1000), Q: (10, 25, 50), E: (25, 50, 100), B: (50, 100, 200)}


def design(budget, *kinds, **price):
    return kinds, people_for(budget, kinds, price=PRICE | price)


TESTS = [("H1: questions or exam, $1,000,000", design(LARGE, Q), design(LARGE, E)),
         ("H1: questions or blood, $1,000,000", design(LARGE, Q), design(LARGE, B)),
         ("H2: questions or basics, $100,000", design(SMALL, Q), design(SMALL)),
         ("H3: questions and blood, or questions, $1,000,000", design(LARGE, Q, B), design(LARGE, Q)),
         ("H3: questions and blood, or questions and exam, $1,000,000", design(LARGE, Q, B), design(LARGE, Q, E))]
ESTIMATES = [("questions or exam, $100,000", design(SMALL, Q), design(SMALL, E)),
             ("questions or blood, $100,000", design(SMALL, Q), design(SMALL, B)),
             ("questions or basics, $1,000,000", design(LARGE, Q), design(LARGE)),
             ("questions and blood, or questions, $100,000", design(SMALL, Q, B), design(SMALL, Q)),
             ("questions and blood, or questions and exam, $100,000", design(SMALL, Q, B), design(SMALL, Q, E))]
ESTIMATES += [(f"{what}, ${b:,}", design(b, *first), design(b, *second)) for b in (SMALL, LARGE) for what, first, second in
              [("exam or basics", (E,), ()), ("blood or basics", (B,), ()), ("questions and exam, or questions", (Q, E), (Q,)),
               ("everything, or questions", (Q, E, B), (Q,)), ("everything, or questions and blood", (Q, E, B), (Q, B))]]
BLOOD_PRICES = (0, 50, 100, 200, 400, 800, 1600)


def label(kinds):
    return " + ".join(("basics",) + kinds)


def split(d, early, late, outcome, columns=COLUMNS):
    return tuple(Table(d[d.year.isin(y)].reset_index(drop=True), outcome, columns) for y in (early, late))


def counts(d):
    rows = []
    for name, years in (("built on", EARLY), ("tested on", LATE), ("later check", LATER)):
        for outcome in ("died10", "heart10", "died5"):
            g = d[d.year.isin(years)].dropna(subset=[outcome])
            if len(g):
                rows.append(dict(people_are=name, outcome=outcome, people=len(g), events=int(g[outcome].sum()),
                                 weighted_rate=np.average(g[outcome], weights=g.weight)))
    return pd.DataFrame(rows)


def designs(early, late, draws):
    """Section 5: every combination at both budgets, with the C statistic beside the share explained."""
    todo = [design(b, *s) for b in (SMALL, LARGE) for s in SETS]
    shares = compare.run_draws(early, late, todo, SEED, draws)
    rng, rows = np.random.default_rng([SEED, 3]), []
    for i, (kinds, n) in enumerate(todo):
        cols, c = early.pick(kinds), []
        for _ in range(max(draws // 5, 1)):
            j = rng.choice(len(early.y), n, p=early.w)
            c.append(weighted_c(late.y, study(early.x[np.ix_(j, cols)], early.y[j], late.x[:, cols], NOT_SHRUNK), late.w))
        rows.append(dict(budget=SMALL if i < len(SETS) else LARGE, design=label(kinds), people=n, measures=len(cols),
                         share_explained=shares[:, i].mean(), low_study=np.quantile(shares[:, i], .025),
                         high_study=np.quantile(shares[:, i], .975), c_statistic=np.mean(c)))
    return pd.DataFrame(rows)


def curves(early, late, draws):
    """Share explained by the number of people, for every combination."""
    todo = [(s, n) for s in SETS for n in CURVE]
    shares = compare.run_draws(early, late, todo, SEED + 1, draws).mean(axis=0)
    return pd.DataFrame([dict(design=label(s), people=n, share_explained=v) for (s, n), v in zip(todo, shares)])


def read_curve(table, kinds, n):
    """Between two points of the curve, the share runs straight in one over the number of people. Beyond its end
    (4,000 people) the last value is used."""
    t = table[table.design == label(kinds)]
    return np.interp(-1 / n, -1 / t.people, t.share_explained)


def by_price(table):
    """The best combination for every set of prices, and which way the main comparisons point."""
    rows = []
    for budget in (SMALL, LARGE):
        for person, q, e, b in product(*RANGE.values()):
            price = {Q: q, E: e, B: b}
            n = {s: people_for(budget, s, person, price) for s in SETS}
            v = {s: read_curve(table, s, n[s]) for s in SETS}
            rows.append(dict(budget=budget, person=person, questions=q, exam=e, blood=b, best=label(max(v, key=v.get)),
                             questions_minus_exam=v[(Q,)] - v[(E,)], questions_minus_blood=v[(Q,)] - v[(B,)],
                             questions_minus_basics=v[(Q,)] - v[()], blood_after_questions=v[(Q, B)] - v[(Q,)],
                             exam_after_questions=v[(Q, E)] - v[(Q,)]))
    return pd.DataFrame(rows)


def verdicts(tests):
    """One verdict per prediction. With two comparisons, both must hold, and one failure is enough to contradict it."""
    rows = []
    for h, g in tests.groupby(tests.comparison.str[:2]):
        rows.append(dict(prediction=h, verdict="supported" if (g.low > 0).all() else "contradicted" if (g.high < 0).any() else "unclear"))
    return pd.DataFrame(rows)


def with_squares(d):
    """Every exam and blood number also enters as a square, measured from the average of the earlier rounds."""
    d, extra = d.copy(), {}
    early = d[d.year.isin(EARLY)]
    for kind, names in ((E, [c for c in EXAM if c not in ("bmi", "bmi_sq")]), (B, BLOOD)):
        extra[kind] = [f"{c}_sq" for c in names]
        for c in names:
            d[f"{c}_sq"] = (d[c] - np.average(early[c].dropna(), weights=early.weight[early[c].notna()])) ** 2
    return d, {Q: QUESTIONS, E: EXAM + extra[E], B: BLOOD + extra[B]}


def run(d, raw_blood, out, draws=compare.DRAWS, resamples=compare.RESAMPLES, inner=compare.INNER):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    size = dict(draws=draws, resamples=resamples, inner=inner)
    results = {"counts": counts(d)}

    def save(name, table):
        results[name] = table
        table.to_csv(out / f"{name}.tsv", sep="\t", index=False, float_format="%.6g")
        print(f"\n{name}\n{table.head(40).round(4).to_string(index=False)}", flush=True)
    save("counts", results["counts"])
    early, late = split(d, EARLY, LATE, "died10")
    save("tests", comparisons(early, late, TESTS, SEED, **size))                                      # section 6
    save("verdicts", verdicts(results["tests"]))
    save("designs", designs(early, late, draws))                                                      # section 8, item 1
    save("estimates", comparisons(early, late, ESTIMATES, SEED, **size))
    save("curves", curves(early, late, max(draws // 4, 25)))                                          # item 2
    save("prices", by_price(results["curves"]))
    save("by_budget", comparisons(early, late, [
        (f"{what}, ${b:,}", design(b, *first), design(b, *second)) for what, first, second in
        (("questions or basics", (Q,), ()), ("exam or basics", (E,), ()), ("blood or basics", (B,), ()),
         ("questions and exam, or questions", (Q, E), (Q,)), ("questions and blood, or questions", (Q, B), (Q,)))
        for b in BUDGETS], SEED, **size))
    save("blood_price", comparisons(early, late, [
        (f"questions and blood at ${p}, or questions, ${b:,}", design(b, Q, B, **{B: p}), design(b, Q))
        for b in (SMALL, LARGE) for p in BLOOD_PRICES], SEED, **size))
    save("heart", comparisons(*split(d, EARLY, LATE, "heart10"), TESTS, SEED, **size))                # item 3
    no_crp = COLUMNS | {B: [c for c in BLOOD if c != "crp"]}
    save("later_years", comparisons(*split(d, EARLY, LATER, "died5", no_crp), TESTS, SEED, **size))   # item 4
    save("complete_people", comparisons(*split(d.dropna(subset=BASE + QUESTIONS + EXAM + BLOOD), EARLY, LATE, "died10"),
                                        TESTS, SEED, **size))                                         # item 5
    hard = {Q: 50, E: 25, B: 50}                                                                      # the worst prices for questions
    save("prices_against_questions", comparisons(early, late, [
        (name, (a, people_for(b1, a, price=hard)), (b, people_for(b1, b, price=hard)))
        for (name, (a, _), (b, _)), b1 in zip(TESTS, (LARGE, LARGE, SMALL, LARGE, LARGE))], SEED, **size))
    save("blood_as_measured", comparisons(*split(raw_blood, EARLY, LATE, "died10"), TESTS, SEED, **size))
    no_walking = COLUMNS | {Q: [c for c in QUESTIONS if c != "walking"]}
    save("without_walking", comparisons(*split(d, EARLY, LATE, "died10", no_walking), TESTS, SEED, **size))
    squared, columns = with_squares(d)
    save("squares", comparisons(*split(squared, EARLY, LATE, "died10", columns), TESTS, SEED, **size))
    return results


if __name__ == "__main__":
    pd.set_option("display.width", 220, "display.max_columns", 30)
    folder, out = sys.argv[1:3]
    years = EARLY + LATE + LATER
    dead, tables = deaths(folder, years), []
    for center in (True, False):
        asked = people(folder, years, center=center)
        d = link(asked, dead)
        d.loc[d.year.isin(LATER), ["died10", "heart10"]] = np.nan                                      # not yet followed for ten years
        tables.append(d)
    Path(out).mkdir(parents=True, exist_ok=True)
    pd.DataFrame({"examined": asked.groupby("year").size(), "matched": d.groupby("year").size()}
                 ).to_csv(Path(out) / "matched.tsv", sep="\t")
    run(*tables, out)
