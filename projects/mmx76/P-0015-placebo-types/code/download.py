"""Get trial records from ClinicalTrials.gov.
  python download.py words words.jsonl                  titles, descriptions and dates only; the request leaves out every measured value
  python download.py values choices.csv values.jsonl    averages and spreads for the chosen trials; run only after the plan has merged"""
import csv, json, sys, time, urllib.parse, urllib.request

API = 'https://clinicaltrials.gov/api/v2/studies?'
FILTER = ('AREA[ResultsFirstPostDate]RANGE[MIN,2026-12-22] AND AREA[DesignAllocation]RANDOMIZED AND AREA[DesignInterventionModel]PARALLEL AND '
          '(AREA[ArmGroupType]PLACEBO_COMPARATOR OR AREA[ArmGroupType]SHAM_COMPARATOR)')
WORDS = ('NCTId BriefTitle OfficialTitle ResultsFirstPostDate StartDate Condition LeadSponsorClass EnrollmentCount DesignMasking ArmGroupLabel ArmGroupType '
         'ArmGroupDescription ArmGroupInterventionName InterventionType InterventionName InterventionDescription InterventionOtherName '
         'OutcomeMeasureType OutcomeMeasureTitle OutcomeMeasureDescription OutcomeMeasureParamType OutcomeMeasureDispersionType '
         'OutcomeMeasureUnitOfMeasure OutcomeMeasureTimeFrame OutcomeGroupId OutcomeGroupTitle OutcomeGroupDescription OutcomeClassTitle').split()


def get(query):
    for attempt in range(5):
        try:
            return json.load(urllib.request.urlopen(API + urllib.parse.urlencode(query), timeout=180))
        except Exception as e:
            print('retry', attempt, e, file=sys.stderr)
            time.sleep(5 * (attempt + 1))
    sys.exit('download failed')


def words(out):
    token = None
    with open(out, 'w') as f:
        while True:
            q = {'filter.advanced': FILTER, 'pageSize': 200, 'fields': ','.join(WORDS)}
            if token:
                q['pageToken'] = token
            page = get(q)
            for s in page['studies']:
                for o in s.get('resultsSection', {}).get('outcomeMeasuresModule', {}).get('outcomeMeasures', []):
                    assert 'denoms' not in o and not any('categories' in c for c in o.get('classes', [])), 'a value came through'
                f.write(json.dumps(s) + '\n')
            token = page.get('nextPageToken')
            if not token:
                return
            time.sleep(.7)


def values(choices, out):
    ids = sorted({r['nct'] for r in csv.DictReader(open(choices))})
    with open(out, 'w') as f:
        for i in range(0, len(ids), 100):
            page = get({'filter.ids': ','.join(ids[i:i + 100]), 'pageSize': 100, 'fields': 'NCTId,OutcomeMeasuresModule'})
            for s in page['studies']:
                f.write(json.dumps(s) + '\n')
            time.sleep(.7)


if __name__ == '__main__':
    {'words': words, 'values': values}[sys.argv[1]](*sys.argv[2:])
