"""Simulated panels: which method catches more, from unrelated to tightly related tests. Written by AI (Claude).
    python3 simulate.py [sites per case] [output.tsv] [seed]
Made-up z-scores only. Each simulated site moves the chart by a random amount, as in P-0008, and is adjusted with n local people."""
import sys
from multiprocessing import Pool
import numpy as np
import panel as P

TA, TB = .6, .11            # spread between sites, in SDs between people and in log spread (P-0008, section 6)
NEW = 20                    # healthy new people per site
SEED = int(sys.argv[3]) if len(sys.argv) > 3 and sys.argv[0].endswith("simulate.py") else 20261223
METHODS = ("usual", "bonferroni", "bh", "shared", "conformal")


def equal(m, r):
    return np.full((m, m), float(r)) + (1 - r) * np.eye(m)


def blocks(m, size, r):
    g = np.arange(m) // size
    return np.where(g[:, None] == g, float(r), 0) + (1 - r) * np.eye(m)


def one_factor(m, lo, hi):
    f = np.linspace(lo, hi, m); R = np.outer(f, f); np.fill_diagonal(R, 1); return R


def site(g, A, n, shifts, ks, c_shared):
    m = len(A)
    a, b = g.normal(0, TA, m), g.normal(0, TB, m)
    x = a + np.exp(b) * (g.standard_normal((n + NEW, m)) @ A.T)
    local, new = x[:n], x[n:]

    def flags(y):
        p = P.chart_p(y, local, TA, TB)
        return dict(usual=p < P.ALPHA, bonferroni=P.bonferroni(p), bh=P.benjamini_hochberg(p), shared=p <= c_shared,
                    conformal=P.conformal(*P.with_new_person(y, local, TA, TB)))
    out = [f.any(1).mean() for f in flags(new).values()]
    for k in ks:
        for s in shifts:
            H = np.zeros((NEW, m), bool)
            np.put_along_axis(H, np.argsort(g.random((NEW, m)), 1)[:, :k], True, 1)
            f = flags(new + H * s * np.exp(b) * g.choice([-1, 1], (NEW, m))).values()
            out += [v[H].mean() for v in f] + [(v & ~H).any(1).mean() for v in f]
    return out


def case(job):
    name, R, n, sites, shifts, ks = job
    w, v = np.linalg.eigh(R); A = v * np.sqrt(np.clip(w, 0, None)); me = P.effective_tests(R)
    g = np.random.default_rng(SEED)
    r = np.array([site(g, A, n, shifts, ks, P.ALPHA / me) for _ in range(sites)])
    return name, len(R), n, me, P.nyholt(R), P.li_ji(R), P.galwey(R), r.mean(0), r.std(0) / sites ** .5, \
        [((r[:, i + 4] - r[:, i + 1]).mean(), (r[:, i + 4] - r[:, i + 1]).std() / sites ** .5) for i in range(5, r.shape[1], 10)]


def cases(sites):
    for m, S in ((6, sites), (19, sites), (204, max(sites // 8, 50))):
        for n in (19, 39, 59, 79):
            for r in (0, .2, .4, .5, .6, .7, .8, .9):
                yield f"equal {r}", equal(m, r), n, S, (3,), (1,)
            for size in (3, 6) if m > 6 else (3,):
                for r in (.5, .7, .9):
                    yield f"blocks of {size}, {r}", blocks(m, size, r), n, S, (3,), (1,)
            for lo, hi in ((0, .9), (.4, .9)):
                yield f"one factor {lo}-{hi}", one_factor(m, lo, hi), n, S, (3,), (1,)


if __name__ == "__main__":
    sites = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
    lines = ["structure\ttests\tlocal\teffective\tshare\tnyholt\tli_ji\tgalwey\t" + "\t".join(f"alarm_{x}" for x in METHODS)
             + "\t" + "\t".join(f"catch_{x}" for x in METHODS) + "\tconformal_minus_bonferroni\tse"]
    with Pool() as pool:
        for name, m, n, me, a, b, c, r, _, d in pool.imap(case, cases(sites), chunksize=1):
            lines.append("\t".join([name, str(m), str(n), f"{me:.1f}", f"{me / m:.3f}", f"{a:.1f}", f"{b:.1f}", f"{c:.1f}"]
                                   + [f"{x:.4f}" for x in r[:10]] + [f"{d[0][0]:.4f}", f"{d[0][1]:.4f}"]))
            print(lines[-1], flush=True)
    if len(sys.argv) > 2:
        open(sys.argv[2], "w").write("\n".join(lines) + "\n")
