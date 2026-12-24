"""Write made-up registry records in the ClinicalTrials.gov format, person by person, to test the whole pipeline.
Usage: python make_trials.py out.jsonl [seed]. Everything here is invented."""
import json, sys
import numpy as np

rng = np.random.default_rng(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
# drug: (average change, SD of personal effects, link between a person's severity and their benefit)
DRUGS = {'sameadol': (-5, 0, 0), 'variprazole': (-5, 9, 0), 'severimab': (-5, 0, -.4), 'nullvastatin': (0, 0, 0),
         'olanzapine': (-5, 0, 0)}                 # the same effect on symptoms for everyone, but weight gain that varies


def trial(i, drug):
    eff, sd, link = DRUGS[drug]
    n = int(rng.integers(40, 200)); year = 2009 + i % 17
    base = rng.normal(0, 10, n * 3)
    arms = {'OG000': 60 + base[:n], }
    for a, dose in (('OG001', 1), ('OG002', 1.2)):
        b = base[n * (1 if a == 'OG001' else 2):][:n]
        arms[a] = 60 + b + dose * eff + rng.normal(0, sd, n) + link * b if sd else 60 + b + dose * eff + link * b
    style = i % 4
    titles = {0: ['Placebo', f'{drug.title()} 10 mg', f'{drug.title()} 20 mg'],
              1: [f'Placebo + Metformin', f'{drug.title()} 10 mg + Metformin', f'{drug.title()} 20 mg + Metformin'],
              2: ['Group A', 'Group B', 'Group C'],
              3: [f'{drug.title()}-Matching Placebo', f'{drug.title()} Low Dose', f'{drug.title()} High Dose']}[style]
    desc = [f'Placebo to {drug} tablets once daily', f'{drug} 10 mg tablets', f'{drug} 20 mg tablets']
    ivs = [{'type': 'DRUG', 'name': f'{drug.title()} 10 mg tablet'}, {'type': 'DRUG', 'name': f'Placebo to {drug}'}]
    if style == 1:
        ivs.append({'type': 'DRUG', 'name': 'Metformin'})
    unit = ['mg/dL', 'score on a scale'][i % 2]
    groups = [{'id': g, 'title': t, 'description': d} for g, t, d in zip(arms, titles, desc)]
    vals = [{'groupId': g, 'value': f'{x.mean():.2f}', 'spread': f'{x.std(ddof=1):.2f}'} for g, x in arms.items()]
    skip = {'type': 'PRIMARY', 'title': 'Number of responders', 'paramType': 'COUNT_OF_PARTICIPANTS', 'groups': groups,
            'classes': [{'categories': [{'measurements': vals}]}]}
    o = {'type': 'PRIMARY', 'title': 'Level at week 12', 'unitOfMeasure': unit, 'paramType': 'MEAN', 'dispersionType': 'Standard Deviation',
         'groups': groups, 'denoms': [{'units': 'Participants', 'counts': [{'groupId': g, 'value': str(n)} for g in arms]}],
         'classes': [{'title': 'Week 12', 'categories': [{'measurements': vals}]}]}
    outcomes = [skip, o]
    if drug == 'olanzapine':
        kg = {g: rng.normal(1, 4, n) if g == 'OG000' else rng.normal(4, 5.6, n) for g in arms}      # SD 1.4 times as large on the drug
        w = [{'groupId': g, 'value': f'{x.mean():.2f}', 'spread': f'{x.std(ddof=1):.2f}'} for g, x in kg.items()]
        outcomes += [dict(o, type='SECONDARY', title='Percent with 7% weight gain', unitOfMeasure='percent of people'),
                     dict(o, type='OTHER_PRE_SPECIFIED', title='Change from baseline in body weight', unitOfMeasure='kg',
                          classes=[{'title': 'Week 12', 'categories': [{'measurements': w}]}])]
    fg = [{'id': g.replace('OG', 'FG'), 'title': t} for g, t in zip(arms, titles)]
    ms = lambda k, f: {'type': k, 'achievements': [{'groupId': g['id'], 'numSubjects': str(int(n * f))} for g in fg]}
    return {'protocolSection': {'identificationModule': {'nctId': f'NCT9{i:07d}'},
                                'statusModule': {'resultsFirstPostDateStruct': {'date': f'{year}-0{1 + i % 9}-01'}},
                                'conditionsModule': {'conditions': ['Schizophrenia' if drug == 'olanzapine' else 'High Blood Pressure']},
                                'armsInterventionsModule': {'interventions': ivs}},
            'derivedSection': {'interventionBrowseModule': {'meshes': []}},
            'resultsSection': {'participantFlowModule': {'groups': fg, 'periods': [{'milestones': [ms('STARTED', 1), ms('COMPLETED', .95)]}]},
                               'outcomeMeasuresModule': {'outcomeMeasures': outcomes}}}


with open(sys.argv[1], 'w') as f:
    i = 0
    for drug in DRUGS:
        for _ in range(16):
            f.write(json.dumps(trial(i, drug)) + '\n'); i += 1
print(i, 'made-up trials')
