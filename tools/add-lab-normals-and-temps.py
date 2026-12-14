#!/usr/bin/env python3
"""Every quiz question that gives a lab value shows its normal range, and every Celsius temperature
shows its Fahrenheit conversion.

Caroline, 3 Dec: "make sure the quizzes show the normal values for things and show what the fahrenheit
conversion is". Her 21 Oct rule still holds: lab values only, never vital signs (blood pressure, pulse,
respirations, temperature, FHR). tools/add-normal-values.py keeps its hand-written NUR 234 lines; this
tool adds a "Normal:" line to every other question whose stem or choices give a lab value it knows,
with the ranges her own guide pages teach (Na 135-145, K 3.5-5.0, glucose 70-110 ...). Pregnancy,
newborn and child questions get their own ranges, or none where an adult range would mislead.
A question that asks what the normal range IS is left alone.

Every copy of a question is changed the same way: the course quizzes, the module pages, nur258-qbank.js,
the Super Mega Quiz and pharmacology-new. Because links.js finds a question's "Where this is taught"
pointer and its wrong-choice explanations by the question's exact text, the new text is added to
assets/quiz-study/question-links.json as another key for the SAME question id, and the feedback rows'
copies of the prompt and choices get the same °F conversion.

    python3 tools/add-lab-normals-and-temps.py           # write
    python3 tools/add-lab-normals-and-temps.py --check   # exit 1 if anything is missing
"""
import glob, html, json, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
QS = 'assets/quiz-study'
SPAN = '<span class="normals" style="display:block;margin:8px 0;color:#ffe9a8;font-size:.92em">Normal: %s</span>'
SPAN_BARE = '<span class="normals">Normal: %s</span>'
NORMALS_RE = re.compile(r'\s*<span class="normals"[^>]*>Normal: .*?</span>', re.S)

# ---- lab catalogue: (key, pattern, adult, pregnancy, newborn, child) - None = leave it out ----------------
D = r'[^.;:?!<]{0,28}?'          # a short gap that does not cross a sentence
NUMBER = r'\d+(?:\.\d+)?'
TREND = NUMBER + r'(?:\s+to\s+' + NUMBER + r')?'
SWEAT = 'sweat chloride 29 mmol/L or less (same numeric value in mEq/L)'
NEWBORN_BILI = 'newborn bilirubin depends on age in hours, gestational age and risk factors'
# Clinical references:
# https://www.cff.org/medical-professionals/sweat-test-clinical-care-guidelines
# https://www.aap.org/en/patient-care/hyperbilirubinemia/
# https://www.mayocliniclabs.com/test-catalog/overview/8408
# https://www.mayocliniclabs.com/test-catalog/overview/601685
# https://medlineplus.gov/ency/article/003463.htm
# https://medlineplus.gov/lab-tests/arterial-blood-gas-abg-test/
# https://www.mayocliniclabs.com/test-catalog/overview/8448
# https://medlineplus.gov/ency/article/007509.htm
# https://www.medlineplus.gov/ency/article/003609.htm
# https://www.cancer.gov/types/prostate/psa-fact-sheet
# https://www.mayocliniclabs.com/test-catalog/overview/8336
LABS = [
    ('k', r'\b(?:(?i:potassium)|K)\b' + D + TREND + r'\s*(?:mEq|mmol)/L', 'potassium 3.5–5.0 mEq/L', 'potassium 3.5–5.0 mEq/L', None, 'potassium 3.5–5.0 mEq/L'),
    ('na', r'(?<!(?i:urine ))\b(?:(?i:sodium)|Na)\b' + D + r'\d{2,3}\s*(?:mEq|mmol)/L', 'sodium 135–145 mEq/L', 'sodium 135–145 mEq/L', 'sodium 135–145 mEq/L', 'sodium 135–145 mEq/L'),
    ('ca', r'\b(?:calcium|Ca2\+|Ca<sup>2\+</sup>|Ca²⁺)' + D + r'\d+(?:\.\d)?\s*mg/dL', 'calcium 9.0–10.5 mg/dL', 'calcium 9.0–10.5 mg/dL', None, 'calcium 9.0–10.5 mg/dL'),
    ('mg', r'\bmagnesium\b(?! sulfate)' + D + NUMBER + r'\s*mEq/L', 'magnesium 1.3–2.1 mEq/L', None, None, None),
    ('mg_mass', r'\bmagnesium\b(?! sulfate)' + D + NUMBER + r'\s*mg/dL', 'serum magnesium 1.7–2.3 mg/dL', None, None, None),
    ('glu', r'\b(?:glucose|blood sugar|fingerstick|capillary blood glucose)' + D + r'\d{2,3}\s*mg/dL', 'fasting blood glucose 70–110 mg/dL', None, 'newborn blood glucose above 40–45 mg/dL', 'fasting blood glucose 70–110 mg/dL'),
    ('bun', r'\b(?:BUN|blood urea nitrogen)\b' + D + r'\d+\s*mg/dL', 'BUN 10–20 mg/dL', None, None, None),
    ('cr', r'\bcreatinine\b(?! clearance)' + D + TREND + r'\s*mg/dL', 'creatinine 0.6–1.2 mg/dL', None, None, None),
    ('hgb', r'\b(?:hemoglobin|Hgb|Hb)\b(?! ?A1c)' + D + r'\d+(?:\.\d)?\s*g/dL', 'hemoglobin 12–16 g/dL (women), 14–18 g/dL (men)', 'hemoglobin 11 g/dL or higher in the first and third trimesters (10.5 g/dL in the second)', None, None),
    ('hct', r'\b(?:hematocrit|Hct)\b' + D + r'\d{2}(?:\.\d)?\s*%', 'hematocrit 36–48% (women), 42–52% (men)', 'hematocrit 33% or higher in the first and third trimesters (32% in the second)', None, None),
    ('wbc', r'\b(?:WBC|white (?:blood )?cells?(?: count)?|leukocytes?)\b' + D + r'\d[\d,.]*\s*(?:/mm|/µL|/uL|/mcL|/microliter|×|x ?10|cells|K/)', 'WBC 5,000–10,000/mm³', 'WBC 5,000–10,000/mm³ (can rise to 20,000–30,000/mm³ in labor and the first days postpartum)', None, None),
    ('plt', r'\bplatelets?(?: count)?\b' + D + r'\d[\d,]{2,}', 'platelets 150,000–400,000/mm³', 'platelets 150,000–400,000/mm³', 'platelets 150,000–400,000/mm³', 'platelets 150,000–400,000/mm³'),
    ('inr', r'\bINR\b' + D + r'\d(?:\.\d+)?', 'INR 0.8–1.2 (2.0–3.0 is the usual target on warfarin)', None, None, None),
    ('aptt', r'\b(?:aPTT|PTT)\b' + D + r'\d{2,3}\s*(?:sec|s\b)', 'aPTT 30–40 seconds (1.5–2.5 times the control on heparin)', None, None, None),
    ('ph', r'(?<!(?i:urine ))\bpH\b' + D + r'[67]\.\d{1,2}', 'ABG pH 7.35–7.45', 'ABG pH 7.35–7.45', None, 'ABG pH 7.35–7.45'),
    ('paco2', r'\b(?:PaCO2|PaCO<sub>2</sub>|PaCO₂|PCO2|CO2)\b' + D + r'\d{2}\b', 'PaCO₂ 35–45 mm Hg', 'PaCO₂ 35–45 mm Hg', None, 'PaCO₂ 35–45 mm Hg'),
    ('hco3', r'\b(?:HCO3|HCO₃|bicarbonate)\b' + D + r'\d{1,2}\s*(?:mEq|mmol)/L', 'HCO₃⁻ 22–26 mEq/L', 'HCO₃⁻ 22–26 mEq/L', None, 'HCO₃⁻ 22–26 mEq/L'),
    ('li', r'\blithium\b' + D + NUMBER + r'\s*mEq/L', 'lithium 0.6–1.2 mEq/L', None, None, None),
    ('dig', r'\bdigoxin\b' + D + r'\d\.\d+\s*ng', 'digoxin 0.5–2.0 ng/mL', None, None, None),
    ('a1c', r'\b(?:A1C|A1c|HbA1c|hemoglobin A1c)\b' + D + r'\d+(?:\.\d)?\s*%', 'A1C below 5.7% (target below 7% with diabetes)', None, None, None),
    ('tsh', r'\b(?:TSH|thyroid-stimulating hormone)\b' + D + NUMBER + r'\s*(?:mIU|mU|milliunits)/L', 'TSH 0.4–4.0 mIU/L', None, None, None),
    ('alb', r'\balbumin\b' + D + r'\d\.\d\s*g/dL', 'albumin 3.5–5.0 g/dL', 'albumin 3.5–5.0 g/dL', None, 'albumin 3.5–5.0 g/dL'),
    ('sg', r'\bspecific gravity\b' + D + r'1\.0\d{1,2}', 'urine specific gravity 1.005–1.030', 'urine specific gravity 1.005–1.030', 'newborn urine specific gravity 1.001–1.020', 'urine specific gravity 1.005–1.030'),
    ('anc', r'\b(?:ANC|absolute neutrophil count)\b' + D + r'\d[\d,]*', 'ANC 1,500/mm³ or more', None, None, 'ANC 1,500/mm³ or more'),
    ('cd4', r'\bCD4\b' + D + r'\d{2,4}', 'CD4 500–1,500 cells/mm³', 'CD4 500–1,500 cells/mm³', None, None),
    ('bili', r'\bbilirubin\b' + D + TREND + r'\s*mg/dL', 'total bilirubin 0.3–1.0 mg/dL', None, NEWBORN_BILI, None),
    ('sweat_cl', r'\bsweat chloride\b' + D + NUMBER + r'\s*(?:mmol|mEq)/L', SWEAT, SWEAT, SWEAT, SWEAT),
    ('phos', r'\b(?:phosphate|phosphorus)\b' + D + NUMBER + r'\s*mg/dL', 'serum phosphorus 2.5–4.5 mg/dL', None, None, None),
    ('pao2', r'\b(?:PaO2|PaO₂)\b' + D + NUMBER + r'\s*mm\s*Hg', 'arterial PaO₂ 75–100 mm Hg on room air', None, None, None),
    ('lactate', r'\blactate\b' + D + NUMBER + r'\s*mmol/L', 'adult plasma lactate 0.5–2.0 mmol/L', None, None, None),
    ('serum_osm', r'\b(?:serum|plasma) osmolality\b' + D + NUMBER + r'\s*mOsm/kg', 'serum osmolality 275–295 mOsm/kg', None, None, None),
    ('urine_osm', r'\burine osmolality\b' + D + NUMBER + r'\s*mOsm/kg', 'random urine osmolality 50–1,200 mOsm/kg (interpret with hydration and serum osmolality)', None, None, None),
    ('bnp', r'\bBNP\b' + D + NUMBER + r'\s*pg/mL', 'BNP below 100 pg/mL is a common reference', None, None, None),
    ('psa', r'\bPSA\b' + D + NUMBER + r'\s*ng/mL', 'PSA reference varies by age and lab (4 ng/mL is a common evaluation threshold)', None, None, None),
    ('ck', r'\b(?:CK|creatine kinase)\b' + D + r'\d[\d,]*\s*(?:U|units)/L', 'creatine kinase 26–192 U/L (women), 39–308 U/L (men)', None, None, None),
]
LABS = [(k, re.compile(p, re.I if k not in ('k', 'na', 'ph') else 0), a, pr, nb, ch) for k, p, a, pr, nb, ch in LABS]
ASKS_RANGE = re.compile(r'normal (?:range|value|level|reference)|reference range|expected (?:range|value|level)|within normal limits|which (?:lab(?:oratory)? )?(?:value|result|finding)s? (?:is|are) (?:normal|expected)', re.I)
NEWBORN = re.compile(r'newborn|neonat|\b\d+-(?:hour|day)-old|NICU|preterm', re.I)
PREG = re.compile(r'pregnan|gestation|postpartum|\bin labor\b|laboring|trimester|prenatal|antepartum|after (?:a vaginal |cesarean )?birth|primigravida|multigravida|\bG\d ?P\d', re.I)
CHILD = re.compile(r'\binfant\b|\b\d+-week-old|\b\d{1,2}-(?:year|month)-old\b(?![^.]{0,20}\b(?:man|woman|adult))|\bchild\b|toddler|preschool|school-age|adolescent|\bteen', re.I)


def ctx(text):
    if NEWBORN.search(text):
        return 4
    if PREG.search(text):
        return 3
    m = re.search(r'\b(\d{1,2})-year-old\b', text)
    if (m and int(m.group(1)) < 18) or (not m and CHILD.search(text)):
        return 5
    return 2


def lab_text(text):
    inline = re.sub(r'</?(?:b|i|em|strong|sub|sup|mark)\b[^>]*>', '', text)
    return html.unescape(re.sub(r'<[^>]+>', '.', inline))


def normals_for(text, choices, context=None):
    text = lab_text(text)
    if ASKS_RANGE.search(text) or re.search(r'Normal:|\(normal\b|normal (?:is|=)|reference for adults', text, re.I):
        return None                      # asks what normal is, or already shows its own range
    if re.search(r'\b(?:mg/dL|mEq/L|seconds)\s*\(\d+(?:\.\d+)?\s*[–-]\s*\d', text, re.I):
        return None                      # lab report already gives its own numeric intervals
    c = ctx(context if context is not None else text)
    choices = [lab_text(choice) for choice in choices]
    out, seen = [], set()
    for k, rx, *ranges in LABS:
        if rx.search(text) or any(rx.search(o) for o in choices):
            r = ranges[c - 2]
            if r and r not in seen:
                seen.add(r)
                out.append(r)
    return '; '.join(out) if out else None


# ---- Celsius -> Fahrenheit -------------------------------------------------------------------------------
DEG = r'(?:°|&deg;|º|&#176;|&#xb0;)'
CEL = re.compile(r'(?<![\d.])((?:3[0-9]|4[0-4])(?:\.\d{1,2})?)\s*(' + DEG + r')?\s*C\b(?![a-zA-Z])')


def to_f(c):
    f = round(float(c) * 9 / 5 + 32, 1)
    return ('%.1f' % f).rstrip('0').rstrip('.') if f != int(f) else '%d' % f


def convert(text):
    if not isinstance(text, str) or 'C' not in text:
        return text
    out, last = [], 0
    for m in CEL.finditer(text):
        before, after = text[max(0, m.start() - 40):m.start()], text[m.end():m.end() + 24]
        if not m.group(2) and not re.search(r'temperature|temp\b|fever|febrile|axillary|rectal|oral|tympanic|°|&deg;', before, re.I):
            continue                     # "38 C" with no degree sign and no temperature nearby: not a temperature
        if re.match(r'\s*(?:\(|/|or|=|,)?\s*\(?\s*\d{2,3}(?:\.\d+)?\s*' + DEG + r'?\s*F\b', after):
            continue                     # already followed by its Fahrenheit value
        if re.search(r'\d{2,3}(?:\.\d+)?\s*' + DEG + r'?\s*F\s*(?:\(|/)\s*$', before):
            continue                     # "101°F (38.3°C" - the Fahrenheit value came first
        deg = m.group(2) or '°'
        out.append(text[last:m.end()] + ' (%s%sF)' % (to_f(m.group(1)), deg if deg != 'º' else '°'))
        last = m.end()
    if not out:
        return text
    return ''.join(out) + text[last:]


# ---- banks ----------------------------------------------------------------------------------------------
def banks():
    for f in ['nur234-quiz.html', 'nur235-quiz.html', 'nur258-quiz.html', 'nur258.html', 'super-mega-quiz.html', 'pharmacology-new.html'] + \
             sorted(glob.glob('nur234-m*.html') + glob.glob('nur235-m*.html')):
        yield f
    yield 'nur258-qbank.js'


def load(f):
    s = open(f, encoding='utf-8').read()
    if f.endswith('.js'):
        i = s.index('=') + 1
        j = len(s.rstrip()) - (1 if s.rstrip().endswith(';') else 0)
    else:
        m = re.search(r'<script\b[^>]*id="qbank"[^>]*>(.*?)</script>', s, re.S)
        if not m:
            return None
        i, j = m.start(1), m.end(1)
    raw = s[i:j]
    d = json.loads(raw)
    sep = None
    for sp in [(',', ':'), (', ', ': ')]:
        if json.dumps(d, ensure_ascii=False, separators=sp) == raw.strip():
            sep = sp
    return s, i, j, d, sep


def items(d):
    return [q for v in d.values() for q in v] if isinstance(d, dict) else d


def normal(v):
    s = html.unescape(re.sub(r'<[^>]+>', ' ', str(v or '')))
    s = unicodedata.normalize('NFKD', s).lower()
    return re.sub(r'[^a-z0-9]', '', s)


def fnv(s):
    h = 2166136261
    for ch in s:
        h = ((h ^ ord(ch)) * 16777619) & 0xFFFFFFFF
    return format(h, 'x')


def place(q, line, bare):
    span = (SPAN_BARE if bare else SPAN) % line
    if q.get('stem'):
        q['stem'] = q['stem'] + span
        return
    t = q['q']
    m = list(re.finditer(r'(?<=[.!?"”])\s+(?=[A-Z"“])', t))
    while m and re.match(r'Select (all|both)', t[m[-1].end():]):
        m.pop()
    if m:
        k = m[-1].start()
        q['q'] = t[:k] + ' ' + span + t[m[-1].end():]
    else:
        q['q'] = t + ' ' + span


def choices_of(q):
    o = q.get('o') or q.get('opts') or []
    out = [str(x) for x in o] if isinstance(o, list) else []
    for r in q.get('rows') or []:
        out.append(str(r.get('text', '')))
    return out


def add_step_references(q, bare):
    count = 0
    context = q.get('stem', '')
    for step in q.get('steps') or []:
        note = step.get('note') or ''
        prompt = step.get('q') or ''
        if 'class="normals"' in note + prompt:
            continue
        # Show references with the chart entry that introduces the results.
        line = normals_for(note + ' ' + prompt, choices_of(step), context)
        if line:
            if note:
                step['note'] += (SPAN_BARE if bare else SPAN) % line
            else:
                place(step, line, bare)
            count += 1
    return count


def run(check):
    cat = json.load(open(os.path.join(QS, 'question-links.json'), encoding='utf-8'))
    keys = cat['keys']
    fbs = {}
    for f in glob.glob(os.path.join(QS, 'feedback-*.json')):
        fbs[f] = json.load(open(f, encoding='utf-8'))
    added_n = conv_n = alias_n = 0
    changed = []
    for f in banks():
        if not os.path.exists(f):
            continue
        got = load(f)
        if not got:
            continue
        s, i, j, d, sep = got
        bare = f in ('super-mega-quiz.html', 'nur258-qbank.js')
        n = 0
        for q in items(d):
            field = 'q' if q.get('q') else ('stem' if q.get('stem') else None)
            if not field:
                continue
            old = q[field]
            old_id = keys.get(fnv(normal(old)))
            # 1) Fahrenheit
            for fld in ('q', 'stem', 'why', 'r'):
                if isinstance(q.get(fld), str):
                    v = convert(q[fld])
                    if v != q[fld]:
                        q[fld] = v; n += 1; conv_n += 1
            for fld in ('o', 'opts'):
                if isinstance(q.get(fld), list):
                    nv = [convert(x) for x in q[fld]]
                    if nv != q[fld]:
                        q[fld] = nv; n += 1; conv_n += 1
            # 2) normal values
            text = (q.get('q') or '') + ' ' + (q.get('stem') or '') + ' ' + (q.get('stemTitle') or '')
            if 'class="normals"' not in text:
                line = normals_for(NORMALS_RE.sub('', text), choices_of(q))
                if line:
                    place(q, line, bare); n += 1; added_n += 1
            step_count = add_step_references(q, bare)
            n += step_count
            added_n += step_count
            new = q[field]
            if new != old and old_id:
                hk = fnv(normal(new))
                if keys.get(hk) != old_id:
                    keys[hk] = old_id; alias_n += 1
        if n:
            changed.append(f)
            if not check:
                body = json.dumps(d, ensure_ascii=False, separators=sep) if sep else json.dumps(d, ensure_ascii=False)
                open(f, 'w', encoding='utf-8').write(s[:i] + body + s[j:])
    # feedback rows: the same conversion in their copies of the prompt, choices and explanations
    fb_n = 0
    for f, F in fbs.items():
        dirty = False
        for qid, e in F.items():
            for fld in ('prompt', 'why'):
                if isinstance(e.get(fld), str):
                    v = convert(e[fld])
                    if v != e[fld]:
                        e[fld] = v; dirty = True
            for fld in ('choices', 'answers', 'options'):
                if isinstance(e.get(fld), list):
                    nv = [convert(x) if isinstance(x, str) else x for x in e[fld]]
                    if nv != e[fld]:
                        e[fld] = nv; dirty = True
        if dirty:
            fb_n += 1
            if not check:
                json.dump(F, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    if not check and alias_n:
        json.dump(cat, open(os.path.join(QS, 'question-links.json'), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('normal-value lines %d · °F conversions %d · catalog aliases %d · feedback files %d · pages %d'
          % (added_n, conv_n, alias_n, fb_n, len(changed)))
    if check:
        sys.exit(1 if (added_n or conv_n) else 0)


if __name__ == '__main__':
    run('--check' in sys.argv)
