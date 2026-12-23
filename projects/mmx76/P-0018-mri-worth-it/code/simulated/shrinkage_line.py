"""The break-even share when both designs use ridge regression instead of ordinary regression. All made up.

Both designs see the same true model. The penalty is chosen by generalized cross-validation.
Run: python3 simulated/shrinkage_line.py
"""
import sys
from multiprocessing import Pool
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from breakeven import *

P, Q = 12, 4
GRID = np.r_[0, np.logspace(-3, 3, 40)]                 # penalty as a multiple of p; 0 is ordinary regression


def excess(x, y, b, ridge):
    """Squared error in new people beyond the noise, for standard normal predictors."""
    n, p = x.shape
    mx, my = x.mean(0), y.mean()
    u, s, vt = np.linalg.svd(x - mx, full_matrices=False)
    z = u.T @ (y - my)
    if ridge:
        keep = s ** 2 / (s ** 2 + GRID[:, None] * p)
        rss = np.sum((y - my) ** 2) - np.sum(z ** 2) + np.sum(((1 - keep) * z) ** 2, axis=1)
        keep = keep[np.argmin(rss / (n - 1 - keep.sum(1)) ** 2)]
    else:
        keep = np.ones(p)
    bhat = vt.T @ (keep * z / s)
    return np.sum((bhat - b) ** 2) + (my - mx @ bhat) ** 2


def tie(args):
    """Share at which the two designs do equally well, from a straight line through the simulated gaps."""
    budget, cheap_r2, pattern, ridge, reps, seed = args
    rng = np.random.default_rng(seed)
    line = break_even(budget, P, Q)
    shares, gaps = np.linspace(0.4, 1.2, 5) * line, []
    w = np.ones(P) if pattern == "even" else np.r_[3.0, 2.0, np.full(P - 2, 0.3)]
    c = np.sqrt(cheap_r2) * w / np.linalg.norm(w)
    n0, n1 = people(budget), people(budget, scan=SCAN)
    for share in shares:
        m = np.full(Q, np.sqrt((1 - cheap_r2) * share / Q))
        noise = (1 - cheap_r2) * (1 - share)
        tot = 0
        for _ in range(reps):
            x = rng.normal(size=(n0, P)); y = x @ c + rng.normal(size=n0) * np.sqrt(1 - cheap_r2)
            a = excess(x, y, c, ridge) + (1 - cheap_r2)
            x = rng.normal(size=(n1, P + Q)); b = np.r_[c, m]
            y = x @ b + rng.normal(size=n1) * np.sqrt(noise)
            tot += excess(x, y, b, ridge) + noise - a
        gaps.append(tot / reps)
    slope, icept = np.polyfit(shares, gaps, 1)
    return -icept / slope


if __name__ == "__main__":
    jobs = [(b, r, pat, True, 8000 if b == SMALL else 1500, 100 + i)
            for i, (b, r, pat) in enumerate((b, r, pat) for b in (SMALL, LARGE) for r in (.1, .25, .4)
                                            for pat in ("even", "few strong"))]
    jobs += [(SMALL, .25, "even", False, 8000, 1), (LARGE, .25, "even", False, 1500, 2)]
    with Pool(4) as pool:
        got = pool.map(tie, jobs, chunksize=1)
    out = ["budget\tcheap_r2\tpattern\tmethod\tline"]
    for (b, r, pat, ridge, _, _), v in zip(jobs, got):
        out.append(f"{b}\t{r}\t{pat}\t{'ridge' if ridge else 'ordinary'}\t{v:.4f}")
    print("\n".join(out))
    print("exact, ordinary:", round(break_even(SMALL, P, Q), 4), round(break_even(LARGE, P, Q), 4))
    Path(__file__).with_suffix(".tsv").write_text("\n".join(out) + "\n")
