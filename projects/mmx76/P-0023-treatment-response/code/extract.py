"""Turn the downloaded records into one row per trial and drug, words first and numbers second.
  python extract.py words  trials.jsonl joins.csv choices.csv    picks groups and outcomes; writes no average or SD
  python extract.py sample choices.csv check.csv [round]         100 random choices, and all on weight, to check by reading
  python extract.py values trials.jsonl choices.csv rows.csv     reads the numbers for those choices
joins.csv has the columns name,use and lists drug names that mean the same drug. It started empty, was filled
in from the names in choices.csv, and must be committed, with `words` run again, before the last step."""
import collections, csv, json, math, os, random, re, sys
from names import assign, extra_drug, is_change, is_log, is_weight, off_treatment, outcome_kind, pick_values, too_late, treated_for, trial_drugs

MIN_ARM = 10
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'classes.csv')) as f:
    ANTIPSYCHOTIC = re.compile({r['class']: r['words'] for r in csv.DictReader(f)}['Antipsychotics'])
OUT = re.compile(r'cluster(?!\w* headache)|crossover|cross-over|randomi[sz]ed[\s\-]withdrawal|withdrawal (study|trial|design)|relapse prevention', re.I)


def records(path):
    with open(path) as f:
        for line in f:
            yield json.loads(line)


def area(s):
    b = s.get('derivedSection', {}).get('conditionBrowseModule', {}).get('browseBranches', [])
    b = [x['name'] for x in b if x.get('name') not in ('All Conditions', 'Rare Diseases', 'Symptoms and General Pathology')]
    return b[0] if b else 'none'


def present(o, c, ids):
    """Was a value posted for every group? Looks only at whether it is there."""
    m = {x['groupId']: x for x in o['classes'][c]['categories'][0].get('measurements', [])}
    return all(i in m and m[i].get('value') not in (None, '', 'NA') and m[i].get('spread') not in (None, '', 'NA') for i in ids)


def words(src, joins, out):
    use = {r['name']: r['use'] for r in csv.DictReader(open(joins))}
    known = {m['term'].lower() for s in records(src) for m in s.get('derivedSection', {}).get('interventionBrowseModule', {}).get('meshes', [])}
    known = {t for t in known if re.fullmatch(r'[a-z]{6,}', t)}
    why, n = collections.Counter(), 0
    with open(out, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow('role,nct,posted,area,conditions,drug,outcome,set,type,title,unit,time_frame,set_title,n_sets,kind,change,log,placebo,arms,placebo_title,arm_titles,placebo_text,arm_texts,outcome_text'.split(','))
        for s in records(src):
            p = s['protocolSection']
            ident = p['identificationModule']
            about = ' '.join([ident.get('briefTitle', ''), ident.get('officialTitle', '')])
            if OUT.search(about):
                why['trials left out: cluster, crossover or withdrawal design'] += 1
                continue
            drugs, done, reasons = trial_drugs(s, use), set(), collections.Counter()
            posted = p['statusModule'].get('resultsFirstPostDateStruct', {}).get('date', '')
            conds = '; '.join(p.get('conditionsModule', {}).get('conditions', []))
            res = s.get('resultsSection', {}).get('outcomeMeasuresModule', {}).get('outcomeMeasures', [])
            order = [i for t in ('PRIMARY', 'SECONDARY', 'OTHER_PRE_SPECIFIED') for i in range(len(res)) if res[i].get('type') == t]
            for i in order:                                    # primary outcomes first, then secondary, in the registry's order
                o = res[i]
                if not o.get('classes'):
                    continue
                if o.get('paramType') != 'MEAN' or o.get('dispersionType') != 'Standard Deviation' or re.search(r'adjusted|least.squares|\bls\b', o.get('title', ''), re.I):
                    reasons['no plain average with an SD'] += 1
                    continue
                if off_treatment(o):
                    reasons['measured only at the start, or after treatment'] += 1
                    continue
                a, reason = assign(o.get('groups', []), drugs)
                name = {g['id']: g.get('title', '') for g in o.get('groups', [])}
                text = {g['id']: g.get('description', '') for g in o.get('groups', [])}
                length = treated_for([text[x] for x in [a[0]] + [y for v in a[1].values() for y in v]]) if a else None
                c = pick_values(o, length)
                if c is not None and too_late(o, c, length):
                    reasons['measured only at the start, or after treatment'] += 1
                    continue
                if c is None:
                    reasons['several sets of values that are not time points'] += 1
                    continue
                if not a:
                    reasons[reason] += 1
                    continue
                for drug, arms in a[1].items():
                    if not present(o, c, [a[0]] + arms):
                        continue
                    if extra_drug([name[x] for x in arms], [text[x] for x in arms], name[a[0]] + ' . ' + text[a[0]], drug, drugs[drug], known):
                        reasons['a group may have got another drug too'] += 1
                        continue
                    roles = ['main'] if o['type'] != 'OTHER_PRE_SPECIFIED' else []       # the first usable outcome
                    ct = o['classes'][c].get('title', '')
                    if ANTIPSYCHOTIC.search(drug) and ' + ' not in drug and is_weight(o) and is_change(o, ct) and not re.search('anorexia', conds + about, re.I):
                        roles.append('weight')                                          # and, for antipsychotics, the first on weight change
                    for role in roles:
                        if (role, drug) in done:
                            continue
                        done.add((role, drug))
                        w.writerow([role, ident['nctId'], posted, area(s), conds, drug, i, c, o['type'], o.get('title', ''), o.get('unitOfMeasure', ''),
                                    o.get('timeFrame', ''), ct, len(o['classes']), outcome_kind(o), int(is_change(o, ct)), int(is_log(o)),
                                    a[0], '|'.join(arms), name[a[0]], '|'.join(name[x].replace('|', ' ') for x in arms),
                                    text[a[0]], '|'.join(text[x] for x in arms), re.sub(r'\d+\.\d+', '#', o.get('description', ''))])       # a few descriptions quote results
                        n += 1
            if not any(role == 'main' for role, _ in done):
                why['trials left out: ' + (reasons.most_common(1)[0][0] if reasons else 'no outcome')] += 1
    print(n, 'choices')
    for k, v in why.most_common():
        print(v, k)


def sample(choices, out, rnd=1):
    rows = list(csv.DictReader(open(choices)))
    weight = [r for r in rows if r['role'] == 'weight']
    rows = [r for r in rows if r['role'] == 'main']
    pick = random.Random(20261223 + int(rnd)).sample(rows, min(100, len(rows)))
    with open(out, 'w', newline='') as f:
        w = csv.DictWriter(f, ['wrong', 'what'] + list(rows[0]))
        w.writeheader()
        w.writerows(dict(r, wrong='', what='') for r in pick + weight)


def num(x):
    try:
        return float(str(x).replace(',', ''))
    except ValueError:
        return math.nan


def finished(s):
    """Share of each group that finished the first period, matched on the group's title."""
    m = s.get('resultsSection', {}).get('participantFlowModule', {})
    title, start, end = {g['id']: g.get('title', '').strip().lower() for g in m.get('groups', [])}, {}, {}
    for p in m.get('periods', [])[:1]:
        for ms in p.get('milestones', []):
            tgt = {'STARTED': start, 'COMPLETED': end}.get(ms.get('type'))
            if tgt is not None:
                for a in ms.get('achievements', []):
                    tgt[title.get(a['groupId'])] = num(a.get('numSubjects'))
    return lambda ts: sum(end.get(t, math.nan) for t in ts) / sum(start[t] for t in ts) if all(start.get(t) for t in ts) else math.nan


def values(src, choices, out):
    want = collections.defaultdict(list)
    for r in csv.DictReader(open(choices)):
        want[r['nct']].append(r)
    kept = 0
    with open(out, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow('role,nct,posted,area,conditions,drug,type,kind,change,log,n_sets,n1,m1,s1,df1,n0,m0,s0,size_lo,size_hi,digits,done1,done0'.split(','))
        for s in records(src):
            for r in want.get(s['protocolSection']['identificationModule']['nctId'], []):
                o = s['resultsSection']['outcomeMeasuresModule']['outcomeMeasures'][int(r['outcome'])]
                c = o['classes'][int(r['set'])]
                den = {x['groupId']: num(x['value']) for x in ((c.get('denoms') or o.get('denoms') or [{}])[0]).get('counts', [])}
                m = {x['groupId']: x for x in c['categories'][0]['measurements']}
                g = lambda i: (den.get(i, math.nan), num(m[i]['value']), num(m[i]['spread']))
                n0, m0, s0 = g(r['placebo'])
                arms = [a for a in map(g, r['arms'].split('|')) if a[0] >= MIN_ARM and a[2] > 0]
                if not (n0 >= MIN_ARM and s0 > 0 and arms):
                    continue
                n1, df1 = sum(a[0] for a in arms), sum(a[0] - 1 for a in arms)
                m1 = sum(a[0] * a[1] for a in arms) / n1
                s1 = math.sqrt(sum((a[0] - 1) * a[2] ** 2 for a in arms) / df1)   # spread within dose groups
                digits = min(len(str(m[i]['spread']).replace('.', '').lstrip('0')) for i in [r['placebo']] + r['arms'].split('|'))
                fin = finished(s)
                w.writerow([r['role'], r['nct'], r['posted'], r['area'], r['conditions'], r['drug'], r['type'], r['kind'], r['change'], r['log'], r['n_sets'],
                            n1, m1, s1, df1, n0, m0, s0, min(a[0] for a in arms) / n0, max(a[0] for a in arms) / n0, digits,
                            fin([t.strip().lower() for t in r['arm_titles'].split('|')]), fin([r['placebo_title'].strip().lower()])])
                kept += 1
    print(kept, 'rows')


if __name__ == '__main__':
    {'words': words, 'sample': sample, 'values': values}[sys.argv[1]](*sys.argv[2:])
