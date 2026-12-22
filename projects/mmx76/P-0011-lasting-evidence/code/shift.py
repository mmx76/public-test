"""How far effects move between studies, and how much evidence that leaves. Written by AI (Claude).

An effect is a coefficient from a survey-weighted linear regression. Two of them, old and new, come with a 2 x 2
covariance matrix that allows for the survey's strata and clusters, and for people who are in both.
"""
import numpy as np

CLEAR = 3.2415                                 # 1.960 + 1.282: a study with this effect has 90% power at two-sided 5%
GRID = np.round(np.arange(-3, 3.0001, .025), 3) # possible relative shifts, (new - old) / old


# --- effects ---------------------------------------------------------------------------------------------------------
def effect(d, cycles=None, who=None, use=None):
    """Coefficient of the exposure (first column) and each person's influence on it.
    Every cycle has its own intercept and the same total weight."""
    keep = np.ones(len(d["y"]), bool) if who is None else who.copy()
    if cycles is not None:
        keep &= np.isin(d["cycle"], cycles)
    x = d["x"][keep][:, [0] + [d["names"].index(u) for u in use]]
    y, w, c = d["y"][keep], d["w"][keep].copy(), d["cycle"][keep]
    x, y = x.astype(float).copy(), y.astype(float).copy()
    for k in np.unique(c):
        i = c == k
        w[i] /= w[i].sum()
        x[i] -= w[i] @ x[i]
        y[i] -= w[i] @ y[i]
    x = x[:, np.r_[True, (x[:, 1:] ** 2).sum(0) > 0]]                    # a category nobody belongs to is left out
    bread = np.linalg.inv((x * w[:, None]).T @ x)
    b = bread @ (x * w[:, None]).T @ y
    influence = np.zeros(len(keep))
    influence[keep] = (x @ bread[0]) * w * (y - x @ b)
    return b[0], influence


def covariance(d, influences):
    """Between clusters within strata, as the survey's analytic guidelines recommend (linearization)."""
    strata, s = np.unique(d["stratum"], return_inverse=True)
    psu = s * 10 + d["psu"].astype(int)
    ids, k = np.unique(psu, return_inverse=True)
    z = np.stack([np.bincount(k, i, len(ids)) for i in influences], 1)
    of = ids // 10
    n = np.bincount(of, minlength=len(strata))
    mean = np.stack([np.bincount(of, z[:, j], len(strata)) for j in range(z.shape[1])], 1) / n[:, None]
    e = (z - mean[of]) * np.sqrt(np.where(n > 1, n / np.maximum(n - 1, 1), 0))[of, None]
    return e.T @ e


def freedom(d, who):
    """Clusters minus strata, the survey's rule for degrees of freedom."""
    s = d["stratum"][who]
    return len(np.unique(s * 10 + d["psu"][who])) - len(np.unique(s))


def two(d, old, new):
    (a, i), (b, j) = effect(d, **old), effect(d, **new)
    return np.array([a, b]), covariance(d, [i, j])


# --- relative shifts, with the sampling noise taken out ----------------------------------------------------------------
def likelihood(theta, V, grid=GRID):
    """For each pair, how well each relative shift fits. If new = (1 + g) old, then new - (1 + g) old has mean zero,
    whatever the old effect is, so noise in both estimates is allowed for (Fieller's argument)."""
    theta, V, r = np.asarray(theta), np.asarray(V), 1 + grid
    c = theta[:, 1, None] - r * theta[:, 0, None]
    v = V[:, 1, 1, None] + r ** 2 * V[:, 0, 0, None] - 2 * r * V[:, 0, 1, None]
    return np.exp(-c ** 2 / (2 * v))


def mixture(L, weight, steps=300):
    """The distribution of true shifts that makes the estimates most likely, with no assumed shape (EM on a grid).
    weight: (repeats, pairs), how often each pair counts."""
    p = np.full((len(weight), L.shape[1]), 1 / L.shape[1])
    total = weight.sum(1, keepdims=True)
    for _ in range(steps):
        p = p * ((weight / np.maximum(p @ L.T, 1e-300)) @ L) / total
    return p


def kept(shift):
    """Share of the old evidence that is left when the allowance is as large as the shift."""
    return np.clip(1 - np.abs(shift), 0, None) ** 2


def summarise(theta, V, outcome, reps=2000, seed=20261222):
    """Average share of evidence kept, and the allowance that would have been enough for 9 in 10 pairs.
    95% intervals from resampling whole outcomes, so that an outcome's exposures stay together."""
    ids, k = np.unique(outcome, return_inverse=True)
    draw = np.random.default_rng(seed).multinomial(len(ids), np.full(len(ids), 1 / len(ids)), size=reps)
    weight = np.vstack([np.ones(len(k)), draw[:, k]]).astype(float)
    p = mixture(likelihood(theta, V), weight)
    size = np.unique(np.abs(GRID))
    cdf = np.stack([p[:, np.abs(GRID) <= s + 1e-9].sum(1) for s in size], 1)
    enough = size[np.argmax(cdf >= .9 - 1e-9, 1)]
    k_, naive = p @ kept(GRID), np.asarray(theta)
    out = {"pairs": len(k), "outcomes": len(ids)}
    for name, v in (("kept", k_), ("enough", enough)):
        out |= {name: float(v[0]), name + "_low": float(np.quantile(v[1:], .025)), name + "_high": float(np.quantile(v[1:], .975))}
    out["kept_if_noise_ignored"] = float(kept(naive[:, 1] / naive[:, 0] - 1).mean())
    return out


# --- does change build up? ----------------------------------------------------------------------------------------------
NEAR, FAR = (1, 2, 3, 4), (5, 6, 7, 8, 9)      # cycles apart


def spread(b, v):
    """Mean squared true difference between cycles near and far apart, for one pair. b, v: per cycle.
    Subtracting the two variances removes the sampling noise on average."""
    out = []
    for lags in (NEAR, FAR):
        q = [(b[i] - b[i + L]) ** 2 - v[i] - v[i + L] for L in lags for i in range(len(b) - L)]
        out.append(np.mean(q))
    return out


def steps_apart(lags, n=10):
    return np.mean([L for L in lags for _ in range(n - L)])


TYPICAL = .2                                   # keeps a few very precise pairs from deciding everything


def build_up(near, far, scale, noise, outcome, reps=10_000, seed=20261222):
    """near, far: mean squared differences per pair. scale: squared overall effect per pair. noise: average sampling
    variance of one cycle. Pairs measured more precisely, relative to their effect, count for more.
    grows: far minus near. short_of_drift: far minus what a steady random drift would make of near."""
    near, far = np.asarray(near) / scale, np.asarray(far) / scale
    w = (np.asarray(noise) / scale + TYPICAL ** 2) ** -2.
    w = w / w.sum()
    ratio = steps_apart(FAR) / steps_apart(NEAR)
    ids, k = np.unique(outcome, return_inverse=True)
    draw = np.random.default_rng(seed).multinomial(len(ids), np.full(len(ids), 1 / len(ids)), size=reps)[:, k]
    out = {"near": w @ near, "far": w @ far, "ratio_if_drift": ratio}
    for name, v in (("grows", far - near), ("short_of_drift", far - ratio * near)):
        m = draw @ (w * v) / (draw @ w)
        out |= {name: w @ v, name + "_low": np.quantile(m, .025), name + "_high": np.quantile(m, .975)}
    return {a: float(b) for a, b in out.items()}


# --- the evidence curve ---------------------------------------------------------------------------------------------------
def curve(x, t, s, df, g=9.):
    """E(t): evidence against "the effect is t" from an estimate x with an estimated standard error s on df degrees of
    freedom. The ratio of two t densities, the wider one by sqrt(1 + g), so it averages exactly 1 if (x - t) / s has a
    t distribution."""
    q = ((x - t) / s) ** 2
    return np.exp(-.5 * np.log1p(g) + (df + 1) / 2 * (np.log1p(q / df) - np.log1p(q / (df * (1 + g)))))


def worst(x, d, s, df, g=9.):
    """The least evidence over all effects within d of zero."""
    return curve(x, np.clip(x, -d, d), s, df, g)
