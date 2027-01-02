"""Made-up tables in the format of tables.py, for testing run_p0017.py. Usage: python3 made_up.py WORLD SEED OUT.npz (worlds as in the plan's simulate.py)"""
import sys
import numpy as np
from simulate import world, WORLDS


def table(name, seed, out):
    rng = np.random.default_rng(seed); pan, a, small = world(rng, **WORLDS[name]); n = len(pan["Y"]); z = {}
    age = np.where(pan["old"], rng.uniform(65, 80, n), rng.uniform(50, 65, n))
    b = dict(Y=pan["Y"], age=age, sex=pan["male"] * 1., head=rng.standard_normal(n), site=pan["site"], day=np.arange(n) * 1.4, fast=(rng.random(n) < .33) * 1., third=(rng.random(n) < .01) * 1., right=(rng.random(n) < .9) * 1.,
             cortex=rng.standard_normal((n, 68)) + (pan["old"][:, None] - .5) * rng.normal(.3, .2, 68))
    z.update({f"pan/{k}": v for k, v in b.items()}); m = len(a["Y"])
    z.update({f"abide/{k}": v for k, v in dict(Y=a["Y"], age=15 + 4 * a["cov"][:, 0], sex=(a["cov"][:, 1] > -1) * 1., head=rng.standard_normal(m), site=a["site"], group=a["aut"]).items()})
    for i, (Y, g) in enumerate(small):
        k = len(g); z.update({f"small{i}/{q}": v for q, v in dict(Y=Y, group=g, age=rng.uniform(20, 40, k), sex=(rng.random(k) < .5) * 1., head=rng.standard_normal(k), site=np.zeros(k, int), day=np.arange(k) * 5., fast=(rng.random(k) < .33) * 1., third=np.zeros(k)).items()})
    z["small"] = np.array([f"small{i}" for i in range(len(small))]); np.savez(out, **z)


if __name__ == "__main__":
    table(sys.argv[1], int(sys.argv[2]), sys.argv[3])
