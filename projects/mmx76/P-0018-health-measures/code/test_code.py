"""Checks on made-up data with known answers. Run: python3 test_code.py     (about a minute)"""
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, roc_auc_score

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "simulated"))
import analyze
import survey
from compare import Table, comparisons, interval
from made_up_files import death_lines, survey_round
from model import *

FAILED = []


def check(what, good):
    print("ok  " if good else "FAIL", what)
    if not good:
        FAILED.append(what)


def close(a, b, by=1e-8):
    return bool(np.all(np.abs(np.asarray(a, float) - np.asarray(b, float)) <= by))


rng = np.random.default_rng(1)

# ---- money ----
check("$100,000 buys 222, 210 and 173 people", [people_for(SMALL, k) for k in ((), ("questions",), ("questions", "blood"))] == [222, 210, 173])

# ---- the model, against two established packages ----
x = rng.normal(size=(400, 6))
y = (rng.random(400) < 1 / (1 + np.exp(-(-1.5 + x[:, 0] - .5 * x[:, 3])))).astype(float)
b = fit(x, y, 6)
check("without shrinkage, the same as statsmodels", close(b, sm.GLM(y, sm.add_constant(x), family=sm.families.Binomial()).fit().params, 1e-4))
for lam in (1.0, 30.0):
    ours = fit(x, y, 0, np.array([lam]))
    theirs = LogisticRegression(alpha=lam, tol=1e-10, max_iter=10_000).fit(x, y)
    check(f"with a penalty of {lam:g}, the same as scikit-learn", close(ours, np.r_[theirs.intercept_, theirs.coef_[0]], 1e-4))
free = fit(np.c_[x[:, :1] * 3, x[:, 1:]], y, 1, np.array([1e7]))
check("measures marked as free are never shrunk", abs(free[1]) > .2 and np.abs(free[2:]).max() < 1e-3)

# ---- scores ----
w, chance = rng.gamma(2, 1, 400), rng.random(400).round(2)
rate = np.average(y, weights=w)
check("share explained", close(share_explained(y, chance, w), 1 - brier_score_loss(y, chance, sample_weight=w) / (rate * (1 - rate))))
check("weighted C statistic, with ties", close(weighted_c(y, chance, w), roc_auc_score(y, chance, sample_weight=w)))

# ---- files to measures ----
raw, truth = {}, []
for year in range(1999, 2015, 2):
    raw[year], t = survey_round(year, 5000, rng)
    truth.append(t)
truth = pd.concat(truth)
people = survey.people(None, raw, read=lambda _, year: raw[year], center=False)
r = raw[1999].set_index(raw[1999].SEQN.astype(int))
m = people[people.year == 1999].set_index("id")
r = r.loc[m.index]
check("examined adults aged 40 to 79 only", people.age.between(40, 79).all() and (r.RIDSTATR == 2).all())
check("5 basics, 18 questions, 8 exam measures, 20 blood tests", [len(set(k) & set(people)) for k in (survey.BASE, survey.QUESTIONS, survey.EXAM, survey.BLOOD)] == [5, 18, 8, 20])
check("four-year weights count twice", close(m.weight, 2 * r.WTMEC4YR) and close(people.weight[people.year == 2005].iloc[0],
      raw[2005].set_index("SEQN").WTMEC2YR[people.id[people.year == 2005].iloc[0]]))
check("smoking", close(m.smokes[r.SMQ040.isin([1, 2])], 1) and close(m.smoked[r.SMQ040 == 3], 1) and close(m.smokes[r.SMQ020 == 2], 0)
      and m.smokes[r.SMQ020 == 9].isna().all())
check("borderline diabetes is no, don't know is missing", close(m.diabetes[r.DIQ010 == 3], 0) and m.diabetes[r.DIQ010 == 9].isna().all())
check("walking: equipment is 4, not asked is 1", close(m.walking[r.PFQ055 == 1], 4)
      and close(m.walking[r.PFQ060B.isna() & (r.PFQ055 != 1)], 1) and m.walking[(r.PFQ060B == 5) & (r.PFQ055 != 1)].isna().all())
check("heart disease from any of three", close(m.heart_disease[(r.MCQ160C == 1) | (r.MCQ160D == 1) | (r.MCQ160E == 1)], 1))
check("creatinine corrections", close(np.exp(m.creatinine.dropna()), (0.147 + 1.013 * r.LBXSCR).dropna(), 1e-6))
check("the first reading is left out", close(m.systolic, r[["BPXSY2", "BPXSY3", "BPXSY4"]].mean(axis=1), 1e-6))
check("refused weight is missing", m.said_bmi[r.WHD020 == 7777].isna().all())
check("C-reactive protein is missing from 2011", people.crp[people.year >= 2011].isna().all())

centered = survey.from_round_average(people)
one = people[people.year == 2005].dropna(subset=["albumin"])
check("blood tests measured from their round's average", close(centered.albumin[one.index], one.albumin - np.average(one.albumin, weights=one.weight))
      and centered.crp[people.year >= 2011].isna().all() and close(centered.pulse.dropna(), people.pulse.dropna()))

# ---- death records ----
with tempfile.TemporaryDirectory() as tmp:
    f = Path(tmp) / survey.death_file(1999)
    f.write_text(death_lines([1, 2, 3, 4, 5, 60000, 7], [1, 1, 1, 3, 1, 1, 1], [1, 1, 0, 0, 1, 1, 1], [1, 10, 0, 0, 5, 2, 1], [120, 121, 240, 0, 40, 60, None]))
    dead = survey.deaths(tmp, [1999]).set_index("id")
check("people without an exam date don't stop the run", dead.loc[7].isna().all() and len(survey.link(pd.DataFrame({"id": [1, 2]}), dead.reset_index())) == 2)
try:
    survey.link(pd.DataFrame({"id": [1, 7]}), dead.reset_index())
    check("an examined person without follow-up stops it", False)
except ValueError:
    check("an examined person without follow-up stops it", True)
dead = dead.drop(index=7)
check("deaths within ten and five years", dead.died10.to_dict() == {1: 1, 2: 0, 3: 0, 5: 1, 60000: 1} and dead.died5.to_dict() == {1: 0, 2: 0, 3: 0, 5: 1, 60000: 1})
check("heart disease or stroke", dead.heart10.to_dict() == {1: 1, 2: 0, 3: 0, 5: 1, 60000: 0})

# ---- the resampled surveys, against the textbook formula for a weighted average ----
raw_blood, people = people, centered.merge(truth[["id", "sick", "blood"]], on="id")
some = people[people.year == 2005].reset_index(drop=True).assign(out=lambda d: (d.sick + .3 * (d.stratum % 3) > 1).astype(float))
t = Table(some, "out")
means = [np.sum(t.resampled(rng) * t.y) for _ in range(3000)]
part = pd.Series(t.w * (t.y - np.sum(t.w * t.y))).groupby(t.unit).sum()
by = part.groupby(t.stratum)
formula = np.sum(by.var(ddof=1) * by.size())
check("spread of resampled surveys", abs(np.std(means) / np.sqrt(formula) - 1) < .06)
check("degrees of freedom are units minus strata", t.freedom() == 15)
low, high = interval(0.0, rng.normal(size=(4000, 1)) * .02 + rng.normal(size=(4000, 20)) * .05, 30)
check("the interval takes out the noise of drawing few studies", abs(high / (2.042 * .02) - 1) < .1)

# ---- the whole analysis, with known answers ----
small = dict(draws=100, resamples=40, inner=5)
for name, q, bl in (("questions only", 1.5, 0), ("blood only", 0, 1.5)):
    eta = -2.3 + .08 * (people.age - 60) + q * people.sick + bl * people.blood
    made = people.assign(died10=(rng.random(len(people)) < 1 / (1 + np.exp(-eta))).astype(float))
    early, late = analyze.split(made, analyze.EARLY, analyze.LATE, "died10")
    got = comparisons(early, late, analyze.TESTS, 5, **small)
    print(got.drop(columns=["first_people", "second_people"]).round(3).to_string(index=False))
    want = ["first is better"] * 3 + ["not first"] * 2 if q else ["not first", "second is better", "not first"] + ["first is better"] * 2
    summary = analyze.verdicts(got).verdict.tolist()
    check(f"predictions when it is {name}", summary[0] == ("supported" if q else "contradicted") and (summary[2] == "supported") == (not q))
    check(f"verdicts when it is {name}", all(w == v or (w == "not first" and v != "first is better") for w, v in zip(want, got.verdict)))

made["heart10"], made["died5"] = made.died10 * (rng.random(len(made)) < .5), made.died10 * (rng.random(len(made)) < .5)
made.loc[made.year >= 2009, ["died10", "heart10"]] = np.nan
analyze.CURVE, analyze.BUDGETS, analyze.BLOOD_PRICES = [60, 330, 1700, 4000], (50_000, LARGE), (0, 100, 1600)
with tempfile.TemporaryDirectory() as tmp:
    results = analyze.run(made, made.assign(**raw_blood.set_index("id").loc[made.id, survey.BLOOD].reset_index(drop=True)), tmp, draws=25, resamples=8, inner=2)
    check("every table is written", len(list(Path(tmp).glob("*.tsv"))) == 16)
check("no gaps in the tables", not any(t.isna().any().any() for t in results.values()))
s = results["blood_price"]
check("the dearer the blood tests, the smaller their gain", s.difference.iloc[3:].is_monotonic_decreasing)
sys.exit(f"{len(FAILED)} failed: {FAILED}" if FAILED else 0)
