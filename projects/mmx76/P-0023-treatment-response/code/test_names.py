"""Checks of the word rules on made-up group titles. Usage: python test_names.py"""
from names import assign, clean, is_change, is_log, is_weight, outcome_kind, pick_values, trial_drugs


def study(names, mesh=()):
    return {'protocolSection': {'armsInterventionsModule': {'interventions': [{'type': 'DRUG', 'name': n} for n in names]}},
            'derivedSection': {'interventionBrowseModule': {'meshes': [{'term': m} for m in mesh]}}}


def case(names, titles, descs=None, mesh=()):
    g = [{'id': str(i), 'title': t, 'description': (descs or [''] * 9)[i]} for i, t in enumerate(titles)]
    return assign(g, trial_drugs(study(names, mesh)))[0]


assert clean('Semaglutide 2.4 mg injection') == 'semaglutide'
assert clean('BMS-986165 6 mg') == clean('BMS 986165') == 'bms986165'
assert clean('Lyrica 150 mg') == clean('Lyrica 300 mg') == 'lyrica'
lab = lambda n, *m: list(trial_drugs(study([n], m)))
assert lab('Sitagliptin phosphate 100 mg', 'Sitagliptin Phosphate') == lab('Sitagliptin') == ['sitagliptin']
assert lab('Insulin glargine', 'Insulin', 'Insulin Glargine') == ['insulin glargine']
assert lab('Fluticasone/Salmeterol 250/50 mcg', 'Fluticasone', 'Salmeterol Xinafoate') == ['fluticasone + salmeterol']
assert lab('Sitagliptin/Metformin', 'Metformin', 'Sitagliptin Phosphate') == ['metformin + sitagliptin']
assert case(['Drugone', 'Placebo'], ['Placebo', 'Drugone 5 mg', 'Drugone 10 mg']) == ('0', {'drugone': ['1', '2']})
# two drugs against one placebo group: one comparison each
assert case(['Drugone', 'Drugtwo', 'Placebo'], ['Drugone', 'Drugtwo', 'Placebo']) == ('2', {'drugone': ['0'], 'drugtwo': ['1']})
# a background drug in both groups
assert case(['Drugone', 'Metformin'], ['Placebo + Metformin', 'Drugone + Metformin']) == ('0', {'drugone': ['1']})
# each group also takes a dummy of the other drug
assert case(['Drugone', 'Drugtwo'], ['Placebo', 'Drugone + Placebo to Drugtwo', 'Drugtwo + Placebo to Drugone']) == ('0', {'drugone': ['1'], 'drugtwo': ['2']})
assert case(['Drugone'], ['Drugone Placebo', 'Drugone']) == ('0', {'drugone': ['1']})
assert case(['Drugone'], ['Placebo (matching Drugone)', 'Drugone']) == ('0', {'drugone': ['1']})
# a combination of two drugs is not a comparison of either one
assert case(['Drugone', 'Drugtwo'], ['Placebo', 'Drugone and Drugtwo']) is None
# names only in the descriptions, and columns that add groups up
assert case(['Drugone'], ['Arm A', 'Arm B', 'Total'], ['Drugone 5 mg daily', 'Matching placebo daily', '']) == ('1', {'drugone': ['0']})
assert case(['Drugone'], ['Placebo', 'Drugone 5 mg', 'All Drugone doses']) == ('0', {'drugone': ['1']})
assert case(['Drugone'], ['Drugone 5 mg', 'Drugone 10 mg']) is None          # no placebo group posted
for switched in ('Placebo/Drugone', 'Drugone Then Placebo', 'Placebo to Drugone', 'Placebo followed by Drugone'):
    assert case(['Drugone'], ['Placebo', 'Drugone', switched]) is None
    assert case(['Drugone'], [switched, 'Drugone']) is None
assert case(['Drugone'], ['Placebo', 'Drugone'], ['Placebo for 12 weeks, then Drugone until week 52', 'Drugone 5 mg']) is None
assert case(['Drugone'], ['Placebo', 'Drugone'], ['Placebo daily', 'Drugone 5 mg for a week, then 10 mg']) == ('0', {'drugone': ['1']})
assert case(['Drugone', 'Metformin'], ['Placebo', 'Drugone 5 mg'], ['Placebo daily', 'Drugone 5 mg plus metformin']) is None
assert case(['Metformin'], ['ABC123', 'Placebo + Metformin'], ['ABC123 with matching placebo', '']) is None
joined = trial_drugs(study(['Januvia', 'Sitagliptin']), {'januvia': 'sitagliptin'})
assert list(joined) == ['sitagliptin'] and joined['sitagliptin'] == {'januvia', 'sitagliptin'}
o = lambda t, u: {'title': t, 'unitOfMeasure': u}
for t, u in [('Pain at week 12', 'score on a scale'), ('Pain VAS', 'mm'), ('WOMAC pain', 'mm'), ('Pain relief over 48 hours', 'units'),
             ('Fatigue in patients with MS', 'units')]:
    assert outcome_kind(o(t, u)) == 'scale', t
for t, u in [('Body weight', 'kg'), ('HbA1c at week 24', 'percentage points'), ('Total sleep time', 'minutes'), ('Body mass index', 'kg/m^2'),
             ('Systolic blood pressure', 'mmHg'), ('LDL cholesterol', 'mg/dL')]:
    assert outcome_kind(o(t, u)) == 'physical', t
assert outcome_kind(o('Bleeding', 'minor bleeding events')) == 'other'
assert outcome_kind(o('Number of headaches over 12 weeks', 'headaches')) == 'other'
assert is_change(o('Change From Baseline in Body Weight', 'kg')) and not is_change(o('Body weight at week 12', 'kg'))
assert is_change(o('Body weight', 'kg'), 'Change at week 12') and not is_change(o('HbA1c at week 24', 'percentage of hemoglobin'))
assert is_log(o('Viral load', 'log10 copies/mL')) and not is_log(o('LDL cholesterol', 'mg/dL'))
assert is_weight(o('Change From Baseline in Body Weight', 'kg')) and is_weight(o('Body Mass Index', 'kg/m^2'))
assert not is_weight(o('Weight of food consumed', 'kg')) and not is_weight(o('Weight-normalised clearance', 'mL/min/kg'))
assert not is_weight(o('Impact of Weight on Quality of Life', 'score')) and not is_weight(o('Participants with weight gain', 'participants'))
c = lambda *t: {'classes': [{'title': x, 'categories': [{}]} for x in t]}
assert pick_values(c('')) == 0 and pick_values(c('Baseline', 'Week 6', 'Week 12')) == 2
assert pick_values(c('Week 12', 'Week 16 (follow-up)')) == 0
assert pick_values(c('Physical function', 'Mental health')) is None
assert pick_values(c('Pain, Week 12', 'Stiffness, Week 12', 'Function, Week 12')) is None
assert pick_values(c('SBP Week 12', 'DBP Week 12')) is None and pick_values(c('Week 12, Male', 'Week 12, Female')) is None
assert pick_values(c('Week 12', 'Week 4')) == 0 and pick_values(c('Day 28', 'Week 2', 'Month 3')) == 2
assert pick_values(c('Baseline', 'Change from Baseline to Week 6', 'Change from Baseline to Week 12')) == 2
assert pick_values(c('Week 4', 'End of treatment')) == 1
print('all word rules pass')
