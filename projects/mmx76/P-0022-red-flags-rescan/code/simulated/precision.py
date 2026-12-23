"""Made-up people only: does the plan's analysis give the right answer, and can the verdicts go either way?
Usage: python3 precision.py    (about 2 minutes on 4 cores; writes precision.tsv beside this file)

Each made-up study has the plan's design, less a few people lost to image quality: 82 rescanned on the same scanner
(47 B-B, 35 C-C) and 122 on another (40 A-B, 35 A-C, 47 B-O), with 68 regions each. Scanners differ in their average.
`r` is the typical scan-rescan correlation of a region, for the same and for another scanner; regions vary around it.
True values share a common factor across regions (correlation 0.48) and so do errors (0.32). `bad` is the share of
scans where every region reads 1.5 SD too low. The truth is the share that holds up in a very large made-up
population with known limits. The analysis follows PREREGISTRATION.md, sections 5 and 6."""
import pathlib
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from scipy.stats import norm, t as student

LINE, REGIONS, STUDIES = 2 / 3, 68, 1000
PAIRS = np.repeat([[1, 1], [2, 2], [0, 1], [0, 2], [1, 3]], [47, 35, 40, 35, 47], axis=0)   # scanners A, B, C, O
SAME = PAIRS[:, 0] == PAIRS[:, 1]
SPREAD = np.exp(.35 * norm.ppf((np.arange(REGIONS) + .5) / REGIONS))


def people(rng, n, rho, bad):
    draw = lambda c: np.sqrt(c) * rng.standard_normal((n, 1)) + np.sqrt(1 - c) * rng.standard_normal((n, REGIONS))
    person = draw(.48)
    return np.stack([person * np.sqrt(rho) + draw(.32) * np.sqrt(1 - rho) - 1.5 * (rng.random((n, 1)) < bad) for _ in (0, 1)])


def scores(y, scanners, X):
    """y: visits x people x regions. Remove scanner differences, estimated within people, then age, age squared and sex."""
    dummies = np.eye(4)[scanners]                                                    # people x visits x scanners
    moved = scanners[:, 0] != scanners[:, 1]
    effect = np.linalg.lstsq((dummies[:, 0] - dummies[:, 1])[moved], (y[0] - y[1])[moved], rcond=None)[0]
    y = np.stack([y[v] - dummies[:, v] @ effect for v in (0, 1)])
    design, both = np.vstack([X, X]), np.vstack(y)
    return (both - design @ np.linalg.lstsq(design, both, rcond=None)[0]).reshape(y.shape)


def low_flags(z):
    """Below the 2.5% quantile of everyone else's scores, both visits together."""
    n = z.shape[1]
    ranked = np.sort(z.reshape(2 * n, -1), axis=0)
    a, b = np.sort(np.stack([np.stack([np.searchsorted(ranked[:, j], z[v, :, j]) for j in range(z.shape[2])], 1) for v in (0, 1)]), axis=0)
    position = .025 * (2 * n - 1) - 1                                                # M + 1 = 2(n - 1) + 1; counting from 0
    def others(q):                                                                   # q-th smallest score without the person's own two
        q = np.where(a <= q, q + 1, q)
        q = np.where(b <= q, q + 1, q)
        return np.take_along_axis(ranked, q, axis=0)
    k = int(position)
    return z < others(k) + (position - k) * (others(k + 1) - others(k))


def held(z):
    """For each person: red flags also present at the other visit, and all red flags, both sides and both visits."""
    low, high = low_flags(z), low_flags(-z)
    return 2 * ((low[0] & low[1]) | (high[0] & high[1])).sum(1), (low | high).sum((0, 2))


def interval(num, den):
    n, p = len(num), num.sum() / den.sum()
    se = np.sqrt(n / (n - 1) * ((num - p * den) ** 2).sum()) / den.sum()
    half = student.ppf(.975, n - 1) * se / (p * (1 - p))
    return p, *(1 / (1 + np.exp(-(np.log(p / (1 - p)) + np.array([-half, half])))))


def each(num, den):
    """Every person with a red flag counts equally: the same interval, for the average of their own shares."""
    own = num[den > 0] / den[den > 0]
    return interval(own, np.ones(len(own)))


def rhos(r):
    return np.clip(1 - (1 - r) * SPREAD, .05, .999)


def studies(job):
    r, bad, seed, count = job
    rng, n = np.random.default_rng(seed), len(PAIRS)
    rho, out = np.where(SAME[:, None], rhos(r[0]), rhos(r[1])), []
    for _ in range(count):
        age, sex = rng.uniform(-1, 1, n), rng.random(n) < .5
        X = np.column_stack([np.ones(n), age, age ** 2, sex])
        offset = .5 * rng.standard_normal((4, REGIONS))
        y = people(rng, n, rho, bad) - .3 * age[:, None] + np.stack([offset[PAIRS[:, v]] for v in (0, 1)])
        num, den = held(scores(y, PAIRS, X))
        out.append(sum(([*interval(num[g], den[g]), *each(num[g], den[g])] for g in (SAME, ~SAME)), []))
    return np.array(out)


def truth(r, bad, rng, n=200000):
    """Same for both groups of scanners: known limits from the mixture of both groups in the study's proportions."""
    z = [people(rng, m, rhos(x), bad) for x, m in zip(r, (int(n * SAME.mean()), int(n * (~SAME).mean())))]
    lo, hi = np.quantile(np.concatenate([x.reshape(-1, REGIONS) for x in z]), [.025, .975], axis=0)
    out = []
    for x in z:
        num = 2 * (((x < lo)[0] & (x < lo)[1]) | ((x > hi)[0] & (x > hi)[1])).sum(1)
        den = ((x < lo) | (x > hi)).sum((0, 2))
        out.append((num.sum() / den.sum(), (num[den > 0] / den[den > 0]).mean()))
    return out


if __name__ == "__main__":
    rows = ["group\tr\tbad\ttrue_share\tmean_estimate\tinterval_width\tcoverage_of_truth\tsupported\tcontradicted"
            "\teach_true_share\teach_mean_estimate\teach_interval_width\teach_coverage_of_truth"]
    cases = [((.83, .78), 0), ((.83, .78), .05), ((.90, .85), 0), ((.93, .90), 0), ((.945, .945), 0), ((.97, .97), 0), ((.98, .98), 0)]
    with ProcessPoolExecutor(4) as pool:
        for i, (r, bad) in enumerate(cases):
            true = truth(r, bad, np.random.default_rng(1000 + i))
            o = np.concatenate(list(pool.map(studies, [(r, bad, 100 * i + j, STUDIES // 4) for j in range(4)])))
            for g, name in enumerate(("same scanner", "other scanner")):
                p, lo, hi, q, qlo, qhi = o[:, 6 * g:6 * g + 6].T
                t, u = true[g]
                rows.append(f"{name}\t{r[g]}\t{bad}\t{t:.3f}\t{p.mean():.3f}\t{(hi - lo).mean():.2f}\t{((lo <= t) & (t <= hi)).mean():.2f}\t{(hi < LINE).mean():.2f}\t{(lo > LINE).mean():.2f}"
                            f"\t{u:.3f}\t{q.mean():.3f}\t{(qhi - qlo).mean():.2f}\t{((qlo <= u) & (u <= qhi)).mean():.2f}")
    pathlib.Path(__file__).with_suffix(".tsv").write_text("\n".join(rows) + "\n"); print("\n".join(rows))
