"""Update one borrowed limit from a stream of people, under different rules for who is learned from.

Values are oriented so that high is abnormal (negate a measure whose low values matter).
A person is flagged when the value is above the limit in use. The limit aims to flag ALPHA of people without the disease.
"""
import numpy as np

ALPHA, BLOCK, PEOPLE, RANDOM_SHARE = 0.025, 10, 1000, 0.05
RULES = ("never", "everyone", "unflagged", "follow-up", "follow-up + random", "truth")


def rank_from_top(n):
    """Which kept value, counted from the largest, is the conformal limit. 0 means too few people (n < 39)."""
    return np.floor(ALPHA * (n + 1) + 1e-9).astype(int)


def weighted_limit(values, weights):
    """Weighted (1 - ALPHA) quantile: the smallest value with at most ALPHA of the weight above it."""
    order = np.argsort(values)
    share_above = 1 - np.cumsum(weights[order]) / weights.sum()
    return values[order][np.argmax(share_above <= ALPHA + 1e-12)]


def run(rule, value, sick, found, start, returned=None, chosen=None, checkpoints=(PEOPLE,)):
    """Follow streams (rows) of people (columns). Returns, at each checkpoint, the limits and the follow-up tests so far.

    value: the measure. sick: the truth. found: what the follow-up test would say. start: the borrowed limit.
    returned: False where a flagged person never gets the follow-up test. They are then left out.
    chosen: True where a person who isn't flagged gets the follow-up test anyway (random share).
    """
    streams, people = value.shape
    limit = np.full(streams, float(start))
    depth = rank_from_top(people) + 1
    top = np.full((streams, depth), -np.inf)
    kept_n, tests, out = np.zeros(streams, int), np.zeros(streams, int), {}
    for a in range(0, people, BLOCK):
        b = slice(a, a + BLOCK)
        v, flagged = value[:, b], value[:, b] > limit[:, None]
        if rule == "truth":
            keep = ~sick[:, b]
        elif rule == "unflagged":
            keep = ~flagged
        elif rule.startswith("follow-up"):
            tested = flagged if returned is None else flagged & returned[:, b]
            keep = ~(flagged & ~tested)
            if rule.endswith("random"):
                tested = tested | (~flagged & chosen[:, b])
            keep &= ~(tested & found[:, b])
            tests += tested.sum(1)
        else:
            keep = np.ones_like(flagged)
        if rule != "never":
            kept_n += keep.sum(1)
            top = -np.sort(-np.hstack([top, np.where(keep, v, -np.inf)]), axis=1)[:, :depth]
            c = rank_from_top(kept_n)
            limit = np.where(c > 0, top[np.arange(streams), np.maximum(c, 1) - 1], limit)
        if a + BLOCK in checkpoints:
            out[a + BLOCK] = limit.copy(), tests.copy()
    return out


def flagged_share(limits, values, weights):
    """Weighted share of people above each limit."""
    order = np.argsort(values)
    cum = np.r_[0, np.cumsum(weights[order])] / weights.sum()
    return 1 - cum[np.searchsorted(values[order], limits, side="right")]
