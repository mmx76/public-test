"""OpenBHB's people and bilateral measures, for this study's own chart. Uses P-0008's loader and institution names.
Usage: python3 openbhb_train.py P0008_ready_people.csv out_folder     (both outside the repository; prints counts only)
Left out: every site from UCLA (which ran CNP) and from the Institute of Psychology in Beijing (IPCAS, which runs CCNP).
Site codes in CoRR run alphabetically and none falls where Nathan Kline would, so no site is left out as a possible Nathan Kline site."""
import sys
import numpy as np, pandas as pd
from measures import REGIONS, bilateral
SEED = 20261225; SHARES = (.10, .25, .50)

if __name__ == "__main__":
    d = pd.read_csv(sys.argv[1]); out = sys.argv[2]; drop = d.institution.isin(["UCLA", "IPCAS"])
    print(len(d), "people;", int(drop.sum()), "left out at", d.site[drop].nunique(), "UCLA and IPCAS sites"); d = d[~drop].reset_index(drop=True)
    get = lambda kind: (np.column_stack([d[f"lh_{r}_{kind}"] for r in REGIONS]), np.column_stack([d[f"rh_{r}_{kind}"] for r in REGIONS]))
    m = bilateral(get("thickness"), get("area"), get("volume")); t = pd.concat([d[["id", "site", "age", "sex"]], m], axis=1)
    order = np.random.default_rng(SEED).permutation(len(t)); rank = np.empty(len(t), int); rank[order] = np.arange(len(t)); t.insert(4, "order", rank)   # the first share*n people form a smaller chart
    t.to_csv(f"{out}/openbhb_train.csv", index=False); print(len(t), "people at", t.site.nunique(), "sites, ages", t.age.min().round(1), "to", t.age.max().round(1), "| shares", [int(round(s * len(t))) for s in SHARES])
