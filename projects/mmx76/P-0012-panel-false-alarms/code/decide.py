"""The three decision rules of ../PREREGISTRATION.md, section 5. Written by AI (Claude)."""
import numpy as np

REPS, SEED = 10_000, 20261223


def verdict(lo, hi, line):
    return "supported" if lo > line else "contradicted" if hi < line else "inconclusive"


def cluster_mean(x, w, stratum, unit, reps=REPS, seed=SEED):
    """H1. x: share of draws in which a person got any ordinary flag. Sampling units are redrawn within their strata, and
    every survey round is its own set of strata. Rounds count equally. Returns the estimate and its 95% interval."""
    g = np.random.default_rng(seed); rounds = {}
    for r, s, u in sorted({(a[0], a, b) for a, b in zip(stratum, unit)}):
        k = np.array([a == s and b == u for a, b in zip(stratum, unit)])
        rounds.setdefault(r, {}).setdefault(s, []).append(((w * x)[k].sum(), w[k].sum()))
    est, boot = [], []
    for strata in rounds.values():
        tot = np.zeros((reps, 2))
        for units in strata.values():
            u = np.array(units); i = g.integers(0, len(u), (reps, len(u))); tot += u[i].sum(1)
        full = np.array([v for units in strata.values() for v in units]).sum(0)
        est.append(full[0] / full[1]); boot.append(tot[:, 0] / tot[:, 1])
    return np.mean(est), *np.quantile(np.mean(boot, 0), [.025, .975])


def group_mean(d, group, reps=REPS, seed=SEED):
    """H2 and H3. d: one value per site. Whole groups of sites are redrawn. Sites count equally."""
    d, g = np.asarray(d, float), np.random.default_rng(seed)
    names, k = np.unique(group, return_inverse=True)
    s, c = np.bincount(k, d), np.bincount(k)
    i = g.integers(0, len(names), (reps, len(names)))
    return d.mean(), *np.quantile(s[i].sum(1) / c[i].sum(1), [.025, .975])


def h2(blood, brain):
    """The blood panel decides. The brain panel can only stop a 'supported', when its whole interval is below zero.
    blood, brain: (lower, upper) limits of borrowed minus learned."""
    v = verdict(*blood, 0)
    return "inconclusive" if v == "supported" and brain[1] < 0 else v


def survey_interval(value, stratum, unit, reps=1000, seed=SEED):
    """H2, blood. value(m) gives the result when sampling unit u counts m[u] times. Units are redrawn within strata.
    stratum, unit: one entry per sampling unit."""
    g, stratum = np.random.default_rng(seed), np.asarray(stratum); out = []
    for _ in range(reps):
        m = np.zeros(len(unit), int)
        for a in np.unique(stratum):
            u = np.flatnonzero(stratum == a); np.add.at(m, g.choice(u, len(u)), 1)
        out.append(value(m))
    return np.quantile(out, [.025, .975])


def matched_level(alarms, levels, target=.05):
    """Bonferroni's level for a fair comparison: 5%, or the largest level tried that keeps its real false alarm rate at 5%.
    alarms: (sites, levels), levels in falling order from 5%. Returns the position in levels."""
    ok = np.asarray(alarms).mean(0) <= target
    return int(np.argmax(ok)) if ok.any() else len(levels) - 1


# Conformal against Bonferroni: share of separate tests at which they catch equally many, in the
# simulations made before registration (one test pushed by 3 SD, panels of 6, 19 and 204).
TIE = {19: .50, 39: .75, 59: .85, 79: .88}


def rule(share, n):
    """'conformal' when the panel's effective share of tests is below the tie for n local people, otherwise 'bonferroni'."""
    return "conformal" if share < np.interp(n, list(TIE), list(TIE.values())) else "bonferroni"
