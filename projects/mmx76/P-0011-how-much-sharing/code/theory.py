"""The numbers in section 3 of the plan. Probability only, no data. Written by AI (Claude)."""
import numpy as np
from sharing import sh

A, LEVELS, DRAWS = sh.CRIT + sh.Z(sh.POWER), (0, .1, .25, .5, .75, .9, 1), 200_000
rng = np.random.default_rng(1)
print("Nonsignificant studies shared:", LEVELS)
for k in (5, 10, 20):
    print(f"{k} earlier studies of equal size")
    for power in (None, .1, .3, .5, .8):
        d = 0 if power is None else sh.CRIT + sh.Z(power)       # the real effect in standard errors of one study
        z, u = d + rng.standard_normal((DRAWS, k)), rng.random((DRAWS, k))
        sig = abs(z) > sh.CRIT
        some, row = sig.any(1), []
        for s in LEVELS:
            keep = sig | (u < s)
            m = np.maximum(keep.sum(1), 1)
            mean = (z * keep).sum(1) / m
            if power is None:
                row.append(np.mean(abs(mean) * m ** .5 > sh.CRIT))
            else:
                r = mean[some] / d                              # planned effect relative to the real one
                row.append(np.mean(np.where(r > 0, sh.cdf(sh.CRIT - A / np.where(r > 0, r, 1)), 1)))
        if power is None:
            print("  no effect, false alarm:", " ".join(f"{x:.0%}" for x in row))
        else:
            print(f"  power {power:.0%}, missed next:", " ".join(f"{x:.0%}" for x in row), "  loss left:",
                  " ".join(f"{(x - row[-1]) / (row[0] - row[-1]):.0%}" for x in row))
