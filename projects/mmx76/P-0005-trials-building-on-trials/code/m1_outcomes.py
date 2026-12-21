"""P-0005 M1 citation outcomes for one sample variant. Writes a local pair table for m1_models.R and
prints summary numbers. Usage: m1_outcomes.py m1_<variant>.pkl variant out_pairs.tsv [val_ratings.tsv val_pairs.tsv]
variant filters on the main sample: main | S1 (>=5 citable) | S3 (both terms <=200 trials) | S5 (one question)"""
import sys, pickle, collections, datetime as dt, numpy as np
M = pickle.load(open(sys.argv[1], 'rb')); var = sys.argv[2]
T, OA, IDX, lag = M['trials'], M['oa'], M['index'], M['lag']
D = dt.date.fromisoformat
cnt_iv = collections.Counter(t for x in T.values() for t in x['iv']); cnt_cn = collections.Counter(t for x in T.values() for t in x['cn'])
def citable(n):
    qs = IDX[n]['qs']
    if var == 'S3': qs = {q: v for q, v in qs.items() if cnt_iv[q[0]] <= 200 and cnt_cn[q[1]] <= 200 and len(v) >= 3}
    if var == 'S5' and len(qs) > 1: return {}
    cit = {}
    for q in sorted(qs, key=lambda q: -len(qs[q])):
        for m in qs[q]: cit.setdefault(m, q)
    if var == 'S1' and len(cit) < 5: return {}
    return cit
def cited(n, m):
    dn = D(T[n]['date']); refs = OA[T[n]['report']]['refs']
    ok = [pm for pm in T[m]['qual'] if (dn - D(OA[pm]['date'])).days >= lag and (lag > 0 or D(OA[pm]['date']) < dn)]
    return int(any(OA[pm]['id'] in refs for pm in ok))
rows = []; per = {}
for n in IDX:
    cit = citable(n)
    if len(cit) < 3: continue
    x = T[n]; ys = {m: cited(n, m) for m in cit}
    big = max(cit, key=lambda m: (T[m]['enroll'] or -1, m))
    prim = max(set(cit.values()), key=lambda q: (sum(v == q for v in cit.values()), q))
    per[n] = dict(prci=np.mean(list(ys.values())), k=len(cit), big=ys[big], primary=prim)
    for m, q in cit.items():
        rows.append((n, m, '|'.join(q), ys[m], len(cit), int(x['date'][:4]), '/'.join(x['phase']) or 'NA',
                     int(x['sponsor'] == 'INDUSTRY'), OA[x['report']]['nref']))
with open(sys.argv[3], 'w') as f:
    f.write('index\tcitable\tquestion\tcited\tk\tyear\tphase\tindustry\tnref\n')
    for r in rows: f.write('\t'.join(map(str, r)) + '\n')
prci = np.array([v['prci'] for v in per.values()])
# cluster bootstrap of the median: index reports grouped by their primary question, questions resampled
groups = collections.defaultdict(list)
for v in per.values(): groups[v['primary']].append(v['prci'])
G = [np.array(g) for g in groups.values()]; rng = np.random.default_rng(5005); bs = []
for _ in range(2000):
    pick = rng.integers(0, len(G), len(G)); bs.append(np.median(np.concatenate([G[i] for i in pick])))
lo, hi = np.percentile(bs, [2.5, 97.5])
ks = np.array([v['k'] for v in per.values()]); big = np.array([v['big'] for v in per.values()])
print(f"{var}\tindex_reports\t{len(per)}\tpairs\t{len(rows)}\tquestions\t{len(G)}\tmedian_prci\t{np.median(prci):.4f}"
      f"\tci\t{lo:.4f}\t{hi:.4f}\tmean_prci\t{prci.mean():.4f}\tshare_prci0\t{(prci == 0).mean():.4f}"
      f"\tmedian_k\t{np.median(ks):.0f}\tmedian_cited\t{np.median(prci * ks):.0f}\tcites_largest\t{big.mean():.4f}")
for lo_k, hi_k in ((3, 4), (5, 9), (10, 19), (20, 49), (50, 10**9)):
    s = (ks >= lo_k) & (ks <= hi_k)
    if s.any(): print(f"  k {lo_k}-{hi_k}: n={s.sum()} median_prci={np.median(prci[s]):.3f} median_cited={np.median((prci*ks)[s]):.0f}")
if len(sys.argv) > 5:  # H1 within the validated sample (pairs rated as the same question)
    rat = [l.rstrip('\n').split('\t') for l in open(sys.argv[4])][1:]
    vp = [l.rstrip('\n').split('\t') for l in open(sys.argv[5])][1:]
    same = [(p[1], p[2]) for p, r in zip(vp, rat) if r[1] == 'yes']
    y = np.array([cited(n, m) for n, m in same])
    bsv = [rng.choice(y, len(y)).mean() for _ in range(2000)]
    print(f"validated pairs same question {len(same)} cited {y.sum()} share {y.mean():.4f} ci {np.percentile(bsv,2.5):.4f} {np.percentile(bsv,97.5):.4f}")
    yall = np.array([cited(p[1], p[2]) for p in vp])
    print(f"all 200 rated pairs cited share {yall.mean():.4f}; not-same-question pairs {yall[[r[1]=='no' for r in rat]].mean():.4f}")
pickle.dump(per, open(sys.argv[3] + '.per.pkl', 'wb'))
