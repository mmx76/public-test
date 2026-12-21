"""Compare combat.py's controls-only fit + apply with ComBatFamily output from verify_predict.R.
Usage: python verify_predict.py DIR"""
import sys
import numpy as np
import pandas as pd
import combat

d = sys.argv[1]
inp = pd.read_csv(f"{d}/verify_in.csv")
ref = pd.read_csv(f"{d}/verify_out_comfam.csv").to_numpy()
Y = inp.filter(like="X").to_numpy()
b = inp["batch"].to_numpy()
X = inp[["age", "sex"]].to_numpy()
c = inp["case"].to_numpy() == 0
mine = combat.apply(combat.fit(Y[c], b[c], X[c]), Y, b, X)
diff = float(np.max(np.abs(mine - ref)))
print(f"max abs difference vs ComBatFamily predict: {diff:.3g}")
sys.exit(0 if diff < 1e-6 else 1)
