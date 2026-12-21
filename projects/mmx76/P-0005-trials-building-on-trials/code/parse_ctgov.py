"""Parse the ClinicalTrials.gov download into one record per trial (local pickle; never committed).
Usage: parse_ctgov.py studies.jsonl trials.pkl pmids.txt [itypes.jsonl]"""
import json, sys, pickle
EXCL = {"Sodium Chloride","Saline Solution","Glucose","Sugars","maltodextrin","Standard of Care","Control Groups",
        "Therapeutics","Drug Therapy","Methods","Tablets","Injections","Educational Status","Population Groups",
        "Nutrition Assessment","salicylhydroxamic acid","BID protein, human","Surgical Procedures, Operative",
        "Radiation","Dietary Supplements","Vaccines","Chemotherapy, Adjuvant"}
def d(s):
    if not s: return None
    return s + ('-01-01' if len(s) == 4 else '-01' if len(s) == 7 else '')[: 10 - len(s)] if len(s) < 10 else s
recs = []
for line in open(sys.argv[1]):
    s = json.loads(line); p = s['protocolSection']; dv = s.get('derivedSection', {})
    st = p.get('statusModule', {})
    pc = (st.get('primaryCompletionDateStruct') or {}).get('date')
    sd = (st.get('startDateStruct') or {}).get('date')
    refs = [(r['type'], str(r['pmid'])) for r in p.get('referencesModule', {}).get('references', [])
            if r.get('type') in ('RESULT', 'DERIVED') and r.get('pmid')]
    ivall = {m['term'] for m in dv.get('interventionBrowseModule', {}).get('meshes', [])}
    recs.append(dict(nct=p['identificationModule']['nctId'], anchor=d(pc or sd), start=d(sd), refs=refs,
        iv=ivall - EXCL, iv_all=ivall,
        cn={m['term'] for m in dv.get('conditionBrowseModule', {}).get('meshes', [])},
        phase=p.get('designModule', {}).get('phases', []),
        sponsor=p.get('sponsorCollaboratorsModule', {}).get('leadSponsor', {}).get('class'),
        enroll=p.get('designModule', {}).get('enrollmentInfo', {}).get('count'),
        ipd=p.get('ipdSharingStatementModule', {}).get('ipdSharing'),
        itypes=[i.get('type') for i in p.get('armsInterventionsModule', {}).get('interventions', [])]))
if len(sys.argv) > 4:  # intervention types, downloaded in a second pass (dl_itypes.py)
    it = {}
    for line in open(sys.argv[4]):
        p = json.loads(line)['protocolSection']
        it[p['identificationModule']['nctId']] = [i.get('type') for i in p.get('armsInterventionsModule', {}).get('interventions', [])]
    for r in recs: r['itypes'] = it.get(r['nct'], [])
pickle.dump(recs, open(sys.argv[2], 'wb'))
seen = {t for r in recs for t in r['iv_all']}
print('records', len(recs), 'excluded terms present', sorted(EXCL & seen), 'missing', sorted(EXCL - seen))
pm = {pm for r in recs if r['iv'] and r['cn'] for _, pm in r['refs']}
open(sys.argv[3], 'w').write('\n'.join(sorted(pm)))
print('pmids to look up', len(pm), 'trials with iv+cn', sum(1 for r in recs if r['iv'] and r['cn']))
