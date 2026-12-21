"""Check combat.py against neuroCombat (Python) on simulated data.

Usage: python verify_combat.py PATH_TO_NEUROCOMBAT_SOURCE
Prints the largest absolute difference; it must be below 1e-6.
"""
import sys
import numpy as np
import pandas as pd

sys.path.insert(0, sys.argv[1])
from neuroCombat import neuroCombat  # noqa: E402
import combat  # noqa: E402

rng = np.random.default_rng(1)
n, V, S = 600, 20, 5
batch = rng.integers(0, S, n)
age = rng.uniform(5, 22, n)
sex = rng.integers(0, 2, n)
case = rng.integers(0, 2, n)
Y = (rng.normal(size=(n, V)) * (1 + 0.3 * batch[:, None]) + rng.normal(size=(S, V))[batch]
     + 0.1 * age[:, None] + 5)
covars = pd.DataFrame(dict(batch=batch, age=age, sex=sex, case=case))
ref = neuroCombat(dat=Y.T, covars=covars, batch_col="batch",
                  continuous_cols=["age", "sex", "case"])["data"].T
mine = combat.combat(Y, batch, np.column_stack([age, sex, case]))
diff = float(np.max(np.abs(ref - mine)))
print(f"max abs difference vs neuroCombat: {diff:.3g}")
sys.exit(0 if diff < 1e-6 else 1)
