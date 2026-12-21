"""Power of the plan's primary test, simulated before any brain measure was read. No real data.

Each simulated study has 30 and 68 patients and 110 and 71 controls at two sites: LA5c without ghosted scans, and COBRE after
an assumed 5% exclusion. The 68 regional z-scores are normal with an assumed correlation of 0.4 between regions. Calibration,
statistics and flags follow PREREGISTRATION.md, with two shortcuts for speed: 40 calibration draws instead of 200, and the
standard deviation over simulated studies in place of the bootstrap.
Usage: python3 power_simulation.py [scenario number]   (numpy only; about three minutes for all six on four cores)
"""
import sys
import zlib
from multiprocessing import Pool
import numpy as np

R, N_CAL, DRAWS, REPS, SEED = 68, 40, 40, 400, 626793666
SITES = ((30, 110), (68, 71))
RHO = 0.4
SCEN = {"no effect": (0.0, 0, 0.0), "all regions -0.4 SD": (-0.4, 0, 0.0),
        "all regions -0.4 SD, 10 regions a further -0.4 SD": (-0.4, 10, -0.4),
        "10 regions -0.8 SD": (0.0, 10, -0.8), "10 regions -1.2 SD": (0.0, 10, -1.2),
        "3 regions -1.5 SD": (0.0, 3, -1.5)}
CUT = -1.959964                               # the 2.5th centile


def people(rng, n, shift=0.0):
    return np.sqrt(RHO) * rng.standard_normal((n, 1)) + np.sqrt(1 - RHO) * rng.standard_normal((n, R)) + shift


def stats(z):
    """Mean deviation, count of low regions, lowest region, lowest region beyond the person's mean."""
    g = z.mean(-1)
    return np.stack([-g, (z < CUT).sum(-1).astype(float), -z.min(-1), g - z.min(-1)])


def site(rng, n_pat, n_con, shift):
    pat, con = people(rng, n_pat, shift), people(rng, n_con)
    flags = np.zeros((4, n_pat))
    for _ in range(DRAWS):
        c = con[rng.permutation(n_con)[:N_CAL]]
        for i in range(n_pat):
            g = np.vstack([pat[i], c])                        # the patient and 40 controls, scaled together
            t = stats((g - g.mean(0)) / g.std(0, ddof=1))
            t = t + 1e-7 * rng.random(t.shape)                # break ties at random
            flags[:, i] += (t[:, 1:] >= t[:, :1]).sum(1) <= 1
    return flags / DRAWS


def one(a):
    name, rep = a
    glob, k, extra = SCEN[name]
    shift = np.full(R, glob)
    shift[:k] += extra
    rng = np.random.default_rng([SEED, zlib.crc32(name.encode()), rep])
    return np.concatenate([site(rng, p, c, shift) for p, c in SITES], 1).mean(1)


if __name__ == "__main__":
    names = ("mean deviation", "count of low regions", "lowest region", "lowest region beyond the mean")
    with Pool(4) as pool:
        for name in (list(SCEN) if len(sys.argv) < 2 else [list(SCEN)[int(sys.argv[1])]]):
            f = np.array(pool.map(one, [(name, r) for r in range(REPS)], chunksize=20))
            d = f[:, 1:] - f[:, :1]
            sd = d.std(0, ddof=1)
            print(f"\n{name}")
            print("  patients flagged, %: " + "; ".join(f"{n} {100 * v:.1f}" for n, v in zip(names, f.mean(0))))
            print("  difference from the mean deviation, points (SD): "
                  + "; ".join(f"{n} {100 * v:+.1f} ({100 * s:.1f})" for n, v, s in zip(names[1:], d.mean(0), sd)))
            print(f"  hypothesis supported in {100 * (d - 2.394 * sd > 0).any(1).mean():.0f}% of simulated studies")
