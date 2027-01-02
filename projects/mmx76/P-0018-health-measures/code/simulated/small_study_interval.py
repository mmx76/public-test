"""Does the interval for H2 hold the truth as often as it should? Invented deaths, as in can_it_fail.py.

Run: python3 simulated/small_study_interval.py DATA_FOLDER     (about 15 minutes on four cores)
can_it_fail.py takes shortcuts to save time, and small studies vary the most, so H2 is checked here with more studies.
"""
import sys

from can_it_fail import *

ONLY = [p for p in PAIRS if p[0].startswith("H2")]
SCENARIO, TRUE = "blood_adds_little", 0.0393                 # the true difference, from can_it_fail_blood_adds_little.tsv


def one(job):
    early, late, seed = job
    rng = np.random.default_rng([77, seed])
    return comparisons(Table(new_survey(early, rng), "died10"), Table(new_survey(late, rng), "died10"), ONLY, seed,
                       draws=400, resamples=100, inner=40, workers=1)


if __name__ == "__main__":
    d = people(sys.argv[1], range(1999, 2009, 2))
    d["eta"] = np.nan
    for part in (d.year < 2005, d.year >= 2005):
        d.loc[part, "eta"] = chances(d[part], SCENARIOS[SCENARIO])
    jobs = [(d[d.year < 2005], d[d.year >= 2005], i) for i in range(100)]
    with ProcessPoolExecutor(4) as pool:
        got = pd.concat(pool.map(one, jobs))
    pd.DataFrame([dict(scenario=SCENARIO, surveys=len(got), true_difference=TRUE, average_estimate=got.difference.mean(),
                       half_width=((got.high - got.low) / 2).median(),
                       holds_truth=((got.low <= TRUE) & (got.high >= TRUE)).mean())]
                 ).to_csv(HERE / "small_study_interval.tsv", sep="\t", index=False, float_format="%.4f")
