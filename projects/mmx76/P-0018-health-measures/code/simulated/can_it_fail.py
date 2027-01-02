"""Can each prediction come out either way? The deaths here are invented.

Run: python3 simulated/can_it_fail.py DATA_FOLDER SCENARIO [WORLDS]

The measures are those of real NHANES people, so that they are as skewed, as correlated and as often missing as in the
real analysis. Who dies is made up from the formula below. No real death is read.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from compare import *
from model import LARGE, SMALL, people_for
from survey import people

# how much each invented risk score matters, per SD, on the log-odds scale: questions, blood, exam
SCENARIOS = {"questions_most_blood_adds": (0.7, 0.5, 0.2), "questions_and_blood_equal": (0.6, 0.6, 0.2),
             "blood_most": (0.4, 0.8, 0.2), "blood_adds_little": (0.7, 0.15, 0.2), "nothing_adds": (0, 0, 0),
             "exam_strong": (0.5, 0.4, 0.5)}
# made-up weights within each score, per unit for the questions and per SD for the rest
SCORE = {"questions": dict(health=.35, smokes=.8, smoked=.25, diabetes=.4, heart_failure=.7, heart_disease=.3, stroke=.4,
                           lung_disease=.4, cancer=.3, high_pressure=.1, kidney_disease=.4, hospital=.3, work_limit=.3,
                           walking=.25, memory=.2, said_bmi_sq=.002,
                           weight_change=-1.5),
         "blood": dict(albumin=-.25, alk_phosphatase=.15, ast=.1, alt=-.1, ggt=.15, urea=.1, creatinine=.15, hba1c=.15,
                       uric_acid=.05, sodium=-.05, cholesterol=-.05, hdl=-.05, crp=.15, white_cells=.15, lymphocytes=-.1,
                       hemoglobin=-.1, cell_volume=.1, red_cell_width=.3),
         "exam": dict(bmi=-.1, bmi_sq=.1, waist=.2, arm=-.25, systolic=.1, diastolic=-.05, pulse=.2)}
Q, E, B = "questions", "exam", "blood"


def design(budget, *kinds):
    return kinds, people_for(budget, kinds)


PAIRS = [("H1 questions or exam", design(LARGE, Q), design(LARGE, E)),
         ("H1 questions or blood", design(LARGE, Q), design(LARGE, B)),
         ("H2 questions, small study", design(SMALL, Q), design(SMALL)),
         ("H3 blood after questions", design(LARGE, Q, B), design(LARGE, Q)),
         ("H3 blood or exam after questions", design(LARGE, Q, B), design(LARGE, Q, E)),
         ("blood after questions, small study", design(SMALL, Q, B), design(SMALL, Q))]


def chances(d, strength):
    """Everyone's invented log-odds of dying within ten years; 13% die overall."""
    eta = 0.085 * (d.age - 58) + 0.4 * d.male - .08 * d.education.fillna(3) - .12 * d.income.fillna(2.7) - .25 * d.partner.fillna(.66)
    for (kind, parts), s in zip(((k, SCORE[k]) for k in (Q, B, E)), strength):
        x = d[list(parts)].fillna(d[list(parts)].mean())
        if kind != Q:
            x = x / x.std()
        z = x @ pd.Series(parts)
        eta = eta + s * (z - z.mean()) / z.std()
    low, high = -10.0, 5.0
    for _ in range(50):
        mid = (low + high) / 2
        low, high = (mid, high) if np.average(1 / (1 + np.exp(-(mid + eta))), weights=d.weight) < 0.13 else (low, mid)
    return (low + eta).to_numpy()


def new_survey(d, rng):
    """Another survey like this one: sampling units drawn again, invented deaths that run a little together."""
    parts, unit = [], 0
    for (year, stratum), g in d.groupby(["year", "stratum"]):
        units = g.psu.unique()
        for u in rng.choice(units, len(units)):
            unit += 1
            parts.append(g[g.psu == u].assign(psu=unit, shift=rng.normal(0, 0.15)))
    d = pd.concat(parts, ignore_index=True)
    return d.assign(died10=(rng.random(len(d)) < 1 / (1 + np.exp(-(d.eta + d["shift"])))).astype(float))


def world(job):
    early, late, seed = job
    rng = np.random.default_rng([18, seed])
    a, b = Table(new_survey(early, rng), "died10"), Table(new_survey(late, rng), "died10")
    small = [p for p in PAIRS if "small" in p[0]]            # small studies vary more, so more of them are drawn
    return pd.concat([comparisons(a, b, small, seed, draws=300, resamples=40, inner=8, workers=1),
                      comparisons(a, b, [p for p in PAIRS if p not in small], seed, draws=50, resamples=30, inner=4, workers=1)
                      ]).assign(world=seed)


def truth(job):
    """Studies drawn from the whole survey with new deaths each time, tested on everyone's true chance."""
    early, late, seed = job
    rng = np.random.default_rng([19, seed])
    late = late.assign(died10=(rng.random(len(late)) < 1 / (1 + np.exp(-late.eta))).astype(float))
    early = early.assign(died10=(rng.random(len(early)) < 1 / (1 + np.exp(-early.eta))).astype(float))
    a, b = Table(early, "died10"), Table(late, "died10")
    designs = sorted({d for _, x, y in PAIRS for d in (x, y)}, key=str)
    s = np.mean([draw(a, b, designs, rng, a.w, b.w) for _ in range(4)], axis=0)
    return {d: v for d, v in zip(designs, s)}


if __name__ == "__main__":
    folder, name = sys.argv[1:3]
    worlds = int(sys.argv[3]) if len(sys.argv) > 3 else 100
    d = people(folder, range(1999, 2009, 2))
    d["eta"] = np.nan
    for part in (d.year < 2005, d.year >= 2005):
        d.loc[part, "eta"] = chances(d[part], SCENARIOS[name])
    early, late = d[d.year < 2005], d[d.year >= 2005]
    with ProcessPoolExecutor(4) as pool:
        got = pd.concat(pool.map(world, [(early, late, i) for i in range(worlds)]))
        true = pd.DataFrame(list(pool.map(truth, [(early, late, i) for i in range(240)]))).mean().to_dict()
    rows = []
    for pair, a, b in PAIRS:
        g, gap = got[got.comparison == pair], true[a] - true[b]
        rows.append(dict(scenario=name, comparison=pair, first_share=true[a], second_share=true[b],
                         true_difference=gap, average_estimate=g.difference.mean(), half_width=((g.high - g.low) / 2).median(),
                         holds_truth=((g.low <= gap) & (g.high >= gap)).mean(), better=(g.low > 0).mean(),
                         unclear=((g.low <= 0) & (g.high >= 0)).mean(), worse=(g.high < 0).mean()))
    for h in ("H1", "H3"):
        g = got[got.comparison.str.startswith(h)].groupby("world").agg(low=("low", "min"), high=("high", "min"))
        rows.append(dict(scenario=name, comparison=f"{h} verdict", better=(g.low > 0).mean(), worse=(g.high < 0).mean(),
                         unclear=((g.low <= 0) & (g.high >= 0)).mean()))
    out = pd.DataFrame(rows)
    out.to_csv(HERE / f"can_it_fail_{name}.tsv", sep="\t", index=False, float_format="%.4f")
    print(out.round(4).to_string(index=False))
