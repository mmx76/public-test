"""Numbers in PREREGISTRATION.md that come from probability theory. No data, no simulation.
Written by AI (Claude). Needs numpy and scipy."""
import numpy as np
from math import ceil, floor
from fractions import Fraction as Fr
from scipy.stats import norm, beta, binom
from scipy.optimize import brentq

T = Fr(975, 1000)
kc = lambda n: min(ceil(T * (n + 1)), n)      # conformal rank of the upper bound
kr = lambda n: ceil(T * n)                    # plain sample quantile

print("== 1. ranks, average total rate and 90% band, no covariates")
d = [ceil(T * (n + 1)) - kr(n) for n in range(39, 5001)]
print("conformal minus refit rank takes values", sorted(set(d)))
def row(n, k):
    j = n + 1 - k                              # spacings outside each limit
    return 2 * j / (n + 1), *beta.ppf([.05, .95], 2 * j, n + 1 - 2 * j)
pc = lambda r: "%.1f%% (%.1f to %.1f)" % tuple(100 * x for x in r)
for n in (19, 20, 28, 39, 40, 60, 78, 79, 80, 100, 119, 199, 200, 500):
    print(f"n={n:4d} conformal {pc(row(n, kc(n)))} | refit {pc(row(n, kr(n)))}")
for nm, f in (("conformal", kc), ("refit", kr)):
    for lim in (.10, .067):
        bad = [n for n in range(5, 5001) if row(n, f(n))[0] > lim + 1e-9]
        print(nm, f"average at most {lim:.1%} at every n from", max(bad) + 1)
print("\n== 2. sizes of change (normal scores): total rate of the old, correct interval")
z = norm.ppf(.975)
rate = lambda dl, s: norm.sf((z - dl) / s) + norm.cdf((-z - dl) / s)
for r in (.15, .20, .40):
    dl = brentq(lambda x: rate(x, 1) - r, 0, 5); s = brentq(lambda x: rate(0, x) - r, 1, 20)
    print(f"{r:.0%}: shift {dl:.3f} SD, or spread x{s:.3f}")
print("spread x0.75:", rate(0, .75))

print("\n== 3. recovery after an upward shift: samples until the average total rate is at most 10% and stays")
G = np.linspace(-6, 9, 501)
def avg(m, Told, dl):
    """exact average total rate among shifted people; set = Told old + m new, conformal limits"""
    n = Told + m; j = n + 1 - kc(n)
    out = 0
    for sgn in (1, -1):                        # upper limit, then lower limit by symmetry
        mu = sgn * dl
        i = np.arange(j)
        a = binom.pmf(i[None, :], m, norm.sf(G - mu)[:, None])
        b_ = binom.cdf(j - 1 - i[None, :], Told, norm.sf(G)[:, None])
        cdf = (a * b_).sum(1)                  # P(limit <= g)
        out += np.trapezoid(cdf * norm.pdf(G - mu), G)   # P(limit < new person)
    return out
def first(ok_from, vals):
    bad = [m for m, v in zip(ok_from, vals) if v > .10]
    return max(bad) + 1 if bad else 0
assert abs(avg(79, 0, 0) - .05) < 1e-4 and abs(avg(28, 0, 1.0) - 2 / 29) < 1e-4
for r in (.15, .20, .40):
    dl = brentq(lambda x: rate(x, 1) - r, 0, 5)
    out = {}
    for Told in (200, 500, 1000):
        ms = range(0, 501); vals = [avg(m, Told, dl) for m in ms]; out[Told] = (first(ms, vals), round(vals[-1], 4))
    ms = range(0, 80); w = [avg(m, 79 - m, dl) for m in ms]
    print(f"old rate {r:.0%}: all samples (count, average at 500) {out}; window of 79: {first(ms, w)}, lowest {min(w):.3f}")
print("\n== 4. relearned quantiles: total average rate is at most 5% + 2d/(n+1)")
for d_ in (1, 3, 4):
    print(d_, {n: round(.05 + 2 * d_ / (n + 1), 3) for n in (20, 79, 119, 159, 319, 639)})

print("\n== 5. quantile tracking: long-run average and 95th percentile of the rate, by step in SD (normal)")
def stat(eta, h=.0025):
    g = np.arange(-1.0, 7, h); p = norm.sf(g); pi = np.full(len(g), 1 / len(g))
    up = eta * .975 / h; dn = eta * .025 / h
    def push(mass, sh):
        o = np.zeros_like(mass); lo = floor(sh); w = sh - lo
        for a, ww in ((lo, 1 - w), (lo + 1, w)):
            idx = np.clip(np.arange(len(mass)) + a, 0, len(mass) - 1); np.add.at(o, idx, mass * ww)
        return o
    for _ in range(3000): pi = push(pi * p, up) + push(pi * (1 - p), -dn)
    # two tails treated as independent
    o = np.argsort(p); ps = p[o]; cs = np.cumsum(pi[o])
    q95 = brentq(lambda c: float((pi[o] * np.interp(c - ps, ps, cs, left=0)).sum()) - .95, .051, .5)
    return round(2 * float((pi * p).sum()), 4), round(q95, 4)
for eta in (.1, .2, .3, .4, .5): print(eta, stat(eta))

print("\n== 6. contamination from the start, very many samples (normal; unwell people shifted up by 2 SD)")
for eps in (0, .05, .10, .20, .50):
    F = lambda x, e=eps: (1 - e) * norm.cdf(x) + e * norm.cdf(x - 2)
    U = brentq(lambda x: F(x) - .975, 0, 8); L = brentq(lambda x: F(x) - .025, -8, 1)
    print(f"share {eps:.0%}: limits {L:.2f} to {U:.2f} SD, healthy flagged {norm.cdf(L)+norm.sf(U):.4f}, unwell flagged {norm.cdf(L-2)+norm.sf(U-2):.3f}")

print("\n== 7. leaving out flagged people before learning, healthy only, no sampling error")
def loop(window, N=1000, n0=20):
    # symmetric, work with c = share of healthy people inside; learned values are uniform-in-rank on the kept centre
    cs = [.95] * n0                       # first n0 people judged by a correct interval; flagged ones are left out
    out = {}
    for n in range(n0, N + 1):
        use = np.array(cs[-window:] if window else cs)
        # learned set = mixture, each kept person lies in the centre c_i; find c with mixture mass .95 inside
        f = lambda c: np.mean(np.minimum(c / use, 1)) - .95
        c = brentq(f, 1e-6, .95)
        out[n] = 1 - c; cs.append(c)
    return out
for w in (None, 79):
    o = loop(w); print("window", w, {n: round(o[n], 3) for n in (20, 100, 200, 500, 1000)})

print("\n== 8. what ignoring age does: one sex, ages uniform 20 to 80, SD 10 at 50 (as in section 5), normal values")
A = np.linspace(20, 80, 601); SD = 10 + .05 * (A - 50); Zc = norm.ppf(.975)
band = [(A < 40), (A >= 40) & (A < 60), (A >= 60)]
for slope in (0, .1, .2, .4):
    M = slope * (A - 50)
    F = lambda x: norm.cdf((x - M) / SD).mean()
    L, U = brentq(lambda x: F(x) - .025, -100, 0), brentq(lambda x: F(x) - .975, 0, 100)
    flat = lambda mv=0: norm.cdf((L - M) / SD - mv) + norm.sf((U - M) / SD - mv)
    adj = norm.cdf(-Zc - 2) + norm.sf(Zc - 2)
    old = A >= 50
    print(f"slope {slope} a year: healthy flagged at 20-39, 40-59, 60-79:", [round(float(flat()[b].mean()), 3) for b in band],
          f"| unwell (up 2 SD) flagged: aged 20-49 {flat(2)[~old].mean():.2f}, aged 50-80 {flat(2)[old].mean():.2f}; with age limits {adj:.2f}")
print("refit with 3 coefficients, average at most:", {n: round(.05 + 6 / (n + 1), 3) for n in (20, 28, 79, 119, 159, 299, 500)})

print("\n== 9. luck over 500 healthy samples, starting at 20 (before that the borrowed interval counts as exactly 5%)")
def luck(n):
    j = n + 1 - kc(n); x = beta.ppf((np.arange(4000) + .5) / 4000, 2 * j, n + 1 - 2 * j)
    return np.array([np.abs(x - .05).mean(), beta.sf(.10, 2 * j, n + 1 - 2 * j)])
for nm, size in (("all samples", lambda n: n), ("last 79", lambda n: min(n, 79))):
    v = sum(luck(size(n)) for n in range(20, 501)) / 500
    print(f"{nm}: average distance from 5% {v[0]:.4f}; share of samples at which a site's own rate is above 10% {v[1]:.4f}")
print("chance that a site's own rate is above 10%:", {n: round(luck(n)[1], 3) for n in (20, 30, 39, 40, 60, 79, 100, 200)})
