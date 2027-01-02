"""Rules that read words only: drug names, which group got placebo, and what kind of outcome it is."""
import re

PLACEBO = re.compile(r'\b(placebos?|sham|vehicle|sugar pills?|dummy|(normal |physiologic(al)? )?saline)\b', re.I)
# "placebo for X", "X placebo" and "X-matching placebo" name a drug that the group did not get
FAKE = re.compile(r'(placebo|vehicle|sham)\s*\(?(for|to match|to|of|matching( to)?|matched to|identical to)\s+[\w\-]+'
                  r'|[\w\-]+[\s\-]+(matching|matched)[\s\-]+(placebo|vehicle)|[\w\-]+\s+(\(\w+\)\s+)?(placebo|vehicle)\b', re.I)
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
            mixed = [n for n in names[1:] if re.search(r'/|\+|\band\b|;', n) and sum(has(h, n.lower()) for h in hit) > 1]
            hit = sorted(h for h in hit if has(h, mixed[0].lower())) if mixed else [max(hit, key=len)]      # a brand with two drugs in it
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


TWO_DOSES = re.compile(r'^\W*(?!.*\d\s*(mg|mcg)\D+(to|then))\D*\d[\d.]*\s*(mg|mcg|µg)?\s*(and|&)\s*\d[\d.]*\s*(mg|mcg|µg)\W*$', re.I)
JOINED = re.compile(r'(?:\+|&|\bplus\b|\band\b|/|\bwith\b)\W*([a-z][a-z\-]{2,})', re.I)
PLAIN = re.compile(r'placebo|vehicle|saline|low|med|high|after|before|part|expansion|panel|cohort|group|dose|titration|standard|background|week|day|month', re.I)


NOT_EXTRA = {'maintenance', 'gelatin', 'lactose', 'starch', 'cellulose', 'mannitol', 'excipients', 'ethanol', 'hydrogen', 'glucose', 'dopamine', 'glucagon', 'histidine',
             'methionine', 'glycine', 'magnesium', 'calcium', 'allergens', 'cannabidiol', 'radiotherapy', 'counseling', 'immunotherapy', 'steroids'}


def extra_drug(titles, texts, placebo, drug, words, known):
    """True when a drug group seems to have got something on top of the drug that the placebo group didn't get: another registered
    drug in its title, or joined to the drug with 'and' or 'with' in its description, or, next to a plain group of the same drug,
    anything joined to it in its title. `known` holds the registry's standard terms from all records."""
    token = lambda t: re.findall(r'[a-z]{6,}|omega-3|\bnac\b', FORM.sub(' ', FAKE.sub(' ', t.lower())))
    allowed = set(token(placebo)) | NOT_EXTRA
    drug_words = set(token(drug))
    own = drug_words | {w for x in words for w in token(x)}
    named = lambda t: {w for w in token(t) if w in known} - allowed
    for t in titles:
        if named(t) - own or (drug_words & named(t) and named(t) - drug_words and '-' in t):       # 'Sitagliptin-Metformin'
            return True
    for t in texts:
        for part in re.split(r'[.;:]\s|\n', FAKE.sub(' ', t.lower())):
            for m in re.finditer(r'([a-z][a-z\-]{3,})[^a-z]{0,25}(?:\b(?:mg|mcg|ml|kg)\b[^a-z]{0,12}){0,3}(?:,|\+|/|\band\b|\bplus\b|\bwith\b)[^a-z]{0,25}(?:\b(?:mg|mcg|ml|of)\b[^a-z]{0,8}){0,3}(omega-3|[a-z][a-z\-]{2,})', part):
                a, b = m.groups()
                if any(x in own and (y in known or y in ('omega-3', 'nac')) and y not in own | allowed and not FORM.fullmatch(y) for x, y in ((a, b), (b, a))):
                    return True
            dosed = re.findall(r'([a-z]{6,})(?: [a-z]+)? \d[\d.,\-]* ?(?:mg|mcg)\b', part)
            if any(y in known and y not in own | allowed and not FORM.fullmatch(y) for y in dosed):
                return True
            if 'omega-3' in part and 'omega-3' not in own | allowed and not re.search('omega|fish|eicosa|docosa', drug) and own & set(token(part)):
                return True
    new = lambda w: not PLAIN.match(w) and not FORM.fullmatch(w) and not any(w.lower() in x for x in words)
    more = lambda t: any(map(new, JOINED.findall(re.sub(r'\d\S*', ' ', t)) + (re.findall(r'^\W*([a-z][a-z\-]{2,})', t, re.I) if re.search(r'\+|&|\bplus\b|\band\b', FAKE.sub(' ', t)) else [])))
    joined = [more(t) for t in titles]
    return not more(placebo) and any(joined) and not all(joined)


def assign(groups, drugs):
    """Which outcome groups got placebo, and which got each drug on top of what the placebo group got.
    Returns ((placebo group id, {drug: [group ids]}), 'ok'), or (None, reason) when the words don't settle it."""
    healthy = [bool(re.search(r'healthy|run[\s\-]in (part|phase|cohort)|lead[\s\-]in', g.get('title', ''), re.I)) for g in groups]
    if not all(healthy):                                     # healthy people, or a first cohort, next to the patients who were randomized
        groups = [g for g, h in zip(groups, healthy) if not h]
    if any(SWITCH.search(g.get('title', '')) for g in groups):
        return None, 'a group switched treatment'
    got, both, titled, described = {}, {}, [], []
    if len(groups) > 3:                                      # 'Drug 1 mg and 2 mg' counts people twice next to the separate doses
        groups = [g for g in groups if not TWO_DOSES.search(g.get('title', ''))] or groups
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
    if re.search(r'baseline|screening|pre[\s\-]?treatment', title, re.I) and not re.search(r'change|(baseline|screening)\W*(\([^)]*\)\W*)?(to|vs|versus|through|-|\u2013)\b|(baseline|screening) - ', title, re.I):
        t = -1.0                                                   # 'Baseline (day 0, visit 1)'
    elif m:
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


def pick_values(o, length=None):
    """Which set of values counts: the only one, or the latest time point during treatment. None when the sets are anything but time points."""
    cl = o['classes']
    if any(len(c.get('categories', [])) != 1 for c in cl):
        return None
    if len(cl) == 1:
        return 0
    ok = [(i, when(c.get('title', ''))) for i, c in enumerate(cl) if not AFTER.search(c.get('title', ''))]
    if not ok or any(t is None for _, t in ok) or len({t[1] for _, t in ok}) > 1:
        return None
    ok = [(t[0], i) for i, t in ok if t[0] >= 0 and not (length is not None and float('inf') > t[0] > 1.1 * length + 2)]
    best = [i for t, i in ok if t == max(ok)[0]] if ok and (max(ok)[0] > 0 or length is None) else []
    return best[0] if len(best) == 1 else None


CHANGE = re.compile(r'change|reduction|improvement|difference|increase|decrease|\bloss\b|\bgain\b|from baseline|percent of baseline', re.I)
SURE = re.compile(r'hba ?1c|a1c|glycosylated h|glycated h|\bbmi\b|body mass index|kg/m|\bhoma\b|homeosta\w+ model|matsuda|insulin sensitivity|clearance index|mass index|oxygenation index|microcirculatory resistance|arterial stiffness', re.I)
# units: scores and ratings; units that only a measurement can have; and lengths, times and shares, where the title decides
UNIT_SCALE = re.compile(r'scores?\b|scale|(?<!percentage )(?<!percent )(?<!end)\bpoints?\b|\bindex\b|\bvas\b|\bnrs\b|grade|rating|^units?$', re.I)
UNIT_LAB = re.compile(r'\b(mg/d?l|[mnpµμu]?mol|[mnpµμu]?mol(e|es)?/\w+|mmol|µmol|μmol|umol|nmol|pmol|[pnµμum]c?g/(ml|dl|l)|g/dl|g/l|gi/l|ie/l|(iu|u|miu|mciu)/(l|ml)|gm/dl|[mnpµμ]?mol\S*/(l|ml)|millimoles?|micromoles?|nanograms?|picograms?|mm ?hg|kpa|cm ?h2o|'
                      r'kg|kilograms?|pounds?|lbs?|lit(er|re)s?|ml|mls|millilit\w+|l/min|ml/min\S*|beats|bpm|cells\S*|copies|msec|ms|milliseconds?|dyn\w*|watts?|kcal|g/cm\S*|m/s|m/sec|'
                      r'mm ?3|mm\^3|cm ?3|cm\^3|celsius|fahrenheit|centigrade|°c|°f|milligrams per (liter|deciliter)|meters?/\w+|titers?|hertz|decibels?|cycles? threshold|ct values?)(?![a-z])', re.I)
UNIT_SIZE = re.compile(r'\b(cm|mm|cm\^?2|mm\^?2|mm²|cm²|centimet\w+|mil+i? ?met\w+|micro(met\w+|ns?)|µm|μm|um|meters?|metres?|feet|grams?|seconds?|sec|minutes?|mins?|hours?|hrs?)\b', re.I)
UNIT_DAYS = re.compile(r'^\W*(days?|weeks?|months?|years?)\b', re.I)
TIME_TO = re.compile(r'resolution|recovery|\btime (to|until|from)\b|duration|length of|latency|\bonset\b|days (to|until|from)|stay\b|survival|distance|wakeful|schirmer|gestational age', re.I)
USED = re.compile(r'(?<!oxygen )consum(ption|ed)|(opioid|morphine|narcotic|fentanyl|analgesi\w+|medication|steroid|corticosteroid|glucocorticoid) (use|usage|utili[sz]ation|dose|requirement|administ)|rescue|requirement|dose intensity|cumulative \w* ?dose|volume of peg|exposure', re.I)
COUNT = re.compile(r'^\W*(mean |average |total )?(number|no\.|#|counts?) of (?!.*(cells|platelets))|\b(events?|episodes?|attacks?|movements?|bouts|micturitions?|voids|awakenings|lesions?|exacerbations?|cigarettes?|drinks?|(percent\w*|proportion|%) of (\w+[\s\-]){0,3}days|days (per|with|without)|[\s\-]free days|transfusions?|tablets?|pills?|capsules?|doses?)\b', re.I)
MEASURE = re.compile(r'h[ae]moglobin|h[ae]matocrit|\bfev|\bfvc\b|forced (expiratory|vital)|cholesterol|\bldl\b|\bhdl\b|triglycerid|lipoprotein|blood pressure|body weight|weight (loss|gain|change)|heart rate|'
                     r'(liver|hepatic|intrahepatic|visceral|body) (fat|steatosis)|bone (mineral|density)|mineral density|\bbmd\b|uric acid|urate|\bglucose\b|plasma|serum|platelet|creatinine|albumin|protein(uria)?\b|'
                     r'c-reactive|\bcrp\b|eosinophil|neutrophil|lymphocyte|leukocyte|flow[\s\-]mediated|\bfmd\b|ejection fraction|temperature|viral load|\big[gemad]\d?\b|immunoglobulin|phosphatase|antibod|cytokine|cycle threshold|intima|intraocular pressure|monocyte|leucocyte|bicarbonate|vascular resistance|glomerular|\bgfr\b|endotheli\w+ (function|dependent)|dilat|\bdlco\b|diffusing capacity|vital capacity|\bsvc\b|pulmonary function|lung function|'
                     r'(tumou?r|kidney|organ|lesion|leg|limb|prostate|spleen|liver) (size|volume)|\bph\b|\bhb\b|birth ?weight|gestational age|\brna\b|concentration|blood level|osmolarity|\bast\b|\balt\b', re.I)
SCALE = re.compile(r'\bscores?\b|dyspn|breathless|nausea|dizz|anxiety|scale\b|\bindex\b|questionnaire|inventory|rating|\bvas\b|\bnrs\b|womac|\bpain\b|fatigue|severity|'
                   r'symptoms?|quality of life|satisfaction|(?<!dose )intensity|itch|prurit|\bgrade|assessment', re.I)


def outcome_kind(o):
    """'physical' (lab values, weight, blood pressure, temperature, lengths and times), 'scale' (scores and ratings) or 'other'."""
    unit, title = o.get('unitOfMeasure', ''), o.get('title', '')
    if SURE.search(title + ' ' + unit):
        return 'physical'
    if UNIT_SCALE.search(unit):
        return 'scale'
    if USED.search(title) and not TIME_TO.search(title) and not re.search(r'\bpain (intensity|score|relief)', title, re.I) or COUNT.search(unit):
        return 'other'                                            # medicine used, and counts of attacks and the like
    if UNIT_LAB.search(unit) or unit.strip() == 'L':
        return 'physical'
    if '*' not in unit and UNIT_SIZE.search(unit):               # 'mm' is a length, or a mark on a pain line
        return 'physical' if TIME_TO.search(title) or not SCALE.search(title) else 'scale'
    if UNIT_DAYS.search(unit):                                    # a time to something, or a count of days
        return 'physical' if TIME_TO.search(title) else 'scale' if SCALE.search(title) else 'other'
    if not re.search(r'^\W*(mg|milligrams?|mcg|micrograms?|µg|μg)\W*$', unit, re.I) and MEASURE.search(title) and not re.search(r'score|(?<!transformed )scale|questionnaire', title, re.I):
        return 'physical'
    return 'scale' if SCALE.search(title + ' ' + unit) else 'other'


ONLY_START = re.compile(r'^((mean|average|absolute) )*baseline\b|\b(at|before) (baseline|treatment|screening)( \([^)]*\))?\W*$', re.I)
AFTER_END = re.compile(r'\b(weeks?|months?|days?) (after|following|post) (the )?(end|stopping|completion|discontinu\w+|cessation)\b|\bafter (the )?(end|stopping|discontinuation|cessation) of\b|'
                       r'\bmonths? after the \d+|observation period|post[\s\-]?intervention|\bOL follow|open[\s\-]label (extension|follow)', re.I)


LENGTH_UNIT = r'(days?|weeks?|wks?|months?|years?)'
LENGTH = re.compile(r'\b(?:for|over|during|of|x)\s+(?:up to |a total of |approximately |about |the |at least |an? |additional |first |remaining |next )*(\d+(?:\.\d+)?)(?:\s*(?:to|-)\s*(\d+))?\s*(?:consecutive |more )?[\s\-]?' + LENGTH_UNIT +
                    r'|\b(\d+)[\s\-]' + LENGTH_UNIT + r'\s+(?:\w+[\s\-]){0,2}(?:treatment|period|phase|course|dosing|titration|maintenance)'
                    r'|\b(?:to|through|until|up to)\s+(?:the end of )?' + LENGTH_UNIT + r'\s+(\d+)', re.I)
ONCE = re.compile(r'cycle|interval|session|single|one[\s\-]time|surg|operat|vaccin|implant|block|course', re.I)
SPACED = re.compile(r'every (\d|other|two|three|four|six)|\bq\d+w|inject|infus|intraven', re.I)
DAY_RANGE = re.compile(r'\bdays? 1 (?:to|through|until|thru) (?:day )?(\d+)|\bdays? 1\s?(?:-|\u2013)\s?(\d+)', re.I)

STEPS = re.compile(r'titrat|escalat|increas|then\b|until|initial|first|followed by|start|begin|remain|maintenance|up[\s\-]?dos|extension|open[\s\-]label|loading|lead[\s\-]in|run[\s\-]in', re.I)


def days(number, unit):
    unit = unit.lower()
    return float(number) * DAYS['min' if unit.startswith('min') else unit[0]]


def treated_for(texts):
    """Days on treatment, going by the groups' descriptions: the lengths named for a group, added up, and the longest group counts.
    A drug given now and then can act for a while, so it gets 30 days more, and only lengths of four weeks or more count.
    None when no length is given, when the words describe steps in the dose (the last step may have no length), or when a drug is
    given once or in courses, since it can act long after."""
    if any(ONCE.search(t) or STEPS.search(t) for t in texts):
        return None
    total = []
    for t in texts:
        found = {days(g[1] or g[0] or g[3] or g[6], g[2] or g[4] or g[5]) for g in (m.groups() for m in LENGTH.finditer(t))}
        found |= {float(a or b) for a, b in DAY_RANGE.findall(t)}
        if found:
            total.append(sum(found))
    if any(SPACED.search(t) for t in texts):
        return max(total) + 30 if total and max(total) >= 28 else None
    return max(total) if total else None


def measured_at(o, c):
    """Days from the start to the time point of set c, going by its title, or else by the outcome's title or time frame. None when not given."""
    for text in (o['classes'][c].get('title', ''), o.get('title', ''), o.get('timeFrame', '')):
        t = [days(m.group(2) or m.group(3), m.group(1) or m.group(4)) for m in STEP.finditer(text)]
        if t:
            return max(t)
    return None


def too_late(o, c, length):
    """True when set c was measured well after treatment had ended (more than 10% and 2 days late)."""
    t = measured_at(o, c)
    return length is not None and t is not None and t > 1.1 * length + 2

POST = re.compile(r'\b(weeks?|months?) (post|after)[\s\-]?(the )?(treatment|therapy|intervention|end of (treatment|therapy))', re.I)


def off_treatment(o):
    """True when the outcome's own title or time frame says that it was measured only at the start, or only after treatment had ended."""
    title, frame = o.get('title', ''), o.get('timeFrame', '')
    if CHANGE.search(title):
        return bool(AFTER_END.search(title) or POST.search(frame))
    rest = re.sub(r'\([^)]*\)|\b(at|the|measured|assessed|baseline|screening|visit|prior to .*|before .*|(day|week|month) ?-?[01]\b)|[^a-z0-9]', ' ', frame.lower())
    start = re.search(r'baseline|screening|\b(day|week) 0\b', frame, re.I) and not rest.strip()
    return bool(start or ONLY_START.search(title) or AFTER_END.search(title) or POST.search(frame))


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
