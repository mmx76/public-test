"""Run every step on made-up registry records, person by person, with a known answer. Usage: python test_pipeline.py
Needles are built to feel better than pills by 0.4 SDs and to do nothing for measured values. Everything here is invented."""
import csv, json, os, subprocess, sys, tempfile
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); CODE = os.path.join(HERE, '..')
rng = np.random.default_rng(3)
FELT = [('Knee Osteoarthritis', 'WOMAC Pain Score', -1), ('Migraine', 'Monthly Migraine Days', -1), ('Rheumatoid Arthritis', 'Health Assessment Questionnaire (HAQ-DI)', -1),
        ('Lupus', 'FACIT-Fatigue Score', 1), ('Asthma', 'Asthma Control Questionnaire (ACQ) Score', -1)]
LAB = [('Type 2 Diabetes', 'HbA1c', -1), ('Osteoporosis', 'Lumbar Spine Bone Mineral Density', 1), ('Hypercholesterolemia', 'LDL Cholesterol', -1), ('Rheumatoid Arthritis', 'C-Reactive Protein', -1), ('Asthma', 'Trough FEV1', 1)]


def trial(i, cond, outcomes, kind):
    n, wk = int(rng.integers(40, 160)), int(rng.choice([8, 12, 24]))
    how = {'pill': 'tablets once daily', 'needle': 'by subcutaneous injection every 2 weeks'}[kind]
    style = i % 3
    names = ['Drug X', 'Placebo'] if style else ['Drug X', 'Group B']
    groups = [dict(id=f'OG00{k}', title=t, description=d) for k, (t, d) in enumerate(zip(names, [f'Drug X {how}', f'Placebo {how}']))]
    outs = [dict(type='PRIMARY', title='Number of responders', paramType='COUNT_OF_PARTICIPANTS', groups=groups, classes=[{}])]
    for title, sign, true in outcomes:
        scale = 10 ** rng.uniform(-1, 1)
        sets, spread = [], ['Standard Deviation', 'Standard Error', '95% Confidence Interval'][i % 3]
        for w in ([wk] if style else [wk // 2, wk]):
            ms = []
            for g, mean in ((0, true + .3), (1, true)):
                x = scale * sign * rng.normal(mean * w / wk, 1, n)
                m, s, se = x.mean(), x.std(ddof=1), x.std(ddof=1) / np.sqrt(n)
                q = dict(groupId=f'OG00{g}', value=f'{m:.5f}')
                q.update({'Standard Deviation': dict(spread=f'{s:.5f}'), 'Standard Error': dict(spread=f'{se:.6f}')}.get(spread, dict(lowerLimit=f'{m - 1.96 * se:.6f}', upperLimit=f'{m + 1.96 * se:.6f}')))
                ms.append(q)
            sets.append(dict(title=f'Week {w}', categories=[dict(measurements=ms)]))
        outs.append(dict(type='SECONDARY', title=f'Change From Baseline in {title}', unitOfMeasure='units', timeFrame=f'Baseline, Week {wk}', paramType='MEAN', dispersionType=spread, groups=groups,
                         denoms=[dict(units='Participants', counts=[dict(groupId=g['id'], value=str(n)) for g in groups])], classes=sets))
    return dict(protocolSection=dict(identificationModule=dict(nctId=f'NCT9{i:07d}', briefTitle=f'Drug X in {cond}'), statusModule=dict(startDateStruct=dict(date=f'{2008 + i % 15}-03'), resultsFirstPostDateStruct=dict(date='2024-01-01')),
                                     conditionsModule=dict(conditions=[cond]), designModule=dict(enrollmentInfo=dict(count=2 * n)),
                                     armsInterventionsModule=dict(armGroups=[dict(label=names[0], type='EXPERIMENTAL'), dict(label=names[1], type='PLACEBO_COMPARATOR', description='', interventionNames=['Drug: Placebo'])],
                                                                  interventions=[dict(type='DRUG', name='Drug X', description=how), dict(type='DRUG', name='Placebo', description=f'Placebo {how}')])),
                resultsSection=dict(outcomeMeasuresModule=dict(outcomeMeasures=outs)))


def strip(s):
    """What the words-only request returns: the same record without any value."""
    s = json.loads(json.dumps(s))
    for o in s['resultsSection']['outcomeMeasuresModule']['outcomeMeasures']:
        o.pop('denoms', None)
        o['classes'] = [{k: v for k, v in c.items() if k == 'title'} for c in o['classes']]
    return s


recs, i = [], 0
for cond in sorted({c for c, *_ in FELT + LAB}):
    for kind in ('pill', 'needle'):
        for _ in range(12):
            out = [(t, s, .6 + .4 * (kind == 'needle') + rng.normal(0, .1)) for c, t, s in FELT if c == cond] + [(t, s, .1 + rng.normal(0, .1)) for c, t, s in LAB if c == cond]
            recs.append(trial(i, cond, out, kind)); i += 1
with tempfile.TemporaryDirectory() as tmp:
    p = lambda f: os.path.join(tmp, f)
    open(p('words.jsonl'), 'w').write('\n'.join(json.dumps(strip(s)) for s in recs))
    open(p('values.jsonl'), 'w').write('\n'.join(map(json.dumps, recs)))
    run = lambda *a: subprocess.run([sys.executable, *a], cwd=CODE, check=True, capture_output=True, text=True).stdout
    print(run('choose.py', p('words.jsonl'), p('choices.csv')))
    kinds = [r['kind'] for r in csv.DictReader(open(p('choices.csv')))]
    print(run('values.py', p('choices.csv'), p('values.jsonl'), p('rows.csv')))
    print(run('analyze.py', p('rows.csv'), p('out')))
    r = json.load(open(p('out/tests.json')))
    h1, h2, lab = r['main']['H1'], r['main']['H2'], r['main']['needle v pill, measured']
    assert set(kinds) == {'pill', 'needle'} and h1['conditions'] == 5 and lab['conditions'] == 5
    assert h1['lo'] < .4 < h1['hi'] and h1['verdict'] == 'supported' and h2['verdict'] == 'supported' and lab['lo'] < 0 < lab['hi']
    print('the built-in answer was found; every step works')
