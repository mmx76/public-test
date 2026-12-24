"""Read the average, spread and size of the chosen placebo groups. Run only after the plan has merged.
Usage: python values.py choices.csv values.jsonl rows.csv"""
import collections, csv, json, math, sys

KEEP = 'nct,condition,level,measure,kind,type,unit,param,spread,groups,weeks,year,severe'.split(',')


def num(x):
    try:
        return float(str(x).replace(',', ''))
    except ValueError:
        return math.nan


def one(o, r):
    """n, average and SD of the largest placebo group, or None when a number is missing. Standard errors and intervals are turned into SDs."""
    c = o['classes'][int(r['set'])]
    den = {x['groupId']: num(x['value']) for x in ((c.get('denoms') or o.get('denoms') or [{}])[0]).get('counts', [])}
    m = {x['groupId']: x for x in c['categories'][0].get('measurements', [])}
    best = None
    for i in r['placebo_ids'].split('|'):
        x, n = m.get(i, {}), den.get(i, math.nan)
        mean = num(x.get('value'))
        if r['spread'] == 'Standard Deviation':
            sd = num(x.get('spread'))
        elif r['spread'] == 'Standard Error':
            sd = num(x.get('spread')) * math.sqrt(n) if n > 0 else math.nan
        else:
            sd = (num(x.get('upperLimit')) - num(x.get('lowerLimit'))) / (2 * 1.96) * math.sqrt(n) if n > 0 else math.nan
        if n >= 10 and math.isfinite(mean) and sd > 0 and (best is None or n > best[0]):
            best = (n, mean, sd)
    return best


def main(choices, src, out):
    want, n = collections.defaultdict(list), collections.Counter()
    for r in csv.DictReader(open(choices)):
        want[r['nct']].append(r)
    with open(out, 'w', newline='') as f:
        w = csv.writer(f)
        w.writerow(KEEP + ['n', 'mean', 'sd', 'better_change'])
        for line in open(src):
            s = json.loads(line)
            outs = s['resultsSection']['outcomeMeasuresModule']['outcomeMeasures']
            for r in want.get(s['protocolSection']['identificationModule']['nctId'], []):
                o = outs[int(r['outcome'])]
                sets = o.get('classes') or [{}]
                names = ' | '.join(g.get('title', '') for i in r['placebo_ids'].split('|') for g in o.get('groups', []) if g['id'] == i)
                if o.get('title', '') != r['title'] or int(r['set']) >= len(sets) or sets[int(r['set'])].get('title', '') != r['set_title'] or names != r['placebo_titles']:
                    n['the record changed since the choices were made'] += 1
                    continue
                if len(sets[int(r['set'])].get('categories', [])) != 1:
                    n['the set holds more than one row of numbers'] += 1
                    continue
                v = one(o, r)
                if v is None:
                    n['a number is missing, or fewer than 10 people'] += 1
                    continue
                w.writerow([r[k] for k in KEEP] + [v[0], v[1], v[2], int(r['better']) * v[1]])
                n['rows'] += 1
    print(dict(n))


if __name__ == '__main__':
    main(*sys.argv[1:])
