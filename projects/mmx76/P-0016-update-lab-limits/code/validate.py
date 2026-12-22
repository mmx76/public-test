"""The two checks that run before any other result (section 10). Written by AI (Claude).

1. Healthy stream without age and sex: the rate after n samples against its Beta(2c, n + 1 - 2c) distribution.
2. The monitor's average wait for a false alarm, and the chance of one within t samples, against A = 1,000.
    python3 validate.py --plan-merged --out <folder outside the repository>
"""
import argparse, json, os, sys
from bisect import insort
from multiprocessing import Pool
import numpy as np
from scipy.stats import beta, kstest
import learn, simulate as sim
from truth import Normal

NS, STREAMS_RATE, STREAMS_WAIT, LONGEST = (20, 28, 39, 40, 60, 79, 80, 100, 200, 500, 1000), 10_000, 4_000, 20_000


def rates(a):
    seed, reps = a
    rng, truth, out = np.random.default_rng(seed), Normal(), []
    for _ in range(reps):
        y = rng.standard_normal(1000)
        out.append([[sum(truth.outside(learn.run_stream(y, y, y, y, "all", truth.start, how=h)[0][list(NS)]))
                     for h in ("conformal", "refit")]])
    return np.array(out)[:, 0]


def waits(a):
    """Samples until the first alarm while nothing changes, or LONGEST if there is none by then."""
    seed, reps = a
    rng, out = np.random.default_rng(seed), []
    for _ in range(reps):
        y, v = rng.standard_normal(LONGEST), rng.random(LONGEST)
        mon, kept = learn.Monitor(), []
        for t in range(LONGEST):
            if mon.add(learn.rank_u(y[t], kept, v[t])):
                break
            insort(kept, y[t])
        out.append(t + 1)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan-merged", action="store_true"); ap.add_argument("--out", required=True)
    a = ap.parse_args()
    if not a.plan_merged:
        sys.exit("This runs the study. Merge the pre-registration first, then pass --plan-merged.")
    os.makedirs(a.out, exist_ok=True)
    seeds = np.random.SeedSequence([sim.SEED, 777]).spawn(200)
    with Pool() as pool:
        r = np.concatenate(pool.map(rates, [(s, STREAMS_RATE // 100) for s in seeds[:100]], chunksize=1))
        w = np.concatenate(pool.map(waits, [(s, STREAMS_WAIT // 100) for s in seeds[100:]], chunksize=1))
    table = []
    for h, how in enumerate(("conformal", "refit")):
        for j, n in enumerate(NS):
            c = n + 1 - learn.RANK[how](n)
            d, x = beta(2 * c, n + 1 - 2 * c), r[:, h, j]
            table.append(dict(method=how, n=n, average=x.mean(), se=x.std() / len(x) ** .5, theory=d.mean(),
                              q05=np.quantile(x, .05), theory_q05=d.ppf(.05), q95=np.quantile(x, .95),
                              theory_q95=d.ppf(.95), ks_p=kstest(x, d.cdf).pvalue))
    wait = dict(streams=len(w), stopped_at=LONGEST, mean_wait_at_least=float(w.mean()), median=float(np.median(w)),
                no_alarm=float(np.mean(w == LONGEST)),
                within={t: float(np.mean(w <= t)) for t in (100, 200, 500, 1000)})
    json.dump(dict(rates=table, wait=wait), open(os.path.join(a.out, "validate.json"), "w"), indent=1, default=float)
    for x in table:
        print({k: v if isinstance(v, str) else round(float(v), 4) for k, v in x.items()})
    print(wait)


if __name__ == "__main__":
    main()
