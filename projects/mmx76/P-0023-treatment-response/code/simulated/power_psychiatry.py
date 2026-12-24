"""How often would a real difference in one class be shown? Made-up trials with the counted numbers of trials per class.
Usage: python power_psychiatry.py extra_kurtosis repeats, or: python power_psychiatry.py weight (the interval for weight on antipsychotics)"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np
import analyze as A
from psychiatry import MIN_TRIALS, holm

# registered trials per less-studied class and condition with at least 20 people, and trial sizes at the 5th, 15th ... 95th percentile
COUNTS = {'Other glutamate drugs': 57, 'Stimulants': 41, 'Sleep drugs': 38, 'Anticonvulsants': 35, 'Varenicline': 31, 'Non-stimulant ADHD drugs': 27,
          'Opioid blockers': 24, 'Ketamine': 22, 'Cannabinoids': 13, 'Neurosteroids': 7}
CONDITIONS = {'Alcohol': 87, 'Nicotine': 81, 'ADHD': 68, 'Cocaine and stimulants': 62, 'PTSD': 61, 'Insomnia': 42, 'Anxiety': 38, 'Opioids': 29, 'Eating': 24}
SIZES = [25, 36, 48, 62, 80, 103, 147, 221, 340, 619]
rng = np.random.default_rng(20261223)


def trials(k, theta, tau, skew):
    n = np.maximum(24, np.exp(np.interp(rng.random(k), np.linspace(.05, .95, 10), np.log(SIZES)))).astype(int)
    a, b = n // 2, n - n // 2
    lsd = lambda m: .5 * np.log(rng.chisquare(m - 1) / (m - 1)) + rng.normal(0, np.sqrt(skew / 4 / m))
    y = theta + rng.normal(0, tau, k) + lsd(a) - lsd(b)
    return y, 1 / (2 * (a - 1)) + 1 / (2 * (b - 1))


def study(target, theta, tau, skew, counts=COUNTS):
    ps, ok, names = [], [], []
    for name, m in counts.items():
        k = rng.binomial(m, .5)
        if k < MIN_TRIALS:
            continue
        y, v = trials(k, theta if name == target else 0, tau, skew)
        x, h = A.pool(y, v), k // 2
        e, l = A.pool(y[:h], v[:h])['est'], A.pool(y[h:], v[h:])['est']
        ps.append(x['p']); ok.append(e * x['est'] > 0 and l * x['est'] > 0); names.append(name)
    s = (holm(ps) < .05) & np.array(ok)
    return target in names and bool(s[names.index(target)]) if target else bool(s.any())


def weight():
    global SIZES
    SIZES = [32, 46, 79, 128, 200, 256, 316, 349, 458, 675]         # sizes of the counted antipsychotic trials
    for k in (4, 6, 10):
        x = [A.pool(*trials(k, np.log(1.08), .15, 0)) for _ in range(2000)]
        print(f"weight on antipsychotics, {k} trials, true ratio 1.08: typical interval",
              *[round(float(np.exp(np.median([i[e] for i in x]))), 2) for e in ('lo', 'hi')])


if __name__ == '__main__' and sys.argv[1] == 'weight':
    weight()
elif __name__ == '__main__':
    skew, reps = int(sys.argv[1]), int(sys.argv[2])
    print(f"{'skewed' if skew else 'normal'} data, {reps} repeats per cell, half of the registered trials usable, trials differ by 15% at random")
    for counts, targets in ((COUNTS, ('Sleep drugs', 'Ketamine')), (CONDITIONS, ('Alcohol', 'PTSD'))):
        print('  nothing differs, any shown:', round(float(np.mean([study(None, 0, .15, skew, counts) for _ in range(reps)])), 3))
        for t in targets:
            print('  ', t, {r: round(float(np.mean([study(t, np.log(r), .15, skew, counts) for _ in range(reps)])), 2) for r in (1.1, 1.15, 1.2, 1.3)})
