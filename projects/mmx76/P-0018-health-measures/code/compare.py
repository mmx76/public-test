"""Draw studies from earlier survey rounds, test them on later ones, and compare what the same money buys.

Every comparison is between two study designs. A design is the kinds of measures collected, and the number of people.
"""
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd
from scipy import stats

from model import share_explained, study
from survey import BASE, BLOOD, EXAM, NOT_SHRUNK, QUESTIONS

COLUMNS = {"questions": QUESTIONS, "exam": EXAM, "blood": BLOOD}
DRAWS, RESAMPLES, INNER = 1000, 300, 50


class Table:
    """One set of survey rounds: the measures, who died, the weights and the sampling units."""
    def __init__(self, d, outcome, columns=COLUMNS):
        self.names = BASE + [c for k in columns.values() for c in k]
        self.x = d[self.names].to_numpy(float)
        self.y = d[outcome].to_numpy(float)
        self.w = d.weight.to_numpy(float) / d.weight.sum()
        self.unit = d.groupby(["year", "stratum", "psu"]).ngroup().to_numpy()
        first = np.unique(self.unit, return_index=True)[1]
        self.stratum = d.groupby(["year", "stratum"]).ngroup().to_numpy()[first]
        self.columns = columns

    def pick(self, kinds):
        keep = set(BASE).union(*[self.columns[k] for k in kinds])
        return [i for i, c in enumerate(self.names) if c in keep]

    def freedom(self):
        return len(self.stratum) - len(np.unique(self.stratum))

    def resampled(self, rng):
        """Rao-Wu bootstrap: in each stratum draw one sampling unit fewer than there are, and rescale."""
        factor = np.zeros(len(self.stratum))
        for h in np.unique(self.stratum):
            units = np.flatnonzero(self.stratum == h)
            m = len(units) - 1
            np.add.at(factor, rng.choice(units, m), len(units) / m)
        w = self.w * factor[self.unit]
        return w / w.sum()


def draw(early, late, designs, rng, w_early, w_late):
    """One study per design, the smaller ones being the first people of the larger. Share explained in the later rounds."""
    order = rng.choice(len(early.y), max(n for _, n in designs), p=w_early)
    out = []
    for kinds, n in designs:
        i, cols = order[:n], early.pick(kinds)
        chance = study(early.x[np.ix_(i, cols)], early.y[i], late.x[:, cols], NOT_SHRUNK)
        out.append(share_explained(late.y, chance, w_late))
    return out


def _batch(job):
    early, late, designs, seed, count, resample = job
    rng = np.random.default_rng(seed)
    a, b = (early.resampled(rng), late.resampled(rng)) if resample else (early.w, late.w)
    return np.array([draw(early, late, designs, rng, a, b) for _ in range(count)])


def run_draws(early, late, designs, seed, draws=DRAWS, workers=4):
    """Rows are studies, columns are designs."""
    size = 25
    jobs = [(early, late, designs, [seed, 1, i], size, False) for i in range(draws // size)]
    return np.concatenate(_map(jobs, workers))


def run_resamples(early, late, designs, seed, resamples=RESAMPLES, inner=INNER, workers=4):
    """Resamples by studies by designs. Each resample is a new pair of surveys."""
    return np.stack(_map([(early, late, designs, [seed, 2, i], inner, True) for i in range(resamples)], workers))


def _map(jobs, workers):
    if workers == 1:
        return list(map(_batch, jobs))
    with ProcessPoolExecutor(workers) as pool:
        return list(pool.map(_batch, jobs, chunksize=1))


def interval(estimate, boot, freedom):
    """95% interval. boot: resamples by studies. The chance element of drawing only a few studies is taken out."""
    spread, noise = boot.mean(axis=1).var(ddof=1), boot.var(axis=1, ddof=1).mean() / boot.shape[1]
    half = stats.t.ppf(0.975, freedom) * np.sqrt(max(spread - noise, spread / 10))
    return estimate - half, estimate + half


def verdict(low, high):
    return "first is better" if low > 0 else "second is better" if high < 0 else "unclear"


def comparisons(early, late, pairs, seed, draws=DRAWS, resamples=RESAMPLES, inner=INNER, workers=4):
    """pairs: a name and two designs. Difference in the share explained, first minus second, with its interval."""
    designs = sorted({d for _, a, b in pairs for d in (a, b)}, key=str)
    one = run_draws(early, late, designs, seed, draws, workers)
    boot = run_resamples(early, late, designs, seed, resamples, inner, workers)
    at = {d: i for i, d in enumerate(designs)}
    rows = []
    for name, a, b in pairs:
        gap, gaps = one[:, at[a]] - one[:, at[b]], boot[:, :, at[a]] - boot[:, :, at[b]]
        low, high = interval(gap.mean(), gaps, late.freedom())
        rows.append(dict(comparison=name, first_people=a[1], second_people=b[1], first_share=one[:, at[a]].mean(),
                         second_share=one[:, at[b]].mean(), difference=gap.mean(), low=low, high=high,
                         studies_where_first_wins=np.mean(gap > 0), verdict=verdict(low, high)))
    return pd.DataFrame(rows)
