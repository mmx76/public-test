"""Not in the plan: how much of H1 is the rounding rule? Written by AI (Claude).    python3 rounding.py D sets [output.csv]
The share of healthy people with at least one ordinary flag when a recorded blood test stands for half a step either side (the plan's rule),
when it is taken at face value, and when a random amount within the step is added back."""
import sys
from pathlib import Path
import numpy as np, pandas as pd
import study as T

D, sets = Path(sys.argv[1]), int(sys.argv[2]); S = T.load(D / "sites_blood_BCT.pkl"); g = np.random.default_rng(0); rows = []
for s, v in S.items():
    c = v["chart"]; h = c.half.copy(); L = [T.who(v, 39, d)[0] for d in range(sets)]; off = c.offsets(L)
    for rule in ("the plan's rule", "face value", "random within the step"):
        a = []
        for l, o in zip(L, off):
            c.half = h if rule.startswith("the plan") else 0 * h; x = np.maximum(c.x + g.uniform(-1, 1, c.x.shape) * h, 1e-6) if rule.startswith("random") else c.x
            up, lo = c.tails(x, np.arange(v["n"]), o); f = 2 * np.minimum(up, lo) < .05; w = v["w"].copy(); w[l] = 0; a.append([np.average(f.any(1), weights=w), np.average(f.mean(1), weights=w)])
        c.half = h; rows.append(dict(round=s, rule=rule, any_ordinary_flag=np.mean(a, 0)[0], one_test_flagged=np.mean(a, 0)[1]))
t = pd.DataFrame(rows); print(t.to_string()); print(t.groupby("rule")[["any_ordinary_flag", "one_test_flagged"]].mean().round(4))
if len(sys.argv) > 3: t.to_csv(sys.argv[3], index=False, float_format="%.4f")
