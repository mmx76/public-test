#!/usr/bin/env python3
"""Re-derive the manuscript's exact numbers from the binomial distribution, with no code shared with make_figures.py.
Standard library only. Prints each number beside the manuscript's and exits 1 on any mismatch. About 5 seconds.
"""
import math
import sys

TAU, H, ALPHA = 0.025, 0.05, 0.05


def pmf(n, p):
    lp, lq = math.log(p), math.log1p(-p)
    return [math.exp(math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1) + k * lp + (n - k) * lq)
            for k in range(n + 1)]


def np_power(n, p0, p1, a, upper=True):
    """Most powerful randomized level-a test of Bin(n,p0) vs Bin(n,p1); rejects for large K if upper."""
    f0, f1 = pmf(n, p0), pmf(n, p1)
    if not upper:
        f0, f1 = f0[::-1], f1[::-1]
    t0, c = 0.0, n + 1          # reject when K >= c, randomize at c - 1
    while c - 1 >= 0 and t0 + f0[c - 1] <= a:
        c -= 1
        t0 += f0[c]
    t1 = sum(f1[c:])
    g = (a - t0) / f0[c - 1] if c >= 1 else 0.0
    return t1 + g * f1[c - 1] if c >= 1 else t1


def kmax_cp(n, h=H, a=ALPHA):
    """Largest k whose one-sided (1-a) Clopper-Pearson upper bound is below h, i.e. P(Bin(n,h) <= k) < a; -1 if none."""
    f, cdf, k = pmf(n, h), 0.0, -1
    for j in range(n + 1):
        cdf += f[j]
        if cdf < a:
            k = j
        else:
            break
    return k


def confirm_prob(n, both=True):
    k = kmax_cp(n)
    if k < 0:
        return 0.0
    if not both:
        return sum(pmf(n, TAU)[:k + 1])
    flo = pmf(n, TAU)
    pc = TAU / (1 - TAU)        # K_hi | K_lo = a is Bin(n - a, tau / (1 - tau))
    tot = 0.0
    for a in range(k + 1):
        tot += flo[a] * sum(pmf(n - a, pc)[:k + 1])
    return tot


def first_and_stays(fun, nmax, target=0.8):
    vals = {n: fun(n) for n in range(1, nmax + 1)}
    first = next(n for n in range(1, nmax + 1) if vals[n] >= target)
    stays = next(n for n in range(1, nmax + 1) if all(vals[m] >= target for m in range(n, nmax + 1)))
    return first, stays


def clsi(p, two_stage=True):
    f = pmf(20, p)
    r1 = sum(f[3:])
    if not two_stage:
        return r1, 20.0
    mid = f[3] + f[4]
    return sum(f[5:]) + mid * sum(f[3:]), 20 + 20 * mid


def two_tail_bound(n, a=ALPHA, m=60):
    """Power of the most powerful level-a test of a correct transfer against an equal mixture of the two one-tail
    hardest transfers. No level-a test can have higher worst-case power when either tail may be the affected one."""
    r1, r0 = math.log(H / TAU), math.log((1 - H) / (1 - TAU))
    cells = []
    for i in range(min(n, m) + 1):
        for j in range(min(n - i, m) + 1):
            lp = (math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(j + 1) - math.lgamma(n - i - j + 1)
                  + (i + j) * math.log(TAU) + (n - i - j) * math.log(1 - 2 * TAU))
            lr = 0.5 * (math.exp(i * r1 + (n - i) * r0) + math.exp(j * r1 + (n - j) * r0))
            cells.append((lr, math.exp(lp)))
    cells.sort(reverse=True)
    size = power = 0.0
    for lr, p in cells:
        if size + p > a:
            return power + (a - size) * lr
        size += p
        power += p * lr
    return power


def binom_two_tail(n, plo, phi, a=ALPHA):
    """Exact rejection probability of the manuscript's binomial test (either tail count >= c, a/2 per tail)."""
    f, tail, c = pmf(n, TAU), 0.0, n + 1
    while c - 1 >= 0 and tail + f[c - 1] <= a / 2:
        c -= 1
        tail += f[c]
    flo = pmf(n, plo)
    return 1 - sum(flo[i] * sum(pmf(n - i, phi / (1 - plo))[:c]) for i in range(c))


def phi_inv(p):
    from statistics import NormalDist
    return NormalDist().inv_cdf(p)


checks = []


def chk(name, got, want, tol):
    checks.append((name, got, want, abs(got - want) <= tol))


det = lambda n: np_power(n, TAU, H, ALPHA)
chk("Detection: first n with best power >= 0.80 (Prop. 1)", first_and_stays(det, 400)[0], 336, 0)
for n, w in [(10, 0.13), (20, 0.17), (40, 0.24), (80, 0.37), (100, 0.41)]:
    chk(f"Best detection power, n = {n}", det(n), w, 0.005)
chk("Confirmation, best one-tail test: first n >= 0.80 (Prop. 2(i))",
    first_and_stays(lambda n: np_power(n, H, TAU, ALPHA, upper=False), 400)[0], 359, 0)
f2, s2 = first_and_stays(lambda n: confirm_prob(n), 700)
chk("Clopper-Pearson both tails: first n >= 0.80 (Prop. 2(ii))", f2, 482, 0)
chk("Clopper-Pearson both tails: stays >= 0.80 from n", s2, 554, 0)
f1, s1 = first_and_stays(lambda n: confirm_prob(n, both=False), 600)
chk("Clopper-Pearson one tail: first n >= 0.80", f1, 361, 0)
chk("Clopper-Pearson one tail: stays >= 0.80 from n", s1, 434, 0)
for n, w in [(200, 0.19), (300, 0.44), (400, 0.63), (500, 0.76), (600, 0.85)]:
    chk(f"Clopper-Pearson both tails, P(confirm), n = {n}", confirm_prob(n), w, 0.005)
chk("Zero outside: confirmation first possible at n", next(n for n in range(1, 200) if kmax_cp(n) >= 0), 59, 0)
r2, en = clsi(2 * TAU)
chk("CLSI two-stage false rejection (5% outside)", r2, 0.008, 0.0005)
chk("CLSI two-stage mean individuals used", en, 21.5, 0.05)
chk("CLSI single-stage false rejection", clsi(2 * TAU, False)[0], 0.0755, 0.00005)
p_star = H + TAU * (1 - H) / (1 - TAU)    # outside rate under the hardest transfer Q*
chk("Outside rate under the hardest transfer (7.4%)", p_star, 0.074, 0.0005)
chk("CLSI two-stage power, hardest transfer", clsi(p_star)[0], 0.045, 0.0005)
chk("CLSI single-stage power, hardest transfer", clsi(p_star, False)[0], 0.18, 0.005)
chk("Best test, n = 20, level 0.008", np_power(20, TAU, H, r2), 0.05, 0.005)
chk("Best test, n = 20, level 0.0755", np_power(20, TAU, H, clsi(2 * TAU, False)[0]), 0.23, 0.005)

chk("Two tails: best worst-case power, n = 416 (below 0.80)", two_tail_bound(416), 0.7996, 0.00005)
chk("Two tails: smallest n with best worst-case power >= 0.80",
    next(n for n in range(410, 425) if two_tail_bound(n) >= 0.8), 417, 0)
P_LO_STAR = TAU * (1 - H) / (1 - TAU)
bt = lambda n: binom_two_tail(n, P_LO_STAR, H)
chk("Binomial test, hardest transfer: first n >= 0.80", next(n for n in range(300, 500) if bt(n) >= 0.8), 426, 0)
chk("Binomial test, hardest transfer: stays >= 0.80 from n (checked to 700)",
    next(n for n in range(300, 700) if all(bt(m) >= 0.8 for m in range(n, 700))), 470, 0)
def one_tail(n):
    f, tail, c = pmf(n, TAU), 0.0, n + 1
    while tail + f[c - 1] <= ALPHA:
        c -= 1
        tail += f[c]
    return sum(pmf(n, H)[c:])


chk("Ordinary one-tail binomial test: first n >= 0.80", next(n for n in range(300, 500) if one_tail(n) >= 0.8), 339, 0)
chk("Ordinary one-tail binomial test: stays >= 0.80 from n (checked to 700)",
    next(n for n in range(300, 700) if all(one_tail(m) >= 0.8 for m in range(n, 700))), 405, 0)
n_bar = clsi(p_star)[1]
chk("CLSI two-stage, mean individuals under the hardest transfer", n_bar, 23, 0.5)
chk("CLSI two-stage power / best test with 20", clsi(p_star)[0] / np_power(20, TAU, H, r2), 0.88, 0.005)
chk("CLSI two-stage power / best test with 23", clsi(p_star)[0] / np_power(23, TAU, H, r2), 0.84, 0.005)
chk("CLSI single-stage power / best test with 20",
    clsi(p_star, False)[0] / np_power(20, TAU, H, clsi(2 * TAU, False)[0]), 0.79, 0.005)
for n, w in [(10, 0.049), (20, 0.026), (40, 0.035), (80, 0.030)]:
    chk(f"Binomial test, exact size, n = {n}", binom_two_tail(n, TAU, TAU), w, 0.0005)
chk("Smallest unacceptable location shift, SD", phi_inv(1 - TAU) - phi_inv(1 - H), 0.315, 0.0005)
chk("Smallest unacceptable scale factor", phi_inv(1 - TAU) / phi_inv(1 - H), 1.192, 0.0005)

# Table 1 row as computed by make_figures.py
import csv, os
tf = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "simulated", "results_thresholds.csv")
row = next(r for r in csv.DictReader(open(tf)) if r["tau"] == "0.025" and r["h"] == "0.05")
for col, want in [("detection", 336), ("confirm_any_1tail", 359), ("confirm_1tail_first", 361),
                  ("confirm_1tail_stays", 434), ("confirm_2tail_first", 482), ("confirm_2tail_stays", 554),
                  ("gauss_location", 63)]:
    chk(f"simulated/results_thresholds.csv, 2.5%/5% row, {col}", int(row[col]), want, 0)

bad = 0
for name, got, want, ok in checks:
    bad += not ok
    print(f"{'ok  ' if ok else 'FAIL'} {name}: {got if isinstance(got, int) else round(got, 4)} (manuscript {want})")
print("all numbers match" if not bad else f"{bad} mismatch(es)")
sys.exit(1 if bad else 0)
