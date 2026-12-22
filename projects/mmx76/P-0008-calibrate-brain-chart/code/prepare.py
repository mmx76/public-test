"""Folds and sample rules of the plan (sections 3 and 4). Input: one row per person with id, study, institution,
site, age, sex and the measures. Never prints or saves anything about how measures sit against a chart."""
import numpy as np, pandas as pd
SEED, K = 20261222, 5
SHARED = {"ABIDE1", "ABIDE2", "CoRR"}            # grouped by institution, the rest by study

def groups(d):
    return np.where(d.study.isin(SHARED), "inst:" + d.institution.astype(str), "study:" + d.study.astype(str))

def folds(group):
    """Random split of whole groups into K folds of similar size: shuffled, then largest first to the smallest fold."""
    n = pd.Series(group).value_counts().sort_index(); g = np.random.default_rng(SEED)
    order = n.iloc[g.permutation(len(n))].sort_values(ascending=False, kind="stable"); size = np.zeros(K); f = {}
    for name, c in order.items(): k = int(size.argmin()); f[name] = k; size[k] += c
    return pd.Series(group).map(f).to_numpy()

def prepare(d, measures):
    ok = d[["age", "sex", "site"]].notna().all(axis=1) & (d[measures] > 0).all(axis=1) & np.isfinite(d[measures]).all(axis=1)
    d = d[ok].drop_duplicates("id").copy(); d["group"] = groups(d); d["fold"] = folds(d.group)
    assert (d.groupby("group").fold.nunique() == 1).all(); return d.reset_index(drop=True)
