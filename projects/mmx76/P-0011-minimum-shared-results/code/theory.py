"""The numbers in section 4. Probability only, no data. Written by AI (Claude)."""
import numpy as np
from shared import CRIT, POWER, Z, cdf

A = CRIT + Z(POWER)
flagged = lambda d: float(cdf(d - CRIT) + cdf(-d - CRIT))

print("Planned at 90% power; the earlier number is R times the effect the next study really has")
for r in (.5, .75, .9, 1, 1.1, 1.157, 1.25, 1.5, 2, 3):
    print(f"  R={r:<5}  people relative to need {1/r**2:5.2f}   missed {float(cdf(CRIT - A / r)):.1%}")
print("R at which misses double to 20%:", round(A / (CRIT + Z(.8)), 3))

print("False 'already answered' when the shared estimate is biased: b = partial correlation left by the missing covariates")
for b in (.02, .05, .1):
    print(f"  b={b}", {n: f"{flagged(b * n ** .5):.0%}" for n in (200, 500, 1000, 2000, 5000, 20000)})
d = np.linspace(0, 3, 300001)
print("bias in SEs at which 5% becomes 10%:", round(float(d[np.argmax([flagged(x) >= .10 for x in d[::100]]) * 100]), 2))

print("Same question, no effect, k studies, only the significant ones shared")
rng = np.random.default_rng(11)
for k in (1, 2, 5, 10, 20):
    z = rng.standard_normal((2_000_000 // k, k))
    keep = abs(z) > CRIT
    m = keep.sum(1)
    pooled = (z * keep).sum(1) / np.sqrt(np.maximum(m, 1))
    print(f"  k={k:<3} nothing shared {np.mean(m == 0):.1%}   false 'answered' {np.mean(abs(pooled) > CRIT):.1%}")

print("Next study adjusts for more. No adjusted effect. 5 studies, own z has mean d and correlates rho with the adjusted z")
for rho in (.95, .8):
    for d0 in (0, .25, .5, .75, 1):
        a = rng.standard_normal((400_000, 5))
        own = d0 + rho * a + (1 - rho ** 2) ** .5 * rng.standard_normal(a.shape)
        keep = abs(own) > CRIT
        m = np.maximum(keep.sum(1), 1)
        raw_sel = np.mean(abs((a * keep).sum(1) / m ** .5) > CRIT)
        est_sel = np.mean(abs((own * keep).sum(1) / m ** .5) > CRIT)
        print(f"  rho={rho} d={d0:<4} estimates from all {flagged(d0 * 5 ** .5):.0%}   raw data from significant only {raw_sel:.0%}"
              f"   estimates from significant only {est_sel:.0%}")

p = lambda k: k * (k + 3) // 2 + 1
print("Numbers in the moments of 12 variables:", p(12), "  of 3 age bands:", 3 * p(12))

print("Estimate plus pilot: shared estimate exact for the old model, pilot of f x the study needed, both models fitted in it")
A, e = CRIT + Z(POWER), rng.standard_normal(400_000)
for rho in (.8, .9, .95, .99, None):                  # None: no earlier estimate, planned from the pilot alone
    row = {}
    for f in (.05, .1, .2, .5):
        found = 1 + np.sqrt((1 if rho is None else 2 * (1 - rho)) / f) / A * e        # relative to the true effect
        row[f] = f"{np.mean(np.where(found > 0, cdf(CRIT - A / np.where(found > 0, found, 1)), 1)):.0%}"
    print(f"  rho={rho}", row)

print("Publication bias, same question, real effect, 5 earlier studies: what the next study makes of it")
K = 5
for power in (.1, .3, .5, .8, .95):
    d = CRIT + Z(power)                               # true effect in standard errors of one earlier study
    z = d + rng.standard_normal((400_000, K))
    keep = abs(z) > CRIT
    some = keep.any(1)                                # compared where at least one study was significant
    every, few = z.mean(1)[some] / d, ((z * keep).sum(1)[some] / keep.sum(1)[some]) / d
    lost = [np.mean(np.where(r > 0, cdf(CRIT - A / np.where(r > 0, r, 1)), 1)) for r in (every, few)]
    print(f"  power {power:.0%}: not shared {1 - keep.mean():.0%}, none shared {1 - some.mean():.0%}, missed next: everyone"
          f" {lost[0]:.0%}, significant only {lost[1]:.0%}; median size {np.median(every ** -2.):.2f} and {np.median(few ** -2.):.2f}")
