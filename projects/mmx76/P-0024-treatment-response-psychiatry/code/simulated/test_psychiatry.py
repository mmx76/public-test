"""Run the whole analysis on made-up rows with known answers. Usage: python test_psychiatry.py path/to/P-0023/code"""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import numpy as np, pandas as pd
import psychiatry

# drug, condition, true SD ratio, cut in the average (a floor shrinks both), trials
MADE = [('methylphenidate', 'ADHD', 1.4, 0, 30), ('zolpidem', 'Insomnia', .7, .3, 30), ('varenicline', 'Smoking Cessation', 1, 0, 30),
        ('naltrexone', 'Alcoholism', 1, .2, 20), ('ketamine', 'Major Depressive Disorder', 1, 0, 20), ('lithium', 'Bipolar Disorder', .6, 0, 12),
        ('olanzapine', 'Schizophrenia', .97, .1, 30), ('metformin', 'Type 2 Diabetes', .7, .3, 30), ('prednisone', 'Alcoholic Hepatitis', .5, 0, 10),
        ('atomoxetine', 'ADHD', .7, -.15, 20), ('ketamine', 'Bipolar Depression', .5, 0, 10), ('topiramate', 'Binge Drinking; Alcoholism', 1, 0, 10)]
rng, rows = np.random.default_rng(3), []
for drug, cond, ratio, cut, k in MADE:
    for j in range(k):
        n = int(rng.integers(40, 200)); sd = lambda s: s * np.sqrt(rng.chisquare(n - 1) / (n - 1))
        rows.append(dict(nct=f'{drug}{cond}{j}', posted=f'20{10 + j % 15}-01-01', area='x', conditions=cond, drug=drug, type='PRIMARY', kind='scale', change=0, log=0,
                         n_sets=1, n1=n, m1=30 * (1 - cut), s1=sd(8 * ratio), df1=n - 1, n0=n, m0=30, s0=sd(8), size_lo=1, size_hi=1, digits=3, done1=1, done0=1))
with tempfile.TemporaryDirectory() as t:
    pd.DataFrame(rows).to_csv(t + '/rows.csv', index=False)
    psychiatry.main(sys.argv[1], t + '/rows.csv', t)
    a = pd.read_csv(t + '/classes_out.csv').set_index('name'); b = pd.read_csv(t + '/conditions_out.csv').set_index('name')
assert set(a.index[a.shown]) == {'Stimulants and wakefulness drugs', 'Sleep drugs', 'Non-stimulant ADHD drugs'}
assert a.limit['Stimulants and wakefulness drugs'] == 'does not explain it' and a.limit['Sleep drugs'] == 'could explain it'
assert a.limit['Non-stimulant ADHD drugs'] == 'could explain it'                     # scores rose and got closer together: a ceiling
assert a.trials['Ketamine and esketamine'] == 20 and a.trials['Anticonvulsants and lithium'] == 10      # bipolar disorder is left out
assert b.trials['Alcohol use disorder'] == 30 and b.trials['Eating disorders'] == 0                    # so is liver disease, and binge drinking isn't binge eating
print('all checks pass')
