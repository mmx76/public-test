"""Made-up surveys shaped like NHANES, to see how sure the study could be. No real data. About 2 minutes on 4 cores."""
from concurrent.futures import ProcessPoolExecutor
import sys
import numpy as np
from analyse import analyse, one_estimate


def table(rng, n=(1800, 3600), share=.08, shift=1.5, misses=.4, jump=.3, strata=15):
    """n: people in the earlier and later period. shift: how far the disease moves the measure, in SD.
    misses: share of sick people the follow-up test misses, all of them among the milder ones.
    jump: how far the measure moves for everyone between the periods, in SD."""
    parts = []
    for p, m in enumerate(n):
        cycles = 1 if p == 0 else 2
        stratum = rng.integers(0, strata * cycles, m) + 1000 * p
        psu = rng.integers(0, 2, m)
        cluster = rng.normal(0, .08, (strata * cycles + 1000 * 2, 2))[stratum, psu]
        sick = rng.random(m) < share
        severity = rng.normal(size=m)
        value = rng.normal(size=m) + cluster + jump * p + sick * (shift + .5 * severity)
        found = sick & (severity > np.quantile(severity, misses))
        parts.append(dict(value=value, sick=sick, found=found, weight=rng.lognormal(0, .5, m), stratum=stratum, psu=psu,
                          period=np.full(m, p)))
    return {k: np.concatenate([q[k] for q in parts]) for k in parts[0]}


CASES = {"diabetes-like, follow-up misses 40%": dict(share=.056, shift=2.0, misses=.4),
         "diabetes-like, follow-up misses 60%": dict(share=.056, shift=2.0, misses=.6),
         "diabetes-like, first test weaker": dict(share=.056, shift=1.5, misses=.4),
         "iron-like, first test strong": dict(share=.13, shift=1.5, misses=0., n=(1300, 2600)),
         "iron-like, first test weak": dict(share=.13, shift=0.8, misses=0., n=(1300, 2600))}


def job(a):
    name, seed = a
    r = analyse(table(np.random.default_rng(seed), **CASES[name]), seed, draws=100, streams=50)
    return name, r["loss"], r["recovery"], r["H1"], r["H2"]


if __name__ == "__main__":
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 24
    with ProcessPoolExecutor(4) as pool:
        res = list(pool.map(job, [(n, 100 * i + s) for i, n in enumerate(CASES) for s in range(reps)]))
    print("case\ttrue loss\ttrue recovery\twidth of loss interval\twidth of recovery interval\thealthy flagged, truth / everyone / follow-up\tH1 supported\tH2 supported\tH2 contradicted\tH2 untestable")
    for i, n in enumerate(CASES):
        big = table(np.random.default_rng(9000 + i), **{**CASES[n], "n": (200000, 200000)})
        e = one_estimate(big, big["weight"], np.random.default_rng(1), 1000)
        t, a, f = (e[r, 1000]["sick"] for r in ("truth", "everyone", "follow-up"))
        well = " / ".join(f"{100 * e[r, 1000]['well']:.1f}%" for r in ("truth", "everyone", "follow-up"))
        mine = [x for x in res if x[0] == n]
        w = lambda j: np.nanmedian([x[j][2] - x[j][1] for x in mine])
        rate = lambda j, v: np.mean([x[j] == v for x in mine])
        print(f"{n}\t{1-a/t:.2f}\t{(f-a)/(t-a):.2f}\t{w(1):.2f}\t{w(2):.2f}\t{well}\t{rate(3,'supported'):.2f}\t{rate(4,'supported'):.2f}\t{rate(4,'contradicted'):.2f}\t{rate(4,'untestable'):.2f}")
