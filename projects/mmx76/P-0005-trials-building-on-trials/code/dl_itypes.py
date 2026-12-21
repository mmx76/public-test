"""Second pass: the intervention types (NCTId, InterventionType) for the same filter, used by sensitivity analysis S4. Usage: dl_itypes.py out.jsonl"""
import json, sys, time, urllib.request, urllib.parse
out = sys.argv[1]
F = ('AREA[StudyType]INTERVENTIONAL AND AREA[DesignAllocation]RANDOMIZED AND '
     '(AREA[DesignPrimaryPurpose]TREATMENT OR AREA[DesignPrimaryPurpose]PREVENTION) AND '
     '(AREA[ReferenceType]RESULT OR AREA[ReferenceType]DERIVED)')
fields = ('NCTId,InterventionType')
tok = None; n = 0
with open(out, 'w') as f:
    while True:
        q = {'filter.advanced': F, 'pageSize': '1000', 'fields': fields, 'format': 'json'}
        if tok: q['pageToken'] = tok
        url = 'https://clinicaltrials.gov/api/v2/studies?' + urllib.parse.urlencode(q)
        for a in range(4):
            try:
                d = json.load(urllib.request.urlopen(url, timeout=120)); break
            except Exception as e:
                print('retry', a, e, file=sys.stderr); time.sleep(5)
        else:
            sys.exit('failed')
        for s in d['studies']:
            f.write(json.dumps(s) + '\n'); n += 1
        tok = d.get('nextPageToken')
        print(n, file=sys.stderr)
        if not tok: break
        time.sleep(1.3)
print('done', n)
