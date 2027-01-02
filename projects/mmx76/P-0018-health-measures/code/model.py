"""Prices, the prediction model and the share explained. No data are read here."""
import numpy as np

PERSON = 450                                                 # dollars; ranges are in the plan
PRICE = {"questions": 25, "exam": 50, "blood": 100}
SMALL, LARGE = 100_000, 1_000_000
PENALTIES = 10.0 ** np.arange(0, 4.6, 0.5)                   # one is chosen in each study


def people_for(budget, kinds, person=PERSON, price=PRICE):
    """How many people a budget pays for when everyone gets these kinds of measures."""
    return int(budget // (person + sum(price[k] for k in kinds)))


def share_explained(y, chance, w):
    """1 minus the weighted squared error, over that of giving everyone the overall rate."""
    overall = np.average(y, weights=w)
    return 1 - np.average((y - chance) ** 2, weights=w) / np.average((y - overall) ** 2, weights=w)


def fit(x, y, free, penalties=PENALTIES):
    """Logistic regression in which the first `free` measures are not shrunk and the others share one ridge penalty.

    x has a column for each measure, already on a common scale. The penalty with the lowest AIC wins, counting
    effective parameters (le Cessie and van Houwelingen 1992) and with the correction for small samples (Hurvich and
    Tsai 1989). Without that correction, small studies overfit badly. Returns the coefficients, intercept first.
    """
    n, p = x.shape
    z = np.c_[np.ones(n), x]
    shrink = np.r_[np.zeros(1 + free), np.ones(p - free)]
    b, best = np.zeros(p + 1), (np.inf, None)
    b[0] = np.log((y.sum() + 0.5) / (n - y.sum() + 0.5))
    for lam in (penalties[::-1] if p > free else [0.0]):     # from strong to weak, each starting from the last
        d = lam * shrink + 1e-6                              # the tiny ridge keeps a study with few deaths solvable
        for _ in range(30):
            m = 1 / (1 + np.exp(-(z @ b)))
            v = np.maximum(m * (1 - m), 1e-9)
            information = (z * v[:, None]).T @ z
            step = np.linalg.solve(information + np.diag(d), z.T @ (y - m) - d * b)
            b = b + step * min(1, 4 / max(np.abs(step).max(), 1e-12))
            if np.abs(step).max() < 1e-4:
                break
        eta = z @ b
        deviance = 2 * np.sum(np.logaddexp(0, eta) - y * eta)
        used = np.trace(np.linalg.solve(information + np.diag(d), information))
        score = deviance + 2 * used + 2 * used * (used + 1) / max(n - used - 1, 1e-3)
        if score < best[0]:
            best = (score, b.copy())
    return best[1]


def study(x, y, x_new, free):
    """What a study would do: fill gaps with its own averages, scale, fit, and give new people their chance of dying."""
    middle = np.nanmean(x, axis=0)
    x = np.where(np.isnan(x), middle, x)
    scale = x.std(axis=0)
    scale[scale == 0] = 1
    b = fit((x - middle) / scale, y, free)
    x_new = np.where(np.isnan(x_new), middle, x_new)
    return 1 / (1 + np.exp(-(b[0] + ((x_new - middle) / scale) @ b[1:])))


def weighted_c(y, chance, w):
    """Weighted chance that someone who died was given a higher chance of dying than someone who didn't. Ties count half."""
    order = np.argsort(chance, kind="stable")
    y, chance, w = y[order], chance[order], w[order]
    alive = np.r_[0, np.cumsum(w * (1 - y))]
    low, high = np.searchsorted(chance, chance, "left"), np.searchsorted(chance, chance, "right")
    return np.sum(w * y * (alive[low] + alive[high]) / 2) / (np.sum(w * y) * alive[-1])
