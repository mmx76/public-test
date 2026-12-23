"""Can each prediction come out either way? Everything here is made up. Run: python3 simulated/can_it_fail.py"""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from breakeven import *

HERE = Path(__file__).resolve().parent
rng = np.random.default_rng(18)
REPS = 1000


def young_adults(n, share):
    """12 cheap terms, 4 correlated scan terms that explain `share` of what is left over."""
    size, sex = rng.normal(size=n), rng.integers(0, 2, n)
    edu = rng.choice(3, n, p=[0.1, 0.43, 0.47])
    forms = rng.normal(size=(n, 6)) @ np.linalg.cholesky(0.8 * np.eye(6) + 0.2)
    cheap = np.c_[rng.uniform(19, 26, n), sex, edu == 1, edu == 2, rng.integers(4, 13, n) / 2,
                  18 + rng.gamma(4, 1.2, n), forms]
    own = 0.6 * size[:, None] + 0.8 * rng.normal(size=(n, 4))
    scan = own + np.c_[sex, 0 * sex, 0.8 * sex, sex] + 0.1 * edu[:, None]
    left = own.sum(1) / np.sqrt(4 * 0.64 + 16 * 0.36)
    y = 0.9 * edu + 0.2 * forms[:, 2] + np.sqrt(share) * left + np.sqrt(1 - share) * rng.normal(size=n)
    return y, cheap, scan


def stroke(n, share):
    """Skewed severity and lesion size, and an outcome cut into the seven Rankin grades."""
    lesion = rng.normal(size=n)
    severity = np.round(rng.gamma(1.2, 5, n) * np.exp(0.5 * lesion))
    z = 0.12 * severity + np.sqrt(share) * lesion + np.sqrt(1 - share) * rng.normal(size=n)
    return np.clip(np.round(1.5 + z), 0, 6), np.c_[rng.normal(65, 14, n), rng.integers(0, 2, n), severity], lesion[:, None]


lines = ["setting\ttrue_share\tcoverage\tsmall_skip\tsmall_unclear\tsmall_worth\tlarge_skip\tlarge_unclear\tlarge_worth"]
for name, make, n, p, q, shares in [
        ("intelligence", young_adults, 924, 12, 4, [0, .0025, .005, .01, .02, .03, .04, .06, .08, .10, .12, .15]),
        ("stroke", stroke, 620, 3, 1, [0, .01, .02, .04, .08, .12])]:
    for share in shares:
        y, c, m = make(400_000, share)                       # truth, after rounding and skew
        truth = max(raw_partial_r2(y, c, m)[1], 0)
        cover, small, large = 0, dict(skip=0, unclear=0), dict(skip=0, unclear=0)
        small["worth it"] = large["worth it"] = 0
        for _ in range(REPS):
            r2 = raw_partial_r2(*make(n, share))[0]
            tail = lambda x: r2_cdf(r2, x, n - p, q)         # same as inverting the interval, but faster
            cover += (tail(truth) >= .025) and (truth < 1e-4 or tail(truth) <= .975)
            for d, budget in ((small, SMALL), (large, LARGE)):
                line = break_even(budget, p, q)
                skip = SKIP_LINE if name == "intelligence" and budget == SMALL else line
                d["worth it" if tail(line) > .975 else "skip" if tail(skip) < .025 else "unclear"] += 1
        f = [cover] + [d[k] for d in (small, large) for k in ("skip", "unclear", "worth it")]
        lines.append("\t".join([name, f"{truth:.4f}"] + [f"{v / REPS:.3f}" for v in f]))
        print(lines[-1], flush=True)
(HERE / "can_it_fail.tsv").write_text("\n".join(lines) + "\n")

# Break-even shares over prices, and the budget where the scan starts to pay
out = ["outcome\tperson\tscan\tbudget\tpeople_without\tpeople_with\tbreak_even_share"]
for name, p, q in (("intelligence", 12, 4), ("stroke", 3, 1)):
    for person in (100, 450, 1000):
        for scan in (250, 325, 800):
            for b in (SMALL, 250_000, 500_000, LARGE):
                out.append(f"{name}\t{person}\t{scan}\t{b}\t{people(b, person)}\t{people(b, person, scan)}"
                           f"\t{break_even(b, p, q, person, scan):.4f}")
(HERE / "break_even.tsv").write_text("\n".join(out) + "\n")
print("\nBudget where the scan starts to pay (12 cheap terms, 4 scan terms):")
for s in (.005, .01, .02, .03, .04, .06, .08, .10):
    print(f"  share {s:.3f}: ${break_even_budget(s, 12, 4):,.0f}")
