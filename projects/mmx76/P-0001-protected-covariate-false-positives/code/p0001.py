"""Designs, methods and tests for the P-0001 pre-registration (sections 4 to 6)."""
import numpy as np
import pandas as pd
from patsy import dmatrix
from scipy import stats

import combat

FEATURES = None  # set from rbc_sample.FEATURES by the runners
D_VALUES = [0.0, 0.5, 1.0, 1.5, 2.0]
C_VALUES = [0.0, 0.5, 1.0, 1.5, 2.0]
CASE_METHODS = ["A0", "A1", "A2", "A3", "A1s", "A2s"]
CONT_METHODS = ["B0", "B1", "B3", "B1s"]


def covariates(age, sex):
    """Age as a natural cubic regression spline (3 df, centred) and sex (0/1)."""
    spl = np.asarray(dmatrix("cr(age, df=3, constraints='center') - 1", {"age": age}))
    return np.column_stack([spl, sex])


def site_dummies(site, S):
    D = np.zeros((len(site), S))
    D[np.arange(len(site)), site] = 1.0
    return D[:, 1:]


def ols_t(Y, X, j):
    """Two-sided p values for column j of X (X includes an intercept), all features at once."""
    n, k = X.shape
    XtXi = np.linalg.inv(X.T @ X)
    B = XtXi @ X.T @ Y
    rss = ((Y - X @ B) ** 2).sum(axis=0)
    se = np.sqrt(rss / (n - k) * XtXi[j, j])
    t = B[j] / se
    return 2 * stats.t.sf(np.abs(t), n - k)


def draw_case(site, S, d, rng, share=0.3):
    z = rng.choice([-1.0, 1.0], S)
    ps = 1 / (1 + np.exp(-(np.log(share / (1 - share)) + d * z)))
    case = np.zeros(len(site))
    for s in range(S):
        idx = np.flatnonzero(site == s)
        k = int(np.clip(round(ps[s] * len(idx)), 5, len(idx) - 5))
        case[rng.choice(idx, k, replace=False)] = 1.0
    return case


def draw_cont(site, S, c, rng):
    z = rng.choice([-1.0, 1.0], S)
    return c * z[site] + rng.normal(size=len(site))


def shuffle_within(x, site, rng):
    out = x.copy()
    for s in np.unique(site):
        idx = np.flatnonzero(site == s)
        out[idx] = x[rng.permutation(idx)]
    return out


def cramers_v(case, site, S):
    tab = np.array([[np.sum((site == s) & (case == k)) for k in (0, 1)] for s in range(S)])
    chi2 = stats.chi2_contingency(tab, correction=False)[0]
    return float(np.sqrt(chi2 / len(case)))


def r2_on_site(x, site):
    m = pd.Series(x).groupby(site).transform("mean").to_numpy()
    return float(1 - np.var(x - m) / np.var(x))


def run_case(Y, site, S, C, case):
    """p values (method -> array over features) for one draw of case status."""
    n = len(site)
    one = np.ones((n, 1))
    Xd = np.column_stack([one, case, C])
    Xs = np.column_stack([Xd, site_dummies(site, S)])
    out = {"A0": ols_t(Y, Xs, 1)}
    Y1 = combat.combat(Y, site, np.column_stack([C, case]))
    out["A1"] = ols_t(Y1, Xd, 1)
    out["A1s"] = ols_t(Y1, Xs, 1)
    ctrl = case == 0
    Y2 = combat.apply(combat.fit(Y[ctrl], site[ctrl], C[ctrl]), Y, site, C)
    out["A2"] = ols_t(Y2, Xd, 1)
    out["A2s"] = ols_t(Y2, Xs, 1)
    out["A3"] = ols_t(combat.combat(Y, site, C), Xd, 1)
    return out


def run_cont(Y, site, S, C, x):
    n = len(site)
    one = np.ones((n, 1))
    Xd = np.column_stack([one, x, C])
    Xs = np.column_stack([Xd, site_dummies(site, S)])
    out = {"B0": ols_t(Y, Xs, 1)}
    Y1 = combat.combat(Y, site, np.column_stack([C, x]))
    out["B1"] = ols_t(Y1, Xd, 1)
    out["B1s"] = ols_t(Y1, Xs, 1)
    out["B3"] = ols_t(combat.combat(Y, site, C), Xd, 1)
    return out


def summarize(reps, V):
    """reps: list of dicts with keys method -> p values. Returns one row per method."""
    rows = []
    for m in reps[0]:
        P = np.vstack([r[m] for r in reps])           # replicates x features
        share05 = (P < 0.05).mean(axis=1)
        share10 = (P < 0.10).mean(axis=1)
        fpr = share05.mean()
        se = share05.std(ddof=1) / np.sqrt(len(share05))
        rows.append(dict(method=m, replicates=len(share05), fpr=fpr, lo=fpr - 1.96 * se, hi=fpr + 1.96 * se,
                         fpr_at_010=share10.mean(), fwer_bonf=(P < 0.05 / V).any(axis=1).mean(),
                         verdict=("causes false positives" if fpr - 1.96 * se > 0.10
                                  else "under cutoff" if fpr + 1.96 * se <= 0.10 else "inconclusive")))
    return rows


def per_feature(reps, features):
    rows = []
    for m in reps[0]:
        P = np.vstack([r[m] for r in reps])
        for v, f in enumerate(features):
            rows.append(dict(method=m, feature=f, fpr=(P[:, v] < 0.05).mean()))
    return rows
