"""Decision rules for H1 to H6 (section 8). Written by AI (Claude)."""
import numpy as np
from scipy.stats import wilcoxon
from learn import TOO_HIGH
from simulate import close_from

SEED = 20261223


def h1(refit_average, conformal_average, grid):
    """One population. Averages on the same grid of sample counts. Never getting close counts as more than the last."""
    n = []
    for avg in (refit_average, conformal_average):
        i = close_from(avg)
        n.append(np.inf if i is None else grid[i])
    return n[0] >= 2 * n[1] and np.isfinite(n[1]), n


def h1_verdict(holds):
    """holds: {'normal': bool, 'skewed': bool}"""
    v = list(holds.values())
    return "supported" if all(v) else "contradicted" if not any(v) else "inconclusive"


def paired(diff):
    """One value per analyte, negative when the prediction holds. One-sided signed-rank test, zeros dropped."""
    d = np.asarray(diff, float)
    rng = np.random.default_rng(SEED)
    boot = np.median(rng.choice(d, (10_000, len(d))), axis=1)
    p = 1.0 if np.all(d == 0) else float(wilcoxon(d, alternative="less", zero_method="wilcox").pvalue)
    return dict(median=float(np.median(d)), interval=tuple(np.quantile(boot, [.025, .975])), p=p,
                supported=p < .05, analytes=len(d), zeros=int((d == 0).sum()))


def share_above(average, before, cutoff=TOO_HIGH):
    """Share of the samples after a change at which the average rate is above the cutoff."""
    return float(np.mean(np.asarray(average)[before:-1] > cutoff))


def moved_by_change(curves, changes):
    """Analytes whose average rate (over sexes) is too high for the first person after any of the changes."""
    return [a for a, x in curves.items() if any(np.mean([c[t] for c in x]) > TOO_HIGH for t in changes)]


def h2(restart, everything, changes):
    """restart, everything: {analyte: [average-rate curve for each sex]}; changes: samples before each change.
    Untestable if the changes moved fewer than 5 analytes."""
    moved = moved_by_change(everything, changes)
    f = lambda x: np.mean([share_above(c, changes[0]) for c in x])
    out = paired([f(restart[a]) - f(everything[a]) for a in everything])
    return dict(out, moved=len(moved), testable=len(moved) >= 5)


def h3(restart, window):
    """restart, window: {analyte: [distance-from-5% curve for each sex]}, healthy stream, after samples 401 to 500."""
    f = lambda x: np.mean([np.mean(c[401:501]) for c in x])
    return paired([f(restart[a]) - f(window[a]) for a in restart])


def h4(contaminated, healthy):
    """Each: {analyte: [curve of unhealthy people flagged for each sex]}, all samples kept, after 500 samples."""
    f = lambda x: np.mean([c[500] for c in x])
    return paired([f(contaminated[a]) - f(healthy[a]) for a in contaminated])


def h1_nhanes(refit, conformal, grid):
    """Each: {analyte: [average-rate curve on the grid for each sex]}, healthy stream, all samples kept, limits with
    age. Sample counts needed to get close; never getting there counts as one step past the last grid point."""
    late = 2 * grid[-1] - grid[-2]
    need = lambda c: late if close_from(c) is None else grid[close_from(c)]
    f = lambda x: np.mean([need(c) for c in x])
    return paired([2 * f(conformal[a]) - f(refit[a]) for a in refit])


def h5(with_age, sex_only):
    """Each: {analyte: [age-gap curve for each sex]}, healthy stream, all samples kept, conformal, after 500 samples."""
    f = lambda x: np.mean([c[500] for c in x])
    return paired([f(with_age[a]) - f(sex_only[a]) for a in with_age])


H6_LEVEL, MARGIN, H6A_MIN = {"a": 0.04, "b": 0.04, "c": 0.01}, 0.05, 5


def h6(timeline, stable, contaminated, changes):
    """Updating (conformal, monitored restart) against never updating, both with age. Each argument is a pair
    (updating, never) of {analyte: [curve for each sex]}: the average rate in the timeline, the share of single streams
    whose own rate is above 10% in the healthy stream, and the share of unhealthy people flagged when contaminated."""
    each = lambda f, pair: [np.mean([f(c) for c in pair[0][a]]) - np.mean([f(c) for c in pair[1][a]]) for a in pair[1]]
    a = paired(each(lambda c: share_above(c, changes[0]), timeline))
    b = paired(np.array(each(lambda c: np.mean(c[1:501]), stable)) - MARGIN)
    b["median"] += MARGIN
    b["interval"] = tuple(x + MARGIN for x in b["interval"])       # reported without the margin
    c = paired(each(lambda c: c[500], contaminated))
    for k, x in (("a", a), ("b", b), ("c", c)):
        x["supported"] = x["p"] < H6_LEVEL[k]
    a["moved"] = len(moved_by_change(timeline[1], changes))
    a["testable"] = a["moved"] >= H6A_MIN
    return dict(a=a, b=b, c=c, healthy=h6_answer(a["testable"], a["supported"], b["supported"]),
                unknown_health="no" if c["supported"] else "no recommendation")


def h6_answer(testable, a, b):
    if not testable:
        return "not answered"
    if not a:
        return "no evidence that updating is worth it"
    return "yes" if b else "only after a change"
