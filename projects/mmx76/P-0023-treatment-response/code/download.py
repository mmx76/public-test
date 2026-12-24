"""Download ClinicalTrials.gov records that match section 4 of the plan, one JSON record per line.
Run only after the plan has merged. The file holds outcome values and is never committed.
Usage: python download.py trials.jsonl"""
import json, sys, time, urllib.parse, urllib.request

FILTER = ('AREA[ResultsFirstPostDate]RANGE[MIN,2026-12-22] AND AREA[DesignAllocation]RANDOMIZED AND '
          'AREA[DesignInterventionModel]PARALLEL AND AREA[ArmGroupType]PLACEBO_COMPARATOR AND '
          '(AREA[InterventionType]DRUG OR AREA[InterventionType]BIOLOGICAL) AND '
          'AREA[OutcomeMeasureDispersionType]"Standard Deviation"')


def main(out):
    token, n = None, 0
    with open(out, 'w') as f:
        while True:
            q = {'filter.advanced': FILTER, 'pageSize': '200', 'format': 'json'}
            if token:
                q['pageToken'] = token
            url = 'https://clinicaltrials.gov/api/v2/studies?' + urllib.parse.urlencode(q)
            for attempt in range(4):
                try:
                    page = json.load(urllib.request.urlopen(url, timeout=180))
                    break
                except Exception as e:
                    print('retry', attempt, e, file=sys.stderr)
                    time.sleep(5 * (attempt + 1))
            else:
                sys.exit('download failed')
            for s in page['studies']:
                f.write(json.dumps(s) + '\n')
                n += 1
            token = page.get('nextPageToken')
            print(n, file=sys.stderr)
            if not token:
                return
            time.sleep(1.3)


if __name__ == '__main__':
    main(sys.argv[1])
