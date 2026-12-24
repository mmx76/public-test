"""Rules that read words only: what kind of placebo a group got, which outcome counts, and which way is better."""
import re

PLACEBO = re.compile(r'\b(placebos?|sham|vehicle|sugar pills?|dummy|(normal |physiologic(al)? )?saline|inert|inactive (stimulation|device|treatment|laser))\b', re.I)
OPEN = re.compile(r'open[\s\-]label placebo|honest placebo|non[\s\-]?deceptive', re.I)
SWITCH = re.compile(r'\bthen\b|followed by|→|->|switch|cross(ed)?[\s\-]?over|placebo\s*/|/\s*placebo|^\s*placebo to\b|\bto placebo\b|open[\s\-]label|responders?\b|re-?randomi[sz]ed|delayed[\s\-]start|\bmoved\b|re-?treatment|extension|maintenance|withdrawal|reversal', re.I)
# the placebo group's title names another treatment, which may have been started with it
WITH = re.compile(r'\+|＋|\balone\b|\bplus\b|\band\b|\bwith\b|\badd(ed)?[\s\-]?on\b|combination|&', re.I)
COMMA = re.compile(r',(?!\s*(once|twice|thrice|three|bid|qd|q\d|every|core|matching|oral|iv\b|sc\b|part|phase|period|week|double|[\dоo]))', re.I)
# the placebo group later got something else: fine if the outcome comes before that
MOVED = re.compile(r'\bthen (received|switch|took|cross)|switch(ed)?\b|cross(ed|ing)?[\s\-]?over|after which|open[\s\-]label (extension|treatment|period|phase)|placebo[^.]{0,60}followed by|delayed[\s\-]start|'
                   r're-?randomi[sz]|re-?assigned|long-term period|extension (phase|period|study)|rescue(d)? (to|with)|escape|\bnon-?responders?|inadequate responders?|\bmet EE\b', re.I)
# the placebo group had an active drug before
PRIOR = re.compile(r're-?randomi[sz]ed to (receive )?(matching )?placebo|previously (treated with|received|randomi[sz]ed)|met (response|criteria|(the )?responder)|run-?\s?in (period|phase) with|(open[\s\-]label|run-?\s?in|lead-?\s?in)[^.]{0,60}(responded|respon[sd]e|completed)|withdrawal (period|phase)|responders? (to|from|were)', re.I)
TOTAL = re.compile(r'\b(total|overall|pooled active|all (participants|patients|subjects|active))\b', re.I)
LEFT_OUT = re.compile(r'cluster(?!\w* headache)|crossover|cross-over|withdrawal|relaps|recurren|maintain|maintenance|enriched|reversal|\bextension\b|'
                      r'undergoing|surgery|surgical|operative|angioplasty|arthroplasty|denervation|challenge|provocation|exposure', re.I)
# the outcome starts from a later point than the start of the placebo, so people had something else before
LATE = re.compile(r'(baseline|randomi[sz]ation)\s*\(\s*(at )?(week|day|month)\s*([2-9]|\d\d+)|change from (week|month) [1-9]|\| *from week \d\d|(double[\s\-]blind|withdrawal|db|parent study) baseline|'
                  r'change from randomi[sz]ation|(?<!/)withdrawal|reversal|maintenance|extension (phase|period|study)|from surmount|difference between|end of (the )?(phase \w|open[\s\-]label|titration)|open[\s\-]label titration', re.I)

# words in a trial's title that point to sicker people
SEVERE = re.compile(r'severe|inadequate|refractory|resistant|uncontrolled|not (adequately|well)[\s\-]controlled|insufficient|failed|failure (to|of)|intoleran|high[\s\-]risk|poorly|persistent', re.I)

# phrases that hold a word from another kind
CLEAN = re.compile(r'oral (rinse|mucosa|hygiene|cavity)|inject\w* device|(auto)?-?injector device|inhal\w* device|'
                   r'(cardiac|venous|arterial|urinary) catheter|electronic\w*|electrolyte\w*|vaccine-preventable|gel ?cap\w*|soft ?gels?', re.I)
INHALED = re.compile(r'(capsules?\s+)?((for|via|by|as)\s+)?oral(ly)?[\s\-]+inhal\w*|capsules?\s+((for|via|by)\s+)?inhal\w*|inhal\w*\s+(capsules?|oral(ly)?)', re.I)
INHALER = re.compile(r'inhal|dry powder|breezhaler|handihaler|atomi[sz]er|bronchodilat|qva149|qab149|nva237|glycopyrronium|indacaterol|tiotropium', re.I)
TABLET = re.compile(r'tablet|\boral(ly)?\b(?!\s+inhal)|\bpo\b|by mouth|swallow', re.I)
KINDS = [
    ('pill', r'\b(tablets?|capsules?|caplets?|pills?|oral(ly)?|by mouth|per os|p\.o\.|po|lozenges?|sachets?|tab|caps?|once daily tablet|gelcap)\b'),
    ('needle', r'\b(inject\w*|subcutaneous(ly)?|intramuscular(ly)?|intradermal(ly)?|intra-?articular(ly)?|intralesional(ly)?|epidural(ly)?|intrathecal(ly)?|'
               r's\.?c\.?|syringes?|auto-?injectors?|prefilled pens?|infus\w*|intravenous(ly)?|i\.?v\.?|nerve block)\b'),
    ('cream', r'\b(creams?|gels?|ointments?|lotions?|topical(ly)?|foams?|patch(es)?|plasters?|transdermal|sprayed on the skin)\b'),
    ('inhaler', r'\b(inhal\w*|nebuli[sz]\w*|dpi|mdi|respimat|diskus|ellipta|turbuhaler|breezhaler|hfa)\b'),
    ('nasal spray', r'\b(nasal(ly)?|intranasal(ly)?)\b'),
    ('eye drops', r'\b(eye ?drops?|ophthalmic)\b'),
    ('device', r'\b(r?tms|t[da]cs|sham (stimulation|coil|device|laser|cpap|acupuncture|needling|needles?|electro\w*|ultrasound|light|tens|taping|tape)|transcranial|'
               r'magnetic stimulation|electrical stimulation|electro-?acupuncture|acupuncture|neurostimulat\w*|laser|tens|cpap|photobiomodulation|shock ?waves?|ultrasound therapy|'
               r'stimulator|deactivated|device (was |is )?(turned |switched )?off|vagus nerve stimulation|electroconvulsive|kinesio\w*)\b'),
    ('procedure', r'\b(sham (surgery|surgical|procedure|operation|denervation|manipulation|massage|bronchoscopy)|placebo surgery|sham intervention)\b')]
KINDS = [(k, re.compile(v, re.I)) for k, v in KINDS]


def kinds(text):
    t = CLEAN.sub(' ', INHALED.sub(' inhalation ', text or ''))
    k = {n for n, r in KINDS if r.search(t)}
    if not k and re.search(r'\bvehicle\b', t, re.I):
        k = {'cream'}
    if k == {'device', 'procedure'}:
        k = {'device'}
    if k == {'device', 'needle'} and re.search(r'acupuncture|needling', t, re.I) and not re.search(r'inject|infus|saline', t, re.I):
        k = {'device'}                                             # a sham acupuncture needle is a device, not an injection
    return k


def placebo_kind(study):
    """The kind of placebo in each placebo or sham arm: from the placebo's own entry, else the arm's text, else the drugs it has to match.
    Returns the set of kinds found across arms, each kind being a frozenset (two members when people got two placebos)."""
    m = study['protocolSection'].get('armsInterventionsModule', {})
    iv = {}
    for i in m.get('interventions', []):                           # two entries can share a name, such as a placebo pill and a placebo injection
        k = i['name'].strip().lower()
        iv[k] = dict(name=i['name'], description=f"{iv.get(k, {}).get('description', '')} {i.get('description') or ''}", otherNames=iv.get(k, {}).get('otherNames', []) + i.get('otherNames', []))
    ident = study['protocolSection'].get('identificationModule', {})
    everything = ' '.join([ident.get('briefTitle', ''), ident.get('officialTitle', '')] + [f"{i['name']} {i.get('description') or ''}" for i in m.get('interventions', [])])
    out = set()
    for a in m.get('armGroups', []):
        if a.get('type') not in ('PLACEBO_COMPARATOR', 'SHAM_COMPARATOR'):
            continue
        own = [iv.get(n.split(': ', 1)[-1].strip().lower(), {}) for n in a.get('interventionNames', [])]
        own = [f"{i.get('name', '')}. {i.get('description') or ''} {' '.join(i.get('otherNames', []))}" for i in own if PLACEBO.search(f"{i.get('name', '')} {i.get('description') or ''}")]
        k = kinds(' '.join(own)) or kinds(f"{a.get('label', '')}. {a.get('description') or ''}")
        if not k:
            k = kinds(' '.join(f"{i['name']}. {i.get('description') or ''}" for i in m.get('interventions', [])))
            k = k if len(k) == 1 else set()
        if k == {'pill'} and INHALER.search(everything) and not TABLET.search(everything):
            k = {'inhaler'}                                        # a capsule that goes into an inhaler
        out.add(frozenset(k))
    return out


def placebo_groups(groups):
    """Ids of the outcome's placebo groups, or None if a group changed treatment or none is found."""
    title = [g for g in groups if PLACEBO.search(g.get('title', '')) and not TOTAL.search(g.get('title', ''))]
    pick = title or [g for g in groups if PLACEBO.search(g.get('description', '') or '') and not TOTAL.search(g.get('title', ''))]
    if not pick or len(pick) == len(groups):
        return None
    if any(WITH.search(g.get('title', '')) or SWITCH.search(g.get('title', '')) or COMMA.search(g.get('title', '')) or PRIOR.search(g.get('description', '') or '') or RAISED.search(g.get('description', '') or '') for g in pick):
        return None
    if not title and any(re.search(r'\+|＋|\bplus\b|\band\b', g.get('description', '') or '') for g in pick):
        return None
    return [g['id'] for g in pick]


RAISED = re.compile(r'titrated (basal )?insulin|insulin glargine titrat|up-?titration|open[\s\-]label titration|opioid[\s\-]experienced', re.I)     # a real drug that was started or raised in the placebo group


# --- time points: the latest one during treatment (rules from P-0023) ---
AFTER = re.compile(r'follow[\s\-]?up|wash[\s\-]?out|extension|open[\s\-]label|off[\s\-]treatment|after (the )?(end|last|stopping)|post[\s\-]treatment|withdrawal', re.I)
DAYS = {'min': 1 / 1440, 'h': 1 / 24, 'd': 1, 'w': 7, 'm': 30.4, 'y': 365}
STEP = re.compile(r'(?<![\w\-])(weeks?|wks?|w|months?|mos?|m|days?|d|years?|yrs?|y|hours?|hrs?|h|minutes?|mins?)[\s\-]*(\d+(?:\.\d+)?)\b'
                  r'|\b(\d+(?:\.\d+)?)[\s\-]*(weeks?|wks?|months?|mos?|days?|years?|yrs?|hours?|hrs?|h|minutes?|mins?)\b', re.I)
END = re.compile(r'\b(end[\s\-]?point|end of (treatment|study|trial|therapy)|final( visit)?|last( visit| observation)?|eot|locf)\b', re.I)
START = re.compile(r'\b(baseline|screening|pre[\s\-]?(dose|treatment)|randomi[sz]ation)\b', re.I)
SMALL = {'change', 'from', 'to', 'at', 'the', 'of', 'in', 'visit', 'n', 'and', 'study', 'treatment', 'mean'}


def days(m):
    unit = (m.group(1) or m.group(4)).lower()
    return float(m.group(2) or m.group(3)) * DAYS['min' if unit.startswith('min') else unit[0]]


def when(title):
    m = STEP.search(title)
    if m:
        t = days(m)
    elif END.search(title):
        t = float('inf')
    elif START.search(title):
        t = -1.0
    else:
        return None
    rest = START.sub(' ', END.sub(' ', STEP.sub(' ', title.lower())))
    return t, ' '.join(w for w in re.findall(r'[a-z]+', rest) if w not in SMALL)


def pick_values(titles):
    """Which set of values counts: the only one, or the latest time point during treatment. None when the sets are anything but time points."""
    if len(titles) <= 1:
        return 0
    ok = [(i, when(t)) for i, t in enumerate(titles) if not AFTER.search(t) and not re.search(r'n\s*=\s*0\b', t)]
    if not ok or any(t is None for _, t in ok) or len({t[1] for _, t in ok}) > 1:
        return None
    ok = [(t[0], i) for i, t in ok if t[0] >= 0]
    best = [i for t, i in ok if t == max(ok)[0]] if ok else []
    return best[0] if len(best) == 1 else None


NOT_TIME = re.compile(r'(ham|hamd|mds|adas|cfb|crp|haq)[\s\-]*[a-z]*[\s\-]*\d+|[≥≤<>=]+\s*\d+\s*years?|\d+\s*years?\s*(of age|old|and|or|at)\b|\d+\s*(to|-|and)\s*[≥≤<>\\]*\s*\d+\s*years?|'
                      r'every \d+ \w+|\blast \d+ (weeks?|months?|days?)|\d+[\s\-]*hours?|\d+[\s\-]*h\b|\d+[\s\-]*(week|day)s?[\s\-]*(average|mean|recall|period before)', re.I)


NUMBER = dict(two=2, three=3, four=4, five=5, six=6, eight=8, ten=10, twelve=12, sixteen=16, twenty=20)
UNIT = r'(weeks?|wks?|days?|months?|years?)'
LIST = re.compile(UNIT + r'\s+(\d+(?:\.\d+)?(?:\s*(?:,\s*and|,\s*or|,|and|&|-|–|to|/|through)\s*\d+(?:\.\d+)?)*)|(\d+(?:\.\d+)?)(?:\s+(?:consecutive|additional))?[\s\-]*' + UNIT + r'\b', re.I)
OTHER_PERIOD = re.compile(r'\d+[\s\-]*(weeks?|days?|months?)[^.;]{0,40}(run-?\s?in|screening|follow[\s\-]?up|wash-?\s?out|lead-?\s?in|baseline)|'
                          r'(run-?\s?in|screening|follow[\s\-]?up|wash-?\s?out|lead-?\s?in)[^.;]{0,25}(\d+[\s\-]*(weeks?|days?|months?)|(week|day|month)s? \d+([\s\-–to]*\d+)?)|'
                          r'every (other |\w+ )?(\d+ )?(weeks?|days?|months?)|q\d+w|\d+[\s\-]*(hour|minute)s?', re.I)
SENTENCE = re.compile(r'(?<=[a-z0-9)\]])\.\s+(?=[A-Z*])|;\s+|\s\*\s')


def times(text):
    """Every time point or stretch of time in a text, in weeks and in order. Lists such as 'Weeks 2, 4 and 8' are read in full."""
    t = re.sub(r'\b(' + '|'.join(NUMBER) + r')(?=[\s\-]+(week|month|day|year))', lambda m: str(NUMBER[m.group(1).lower()]), text or '', flags=re.I)
    out = []
    for m in LIST.finditer(OTHER_PERIOD.sub(' ', NOT_TIME.sub(' ', t))):
        u = DAYS[(m.group(1) or m.group(4))[0].lower()] / 7
        out += [float(x) * u for x in re.findall(r'\d+(?:\.\d+)?', m.group(2) or m.group(3))]
    return out


def weeks(*texts):
    """Length of treatment at the chosen time point, from the first text that names one."""
    for t in texts:
        d = times(t)
        if d and max(d) > 0:
            return max(d)
    return None


def given_for(*texts):
    """How long the placebo is said to be given, in weeks. None when the text names no time. Doses on days 1, 15 and 29 count until day 43."""
    out = []
    for t in texts:
        if re.search(r'thereafter|then every|until the end of the (study|trial)', t or '', re.I):
            return None
        x = sorted(set(times(t)))
        spans = [n for m in re.finditer(r'\b(for|up to|over|during|of|until|through|to|a|the)\s+[^.,;]{0,30}', t or '', re.I) for n in times(m.group(0) + ' ' + (t or '')[m.end():m.end() + 12])]
        if spans:
            out.append(max(max(spans), max(x) if x else 0))
        elif len(x) > 1:
            out.append(2 * x[-1] - x[-2])
        elif x:
            out.append(x[0])
    return max(out) if out else None


def moved_at(*texts):
    """The first time, in weeks, at which a text says that the placebo group got something else. 0 when no time is named, None when nobody moved."""
    out = []
    for t in texts:
        parts = SENTENCE.split(t or '')
        for i, x in enumerate(parts):
            m = MOVED.search(x)
            if m:
                before, after = times(x[:m.start()]), times(x[m.start():])
                if re.search('follow|then', m.group(0), re.I):
                    before, after = after[:1], before
                out.append(before[-1] if before else after[0] if after else max(times(' . '.join(parts[:i])), default=0.0))
    return min([t for t in out if t > 0], default=0.0) if out else None


CHANGE = re.compile(r'\bchange|\bcfb\b|difference from baseline', re.I)
UNCLEAR = re.compile(r'reduction|decrease|improvement|\bloss\b|percent(age)? of (participants|patients|subjects)|number of (participants|patients|subjects)|proportion|time to|change point', re.I)


def direction_known(title, unit):
    """'Change from baseline' has a fixed sign. 'Reduction' or 'improvement' may be written either way, so those are left out."""
    return bool(CHANGE.search(title)) and not UNCLEAR.search(title + ' ' + (unit or ''))


# the description says that a higher (or for `better` = 1, a lower) number is an improvement, or subtracts the wrong way round
TURNED = re.compile(r'(?<!post)(?<!post[\s\-])(?<!from )(?<!from the )\bbaseline( [\w\-]+){0,4}\s*[)"”]?( minus | - )(?!.{0,12}baseline)|subtract\w*\s(?!(the )?baseline)[^.]{0,90}\sfrom (the )?(\w+ at )?baseline|percent reduction', re.I)
UP = re.compile(r'\b(positive|higher|greater|larger|increase\w*)\b(?:(?!negative|lower|decreas|worse|reduc\w* from|disab)[^.,;]){0,70}\b(improve\w*|better|less|fewer|lower pain|reduction|no pain|favou?rable)\b', re.I)
DOWN = re.compile(r'\b(negative|lower|decrease\w*)\b(?:(?!positive|higher|increas|worse|disab)[^.,;]){0,70}\b(improve\w*|better)\b', re.I)


def turned(text, better):
    return bool(TURNED.search(text or '') or (UP if better == '-1' else DOWN).search(text or ''))
