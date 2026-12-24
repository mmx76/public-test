"""Published limits, the updated limit, and the summaries of the plan. Written by AI (Claude).
See ../PREREGISTRATION.md, sections 3 to 6. Nothing here opens a data file.
Usage: python3 limits.py     (prints the tables of sections 4 and 5, which need no data)
"""
import numpy as np
from scipy.stats import beta, binom

TARGET, LEVEL, START = .05, .975, 20       # flag 5% of healthy people; 97.5% intervals for two tests; first update at 20
# published limits: (value, True if a value equal to the limit is flagged)
ALZPATH, LUMIPULSE = (.63, False), (.325, True)
OTHER = {"ALZpath": {"0.40": (.40, False), "0.42": (.42, False), "0.920": (.92, False)}, "Lumipulse": {"0.18": (.18, False), "0.185": (.185, False)}}
# share of cognitively normal people with amyloid by age (Jansen et al. 2015, Table 2)
AMYLOID = np.array([[50, 10.4], [55, 12.9], [60, 15.8], [65, 19.2], [70, 23.1], [75, 27.6], [80, 32.6], [85, 38.0]])


def flagged(y, limit):
    """Which values a published limit flags."""
    value, at = limit
    y = np.asarray(y, float)
    return y >= value if at else y > value


def rank(n):
    """k = min(ceil(0.95 (n + 1)), n), in whole numbers so that rounding can't matter."""
    return min(-(-19 * (n + 1) // 20), n)


def updated(healthy):
    """The updated limit: the k-th smallest local healthy value. Values above it are flagged."""
    y = np.sort(np.asarray(healthy, float))
    return y[rank(len(y)) - 1]


def healthy_limit(age):
    """Published 97.5% upper ALZpath limits in amyloid-negative people: 60 to 69, 70 to 80, over 80."""
    age = np.asarray(age, float)
    return np.select([age < 70, age <= 80], [.36, .51], .93)


def exact(x, n, level=LEVEL):
    """Exact (Clopper-Pearson) interval for a share."""
    a = (1 - level) / 2
    return (0. if x == 0 else float(beta.ppf(a, x, n - x + 1)), 1. if x == n else float(beta.ppf(1 - a, x + 1, n - x)))


def allowance(age):
    """Largest share that a limit working as published would flag in healthy people of these ages:
    everyone with silent amyloid, and 5% of the rest. Outside 50 to 85 the nearest age is used."""
    age = np.asarray(age, float)
    if not np.isfinite(age).all():
        raise ValueError("an age is missing")
    a = np.interp(age, *AMYLOID.T).mean() / 100
    return a + TARGET * (1 - a)


def verdict(x, n, allow):
    """Section 5: what one sample says about its published limit."""
    lo, hi = exact(x, n)
    if hi < TARGET:
        return "flags too few"
    if lo > allow:
        return "flags too many, more than silent amyloid explains"
    if lo > TARGET:
        return "flags more than 5%, which silent amyloid could explain"
    return "no difference from 5% shown"


def orders(healthy, patients, sizes, reps, rng):
    """Updating in random orders. For each number of local people: the limit, and the share flagged among
    healthy people not used yet and among patients. Rows are orders."""
    h, p = np.asarray(healthy, float), np.sort(np.asarray(patients, float))
    out = {n: np.full((reps, 3), np.nan) for n in sizes}
    for r in range(reps):
        z = rng.permutation(h)
        for n in sizes:
            u = updated(z[:n])
            rest = z[n:]
            out[n][r] = u, (rest > u).mean() if len(rest) else np.nan, 1 - np.searchsorted(p, u, "right") / len(p)
    return out


def mixed(healthy, patients, n, share, reps, rng):
    """The same with a share of the n samples from patients nobody recognized, next to n healthy samples in the
    same order. Columns: share of the other patients flagged, learning from the mix and from healthy people only."""
    h, p, m = np.asarray(healthy, float), np.asarray(patients, float), round(n * share)
    out = np.empty((reps, 2))
    for r in range(reps):
        z, q = rng.permutation(h), rng.permutation(p)
        a, b = updated(np.concatenate([z[:n - m], q[:m]])), updated(z[:n])
        out[r] = (q[m:] > a).mean(), (q[m:] > b).mean()
    return out


def cost(healthy, patients, limit, reps, rng):
    """Share of patients flagged by the limit from all local healthy people minus the published one, with a 95%
    interval from resampling healthy people and patients."""
    h, p = np.asarray(healthy, float), np.asarray(patients, float)
    d = lambda h, p: (p > updated(h)).mean() - flagged(p, limit).mean()
    b = [d(rng.choice(h, len(h)), rng.choice(p, len(p))) for _ in range(reps)]
    return d(h, p), *np.quantile(b, [.025, .975])


def region(n):
    """Counts at which the interval lies wholly below or wholly above 5%."""
    low = [x for x in range(n + 1) if exact(x, n)[1] < TARGET]
    return (low[-1] if low else None), next(x for x in range(n + 1) if exact(x, n)[0] > TARGET)


def chance(n, p):
    """Chance that a sample of n shows a true share p to be different from 5%, on the right side."""
    low, high = region(n)
    return (0. if low is None else float(binom.cdf(low, n, p))) if p < TARGET else float(binom.sf(high - 1, n, p))


if __name__ == "__main__":
    print("local people, average share flagged, range for 90% of labs, labs above 10%")
    for n in (20, 39, 49, 99, 194, 394):
        c = n + 1 - rank(n); b = beta(c, n + 1 - c)
        print(f"{n:5d} {100 * c / (n + 1):5.1f}  {100 * b.ppf(.05):4.1f} to {100 * b.ppf(.95):4.1f}  {100 * b.sf(.1):4.0f}")
    for name, n in (("ESTHER", 394), ("Latin America", 194), ("Rio", 49)):
        print(name, "low at", region(n)[0], "high at", region(n)[1],
              "wrong", round(100 * (chance(n, .05) + (binom.cdf(region(n)[0], n, .05) if region(n)[0] is not None else 0)), 1),
              {f"{100 * p:g}%": round(100 * chance(n, p)) for p in (.01, .02, .03, .08, .10, .15, .20)})
