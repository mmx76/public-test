"""How well the next study can be planned when only some nonsignificant studies are shared. Written by AI (Claude).

A question is a set of earlier studies that all asked it: an estimate b, its standard error se and a sample size n each.
Significant studies are always shared. Each nonsignificant one is shared with chance s, the sharing level.
The planning rule and the chance of a miss come from the first P-0011 study and are used unchanged."""
import sys
from pathlib import Path
import numpy as np
sys.path.append(str(Path(__file__).resolve().parents[2] / "P-0011-minimum-shared-results" / "code"))
import shared as sh                                             # the first study's code: plan, missed, pool_estimates

LEVELS = np.round(np.arange(0, 21) * .05, 2)                    # 0%, 5%, ... 100% of nonsignificant studies shared
HALF, MOST, MARGIN = .50, .75, .05                              # the two levels tested, and "nearly as well"
STUDIES, MORE, REPS, SEED = 5, (10, 20), 4000, 20261222
CLEAR = sh.CRIT + sh.Z(sh.POWER)                                # 3.24 standard errors, as in the first study
LEFT_OVER = 10                                                  # labs that must remain to say what the truth is


def is_clear(b, se):
    """Is the average effect at least 3.24 standard errors from zero? The error allows for real differences between labs."""
    w = se ** -2.
    mean = (w * b).sum() / w.sum()
    return abs(mean) >= CLEAR * np.sqrt((w ** 2 * (b - mean) ** 2).sum()) / w.sum()


def by_level(b, se, n, u, truth, v, spare, robust=None):
    """b, se, u: (draws, studies). u is one random number per study: a nonsignificant study is shared if u < s, so a study
    shared at one level is shared at every higher one. truth and v: the real effect and one person's variance, per draw.
    robust: the variance that holds with unequal spread, where it is known (the blood tests).
    Returns per level: missed (draws where at least one study was significant), missed (every draw; a team that hears
    of nothing runs a study of `spare` people), planned size over the size needed (median), and how often nothing was heard."""
    robust = v if robust is None else robust
    significant = abs(b / se) > sh.CRIT
    some = significant.any(1)
    out = np.full((4, len(LEVELS)), np.nan)
    for i, s in enumerate(LEVELS):
        keep = significant | (u < s)
        heard = keep.any(1)
        B, _, V = sh.pool_estimates(b, se, n, keep)
        size, miss = sh.missed(np.where(heard, B, 1.), np.where(heard, V, 1.), truth, v, robust)
        miss = np.where(heard, miss, sh.miss(spare, truth, v, robust))
        if some.any():
            out[0, i], out[2, i] = miss[some].mean(), np.median((size / sh.plan(truth, v))[some])
        out[1, i], out[3, i] = miss.mean(), 1 - heard.mean()
    return out


def one_question(b, se, n, studies=STUDIES, reps=REPS, seed=SEED):
    """Draws sets of labs as the earlier studies. The labs that weren't drawn say what the real effect is."""
    b, se, n = (np.asarray(x, float) for x in (b, se, n))
    if len(b) < studies + LEFT_OVER:
        return None
    rng = np.random.default_rng(seed)
    i = rng.random((reps, len(b))).argsort(1)[:, :studies]
    w = se ** -2.
    W, N = w.sum() - w[i].sum(1), n.sum() - n[i].sum(1)
    truth = ((w * b).sum() - (w * b)[i].sum(1)) / W
    out = by_level(b[i], se[i], n[i], rng.random(i.shape), truth, N / W, np.median(n))
    return dict(missed=out[0], missed_all=out[1], size=out[2], silent=out[3], labs=len(b), clear=bool(is_clear(b, se)),
                not_significant=float((abs(b / se) <= sh.CRIT).mean()))


def interval(x):
    """Mean of one number per question with a 95% t interval."""
    x = np.asarray(x, float)
    half = t975(len(x) - 1) * x.std(ddof=1) / len(x) ** .5
    return float(x.mean()), float(x.mean() - half), float(x.mean() + half)


def t975(df):
    """97.5% point of Student's t, by bisection on a numerical integral (so that numpy is all that's needed)."""
    grid = np.linspace(0, 60, 600_001)
    dens = (1 + grid ** 2 / df) ** (-(df + 1) / 2)
    area = np.concatenate([[0], np.cumsum((dens[1:] + dens[:-1]) / 2)]) * (grid[1] - grid[0])
    from math import lgamma, exp, pi
    c = exp(lgamma((df + 1) / 2) - lgamma(df / 2)) / (df * pi) ** .5
    return float(np.interp(.475, c * area, grid))


def extra(missed, s):
    """Extra share missed at level s compared with every study sharing, one number per question."""
    m = np.asarray(missed)
    return m[:, LEVELS == s][:, 0] - m[:, -1]


def verdicts(missed):
    """H1 and H2 from one row of missed shares per clear question."""
    if len(missed) < 5:
        return {"H1": ("untestable", None), "H2": ("untestable", None)}
    half, most = interval(extra(missed, HALF)), interval(extra(missed, MOST))
    side = lambda x: "over" if x[1] >= MARGIN else "under" if x[2] < MARGIN else "unclear"
    return {"H1": ({"over": "supported", "under": "contradicted"}.get(side(half), "inconclusive"), half),
            "H2": ({"under": "supported", "over": "contradicted"}.get(side(most), "inconclusive"), most)}


def curve(missed, reps=10_000, seed=11):
    """Per level: share missed and share of the loss still left, averaged over questions. Bootstrap intervals over whole
    questions (missed: t interval). The loss is what sharing only significant studies adds to the misses."""
    m = np.asarray(missed, float)
    k = np.random.default_rng(seed).integers(len(m), size=(reps, len(m)))
    draws, mean = m[k].mean(1), m.mean(0)
    left = lambda a: (a - a[..., -1:]) / (a[..., :1] - a[..., -1:])
    low, high = np.nanquantile(left(draws), [.025, .975], axis=0)
    rows = []
    for i, s in enumerate(LEVELS):
        x, l, h = interval(m[:, i])
        e, el, eh = interval(m[:, i] - m[:, -1])
        rows.append(dict(shared=float(s), missed=x, missed_low=l, missed_high=h, extra=e, extra_low=el, extra_high=eh,
                         loss_left=float(left(mean)[i]), loss_left_low=float(low[i]), loss_left_high=float(high[i])))
    return rows
