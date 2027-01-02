"""The checks in CHECK-2026-12-23-machines.md. Prints differences only, never a volume.

Usage: python3 machines.py FOLDER META_DIR [types|third|batch] ...   (FOLDER holds volumes/ and check/)
types: 2.6 against 2.3 GHz. third: 2.1 GHz against the others. batch: scans measured in batches against one start for each scan.
"""
import json, sys
import numpy as np, pandas as pd
import tables as T

root, meta, which = sys.argv[1], sys.argv[2], sys.argv[3:] or ["types", "third", "batch"]
A, _ = T.synthseg(f"{root}/volumes"); X = T.MEASURES + ["head"]
SETS = {"types": [("check/worker0", "check/worker1"), ("check/again", "volumes")], "third": [("check/third", "volumes")], "batch": [("check/batch", "volumes")]}
ds = A.index.str.split("__").str[0]; site = pd.Series(ds, A.index)
pan = T.participants(meta, "ds007522").site; w = ds == "ds007522"; site[w] = A.index[w].str.split("__").str[1].map(pan)
logv = lambda x: x.assign(**{"lateral ventricle": np.log(x["lateral ventricle"])})       # ventricles are analyzed on a log scale
L = logv(A[X])
sd = np.sqrt(L.groupby(site).var().mul(site.value_counts() - 1, axis=0).sum() / (len(L) - site.nunique()))
for name in which:
    pairs = []
    for a, b in SETS[name]:
        p, q = T.synthseg(f"{root}/{a}")[0], A if b == "volumes" else T.synthseg(f"{root}/{b}")[0]; k = p.index.intersection(q.index)
        if name == "types":
            assert (p.fast[k] == 1).all() and (q.fast[k] == 0).all()
        else:
            assert len(k) == len(p) and (p.third[k] == 0).all() and (q.third[k] == (name == "third")).all()
        pairs.append(logv(p.loc[k, X]) - logv(q.loc[k, X]))
    d = pd.concat(pairs) / sd; o = pd.DataFrame(dict(mean=d.mean(), sd=d.std(), largest=d.abs().max()))
    ok = (o["mean"].abs() < .02).all() and (o.sd < .1).all()
    print(f"\n{name}: {len(d)} pairs, {'passes' if ok else 'FAILS'}"); print(o.round(4))
