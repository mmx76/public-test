"""Rough guess of how many NHANES blood tests an analyzer change pushes past 10% outside. Written by AI (Claude).

Uses no data: only the conversion equations printed in the NHANES documentation (BIOPRO_J and BIOPRO_L), and typical
adult reference limits from general knowledge (rounded, not looked up). Each test is taken as normal, or log-normal
where marked, with those limits as its true 2.5th and 97.5th percentiles in 2015-2016. Tests for which NHANES
recommends no adjustment are taken as unchanged."""
import numpy as np
from scipy.stats import norm

LIMITS = {"albumin": (3.7, 5.0, 0), "ALP": (38, 115, 1), "AST": (14, 38, 1), "ALT": (9, 48, 1), "BUN": (7, 21, 0),
          "CPK": (40, 280, 1), "creatinine": (.6, 1.15, 0), "GGT": (8, 60, 1), "iron": (35, 155, 0), "LDH": (95, 180, 0),
          "uric acid": (3.2, 7.4, 0), "bicarbonate": (20, 29, 0), "chloride": (98, 108, 0), "potassium": (3.4, 4.7, 0),
          "sodium": (135, 144, 0), "bilirubin": (.2, 1.2, 1)}
log = lambda a, b: (lambda x: 10 ** (a * np.log10(x) + b)); line = lambda a, b: (lambda x: a * x + b)
FIRST = {"albumin": line(.9581, -.0108), "ALP": log(.9986, .04288), "AST": line(.9822, -3.695), "ALT": line(.9869, -2.653),
         "BUN": line(.9992, -.4484), "CPK": line(1.068, -1.131), "creatinine": line(.9515, .06608), "GGT": line(1.243, -2.938),
         "iron": line(1.023, 4.597), "LDH": line(1.167, -2.407), "uric acid": line(1.073, -.2495)}
SECOND = {"ALP": line(1.106, -.6745), "ALT": line(.9663, 1.477), "BUN": line(.9798, -.09197), "bicarbonate": line(.9788, -1.341),
          "CPK": line(1.017, -.5307), "chloride": line(1.088, -9.942), "GGT": line(1.059, -1.031), "iron": line(1.008, 1.693),
          "potassium": line(1.083, -.2283), "LDH": line(1.021, -2.513), "sodium": line(1.432, -60.07), "bilirubin": line(.9881, -.01772)}
same = lambda x: x


def outside(test, *steps):
    a, b, is_log = LIMITS[test]
    p = (np.arange(200000) + .5) / 200000
    f, g = (np.log, np.exp) if is_log else (same, same)
    x = g((f(a) + f(b)) / 2 + (f(b) - f(a)) / (2 * norm.ppf(.975)) * norm.ppf(p))
    for s in steps:
        x = s(x)
    return np.mean((x < a) | (x > b))


if __name__ == "__main__":
    n7, n10 = [0] * 3, [0] * 3
    ever7 = ever10 = 0
    print("share outside the 2015-2016 limits: in 2017-2018, in 2021-2023, and 2017-2018 limits in 2021-2023")
    for t in LIMITS:
        one, two = FIRST.get(t, same), SECOND.get(t, same)
        r = [outside(t, one), outside(t, one, two), outside(t, two)]
        n7 = [n + (x > .07) for n, x in zip(n7, r)]; n10 = [n + (x > .10) for n, x in zip(n10, r)]
        ever7 += max(r[:2]) > .07; ever10 += max(r[:2]) > .10
        print(f"{t:12s}", *[f"{x:6.1%}" for x in r])
    print("above 7%:", n7, "| above 10%:", n10, "| 2015-2016 limits above 7% / 10% in either later cycle:", ever7, "/", ever10)
