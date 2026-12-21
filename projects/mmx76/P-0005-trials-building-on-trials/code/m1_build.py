"""P-0005 M1 sample: eligible trials, questions, index reports and citable trials (section 4).
No citation outcome is computed here. Usage: m1_build.py trials.pkl openalex.jsonl out.pkl [variant]
variant: main | S2 (no one-year lag) | S4 (drug/biological only) | S6 (one intervention term)"""
import sys, json, pickle, collections, datetime as dt
trials_raw = pickle.load(open(sys.argv[1], 'rb'))
variant = sys.argv[4] if len(sys.argv) > 4 else 'main'
oa = {}; multi = 0
for l in open(sys.argv[2]):
    r = json.loads(l)
    for w in r['results']:
        pm = (w.get('ids') or {}).get('pmid', '').rsplit('/', 1)[-1]
        if not pm or not w.get('publication_date'): continue
        if pm in oa: multi += 1
        if pm not in oa or w['publication_date'] < oa[pm]['date']:
            oa[pm] = dict(id=w['id'], date=w['publication_date'], nref=w.get('referenced_works_count') or 0,
                          refs=set(w.get('referenced_works') or []), title=w.get('title'), type=w.get('type'))
C = collections.Counter()
tr = {}
for r in trials_raw:
    iv = r['iv']
    if variant == 'S4' and (not r['itypes'] or any(t not in ('DRUG', 'BIOLOGICAL') for t in r['itypes'])): continue
    if variant == 'S6' and len(iv) != 1: continue
    if not r['refs']: continue
    C['with ref'] += 1
    if not iv or not r['cn']: C['no intervention or condition term'] += 1; continue
    dated = [(oa[pm]['date'], pm) for _, pm in r['refs'] if pm in oa]
    undated = [pm for _, pm in r['refs'] if pm not in oa]
    if not dated: C['no ref dated in OpenAlex'] += 1; continue
    anchor = r['anchor']
    q = [(d, pm) for d, pm in dated if anchor is None or d >= anchor]
    if not q: C['no ref on/after completion'] += 1; continue
    q.sort(); rep = q[0][1]
    tr[r['nct']] = dict(r, report=rep, date=q[0][0], qual=[pm for _, pm in q], undated_refs=len(undated))
C['eligible'] = len(tr)
ic = collections.Counter(t for x in tr.values() for t in x['iv']); cc = collections.Counter(t for x in tr.values() for t in x['cn'])
broad_iv = {k for k, v in ic.items() if v > 1000}; broad_cn = {k for k, v in cc.items() if v > 1000}
Q = collections.defaultdict(list)
for n, x in tr.items():
    for i in x['iv'] - broad_iv:
        for c in x['cn'] - broad_cn:
            Q[(i, c)].append(n)
lag = 0 if variant == 'S2' else 365
D = lambda s: dt.date.fromisoformat(s)
index = {}
for q, ns in Q.items():
    if len(ns) < 4: continue
    for n in ns:
        x = tr[n]; dn = D(x['date'])
        cit = [m for m in ns if m != n and tr[m]['report'] != x['report']
               and (dn - D(tr[m]['date'])).days >= lag and (lag > 0 or D(tr[m]['date']) < dn)]
        if len(cit) >= 3:
            index.setdefault(n, {})[q] = cit
pairs = []; idx = {}
for n, qs in index.items():
    x = tr[n]
    if oa[x['report']]['nref'] < 10: C['index excluded <10 references'] += 1; continue
    cit = {}
    for q in sorted(qs, key=lambda q: -len(qs[q])):
        for m in qs[q]: cit.setdefault(m, q)
    primary = max(qs, key=lambda q: (len(qs[q]), q))
    idx[n] = dict(questions=list(qs), qs=qs, primary=primary, citable=cit)
    for m, q in cit.items(): pairs.append((n, m, q))
C['index reports'] = len(idx); C['pairs'] = len(pairs); C['questions'] = len(Q)
C['questions >=4 trials'] = sum(len(v) >= 4 for v in Q.values())
pickle.dump(dict(trials=tr, oa={pm: oa[pm] for x in tr.values() for pm in x['qual']}, index=idx, pairs=pairs,
                 Q={k: v for k, v in Q.items()}, broad=(sorted(broad_iv), sorted(broad_cn)), counts=dict(C),
                 lag=lag, variant=variant), open(sys.argv[3], 'wb'))
for k, v in C.items(): print(f'{k}\t{v}')
print('broad terms', sorted(broad_iv), sorted(broad_cn), 'duplicate pmid works', multi)
