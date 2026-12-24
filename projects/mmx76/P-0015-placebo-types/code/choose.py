"""Choose one outcome per trial and level from words only. No average or SD is read.
  python choose.py words.jsonl choices.csv        writes the choices, the counts and a checksum of the choices
  python choose.py sample choices.csv check.csv [round]   100 choices to check by reading, with a fixed seed"""
import collections, csv, hashlib, json, os, random, re, sys
from words import LATE, LEFT_OUT, OPEN, PRIOR, SEVERE, direction_known, given_for, moved_at, pick_values, placebo_groups, placebo_kind, turned, weeks

HERE = os.path.dirname(os.path.abspath(__file__))
MIN_WEEKS = 2
SEEN = {'NCT06230523'}         # its results were opened by mistake while testing the download, so it is left out
with open(os.path.join(HERE, 'left_out.csv')) as f:
    BY_HAND = {r['nct'] for r in csv.DictReader(f)}      # found by reading the words; no result was known
TYPE1, TYPE2 = re.compile(r'type[\s\-]?(1|i)\b|\bt1d|juvenile|gestational', re.I), re.compile(r'type[\s\-]?(2|ii)\b|\bt2d', re.I)
SPREAD = ('Standard Deviation', 'Standard Error', '95% Confidence Interval')
COLS = 'nct,condition,level,measure,better,kind,outcome,set,type,title,unit,set_title,param,spread,placebo_ids,groups,weeks,year,severe,people,posted,placebo_titles,placebo_text'.split(',')


def table():
    with open(os.path.join(HERE, 'conditions.csv')) as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        for k in ('words', 'measure_words', 'not_words'):
            r[k + '_re'] = re.compile(r[k], re.I)
    return rows


def kind_name(k):
    return ' + '.join(sorted(k))


def study_choices(s, tab, why):
    p = s['protocolSection']
    ident = p['identificationModule']
    if ident['nctId'] in SEEN:
        why['results seen before the plan'] += 1
        return []
    if ident['nctId'] in BY_HAND:
        why['left out by hand, see left_out.csv'] += 1
        return []
    names = ident.get('briefTitle', '') + ' ' + ident.get('officialTitle', '')
    if LEFT_OUT.search(names):
        why['cluster, crossover, withdrawal, maintenance, surgery or exposure trial'] += 1
        return []
    if OPEN.search(json.dumps(p)):
        why['placebo given openly'] += 1
        return []
    listed = p.get('conditionsModule', {}).get('conditions', [])
    cond = next((r['condition'] for c in listed for r in tab if r['words_re'].search(c)), None)     # the first listed condition that is in the table
    if cond == 'type 2 diabetes' and TYPE1.search(names + ' ' + ' '.join(listed)) and not TYPE2.search(names):
        cond = None
    if cond is None:
        why['another condition'] += 1
        return []
    kinds = placebo_kind(s)
    if len(kinds) != 1 or not next(iter(kinds)):
        why['kind of placebo not stated, or differs between groups'] += 1
        return []
    arms = [a.get('description') or '' for a in p.get('armsInterventionsModule', {}).get('armGroups', []) if a.get('type') in ('PLACEBO_COMPARATOR', 'SHAM_COMPARATOR')]
    outs = s.get('resultsSection', {}).get('outcomeMeasuresModule', {}).get('outcomeMeasures', [])
    order = [i for t in ('PRIMARY', 'SECONDARY') for i in range(len(outs)) if outs[i].get('type') == t]
    found, seen = [], False
    for r in (r for r in tab if r['condition'] == cond):
        for i in order:
            o = outs[i]
            t = o.get('title', '')
            if not r['measure_words_re'].search(t) or r['not_words_re'].search(t) or not direction_known(t, o.get('unitOfMeasure')):
                continue
            if o.get('paramType') not in ('MEAN', 'LEAST_SQUARES_MEAN') or o.get('dispersionType') not in SPREAD:
                continue
            seen = True
            ids = placebo_groups(o.get('groups', []))
            sets = [c.get('title', '') for c in o.get('classes', [])] or ['']
            text = [x.get('description') or '' for x in o.get('groups', []) if x['id'] in (ids or [])]
            if ids is None or turned(o.get('description'), r['better']) or LATE.search(' | '.join([t, o.get('timeFrame') or ''])) or (len(' '.join(text)) < 40 and any(PRIOR.search(a) for a in arms)):
                continue
            given = given_for(*text) or given_for(*arms) or given_for(names)
            limit = max(given * 1.15, given + 1.5) if given else float('inf')          # visits are often a little late
            move = moved_at(*text, *arms)
            limit = limit if move is None else min(limit, move) if move else (given or 0)      # moved at an unknown time: only the stated length counts
            during = [i for i, x in enumerate(sets) if len(sets) == 1 or (weeks(x) or 0) <= limit]
            c = pick_values([sets[i] for i in during]) if during else None
            if c is None:
                continue
            c = during[c]
            wk, frame = weeks(sets[c], t, o.get('timeFrame')), weeks(o.get('timeFrame'))
            if wk is None or wk < MIN_WEEKS or wk > limit or (frame and wk > 1.3 * frame) or LATE.search(sets[c]):
                continue
            g = {x['id']: x for x in o['groups']}
            found.append(dict(nct=ident['nctId'], condition=cond, level=r['level'], measure=r['measure'], better=r['better'],
                              kind=kind_name(next(iter(kinds))), outcome=i, set=c, type=o['type'], title=t,
                              unit=o.get('unitOfMeasure', ''), set_title=sets[c], param=o['paramType'], spread=o['dispersionType'], placebo_ids='|'.join(ids),
                              groups=len(o['groups']), weeks=round(wk, 2), year=(p.get('statusModule', {}).get('startDateStruct', {}).get('date') or '')[:4], severe=int(bool(SEVERE.search(names))),
                              people=p.get('designModule', {}).get('enrollmentInfo', {}).get('count', ''),
                              posted=p.get('statusModule', {}).get('resultsFirstPostDateStruct', {}).get('date', ''),
                              placebo_titles=' | '.join(g[x].get('title', '') for x in ids), placebo_text=' | '.join((g[x].get('description') or '')[:400] for x in ids)))
            break
    if not found:
        why['no change score with a clear direction' if not seen else 'direction, time point or groups not clear, under 2 weeks, or after the placebo had stopped'] += 1
    return found


def choose(src, out):
    tab, why, rows = table(), collections.Counter(), []
    with open(src) as f:
        for line in f:
            rows += study_choices(json.loads(line), tab, why)
    rows.sort(key=lambda r: (r['nct'], r['level']))
    with open(out, 'w', newline='') as f:
        w = csv.DictWriter(f, COLS)
        w.writeheader()
        w.writerows(rows)
    print(len({r['nct'] for r in rows}), 'trials,', len(rows), 'choices')
    for k, v in why.most_common():
        print(v, 'left out:', k)
    print('checksum of the choices:', hashlib.sha256(open(out, 'rb').read()).hexdigest())


def sample(choices, out, rnd=1):
    rows = [r for r in csv.DictReader(open(choices)) if r['kind'] in ('pill', 'needle', 'device')]
    pick = random.Random(20261224 + int(rnd)).sample(rows, min(100, len(rows)))
    with open(out, 'w', newline='') as f:
        w = csv.DictWriter(f, ['wrong', 'what'] + COLS)
        w.writeheader()
        w.writerows(dict(r, wrong='', what='') for r in pick)


if __name__ == '__main__':
    sample(*sys.argv[2:]) if sys.argv[1] == 'sample' else choose(*sys.argv[1:])
