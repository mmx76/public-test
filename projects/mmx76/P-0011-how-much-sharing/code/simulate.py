"""Made-up questions only: do the intervals and verdicts behave? Written by AI (Claude)."""
import sys
from multiprocessing import Pool
import numpy as np
import sharing as s


def made_up(rng, power, labs=55, spread=.0):
    """One question: `labs` labs with about 100 people each. power: the chance that a typical lab finds the effect.
    spread: how much the real effect differs between labs, as a share of the effect."""
    n = np.round(np.clip(rng.lognormal(np.log(100), .5, labs), 30, 800))
    se = 2 / np.sqrt(n)
    d = (s.sh.CRIT + s.sh.Z(power)) * .2
    return d * (1 + spread * rng.standard_normal(labs)) + se * rng.standard_normal(labs), se, n


WORLDS = {"weak (10% to 30%)": (.10, .30), "mixed (10% to 95%)": (.10, .95), "middling (30% to 70%)": (.30, .70),
          "strong (70% to 95%)": (.70, .95)}


def study(job):
    name, spread, seed = job
    rng = np.random.default_rng([7, seed])
    low, high = WORLDS[name]
    rows = [s.one_question(*made_up(rng, p, spread=spread), reps=1000, seed=seed * 100 + i)
            for i, p in enumerate(rng.uniform(low, high, 15))]
    rows = [r["missed"] for r in rows if r["clear"]]
    return name, spread, len(rows), s.verdicts(rows), np.mean(rows, 0)


if __name__ == "__main__":
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    jobs = [(w, t, i) for w in WORLDS for t in (0., .3) for i in range(reps)]
    with Pool() as pool:
        done = pool.map(study, jobs, 8)
    at = [int(np.where(s.LEVELS == x)[0][0]) for x in (0, .1, .25, .5, .75, .9, 1)]
    for w in WORLDS:
        for t in (0., .3):
            r = [x for x in done if x[:2] == (w, t)]
            m = np.mean([x[4] for x in r], 0)
            line = f"{w}, spread {t:.0%}: questions {np.mean([x[2] for x in r]):.1f}; missed at 0,10,25,50,75,90,100%: " + " ".join(f"{m[i]:.0%}" for i in at)
            for h, level in (("H1", s.HALF), ("H2", s.MOST)):
                v = [x[3][h] for x in r]
                target = np.mean([x[1][0] for x in v])
                cover = np.mean([x[1][1] <= target <= x[1][2] for x in v])
                line += f"\n   {h}: extra missed {target:.1%}, " + ", ".join(
                    f"{k} {np.mean([x[0] == k for x in v]):.0%}" for k in ("supported", "inconclusive", "contradicted")) + f", interval covers {cover:.0%}"
            print(line)
