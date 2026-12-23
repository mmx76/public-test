"""The two middle options, which use the reference site's correlations and the local people. Written by AI (Claude).
    python3 simulate_middle.py blood|brain [sites per case] [output.tsv]
Made-up sites with 19, 39, 59 or 79 local people and the full site adjustment. Each site has its own 200 healthy people to score."""
import itertools
import sys
from multiprocessing import Pool
import numpy as np
import panel as P, panels as Q, simulate as S, simulate_h2 as H

NEW = 200
SHOW = ("shared", "conformal") + Q.MIDDLE


def one(job):
    case, panel, N, seed = job
    g = np.random.default_rng(seed); R = H.blood_like() if panel == "blood" else H.brain_like(); m = len(R)
    w, v = np.linalg.eigh(R); A = v * np.sqrt(np.clip(w, 0, None))
    c = {"tighter": .45, "vary": g.uniform(0, .6)}.get(case, 0.)
    z = np.sqrt(1 - c) * (g.standard_normal((N + NEW, m)) @ A.T) + np.sqrt(c) * g.standard_normal((N + NEW, 1))
    z = H.tails(z, 10) if case == "heavy" else H.tails(z, 6) if case == "site tails" and seed % 2 else z
    z = z * g.choice([.92, 1, 1.08]) if case == "spread" else z
    adj = Q.Normal(g.normal(0, S.TA, m) + np.exp(g.normal(0, S.TB, m)) * z, S.TA, S.TB)
    ref = P.Reference(R, seed=seed); cut = 2 * P.ndtr(-np.quantile(ref.top, .95))
    a, k = Q.one_draw(adj, np.arange(N, N + NEW), np.arange(N), [np.arange(m)], [cut], refs=[ref])
    return [np.mean(a[x]) for x in SHOW] + [np.ravel(k[3., x])[0] for x in SHOW]


if __name__ == "__main__":
    panel, n = sys.argv[1], int(sys.argv[2])
    lines = ["panel\tlocal\tcase\tsites\tmethod\tfalse_alarms\tsites_above_10_percent\tcaught\tse_caught"]
    with Pool() as pool:
        for local, (case, words) in itertools.product(Q.SIZES, H.CASES.items()):
            r = np.array(pool.map(one, [(case, panel, local, i) for i in range(n)]))
            for i, m in enumerate(SHOW):
                lines.append(f"{panel}\t{local}\t{words}\t{n}\t{m}\t{r[:, i].mean():.3f}\t{(r[:, i] > .1).mean():.2f}\t{r[:, 4 + i].mean():.3f}\t{r[:, 4 + i].std() / n ** .5:.4f}")
                print(lines[-1], flush=True)
    if len(sys.argv) > 3:
        open(sys.argv[3], "w").write("\n".join(lines) + "\n")
