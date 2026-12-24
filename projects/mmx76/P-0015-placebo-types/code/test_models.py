"""Check the averages against statsmodels, and the word rules against hand-made examples. Usage: python test_models.py"""
import numpy as np, pandas as pd, statsmodels.api as sm
from statsmodels.stats.meta_analysis import combine_effects
from analyze import ADJUST, average, fit, prepare
from words import direction_known, given_for, kinds, moved_at, pick_values, placebo_groups, placebo_kind, times, turned, weeks

rng = np.random.default_rng(5)
for _ in range(20):                                     # the second step: a random-effects average with Hartung-Knapp intervals
    k = int(rng.integers(4, 20)); v = rng.uniform(.005, .05, k); y = rng.normal(.2, np.sqrt(v + .03))
    r = average(dict(b=y, V=np.diag(v), pill=[1] * k, other=[1] * k))
    s = combine_effects(y, v, method_re='iterated', use_t=True)
    assert abs(r['est'] - s.mean_effect_re) < 1e-5 and abs(r['spread_between_conditions'] ** 2 - s.tau2) < 1e-5, (r, s.tau2)
    assert r['se'] >= s.sd_eff_w_re_hksj - 1e-6 and (r['se'] - s.sd_eff_w_re_hksj < 1e-6 or r['se'] - s.sd_eff_w_re < 1e-6)
n = 400                                                 # the first step: the same weighted regression in statsmodels
d = pd.DataFrame(dict(level='felt', condition=rng.choice(list('abcdef'), n), kind=rng.choice(['pill', 'needle'], n), year=rng.integers(2005, 2025, n), weeks=rng.choice([4, 12, 24, 52], n),
                      groups=rng.choice([2, 3, 4], n), severe=rng.integers(0, 2, n), param=rng.choice(['MEAN', 'LEAST_SQUARES_MEAN'], n), n=rng.integers(20, 300, n), sd=2.0))
d['better_change'] = 2 * rng.normal(.5 + .2 * (d.kind == 'needle'), .3)
d = prepare(d); f = fit(d, 'needle'); L = pd.get_dummies(d.condition).to_numpy(float)
X = np.hstack([L * (d.kind == 'needle').to_numpy(float)[:, None], L, d[ADJUST].to_numpy(float)])
s = sm.WLS(d.y.to_numpy(), X, weights=1 / (d.v + f['tau'] ** 2)).fit()
assert np.allclose(s.params[:6], f['b'], atol=1e-6) and np.allclose((s.cov_params() / s.scale)[:6, :6], f['V'], atol=1e-8)
assert abs(s.scale - 1) < 1e-6                          # what the method of moments asks for

assert kinds('Placebo tablets once daily') == {'pill'}
assert kinds('Placebo by subcutaneous injection') == kinds('saline infusion') == {'needle'}
assert kinds('sham rTMS with the coil turned away') == {'device'}
assert kinds('Sham acupuncture with a blunt needle') == {'device'}
assert kinds('vehicle') == kinds('vehicle cream') == {'cream'}
assert kinds('orally inhaled placebo from a DPI') == {'inhaler'}
assert kinds('capsules for oral inhalation') == kinds('inhalation capsules') == {'inhaler'}
assert kinds('placebo capsule and placebo injection') == {'pill', 'needle'}
assert kinds('matching placebo') == set()
g = lambda *t: [dict(id=str(i), title=x) for i, x in enumerate(t)]
assert placebo_groups(g('Drug A 10 mg', 'Placebo')) == ['1']
assert placebo_groups(g('Drug A', 'Placebo Then Drug A')) is None
assert placebo_groups(g('Drug A + Methotrexate', 'Drug A + Placebo')) is None
assert placebo_groups(g('Placebo', 'Sham')) is None
assert direction_known('Change From Baseline in Pain', 'points') and not direction_known('Reduction in Pain', 'points') and not direction_known('Pain at Week 12', 'points')
assert pick_values(['Week 4', 'Week 12', 'Week 16 follow-up']) == 1 and pick_values(['Men', 'Women']) is None
assert weeks('', 'Change at Day 28', 'Baseline, Day 28') == 4
arm = dict(type='PLACEBO_COMPARATOR', label='Placebo', interventionNames=['Drug: Placebo', 'Drug: Methotrexate'])
st = dict(protocolSection=dict(armsInterventionsModule=dict(armGroups=[arm], interventions=[dict(name='Placebo', description='subcutaneous injection every 2 weeks'), dict(name='Methotrexate', description='oral tablets')])))
assert placebo_kind(st) == {frozenset({'needle'})}      # the background pills are not the placebo
assert times('Baseline, Weeks 2, 4, 8 and 12') == [2, 4, 8, 12] and times('in people >=18 years after twelve weeks') == [12] and times('HAM-D 17 at Week 6') == [6]
assert given_for('placebo capsules for 8 weeks') == 8 and abs(given_for('one injection on Day 1, 15 and 29') - 43 / 7) < 1e-9 and given_for('placebo tablets') is None
assert moved_at('Placebo up to Week 16. At Week 16, people were re-randomized to Drug A.') == 16 and moved_at('Placebo up to Week 16') is None
assert placebo_groups(g('Drug A', 'Placebo, Drug A 5 mg')) is None and placebo_groups(g('Drug A', 'Placebo, Once Weekly')) == ['1']
assert turned('calculated as baseline minus week 13', '-1') and turned('A positive change indicates improvement', '-1') and turned('Higher scores mean less pain', '-1')
assert not turned('A negative change from baseline indicates improvement', '-1') and not turned('post-baseline value minus baseline value', '-1')
print('all checks passed')
