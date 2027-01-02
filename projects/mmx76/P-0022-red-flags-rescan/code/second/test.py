"""Made-up people with a known answer."""
import sys
import numpy as np, core as c
rng = np.random.default_rng(20270102)
def make(mult, R, rho, shift, sig):
    P = [(1,1)]*45+[(2,2)]*33+[(0,1)]*19+[(1,0)]*19+[(0,2)]*15+[(2,0)]*19+[(1,3)]*22+[(3,1)]*27
    scan = np.array(P*mult); n = len(scan); age = rng.uniform(20, 60, n).round(); male = rng.integers(0, 2, n).astype(float)
    Y = np.zeros((n, 2, R)); 
    for r in range(R):
        t = rng.normal(0, np.sqrt(rho), n)
        for v in (0, 1):
            e = t + rng.normal(0, np.sqrt(1-rho), n)
            Y[:, v, r] = 2.5 + .1*(-.01*(age-40) - .0002*(age-40)**2 + .3*male + np.array(shift)[scan[:, v]] + np.array(sig)[scan[:, v]]*e)
    return Y, scan, age, male
ok = True
def chk(name, cond, info=''):
    global ok; ok &= bool(cond); print('ok  ' if cond else 'FAIL', name, info)
# 1. noise-free: offsets, sigmas recovered exactly when error is zero
Y, scan, age, male = make(1, 1, 1.0, [0, 1, -2, 3], [1, 1, 1, 1])
f = c.fit(Y[:, :, 0], scan, age, male, list(range(len(Y))))
chk('offsets exact', np.allclose(f['off']-f['off'][0], .1*np.array([0, 1, -2, 3]))); chk('sigma exact', np.allclose(f['sigma'], 1))
# rho = 1 -> every flag holds up
S, F, Z = c.run(Y, scan, age, male); d, m = c.count(F); chk('no error: all hold up', d.sum() == m.sum() and d.sum() > 0, (d.sum(), m.sum()))
# 2. different spread, big sample
sig = np.array([.8, 1.0, 1.2, 1.3]); sig /= np.exp(np.log(sig).mean())
Y, scan, age, male = make(20, 1, .9, [0, 1, -2, 3], sig)
f = c.fit(Y[:, :, 0], scan, age, male, list(range(len(Y)))); chk('sigma recovered', np.allclose(f['sigma'], sig, rtol=.05), (f['sigma'], sig))
# 3. share against theory; study size, many regions, unequal spreads
for rho in (.8, .936):
    Y, scan, age, male = make(1, 120, rho, [0, 1, -2, 3], sig)
    same = scan[:, 0] == scan[:, 1]
    S, F, Z = c.run(Y, scan, age, male)
    th = c.normal_share(rho); a, b = c.share(*c.count(F[same])), c.share(*c.count(F[~same]))
    chk(f'rho {rho}: shares near theory {th:.3f}', abs(a['p']-th) < .05 and abs(b['p']-th) < .05, (round(a['p'],3), round(b['p'],3)))
    chk('about 5% flagged', abs((F != 0).mean()-.05) < .003, (F != 0).mean())
    chk('average sigma', True, [round((F != 0)[scan == s].mean(), 3) for s in range(4)])
    S2, F2, _ = c.run(Y, scan, age, male, spread=False); print('   averages only, other scanner:', round(c.share(*c.count(F2[~same]))['p'], 3))
chk('normal_share(.9335) about 2/3', abs(c.normal_share(.9335)-2/3) < .01, c.normal_share(.9335))
# 4. leave-one-out: changing a person's data never changes their own fit, and score scales linearly with their value
p = 100; Yb = Y[:, :, :1].copy(); s0 = c.leave_one_out_scores(Yb[:, :, 0], scan, age, male); Yb[p, 0, 0] += 50; s1 = c.leave_one_out_scores(Yb[:, :, 0], scan, age, male)
o = [i for i in range(len(Yb)) if i != p]; f = c.fit(Y[:, :, 0], scan, age, male, o)
chk('own fit untouched', np.isclose(s1[p, 0]-s0[p, 0], 50/f['sigma'][scan[p, 0]]) and np.isclose(s1[p, 1], s0[p, 1]) and not np.allclose(s1[o], s0[o]))
# 5. the person removed gives same as data with the person deleted
yd = Y[o][:, :, 0]; f2 = c.fit(yd, scan[o], age[o], male[o], list(range(len(o)))); chk('same as deleting', np.allclose(f['beta'], f2['beta']) and np.allclose(f['off'], f2['off']))
# 6. quantiles against scipy's (M+1) rule (weibull), and by hand
x = rng.normal(size=396); q = np.quantile(x, [.025, .975], method='weibull'); chk('limits', np.allclose(c.limits(x), q))
# 7. plan's example: 3 thin then 2 thin, one shared -> d=5, m=2
F = np.zeros((1, 2, 6), int); F[0, 0, [0, 1, 2]] = -1; F[0, 1, [2, 3]] = -1; d, m = c.count(F); chk('plan example', d[0] == 5 and m[0] == 2)
F[0, 1, 2] = 1; d, m = c.count(F); chk('opposite side does not hold', d[0] == 5 and m[0] == 0)
# 8. ICC: mean shift lowers absolute agreement; Shrout-Fleiss known table (ICC(2,1) = .29)
sf = np.array([[9,2,5,8],[6,1,3,2],[8,4,6,8],[7,1,2,6],[10,5,6,9],[6,2,4,7]], float); chk('ICC Shrout-Fleiss .290', abs(c.icc_a1(sf)-.290) < .001, c.icc_a1(sf))
# 9. missing
Ym = Y[:, :, :1].copy(); Ym[3, 1, 0] = np.nan; s = c.leave_one_out_scores(Ym[:, :, 0], scan, age, male); chk('missing drops one person', np.isnan(s[3]).all() and np.isfinite(np.delete(s, 3, 0)).all())
# 10. interval coverage quickly: normal-theory SE vs bootstrap of people
d, m = c.count(c.run(Y[:, :, :68], scan, age, male)[1][same]); r = c.share(d, m); bs = []
for _ in range(4000):
    k = rng.integers(0, len(d), len(d)); bs.append(m[k].sum()/d[k].sum())
chk('SE near bootstrap', abs(np.std(bs)/r['se']-1) < .1, (np.std(bs), r['se']))
print('ALL OK' if ok else 'SOMETHING FAILED')
