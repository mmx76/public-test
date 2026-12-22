"""The in-between levels for the first P-0011 study's blood tests (secondary, no verdict). Written by AI (Claude).

Same people, same models and same rules as that study's part B: five studies of 200 people, one from each NHANES survey of
1999 to 2008, and a next study that asks the same question in 2009 to 2018. Only the sharing levels are new."""
import numpy as np
import sharing as s
import analysis as first                                         # the first study's code, on the path through sharing.py
from nhanes import EARLIER, LATER, EXPOSURES, TESTS, pair

SIZE = 200


def one_test(table, test, reps=2000, chunk=250):
    rows = []
    for j, exposure in enumerate(EXPOSURES):
        names, data = pair(table, test, exposure)
        t = first.truth(data, LATER, names, "same")
        if abs(t["z"]) < first.DETECTABLE:
            continue
        src = [first.Source(*data[c], names) for c in EARLIER]
        rng = np.random.default_rng([s.SEED, 2, list(TESTS).index(test), j])
        parts = []
        for _ in range(reps // chunk):
            x = np.stack([a.draw(rng, (chunk, SIZE)) for a in src], 1)
            parts.append(s.sh.fit(SIZE, s.sh.moments(x)[2], first.use(names, "same"))[:2])
        b, se = (np.concatenate(x) for x in zip(*parts))
        out = s.by_level(b, se, np.full(b.shape, float(SIZE)), rng.random(b.shape), t["beta"], t["v"], SIZE, t["v_robust"])
        rows.append(dict(test=test, exposure=exposure, missed=out[0], size=out[2], silent=out[3]))
    return rows


def average(rows):
    """Average over pairs per level, with intervals from resampling whole blood tests, as in the first study."""
    m, tests = np.array([r["missed"] for r in rows]).T, [r["test"] for r in rows]
    draws = s.sh.resample(m, tests)
    left = lambda a: (a - a[-1]) / (a[0] - a[-1])
    out = []
    for i, level in enumerate(s.LEVELS):
        q = lambda x: [float(v) for v in np.quantile(x, [.025, .975])]
        out.append(dict(zip(("shared", "missed", "missed_low", "missed_high", "extra", "extra_low", "extra_high", "loss_left",
                             "loss_left_low", "loss_left_high"),
                            (float(level), float(m[i].mean()), *q(draws[i]), float(m[i].mean() - m[-1].mean()),
                             *q(draws[i] - draws[-1]), float(left(m.mean(1))[i]), *q(left(draws)[i])))))
    return out
