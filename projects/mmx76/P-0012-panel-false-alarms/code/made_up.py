"""Writes made-up people in the form of the two real tables, to try the whole run before any real file is used.
Written by AI (Claude).   python3 made_up.py folder"""
import sys
from pathlib import Path
import numpy as np, pandas as pd

D = Path(sys.argv[1]); D.mkdir(parents=True, exist_ok=True); g = np.random.default_rng(1)
R = np.full((8, 8), .1); R[:4, :4] = .7; np.fill_diagonal(R, 1); L = np.linalg.cholesky(R).T
T = [f"t{j}" for j in range(8)]


def values(N, site, sites, age, sex):
    a, b = g.normal(0, .4, (sites, 8)), g.normal(0, .06, (sites, 8)); z = g.standard_normal((N, 8)) @ L
    return (5 + 10 * np.arange(8)) * np.exp(.002 * age[:, None] + .05 * sex[:, None] + .1 * (a[site] + np.exp(b[site]) * z))


n = 900; N = 4 * n; r = np.repeat(np.arange(4), n); age, sex = g.integers(20, 80, N), g.integers(0, 2, N)
y = np.round(values(N, r, 4, age, sex), 1)
pd.DataFrame(dict(id=np.arange(N), round=np.array(["A", "B", "C", "D"])[r], age=age, sex=np.where(sex, "male", "female"), w=g.gamma(3, 1, N), stratum=g.integers(0, 15, N), psu=g.integers(1, 3, N),
                  **{t: y[:, j] for j, t in enumerate(T)})).to_csv(D / "blood_people.csv", index=False)
(D / "blood_tests.txt").write_text("\n".join(T) + "\n")
size = [200, 120, 100, 90, 90, 70, 66, 50, 48, 46] + [20] * 30; s = np.repeat(np.arange(40), size); N = len(s); age, sex = g.uniform(8, 80, N), g.integers(0, 2, N)
y = values(N, s, 40, age, sex)
pd.DataFrame(dict(id=np.arange(N), site=s, group=[f"g{i}" for i in s], fold=s % 5, age=age, sex=sex, **{t: y[:, j] for j, t in enumerate(T)})).to_csv(D / "brain_people.csv", index=False)
(D / "m204.txt").write_text("\n".join(T) + "\n")
