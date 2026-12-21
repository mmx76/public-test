"""How much the few people at the ends of the age range drive the main result (post hoc, not in ../PLAN.md).

Repeats the N* calculation of simulate.py after leaving out 0, 1, 2, 3 or 5 years at each end of 45-80.
Same seeds and replicates as the main run. Usage: python3 trimmed_ages.py   (about 30 s on 4 cores)
Writes ../results/trimmed_ages.csv. criterion "bias removed" is the plan's MAE_fl; "as defined" is the paper's.
"""
import csv, os, sys
from multiprocessing import Pool
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import simulate as K  # noqa: E402

SEED_AGES, SEED_A = 14045411593314804217, 10559243180952191980

if __name__ == "__main__":
    rows = []
    with Pool(4) as pool:
        for design in "MP":
            jobs = [("ii", "sliwin", design, n, K.REPS_A_BIG if n == 50000 else K.REPS_A, SEED_AGES, SEED_A)
                    for n in K.NGRID]
            res = dict(pool.map(K.arm_a_cell, jobs, chunksize=1))
            w = K.weights(design)
            for j, p in enumerate(K.P_LIST):
                E = {n: res["ii", "sliwin", design, n][:, j] for n in K.NGRID}
                for crit, floor in (("bias removed", np.nanmean(E[50000], 0)), ("as defined", 0.0)):
                    for t in (0, 1, 2, 3, 5):
                        s = slice(t, len(K.AGES) - t)
                        m = np.array([np.nanmean(np.abs(E[n] - floor), 0) for n in K.NGRID])[:, s]
                        eq = K.nstar(K.NGRID, m.mean(1), p / 4)
                        part = K.nstar(K.NGRID, m @ w[s] / w[s].sum(), p / 4)
                        rows.append(dict(ages=design, p=p, criterion=crit, first_age=45 + t, last_age=80 - t,
                                         Nstar_eq=eq[1] or round(eq[0]), Nstar_part=part[1] or round(part[0]),
                                         ratio="" if eq[1] or part[1] else round(part[0] / eq[0], 3)))
    with open(os.path.join(HERE, "..", "results", "trimmed_ages.csv"), "w", newline="") as fh:
        wr = csv.DictWriter(fh, rows[0].keys())
        wr.writeheader()
        wr.writerows(rows)
    for r in rows:
        if r["p"] == 0.01:
            print(*r.values())
