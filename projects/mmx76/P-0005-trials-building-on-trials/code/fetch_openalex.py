"""Look up OpenAlex works by PubMed ID, 50 per request (basic list queries, no key). Output: local JSONL."""
import json, sys, time, urllib.request, urllib.parse
pm = open(sys.argv[1]).read().split()
done = set()
try:
    for l in open(sys.argv[2]): done.update(json.loads(l)['_q'])
except FileNotFoundError: pass
todo = [p for p in pm if p not in done]
sel = 'id,ids,publication_date,type,title,referenced_works,referenced_works_count'
with open(sys.argv[2], 'a') as f:
    for i in range(0, len(todo), 50):
        b = todo[i:i+50]
        url = 'https://api.openalex.org/works?' + urllib.parse.urlencode(
            {'filter': 'pmid:' + '|'.join(b), 'per-page': '200', 'select': sel})
        for a in range(5):
            try:
                d = json.load(urllib.request.urlopen(url, timeout=120)); break
            except Exception as e:
                print('retry', a, e, file=sys.stderr, flush=True); time.sleep(3 * (a + 1))
        else:
            sys.exit('failed at %d' % i)
        f.write(json.dumps({'_q': b, 'results': d['results'], 'count': d['meta']['count']}) + '\n'); f.flush()
        if i % 5000 == 0: print(i, len(todo), file=sys.stderr, flush=True)
        time.sleep(0.15)
print('done')
