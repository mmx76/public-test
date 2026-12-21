"""Draw the 200 validation pairs (seed 5005) and write a rating sheet with registry details and report titles.
Shows no citation outcome. Usage: validation_sheet.py m1_main.pkl out_sheet.txt out_pairs.tsv"""
import sys, pickle, random, json, urllib.request, urllib.parse
M = pickle.load(open(sys.argv[1], 'rb'))
pairs = sorted(M['pairs'])
sample = random.Random(5005).sample(pairs, 200)
ncts = sorted({n for p in sample for n in p[:2]})
info = {}
for i in range(0, len(ncts), 100):
    q = {'filter.ids': ','.join(ncts[i:i+100]), 'pageSize': '100', 'format': 'json',
         'fields': 'NCTId,BriefTitle,Condition,InterventionName,ArmGroupLabel,ArmGroupDescription,MinimumAge,MaximumAge'}
    d = json.load(urllib.request.urlopen('https://clinicaltrials.gov/api/v2/studies?' + urllib.parse.urlencode(q), timeout=120))
    for s in d['studies']:
        p = s['protocolSection']
        arms = p.get('armsInterventionsModule', {})
        el = p.get('eligibilityModule', {})
        info[p['identificationModule']['nctId']] = dict(
            title=p['identificationModule'].get('briefTitle'), cond='; '.join(p.get('conditionsModule', {}).get('conditions', [])),
            arms=' | '.join(f"{a.get('label')}: {(a.get('description') or '')[:90]}" for a in arms.get('armGroups', []))[:260],
            ages=f"{el.get('minimumAge', '?')} to {el.get('maximumAge', '?')}")
T, OA = M['trials'], M['oa']
with open(sys.argv[2], 'w') as f, open(sys.argv[3], 'w') as g:
    g.write('pair\tindex_nct\tcitable_nct\tquestion\n')
    for k, (n, m, q) in enumerate(sample, 1):
        g.write(f'{k}\t{n}\t{m}\t{q[0]} / {q[1]}\n')
        f.write(f'### Pair {k} (shared terms: {q[0]} / {q[1]})\n')
        for lab, t in (('A', n), ('B', m)):
            x = info.get(t, {})
            f.write(f"{lab} {t}: {x.get('title')}\n  conditions: {x.get('cond')}; ages {x.get('ages')}\n  arms: {x.get('arms')}\n"
                    f"  report: {OA[T[t]['report']]['title']} ({T[t]['date'][:4]})\n")
        f.write('\n')
print(len(sample), 'pairs', len(info), 'trials found of', len(ncts))
