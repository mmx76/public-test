"""A faster exact solver for the simulated streams, where no two people tie. Written by AI (Claude).

About 10 to 50 times faster than learn.quantile_regression. Both are exact. In about 1 problem in 200 several
solutions fit equally well, and then the two can pick different ones. `python3 fast_qr.py` compares them. NHANES has
many ties, so the solver in learn.py is used there.
"""
import ctypes, os, subprocess, tempfile
import numpy as np
import learn

SLOW = learn.quantile_regression
_lib = None


def _load():
    global _lib
    if _lib is None:
        here = os.path.dirname(os.path.abspath(__file__))
        so = os.path.join(tempfile.mkdtemp(), "fast_qr.so")
        subprocess.run(["gcc", "-O3", "-shared", "-fPIC", "-o", so, os.path.join(here, "fast_qr.c"), "-lm"], check=True)
        _lib = ctypes.CDLL(so)
        d, i = np.ctypeslib.ndpointer(np.float64, flags="C"), np.ctypeslib.ndpointer(np.int32, flags="C")
        _lib.fit.argtypes = [d, d, ctypes.c_int, ctypes.c_double, i, d]
    return _lib


def _start(X, y, tau):
    """Four people the starting solution passes through: near the quantile, spread over age in both sexes."""
    o = np.argsort(y)[::-1] if tau > .5 else np.argsort(y)
    basis = []
    for i in o:
        if np.linalg.matrix_rank(X[basis + [i]]) > len(basis):
            basis.append(int(i))
        if len(basis) == 4:
            return np.array(basis, np.int32)
    raise RuntimeError("no starting basis")


def quantile_regression(X, y, tau, w=None):
    if w is not None or X.shape[1] != 4:
        return SLOW(X, y, tau, w)
    X, y, b = np.ascontiguousarray(X, float), np.ascontiguousarray(y, float), np.empty(4)
    if _load().fit(X, y, len(y), tau, _start(X, y, tau), b) < 0:
        return SLOW(X, y, tau)
    return b


def compare(problems=3000, seed=1):
    """Largest difference in the misfit that is minimised, relative to its size, and the share of problems in which
    the fitted limits differ."""
    rng, worst, differ = np.random.default_rng(seed), 0.0, 0
    for _ in range(problems):
        n = int(rng.integers(20, 1001)); age, sex = rng.uniform(20, 80, n), rng.integers(0, 2, n)
        X, y, tau = learn.design(age, sex), 100 + .2 * age + 10 * rng.standard_normal(n), rng.choice([.025, .975])
        b = [f(X, y, tau) for f in (quantile_regression, SLOW)]
        misfit = [np.sum(np.where(r > 0, tau * r, (tau - 1) * r)) for r in (y - X @ x for x in b)]
        worst = max(worst, abs(misfit[0] / misfit[1] - 1)); differ += np.abs(X @ (b[0] - b[1])).max() > 1e-6
    return worst, differ / problems


if __name__ == "__main__":
    print("largest relative difference in misfit, share of problems with different limits:", *compare())
