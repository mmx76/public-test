"""Estimates, intervals and verdicts for one lab test. Input: a table with one row per person (see nhanes.py)."""
import numpy as np
from updating import PEOPLE, RANDOM_SHARE, RULES, flagged_share, run, weighted_limit

LOSS_LINE, RECOVERY_LINE, MIN_LOSS_POINTS = 0.20, 0.50, 0.02


def one_estimate(t, w, rng, streams=200, rules=RULES, returns=1.0, checkpoints=(PEOPLE,)):
    """Run every rule on the same streams, drawn from the later period with probability proportional to weight w."""
    old, new = t["period"] == 0, t["period"] == 1
    well_old = old & ~t["sick"]
    start = weighted_limit(t["value"][well_old], w[well_old])
    idx = np.flatnonzero(new & (w > 0))
    draw = rng.choice(idx, size=(streams, PEOPLE), p=w[idx] / w[idx].sum())
    returned = rng.random(draw.shape) < returns
    chosen = rng.random(draw.shape) < RANDOM_SHARE
    v, s, f = t["value"][draw], t["sick"][draw], t["found"][draw]
    well, ill = new & ~t["sick"] & (w > 0), new & t["sick"] & (w > 0)
    out = {}
    for r in rules:
        at = run(r, v, s, f, start, returned if returns < 1 else None, chosen, checkpoints)
        for c in checkpoints:
            limits, tests = at[c]
            h = flagged_share(limits, t["value"][well], w[well])
            d = flagged_share(limits, t["value"][ill], w[ill])
            out[r, c] = dict(well=h.mean(), sick=d.mean(), tests=100 * tests.mean() / c,
                             well_band=np.quantile(h, [.05, .95]), sick_band=np.quantile(d, [.05, .95]))
    return out


def summary(est, c=PEOPLE):
    """Loss: share of the disease a correct limit finds that is lost by learning from everyone.
    Recovery: share of that loss that learning from follow-ups wins back."""
    truth, everyone, follow = (est[r, c]["sick"] for r in ("truth", "everyone", "follow-up"))
    gap = truth - everyone
    return np.array([gap / truth if truth > 0 else np.nan, (follow - everyone) / gap if gap > 0 else np.nan, gap])


def survey_weights(t, rng):
    """Rao-Wu bootstrap: in each stratum draw one fewer primary sampling units than there are, with replacement."""
    f = np.zeros(len(t["weight"]))
    for h in np.unique(t["stratum"]):
        rows = np.flatnonzero(t["stratum"] == h)
        units = np.unique(t["psu"][rows])
        m = len(units)
        if m < 2:
            f[rows] = 1
            continue
        times = np.bincount(rng.integers(0, m, m - 1), minlength=m) * m / (m - 1)
        f[rows] = times[np.searchsorted(units, t["psu"][rows])]
    return t["weight"] * f


def verdict(low, high, line):
    return "supported" if low > line else "contradicted" if high < line else "inconclusive"


def analyse(t, seed, draws=1000, streams=200, tested=("H1", "H2"), **kw):
    """tested: the predictions that get a verdict for this table. The rest are estimates."""
    rng = np.random.default_rng(seed)
    est = one_estimate(t, t["weight"], rng, max(streams, 2000), **kw)
    boot = np.array([summary(one_estimate(t, survey_weights(t, rng), rng, streams, ("everyone", "follow-up", "truth"), **kw))
                     for _ in range(draws)])
    if not np.isfinite(boot[:, [0, 2]]).all():
        raise ValueError("a bootstrap draw gave no answer")
    point = summary(est)
    lo, hi = np.quantile(boot[:, [0, 2]], [.025, .975], axis=0)
    # A draw with no loss has nothing to win back. It counts against recovery, so it can only make H2 harder to support.
    r_lo, r_hi = np.quantile(np.nan_to_num(boot[:, 1], nan=-np.inf), [.025, .975], method="closest_observation")
    testable = lo[1] >= MIN_LOSS_POINTS
    out = dict(estimates=est, loss=(point[0], lo[0], hi[0]), recovery=(point[1], r_lo, r_hi), gap=(point[2], lo[1], hi[1]))
    if "H1" in tested:
        out["H1"] = verdict(lo[0], hi[0], LOSS_LINE)
    if "H2" in tested:
        out["H2"] = verdict(r_lo, r_hi, RECOVERY_LINE) if testable else "untestable"
    return out
