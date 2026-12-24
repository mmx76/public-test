"""The plan's own formula for false positives from leftover age (theory.py, fpr_formula)."""
import numpy as np
from scipy import stats
def fpr_formula(r, assoc, n, eff=1.0): l = np.arctanh(eff * r * assoc) * np.sqrt(n - 3); return stats.norm.sf(1.96 - l) + stats.norm.cdf(-1.96 - l)
