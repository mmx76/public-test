"""Checks of the models in analyze.py against other software and by hand. Run: python3 test_models.py"""
import numpy as np
import statsmodels.api as sm
from sklearn.linear_model import Ridge

import analyze

rng = np.random.default_rng(7)

# 1. Ridge: the penalty from generalized cross-validation written out with the full hat matrix, the fit from scikit-learn
for n, p in ((222, 12), (129, 16), (129, 155), (150, 40)):
    for _ in range(5):
        x = rng.normal(size=(n, p)) * rng.uniform(0.1, 50, p) + 0.5 * rng.normal(size=(n, 1)) + 3
        y = x[:, :3] @ (1 / x[:, :3].std(0)) * rng.choice([0.1, 0.5]) + rng.normal(size=n)
        z, yc = (x - x.mean(0)) / x.std(0), y - y.mean()
        gcv = []
        grid = analyze.PENALTIES if p < n - 1 else analyze.PENALTIES[1:]
        for g in grid:
            hat = z @ np.linalg.solve(z.T @ z + g * p * np.eye(p), z.T)
            gcv.append(np.sum((yc - hat @ yc) ** 2) / (n - 1 - np.trace(hat)) ** 2)
        other = Ridge(alpha=max(grid[np.argmin(gcv)] * p, 1e-10), solver="svd").fit(z, y)
        a, b = analyze.fit(x, y, True)
        assert np.abs(a + x @ b - other.predict(z)).max() < 1e-6, (n, p)
    print(f"ridge, {n} people and {p} measures: same penalty and predictions as the second method")

# 2. Ordinary regression and the weighted share against statsmodels
n = 620
x, w = rng.normal(size=(n, 4)), rng.uniform(1, 4, n)
y = x @ [0.3, 0.1, 0.5, 0.3] + rng.normal(size=n)
a, b = analyze.fit(x, y, False)
ols = sm.OLS(y, sm.add_constant(x)).fit()
assert np.allclose(np.r_[a, b], ols.params) and np.isclose(analyze.r2_all(y, x), ols.rsquared_adj)
big, small = (sm.WLS(y, sm.add_constant(x[:, :k]), weights=w).fit() for k in (4, 3))
assert np.isclose(analyze.weighted_share(y, x[:, :3], x[:, 3:], w), 1 - big.mse_resid / small.mse_resid)
print("ordinary and weighted regression: same as statsmodels\nall passed")
