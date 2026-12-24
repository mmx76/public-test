"""A made-up copy of the whole input, to run every script before any brain measure is opened: made-up people whose measures follow the OpenBHB chart's
curves (or those curves with a wrong age slope), with a made-up shift at each site and scanner.
Usage: python3 made_up_study.py data_folder private_out [slope error in SDs per SD of age, default 0]     (uses only the charts from data_folder, nothing about the test studies)"""
import os, sys
import numpy as np, pandas as pd
from engine import standard
from run import ALL, read_chart
from measures import GLOBAL4
root, out = sys.argv[1:3]; wrong = float(sys.argv[3]) if len(sys.argv) > 3 else 0.; rng = np.random.default_rng(11); os.makedirs(out, exist_ok=True)
if not os.path.exists(f"{out}/charts"): os.symlink(os.path.abspath(f"{root}/charts"), f"{out}/charts")
SITES = dict([("BHRC-1", ("BHRC", 155, 6.6, 13.7)), ("BHRC-2", ("BHRC", 387, 5.9, 14.3)), ("Colornest", ("CCNP", 177, 6.5, 17.9)), ("HBNsiteCBIC", ("HBN", 561, 6, 21.9)), ("HBNsiteRU", ("HBN", 471, 6, 21.8)), ("HBNsiteSI", ("HBN", 251, 6, 21.8)), ("NKI", ("NKI", 900, 6.2, 85.6)), ("PNC1", ("PNC", 900, 8.2, 23)), ("CNP", ("CNP", 110, 21, 50)), ("DLBS", ("DLBS", 464, 21, 87.9)), ("IDEAS", ("IDEAS", 100, 17.5, 57.5))]); rows = []
for s, (c, n, lo, hi) in SITES.items():
    age = lo + (hi - lo) * rng.beta(1.5, 1.5, n); male = rng.integers(0, 2, n); scan = rng.random(n) < .3 if s in ("CNP", "IDEAS") else np.zeros(n, bool); ch = read_chart(root, "openbhb", age, male, ALL); sg = np.exp(ch.lsig); th = 1 / (sg * ch.nu) ** 2
    ly = ch.lmu + np.log(rng.gamma(th) / th) / ch.nu + rng.normal(0, .05, len(ALL)) + scan[:, None] * rng.normal(0, .05, len(ALL)) + wrong * sg * standard(age)[:, None] * rng.choice([-1, 1], len(ALL))
    d = pd.DataFrame(np.exp(ly), columns=ALL); d[GLOBAL4] = np.exp(rng.normal(12, .1, (n, 4))); d.insert(0, "pfactor", rng.normal(size=n)); d.insert(0, "male", male); d.insert(0, "age", age); d.insert(0, "group", "control" if s in ("CNP", "IDEAS") else "all"); d.insert(0, "scanner", [f"{s}-{int(x)}" for x in scan]); d.insert(0, "site", s); d.insert(0, "cohort", c); rows.append(d)
    if s in ("CNP", "IDEAS"): p = d.sample(40, random_state=1).copy(); p["group"] = {"CNP": "schizophrenia", "IDEAS": "left temporal, sclerosis"}[s]; rows.append(p)
pd.concat(rows).to_csv(f"{out}/tests.csv", index=False); print("made-up people:", sum(map(len, rows)))
