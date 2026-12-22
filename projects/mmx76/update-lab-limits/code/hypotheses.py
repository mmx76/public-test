"""The three hypotheses (section 8) and the planned comparisons without a test (section 9). Written by AI (Claude)."""
import numpy as np
from scipy.stats import wilcoxon
from learn import TOO_HIGH
from simulate import close_from

SEED = 20261223


def estimate(diff):
    """One value per analyte. The mean and median difference, each with a 95% interval from resampling analytes. No
    test. The median can be 0 when most analytes don't differ, so the mean and the counts are given beside it."""
    d = np.asarray(diff, float)
    boot = np.random.default_rng(SEED).choice(d, (10_000, len(d)))
    between = lambda x: tuple(np.quantile(x, [.025, .975]))
    return dict(median=float(np.median(d)), interval=between(np.median(boot, axis=1)),
                mean=float(d.mean()), mean_interval=between(boot.mean(axis=1)),
                analytes=len(d), lower=int((d < 0).sum()), higher=int((d > 0).sum()), zeros=int((d == 0).sum()))


def paired(diff, level):
    """estimate(), plus a one-sided signed-rank test that the values are negative, with zeros dropped."""
    d = np.asarray(diff, float)
    p = 1.0 if np.all(d == 0) else float(wilcoxon(d, alternative="less", zero_method="wilcox").pvalue)
    return dict(estimate(d), p=p, supported=p < level)


def share_above(average, before, cutoff=TOO_HIGH):
    """Share of the samples after a change at which the average rate is above the cutoff."""
    return float(np.mean(np.asarray(average)[before:-1] > cutoff))


def moved_by_change(curves, changes):
    """Analytes whose average rate (over sexes) is too high for the first person after any of the changes."""
    return [a for a, x in curves.items() if any(np.mean([c[t] for c in x]) > TOO_HIGH for t in changes)]


def differences(first, second, f):
    """Each: {analyte: [curve for each sex]}. f turns a curve into one number, which is averaged over the sexes."""
    return np.array([np.mean([f(c) for c in first[a]]) - np.mean([f(c) for c in second[a]]) for a in second])


# ---- the three hypotheses -------------------------------------------------------------------------
LEVEL, MARGIN, MIN_MOVED = {"h1": 0.04, "h2": 0.04, "h3": 0.01}, 0.05, 5


def h1(timeline, changes):
    """Each function takes a pair (updating, never), both with age. Here: the average rate in the timeline."""
    out = paired(differences(*timeline, lambda c: share_above(c, changes[0])), LEVEL["h1"])
    out["moved"] = len(moved_by_change(timeline[1], changes))
    return dict(out, testable=out["moved"] >= MIN_MOVED)


def h2(stable):
    """The share of single streams whose own rate is above 10%, in the healthy stream."""
    d = differences(*stable, lambda c: np.mean(c[1:501]))
    test = paired(d - MARGIN, LEVEL["h2"])
    return dict(estimate(d), p=test["p"], supported=test["supported"])       # reported without the margin


def h3(contaminated):
    """The share of unhealthy people flagged after 500 samples, when contaminated."""
    return paired(differences(*contaminated, lambda c: c[500]), LEVEL["h3"])


def answer(one, two, three):
    """The results of h1, h2 and h3 to the two answers of section 8."""
    if not one["testable"]:
        healthy = "not answered"
    elif not one["supported"]:
        healthy = "no evidence that updating is worth it"
    else:
        healthy = "yes" if two["supported"] else "only after a change"
    return dict(healthy=healthy, unknown_health="no" if three["supported"] else "no recommendation")


# ---- planned secondary comparisons: estimates only (section 9) ------------------------------------
def samples_needed(average, grid):
    """Samples until the average rate gets close and stays there. Never counts as one step past the last grid point."""
    i = close_from(average)
    return int(2 * grid[-1] - grid[-2] if i is None else grid[i])


def learning(refit, conformal, grid):
    """Extra samples that refitting needs. Average-rate curves on the grid, healthy stream, all samples, with age."""
    return estimate(differences(refit, conformal, lambda c: samples_needed(c, grid)))


def forgetting(restart, everything, changes):
    """Average-rate curves in the timeline: share of the samples after the first change with a rate above 10%."""
    out = estimate(differences(restart, everything, lambda c: share_above(c, changes[0])))
    return dict(out, moved=len(moved_by_change(everything, changes)))


def cost_of_forgetting(restart, other):
    """Distance-from-5% curves in the healthy stream, over samples 401 to 500."""
    return estimate(differences(restart, other, lambda c: np.mean(c[401:501])))


def contamination(contaminated, healthy):
    """Unhealthy people flagged after 500 samples, all kept: learned with contamination and without."""
    return estimate(differences(contaminated, healthy, lambda c: c[500]))


def age_gap(with_age, sex_only):
    """Age-gap curves in the healthy stream after 500 samples, all kept, conformal."""
    return estimate(differences(with_age, sex_only, lambda c: c[500]))


def default_rule(after_change, against_window, recovered, recovered_known):
    """Whether the estimates favor the monitored restart as the default: both mean differences are below 0, and in the
    main simulated change it recovers (None: never) within twice the samples needed when the change is known."""
    quick = recovered is not None and recovered_known is not None and recovered <= 2 * recovered_known
    return bool(after_change["mean"] < 0 and against_window["mean"] < 0 and quick)
