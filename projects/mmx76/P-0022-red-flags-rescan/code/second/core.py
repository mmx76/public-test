"""Second analysis of P-0022, written from the plan's text only.
Y[i, v] = measure of person i at visit v (0/1), for one region. scan[i, v] = scanner 0..3 = A,B,C,O."""
import numpy as np
from scipy import stats
SC = 'ABCO'
PAIRS = [(0, 1), (0, 2), (1, 3)]        # the chain: A-B, A-C, B-O

def leave_one_out_scores(Y, scan, age, male, head=None, averages=True, spread=True):
    """Score of each person at both visits, from a fit to everyone else. NaN where missing.
    Also returns mean sigma per scanner over fits (not used for anything but a check)."""
    n = len(Y); out = np.full((n, 2), np.nan)
    have = np.isfinite(Y).all(axis=1)   # a region missing at one visit drops the person for that region
    for p in range(n):
        if not have[p]: continue
        others = [i for i in range(n) if i != p and have[i]]
        f = fit(Y, scan, age, male, others, head, averages, spread)
        for v in (0, 1):
            out[p, v] = apply_fit(f, Y[p, v], scan[p, v], age[p], male[p], None if head is None else head[p, v])
    return out

def design_row(f, a, m, h):
    x = (a - f['a0']) / 10
    r = [1.0, x, x * x, m]
    if h is not None: r.append((h - f['h0']) / f['h1'])
    return r

def apply_fit(f, y, s, a, m, h):
    e = y - f['off'][s] - np.dot(design_row(f, a, m, h), f['beta'])
    return e / f['sigma'][s]

def fit(Y, scan, age, male, people, head=None, averages=True, spread=True):
    f = dict(a0=np.mean([age[i] for i in people]), h0=0., h1=1.)
    if head is not None:
        f['h0'] = head[people].mean(); f['h1'] = head[people].std()
    # step 1. change between visits = offset(scanner at visit 2) - offset(scanner at visit 1); no intercept
    off = np.zeros(4)
    if averages:
        R, d = [], []
        for i in people:
            s, t = scan[i]
            if s != t:
                row = np.zeros(4); row[t] += 1; row[s] -= 1
                R.append(row); d.append(Y[i, 1] - Y[i, 0])
        off = np.linalg.lstsq(np.array(R), np.array(d), rcond=None)[0]   # minimum norm: offsets sum to 0
    f['off'] = off
    # step 2. all scans, both visits
    X, z = [], []
    for i in people:
        for v in (0, 1):
            X.append(design_row(f, age[i], male[i], None if head is None else head[i, v]))
            z.append(Y[i, v] - off[scan[i, v]])
    X = np.array(X); z = np.array(z)
    f['beta'] = np.linalg.lstsq(X, z, rcond=None)[0]
    e = (z - X @ f['beta']).reshape(-1, 2)
    # step 3. spread from the people scanned on both scanners of a pair
    logs = np.zeros(4)
    if spread:
        ratio = {}
        for (s, t) in PAIRS:
            ss = tt = 0.0
            for k, i in enumerate(people):
                if set(scan[i]) == {s, t}:
                    ss += e[k, list(scan[i]).index(s)] ** 2
                    tt += e[k, list(scan[i]).index(t)] ** 2
            ratio[(s, t)] = 0.5 * np.log(ss / tt)        # log sigma_s - log sigma_t
        logs[0] = 0
        logs[1] = -ratio[(0, 1)]
        logs[2] = -ratio[(0, 2)]
        logs[3] = logs[1] - ratio[(1, 3)]
        logs -= logs.mean()
    f['sigma'] = np.exp(logs)
    return f

def limits(x):
    """2.5% and 97.5% quantiles at position 0.025(M+1) from each end."""
    x = np.sort(x); M = len(x); h = 0.025 * (M + 1); k = int(np.floor(h + 1e-12)); g = h - k
    lo = x[k - 1] + g * (x[k] - x[k - 1])
    hi = x[M - k] + g * (x[M - k - 1] - x[M - k])
    return lo, hi

def flags(S, rule='quantile'):
    """-1 thin, +1 thick, 0 none for one region; and z (score / SD of everyone else's scores)."""
    n = len(S); F = np.zeros((n, 2), int); Z = np.full((n, 2), np.nan)
    for p in range(n):
        if not np.isfinite(S[p]).all(): continue
        o = np.array([S[i, v] for i in range(n) if i != p for v in (0, 1) if np.isfinite(S[i, v])])
        sd = o.std(ddof=1); Z[p] = S[p] / sd
        if rule == 'quantile':
            lo, hi = limits(np.round(o, 9)); lo, hi = round(lo, 9), round(hi, 9)
            val = np.round(S[p], 9)
        else:
            lo, hi, val = -1.96, 1.96, Z[p]
        for v in (0, 1):
            F[p, v] = -1 if val[v] < lo else (1 if val[v] > hi else 0)
    return F, Z

def count(F, side=None, keep=None):
    """F[person, visit, region] -> d_i and m_i. side: only that sign. keep: mask over flags."""
    n = len(F); d = np.zeros(n); m = np.zeros(n)
    for i in range(n):
        for v in (0, 1):
            for r in range(F.shape[2]):
                a = F[i, v, r]
                if a == 0 or (side is not None and a != side): continue
                if keep is not None and not keep[i, v, r]: continue
                d[i] += 1
                m[i] += (F[i, 1 - v, r] == a)
    return d, m

def logit_ci(p, se, df):
    if not 0 < p < 1: return np.nan, np.nan
    h = stats.t.ppf(.975, df) * se / (p * (1 - p)); L = np.log(p / (1 - p))
    return 1 / (1 + np.exp(-(L - h))), 1 / (1 + np.exp(-(L + h)))

def share(d, m):
    n = len(d); D = d.sum()
    if D == 0: return dict(p=np.nan, lo=np.nan, hi=np.nan, se=np.nan, n=n, d=0, m=0)
    p = m.sum() / D
    se = np.sqrt(n / (n - 1) * ((m - p * d) ** 2).sum()) / D
    lo, hi = logit_ci(p, se, n - 1)
    return dict(p=p, lo=lo, hi=hi, se=se, n=n, d=int(D), m=int(m.sum()))

def share_person(d, m):
    q = m[d > 0] / d[d > 0]; k = len(q); p = q.mean(); se = q.std(ddof=1) / np.sqrt(k)
    lo, hi = logit_ci(p, se, k - 1)
    return dict(p=p, lo=lo, hi=hi, se=se, n=k, d=int(d.sum()), m=int(m.sum()))

def verdict(r):
    return 'supported' if r['hi'] < 2/3 else 'contradicted' if r['lo'] > 2/3 else 'inconclusive'

def icc_a1(x):
    """two-way ANOVA, absolute agreement, single measurement: ICC(A,1)"""
    x = x[np.isfinite(x).all(axis=1)]; n, k = x.shape; g = x.mean()
    msr = k * ((x.mean(1) - g) ** 2).sum() / (n - 1)
    msc = n * ((x.mean(0) - g) ** 2).sum() / (k - 1)
    mse = ((x - x.mean(1, keepdims=True) - x.mean(0) + g) ** 2).sum() / ((n - 1) * (k - 1))
    return (msr - mse) / (msr + (k - 1) * mse + k / n * (msc - mse))

def normal_share(r):
    """P(flagged again, same side | flagged) for a bivariate normal, 2.5% each side."""
    from scipy.integrate import quad
    if r >= 1: return 1.0
    c = stats.norm.ppf(.025)
    return quad(lambda x: stats.norm.pdf(x) * stats.norm.cdf((c - r * x) / np.sqrt(1 - r * r)), -12, c, epsabs=1e-12)[0] / .025

def run(Y, scan, age, male, head=None, averages=True, spread=True, rule='quantile'):
    """Y[person, visit, region]"""
    S = np.stack([leave_one_out_scores(Y[:, :, r], scan, age, male, head, averages, spread) for r in range(Y.shape[2])], axis=2)
    return (S,) + flag_all(S, rule)

def flag_all(S, rule='quantile'):
    FZ = [flags(S[:, :, r], rule) for r in range(S.shape[2])]
    return np.stack([a for a, _ in FZ], 2), np.stack([b for _, b in FZ], 2)
