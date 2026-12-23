"""Can hypothesis 2 fail? Borrowed against learned correlations at the real numbers of people. Written by AI (Claude).
    python3 simulate_h2.py [studies per case] [output.tsv]
Made-up panels only. Everyone is already adjusted to their own site. The correlations are round guesses, not estimates."""
import sys
from multiprocessing import Pool
import numpy as np
from scipy.special import ndtr, stdtrit
import decide as D, panel as P, panels as Q

BRAIN = [957, 277, 244, 235, 166, 153, 150, 91, 90, 73, 61, 56, 52, 52, 51, 50, 47, 45]        # P-0008's public site counts
GROUP = [0, 0, 1, 2, 3, 4, 1, 5, 6, 0, 3, 7, 1, 8, 9, 10, 10, 11]
BLOOD = [2900, 2800, 2550, 2250]                                                                # healthy people a round, roughly
CASES = {"same": "The new site is like the reference", "heavy": "The chart's tails are too light everywhere",
         "site tails": "The tails are heavier at every second site", "spread": "Spread is off by 8% at some sites",
         "tighter": "Tests move together more at the new sites", "vary": "Correlations differ from site to site"}


def blood_like():
    R = np.eye(19)
    for i, j, r in ((0, 1, .65), (0, 2, .45), (1, 2, .35), (3, 4, .45), (3, 5, .45), (6, 7, .6), (8, 9, .35), (1, 10, .4), (1, 11, .35),
                    (6, 12, -.1), (7, 13, -.35), (9, 14, .35), (9, 10, .2)):
        R[i, j] = R[j, i] = r
    w, v = np.linalg.eigh(R); R = (v * np.clip(w, .02, None)) @ v.T; d = np.sqrt(np.diag(R))
    return R / d / d[:, None]


def brain_like(r=.45, sides=.7, area=.85, thick=.35):
    """68 areas, 68 thicknesses and 68 volumes, where volume follows area and thickness."""
    C = np.full((68, 68), r) + (1 - r) * np.eye(68); k = np.arange(34); C[k, k + 34] = C[k + 34, k] = sides
    O, rest = np.zeros((68, 68)), 1 - area ** 2 - thick ** 2
    return np.block([[C, O, area * C], [O, C, thick * C], [area * C, thick * C, (area ** 2 + thick ** 2) * C + rest * np.eye(68)]])


def tails(z, df):
    return stdtrit(df, ndtr(z)) / np.sqrt(df / (df - 2))


def study(job):
    case, panel, seed = job
    g = np.random.default_rng(seed); R, sizes = (blood_like(), BLOOD) if panel == "blood" else (brain_like(), BRAIN)
    w, v = np.linalg.eigh(R); A = v * np.sqrt(np.clip(w, 0, None)); m = len(R)
    ref = g.standard_normal((8000 if panel == "blood" else 3000, m)) @ A.T
    cut = float(P.z_of(np.float64(P.ALPHA / P.effective_tests(np.corrcoef((tails(ref, 10) if case == "heavy" else ref).T), draws=60_000, seed=seed))))
    sites = []
    for s, N in enumerate(sizes):
        c = {"tighter": .45, "vary": g.uniform(0, .6)}.get(case, 0.)
        z = np.sqrt(1 - c) * (g.standard_normal((N, m)) @ A.T) + np.sqrt(c) * g.standard_normal((N, 1))
        z = tails(z, 10) if case == "heavy" else tails(z, 6) if case == "site tails" and s % 2 else z
        sites.append(z * g.choice([.92, 1, 1.08]) if case == "spread" else z)
    alarm = np.mean([(np.abs(z).max(1) > cut).mean() for z in sites])
    d = Q.borrowed_minus_learned(sites, [cut] * len(sites), draws=2000, seed=seed)
    return alarm, *(D.group_mean(d, GROUP, reps=2000) if panel == "brain" else (d.mean(), 0, 0))


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    lines = ["panel\tcase\tstudies\tfalse_alarms_before_the_fair_step\tdifference_in_points\tstandard_deviation\tinterval_above_zero\tinterval_below_zero"]
    with Pool() as pool:
        for panel in ("blood", "brain"):
            for case in CASES:
                r = np.array(pool.map(study, [(case, panel, i) for i in range(n)])); sd = r[:, 1].std(ddof=1)
                lo, hi = (r[:, 1] - 1.96 * sd, r[:, 1] + 1.96 * sd) if panel == "blood" else (r[:, 2], r[:, 3])
                lines.append(f"{panel}\t{CASES[case]}\t{n}\t{r[:, 0].mean():.3f}\t{100 * r[:, 1].mean():.1f}\t{100 * sd:.1f}\t{(lo > 0).mean():.2f}\t{(hi < 0).mean():.2f}")
                print(lines[-1], flush=True)
    if len(sys.argv) > 2:
        open(sys.argv[2], "w").write("\n".join(lines) + "\n")
