"""Rules that read words only: drug names, which group got placebo, and what kind of outcome it is."""
import re

PLACEBO = re.compile(r'\b(placebos?|sham|vehicle|sugar pills?|dummy|(normal |physiologic(al)? )?saline)\b', re.I)
# "placebo for X", "X placebo" and "X-matching placebo" name a drug that the group did not get
FAKE = re.compile(r'(placebo|vehicle|sham)\s*\(?(for|to match|to|of|matching( to)?|matched to|identical to)\s+[\w\-]+'
                  r'|[\w\-]+[\s\-]+(matching|matched)[\s\-]+(placebo|vehicle)|[\w\-]+\s+(placebo|vehicle)\b', re.I)
# titles of groups that changed treatment during the trial; "+ placebo to X" is a dummy pill, "Placebo to X" on its own may be a switch
SWITCH = re.compile(r'\bthen\b|followed by|→|->|switch|cross(ed)?[\s\-]?over|placebo\s*/|/\s*placebo|^\s*placebo to\b|\bto placebo\b|open[\s\-]label', re.I)
TOTAL = re.compile(r'\b(total|overall|all|any|pooled|combined)\b', re.I)
NOT_DRUG = re.compile(r'placebo|sham|vehicle|sugar|saline|questionnaire|laborator|counsel|assessment|standard of care|'
                      r'usual care|therapy as|administration|survey|imaging|dextrose|comparator|rescue|best supportive', re.I)
UNIT = r'(mg|mcg|µg|μg|ug|g|ml|iu|units?|%)'
FORM = re.compile(r'\b(matching|tablets?|capsules?|injections?|injectable|oral|orally|hydrochloride|hcl|sodium|potassium|acetate|dose|'
                  r'low|high|medium|extended|immediate|release|xr|er|sr|cr|intravenous|iv|subcutaneous|sc|solution|suspension|'
                  r'cream|gel|ointment|topical|foam|patch|spray|nasal|inhaled|inhalation|citrate|sulfate|maleate|fumarate|tartrate|'
                  r'mesylate|succinate|phosphate|bromide|chloride|besylate|calcium salt|once|twice|daily|weekly|monthly|qd|bid|'
                  r'treatment|group|arm|drug|product|active|experimental|only|alone|for|and|plus|with|mg|mcg|kg|day)\b', re.I)


def clean(name):
    """One plain name for a drug: 'Semaglutide 2.4 mg injection' becomes 'semaglutide'."""
    x = re.sub(r'\(.*?\)|\[.*?\]|®|™', ' ', name.lower())
    code = re.match(r'\s*([a-z]{1,6})[\s\-]?(\d{3,})(?!\d|[.,]\d|\s*' + UNIT + r'\b)', x)
    if code:
        return code.group(1) + code.group(2)
    x = re.sub(r'\d+([.,]\d+)?\s*' + UNIT + r'?(/\w+)?', ' ', x)
    x = FORM.sub(' ', re.sub(r'[^a-z\- ]', ' ', x))
    x = re.sub(r'\s+', ' ', x).strip(' -')
    return x if len(x) >= 4 else ''


def has(word, text):
    return re.search(r'(?<![a-z0-9])' + re.escape(word) + r'(?![a-z0-9])', text) is not None


def label(names, mesh):
    """The registry's standard term when the name holds one. Two terms, or a slash between names, make a combination."""
    for text in (names[0].lower(), ' | '.join(names).lower()):
        hit = [m for m in mesh if has(m, text)]
        hit = [m for m in hit if not any(m != k and has(m, k) for k in hit)]        # 'insulin' goes when 'insulin glargine' is there
        if hit:
            hit = sorted({clean(m) or m for m in hit})
            if text == names[0].lower():
                break
            hit = [max(hit, key=len)]
            break
    parts = sorted({p for p in map(clean, re.split(r'\s*(?:/|\+|\bplus\b|\band\b)\s*', re.sub(r'\d[\d.,/ ]*' + UNIT + r'?', ' ', names[0]))) if p})
    if len(parts) > 1 and len(parts) > len(hit):
        return ' + '.join(parts)
    return ' + '.join(hit) if hit else clean(names[0])


def trial_drugs(study, use={}):
    """{plain name: set of words that identify it} for each real drug in the record. `use` joins names that mean the same drug."""
    p = study['protocolSection'].get('armsInterventionsModule', {})
    mesh = [m['term'].lower() for m in study.get('derivedSection', {}).get('interventionBrowseModule', {}).get('meshes', [])]
    out = {}
    for iv in p.get('interventions', []):
        if iv.get('type') not in ('DRUG', 'BIOLOGICAL') or NOT_DRUG.search(iv['name']):
            continue
        names = [iv['name']] + [o for o in iv.get('otherNames', []) if not NOT_DRUG.search(o)]
        lab = label(names, mesh)
        if lab:
            words = {w for w in map(clean, names) if w} | {lab.replace(' + ', ' ')}
            out.setdefault(use.get(lab, lab), set()).update(words)
    return out


def drugs_in(text, drugs):
    t = re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9\-]', ' ', FAKE.sub(' ', text.lower())))
    flat = re.sub(r'([a-z])[\s\-](\d)', r'\1\2', t)
    return {d for d, words in drugs.items() if any(has(w, s) for w in words for s in (t, flat))}


MOVED = re.compile(r'\bthen\b|followed by|switch|cross(ed|ing)?[\s\-]?over|after which|subsequently|thereafter|open[\s\-]label', re.I)


def compare(got, plac):
    """The placebo group with the fewest drugs, and the groups that got exactly one drug more than it."""
    small = min(len(got[i]) for i in plac)
    ref = [i for i in plac if len(got[i]) == small]
    if len(ref) != 1:
        return None
    arms = {}
    for i, d in got.items():
        extra = d - got[ref[0]]
        if i != ref[0] and len(extra) == 1 and got[ref[0]] <= d:
            arms.setdefault(extra.pop(), []).append(i)
    return ref[0], arms


def assign(groups, drugs):
    """Which outcome groups got placebo, and which got each drug on top of what the placebo group got.
    Returns ((placebo group id, {drug: [group ids]}), 'ok'), or (None, reason) when the words don't settle it."""
    if any(SWITCH.search(g.get('title', '')) for g in groups):
        return None, 'a group switched treatment'
    got, both, titled, described = {}, {}, [], []
    for g in groups:
        i, title, desc = g['id'], g.get('title', ''), g.get('description', '')
        if TOTAL.search(title):
            continue
        d, more = drugs_in(title, drugs), drugs_in(desc, drugs)
        if MOVED.search(desc) and more and PLACEBO.search(desc):
            return None, 'a group switched treatment'
        got[i] = d if d or PLACEBO.search(title) else more
        both[i] = d | more
        if PLACEBO.search(title):
            titled.append(i)
        elif not got[i] and PLACEBO.search(desc):
            described.append(i)
    plac = titled or described
    if not plac:
        return None, 'no placebo group found'
    a, b = compare(got, plac), compare(both, plac)
    if a is None:
        return None, 'more than one placebo group'
    if not a[1]:
        return None, 'no group with exactly one more drug'
    return (a, 'ok') if a == b else (None, 'titles and descriptions disagree')


AFTER = re.compile(r'follow[\s\-]?up|wash[\s\-]?out|extension|open[\s\-]label|off[\s\-]treatment|after (the )?(end|last|stopping)|post[\s\-]treatment|withdrawal', re.I)
DAYS = {'min': 1 / 1440, 'h': 1 / 24, 'd': 1, 'w': 7, 'm': 30.4, 'y': 365}
STEP = re.compile(r'\b(weeks?|wks?|w|months?|mos?|m|days?|d|years?|yrs?|y|hours?|hrs?|h|minutes?|mins?)[\s\-]*(\d+(?:\.\d+)?)\b'
                  r'|\b(\d+(?:\.\d+)?)[\s\-]*(weeks?|wks?|months?|mos?|days?|years?|yrs?|hours?|hrs?|h|minutes?|mins?)\b', re.I)
END = re.compile(r'\b(end[\s\-]?point|end of (treatment|study|trial|therapy)|final( visit)?|last( visit| observation)?|eot|locf)\b', re.I)
START = re.compile(r'\b(baseline|screening|pre[\s\-]?(dose|treatment)|randomi[sz]ation)\b', re.I)


def when(title):
    """(days since the start, what is left of the title) for a time point, or None if the title gives no time."""
    m = STEP.search(title)
    if m:
        unit = (m.group(1) or m.group(4)).lower()
        t = float(m.group(2) or m.group(3)) * DAYS['min' if unit.startswith('min') else unit[0]]
    elif END.search(title):
        t = float('inf')
    elif START.search(title):
        t = -1.0
    else:
        return None
    rest = START.sub(' ', END.sub(' ', STEP.sub(' ', title.lower())))
    return t, ' '.join(w for w in re.findall(r'[a-z]+', rest) if w not in ('change', 'from', 'to', 'at', 'the', 'of', 'in', 'visit', 'n', 'and', 'study', 'treatment'))


def pick_values(o):
    """Which set of values counts: the only one, or the latest time point during treatment. None when the sets are anything but time points."""
    cl = o['classes']
    if any(len(c.get('categories', [])) != 1 for c in cl):
        return None
    if len(cl) == 1:
        return 0
    ok = [(i, when(c.get('title', ''))) for i, c in enumerate(cl) if not AFTER.search(c.get('title', ''))]
    if not ok or any(t is None for _, t in ok) or len({t[1] for _, t in ok}) > 1:
        return None
    ok = [(t[0], i) for i, t in ok if t[0] >= 0]
    best = [i for t, i in ok if t == max(ok)[0]] if ok else []
    return best[0] if len(best) == 1 else None


CHANGE = re.compile(r'change|reduction|improvement|difference|increase|decrease|\bloss\b|\bgain\b|from baseline|percent of baseline', re.I)
SURE = re.compile(r'hba ?1c|a1c|glycosylated h|glycated h|\bbmi\b|body mass index|kg/m', re.I)
SCALE = re.compile(r'scores?\b|scale|points?\b|index|questionnaire|inventory|rating|\bvas\b|\bnrs\b|womac|\bpain\b|fatigue|severity|'
                   r'symptoms?|quality of life|satisfaction|intensity|itch|prurit|grade|assessment', re.I)
PHYSICAL = re.compile(r'\b(mg/d?l|mmol|µmol|μmol|umol|nmol|pmol|pg/ml|ng/ml|ng/dl|mg/l|g/dl|g/l|iu/l|u/l|miu|mm ?hg|kg|kilograms?|pounds?|lbs?|cm|mm|'
                      r'meters?|metres?|millimet\w+|centimet\w+|lit(er|re)s?|ml|l/min|ml/min|beats|bpm|cells|copies|msec|ms|milliseconds?|'
                      r'seconds?|sec|minutes?|min|hours?|hrs?|dyn\w*|watts?|kcal|g/cm\d?)\b', re.I)
MEASURE = re.compile(r'h[ae]moglobin|fev1|cholesterol|blood pressure|body weight', re.I)


def outcome_kind(o):
    """'physical' (lab values, weight, time, blood pressure), 'scale' (scores and ratings) or 'other'. Scale words win when both appear."""
    unit, text = o.get('unitOfMeasure', ''), o.get('title', '') + ' ' + o.get('unitOfMeasure', '')
    if SURE.search(text):
        return 'physical'
    if SCALE.search(text):
        return 'scale'
    return 'physical' if PHYSICAL.search(unit) or MEASURE.search(o.get('title', '')) else 'other'


def is_change(o, class_title=''):
    unit = o.get('unitOfMeasure', '')
    text = ' '.join([o.get('title', ''), unit, class_title])
    return bool(CHANGE.search(text) or (re.search(r'percent|%', unit, re.I) and not SURE.search(text) and 'hemat' not in text.lower()))


WEIGHT = re.compile(r'\b(body[\s\-]?)?weight\b(?! of|[\s\-]normali[sz]ed|[\s\-]adjusted)|\bbmi\b|body mass index', re.I)
WEIGHT_UNIT = re.compile(r'^\W*(kg|kilograms?|pounds?|lbs?)\b(?!\s*/\s*(d|w|h|k))|^\W*(kg|kilograms?)\W*(/|per)\s*(m|square)', re.I)


def is_weight(o):
    """Body weight or body mass index in kilograms, pounds or kg/m2, not a score about weight."""
    return bool(WEIGHT.search(o.get('title', '')) and WEIGHT_UNIT.search(o.get('unitOfMeasure', '')))


def is_log(o):
    return bool(re.search(r'\blog', o.get('title', '') + ' ' + o.get('unitOfMeasure', ''), re.I))
