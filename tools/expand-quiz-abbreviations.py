#!/usr/bin/env python3
"""Expand quiz acronyms while retaining grading keys, IDs and study link aliases."""
from collections import Counter
from copy import deepcopy
import json
from pathlib import Path
import re
import runpy
import unicodedata
from html import unescape

from clinical_abbreviations import ALIASES, TOKEN, TAG, expand_card, term_for

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / 'assets/quiz-study/question-links.json'
GROUPS = ROOT / 'assets/quiz-study/duplicates.js'
BANK = re.compile(r'<script\b[^>]*id=["\']qbank["\'][^>]*>\s*', re.I)
INLINE = re.compile(r'(?m)^window\.(?:NUR258_QBANK|ABSN_QBANK)\s*=\s*')
SCENARIO = ('caseTitle', 'stemTitle', 'stem', 'q', 'prompt', 'question', 'noteTitle', 'note', 'text', 'rowHead')
OPTIONS = ('opts', 'o', 'c', 'options', 'choices', 'cond', 'actions', 'params', 'right', 'cols')
REASONS = ('r', 'why', 'rationale', 'explanation', 'work')
GENERIC_LABELS = set('BP HR RR BPM TEMP O2 SpO2 SpO₂ IV PO ANC WBC RBC A1C'.split())
MNEMONICS = set('ABC ABCDE ACID AIMS APGAR BE-FAST CAGE CRAB CRIES FAST FLACC GTPAL HELLP LATCH NIHSS PERRLA PQRST REEDA START'.split())
MEANING = re.compile(r'\b(?:stand(?:s)? for|(?:full|expanded|complete) (?:form|term|name)|spell(?:ed)? out|abbreviation (?:means|for)|definition of (?:the abbreviation|the acronym)|what (?:does|do) (?-i:[A-Z][A-Z0-9-]+) (?:mean|represent))\b',re.I)
CHOICE_STOP = set('a an and as at by for from is in of on or the to with it this that which client patient nurse will may needs initial first correct expected type assessment mode condition findings symptoms test finding should only'.split())
NUMERIC = re.compile(r'\b(?:calculate|how (?:many|much)|drop factor|round to|mL/hr|drops/min)\b',re.I)
REVERSE_MEANING = re.compile(r'(?:which|what) (?:\w+ ){0,3}(?:abbreviation|initialism|acronym)', re.I)
REVEALING_COMPONENTS = {
    'DKA': r'keto(?:nes|sis|acidosis)|metabolic acidosis',
    'HHS': r'hyperosmolar|osmolality',
    'SIADH': r'antidiuretic hormone|ADH|inappropriate (?:water|hormone)',
}
CLUE_TASK = re.compile(r'\b(?:components?|initials?|letters?|letters? in|mnemonic|which comes first|which .*?included|which .*?part of|stages? of)\b',re.I)
DECODER = json.JSONDecoder()


def plain(value):
    return unescape(TAG.sub(' ', value)).strip()


def norm(value):
    return re.sub('[^a-z0-9]', '', unicodedata.normalize('NFKD', plain(value)).lower())


def fingerprint(value):
    state = 2166136261
    for c in norm(value):
        state = ((state ^ ord(c)) * 16777619) & 0xffffffff
    return format(state,'x')


def words(value):
    return {w for w in re.findall(r'[a-z0-9]+', plain(value).lower()) if len(w) > 2 and w not in CHOICE_STOP}


def field_text(obj, fields):
    return next((obj[k] for k in fields if isinstance(obj.get(k),str) and obj[k]), '')


def slots(obj, names):
    return [(obj,n) for n in names if isinstance(obj.get(n),str)]


def entries(values):
    return [(values,i) for i,text in enumerate(values) if isinstance(text,str)] if isinstance(values,list) else []


def prompts(obj):
    return slots(obj,SCENARIO)


def choice_fields(obj):
    result = [entry for key in OPTIONS for entry in entries(obj.get(key))]
    for group, key in [('gaps','options'),('pairs','left'),('rows','text'),('tokens','text')]:
        for member in obj.get(group,[]):
            if isinstance(member,dict):
                result.extend(entries(member[key]) if isinstance(member.get(key),list) else slots(member,(key,)))
    return result


def visible(fields):
    return ' '.join(plain(container[key]) for container,key in fields)


def correct_strings(obj):
    for name in ('opts','o','c','options','choices'):
        if options := obj.get(name):
            key = next((obj[k] for k in ('ans','correct','a','answer') if k in obj),None)
            indices = key if isinstance(key,list) else [key]
            return [options[i] for i in indices if type(i) is int and 0 <= i < len(options) and isinstance(options[i], str)]
    if isinstance(obj.get('answer'),dict):
        key = obj['answer']
        return [obj[field][i] for label,field in (('cond','cond'),('action','actions'),('param','params'))
                for i in key.get(label,[]) if type(i) is int and 0<=i<len(obj.get(field,[]))]
    return [gap['options'][gap['answer']] for gap in obj.get('gaps',[])
            if type(gap.get('answer')) is int and 0<=gap['answer']<len(gap.get('options',[]))]


def terms_in(text, context):
    return {m[1]: term for m in TOKEN.finditer(text) if (term:=term_for(m[1],context))}


def spoiler_terms(prompt, option_text, answers, context, *, dosage=False):
    terms = terms_in(prompt+' '+option_text,context)
    guarded = set()
    prompt_tail = re.split(r'[.!?]\s+(?=[A-Z])', prompt)[-1]
    asks_meaning = bool(MEANING.search(prompt_tail) or MEANING.search(prompt) or re.search(r'\b(?i:what is (?:the meaning of )?)[A-Z][A-Z0-9-]+\s*\?', prompt))
    asks_components = bool(CLUE_TASK.search(prompt_tail))
    asks_abbreviation = bool(REVERSE_MEANING.search(prompt_tail))
    preanswer_tokens = terms_in(prompt,context)
    for abbreviation, expansion in terms.items():
        phrase = norm(expansion)
        names = [phrase,*(norm(t) for t in ALIASES.get(abbreviation,()))]
        meaningful = words(expansion)
        for answer in answers:
            normalized_answer = norm(answer)
            keywords = words(answer)
            if (len(normalized_answer) >= 7 and normalized_answer in names) or (
                abbreviation in MNEMONICS and keywords & meaningful and (asks_components or keywords <= meaningful)
            ) or (
                abbreviation not in GENERIC_LABELS and phrase and len(phrase) >= 10 and phrase in normalized_answer
                and abbreviation in preanswer_tokens and phrase not in norm(prompt)
            ):
                guarded.add(abbreviation)
                break
        clue = REVEALING_COMPONENTS.get(abbreviation)
        if clue and abbreviation in preanswer_tokens and any(re.search(clue,answer,re.I) for answer in answers):
            guarded.add(abbreviation)
        if asks_meaning or asks_abbreviation or (abbreviation in MNEMONICS and asks_components):
            guarded.add(abbreviation)
        if (dosage or NUMERIC.search(prompt)) and any(c.isdigit() for c in expansion):
            guarded.add(abbreviation)
    return guarded, terms


def reform_question(obj, alias, counts, shared=''):
    """Treat a case step as its own question while retaining its common case context."""
    cases = obj.get('steps')
    lead = prompts(obj)
    opts = choice_fields(obj)
    prompt = visible(lead)
    context = ' '.join((shared,prompt,visible(opts)))
    answers = correct_strings(obj)
    if cases:
        answers.extend(answer for step in cases for answer in correct_strings(step))
    blocked, terms = spoiler_terms(prompt,visible(opts),answers,context,dosage=obj.get('type')=='dosage')
    if cases:
        for step in cases:
            step_options = visible(choice_fields(step))
            hidden, _ = spoiler_terms(prompt+' '+visible(prompts(step)),step_options,correct_strings(step),context)
            blocked.update(hidden.intersection(terms))
    local_seen = set()
    for container, key in lead:
        old = container[key]
        new = expand_card(old, seen=local_seen, exclude=blocked, context=context)
        if new != old:
            container[key] = new
            alias('text', old, new)
    # Options can be shuffled, so an abbreviation introduced only in options
    # must be understandable in whichever option the learner encounters first.
    stem_terms = local_seen.copy()
    for container, key in opts:
        old = container[key]
        option_terms = stem_terms.copy()
        new = expand_card(old, seen=option_terms, exclude=blocked, context=context)
        local_seen.update(option_terms)
        if new != old:
            container[key] = new
            alias('choice', old, new)
    if cases:
        for step in cases:
            reform_question(step,alias,counts,shared=prompt)
        return
    counts['deferred'] += bool(blocked)
    for holder,key in slots(obj,REASONS):
        prior = holder[key]
        explained = set(local_seen)
        holder[key] = expand_card(prior,seen=explained,context=context+' '+plain(prior))
        remaining = [f'{terms[t]} ({t})' for t in sorted(blocked) if t not in explained]
        if remaining:
            sentence = '. '.join(x[0].upper()+x[1:] for x in remaining)+'.'
            # Prepend outside the original markup so existing rationale and citations stay intact.
            holder[key] = sentence+' '+holder[key]
        if prior!=holder[key]:
            alias('text',prior,holder[key])
        # Dosage work is an optional second explanation, not a second glossary.
        local_seen.update(explained | blocked)
    # Some longer case-step schemas call the explanation "exp" instead of "why".
    for name in ('exp','reason'):
        if isinstance(obj.get(name),str):
            old=obj[name]
            obj[name]=expand_card(old,seen=local_seen,context=context+' '+plain(old))
            if old!=obj[name]:
                alias('text',old,obj[name])


def blocks():
    for path in sorted(ROOT.glob('*.html')):
        text = path.read_bytes().decode('utf-8')
        if mark := BANK.search(text):
            yield path,text,mark.end()
    for path in (ROOT/'nur258-qbank.js',ROOT/'patho-qbank.js'):
        text = path.read_bytes().decode('utf-8')
        mark = INLINE.search(text)
        yield path,text,mark.end()
    path = ROOT/'assets/module06/quiz-data.json'
    text = path.read_bytes().decode('utf-8')
    yield path,text,len(text)-len(text.lstrip())


def bank_rows(data):
    if isinstance(data,list):
        yield from data
    else:
        for values in data.values():
            if isinstance(values,list):
                yield from values


def json_text(data):
    # These banks live inside script elements.
    return json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/')


def main():
    dry='--write' not in __import__('sys').argv
    catalog=json.loads(CATALOG.read_bytes().decode())
    keys=catalog['keys']
    exact=catalog['exact']
    choice_aliases=catalog.setdefault('choiceAliases',{})
    # Read aliases only from pre-edit tables, so an alias never chains across questions.
    original_keys=deepcopy(keys)
    groups_body=GROUPS.read_bytes().decode()
    group_start=groups_body.index('=')+1
    groups=DECODER.raw_decode(groups_body,group_start)[0]
    original_groups=groups.copy()
    original_exact=exact.copy()
    counts=Counter()
    pending=[]
    feedback=[]

    def alias(kind,old,new):
        if kind=='choice':
            a,b=norm(old),norm(new)
            if a and b and a!=b:
                options=choice_aliases.setdefault(b,[])
                if a not in options:
                    options.append(a)
            return
        a,b=fingerprint(old),fingerprint(new)
        ids=original_keys.get(a)
        if a==b or ids is None:
            return
        before=keys.get(b,[])
        merged=list(dict.fromkeys((before if isinstance(before,list) else [before])+(ids if isinstance(ids,list) else [ids])))
        keys[b]=merged[0] if len(merged)==1 else merged

    def fingerprints(old,new):
        prompt_fields=('q','prompt','question','stem','caseTitle','text')
        a,b=fingerprint(field_text(old,prompt_fields)),fingerprint(field_text(new,prompt_fields))
        r,s=fingerprint(field_text(old,('why','r','rationale','explanation','exp'))),fingerprint(field_text(new,('why','r','rationale','explanation','exp')))
        for x,y in ((a,b),(a+'-'+r,b+'-'+s)):
            if x in original_groups and x!=y:
                assert y not in groups or groups[y]==original_groups[x],(x,y)
                groups[y]=original_groups[x]
        if a+'-'+r in original_exact and (a,r)!=(b,s):
            assert b+'-'+s not in exact or exact[b+'-'+s]==original_exact[a+'-'+r],(a,b)
            exact[b+'-'+s]=original_exact[a+'-'+r]
        for prev,next_ in zip(old.get('steps',[]),new.get('steps',[]),strict=True):
            fingerprints(prev,next_)

    for path,text,start in blocks():
        data,n=DECODER.raw_decode(text,start)
        visited=changed=0
        for item in bank_rows(data):
            if not isinstance(item,dict) or not prompts(item):
                continue
            visited+=1
            old=deepcopy(item)
            reform_question(item,alias,counts)
            if item!=old:
                fingerprints(old,item)
                changed+=1
        counts['visited']+=visited
        counts['changed']+=changed
        if changed:
            body = json_text(data)
            if path.suffix == '.js':
                body = json.dumps(data,ensure_ascii=False)
            elif path.suffix == '.json':
                body = json.dumps(data,ensure_ascii=False,indent=2)
            pending.append((path,text[:start]+body+text[n:]))
        print(f'{path.relative_to(ROOT)}: {changed}/{visited} question records')
    for path in sorted(CATALOG.parent.glob('feedback-*.json')):
        old=path.read_bytes()
        bank=json.loads(old)
        before=deepcopy(bank)
        for row in bank.values():
            prompt=row.get('prompt','')
            choices=row.get('choices',[])
            answers=row.get('answers',[])
            if not isinstance(prompt,str) or not isinstance(choices,list):
                continue
            pseudo={'q':prompt,'opts':choices.copy(),'ans':[i for i,c in enumerate(choices) if c in answers],
                    'why':row.get('why','')}
            reform_question(pseudo,alias,Counter())
            # Feedback choices remain in their canonical form for older quiz views.
            row['why']=pseudo['why']
        if bank!=before:
            feedback.append((path,json_text(bank)+'\n' if old.endswith(b'\n') else json_text(bank)))
    print(dict(counts),f'{len(pending)} banks, {len(feedback)} feedback files, {len(choice_aliases)} choice aliases')
    if not dry:
        for path,text in pending+feedback:
            path.write_bytes(text.encode('utf-8'))
        CATALOG.write_bytes(json_text(catalog).encode('utf-8'))
        GROUPS.write_bytes((groups_body[:group_start]+json_text(groups)+';\n').encode('utf-8'))


if __name__=='__main__':
    main()
