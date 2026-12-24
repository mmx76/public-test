"""The plan's simulations with new random numbers (section 6, item 10). Written by AI (Claude).
    python3 again.py SEED simulate.py|simulate_h2.py|simulate_middle.py [its arguments]
Runs the locked script unchanged, but every seed s inside it becomes the pair (SEED, s)."""
import os, runpy, sys
import numpy as np

new, old, script = int(sys.argv[1]), np.random.default_rng, sys.argv[2]
np.random.default_rng = lambda s=None: old(None if s is None else [new, *np.atleast_1d(s).tolist()])
sys.argv = sys.argv[2:]
folder = next(p for p in sys.path if os.path.exists(os.path.join(p, script)))
runpy.run_path(os.path.join(folder, script), run_name="__main__")
