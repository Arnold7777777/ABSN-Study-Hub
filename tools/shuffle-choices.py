#!/usr/bin/env python3
"""Shuffle the answer choices of questions written from transcripts, in every copy at once.

    python3 tools/shuffle-choices.py MERGED.json [MERGED.json ...] [--dry]

Why (2 Dec): the helpers who wrote questions from lecture transcripts usually put the right answer
first - 67% of the 1 Dec single-answer questions and ~95% of the 2 Dec ones were "A". The quizzes show
choices in stored order, so the key was guessable. This reorders each question's choices with a
permutation seeded by its Mega Quiz qid (so re-running changes nothing), in:
  * the course quiz (#qbank in nur234/235/258-quiz.html), the module pages' #qbank, nur258-qbank.js
  * super-mega-quiz.html (o / correct)
  * assets/quiz-study/feedback-*.json (choices, options) so each wrong-choice reason stays under its choice
MERGED.json is a merge record (list of {qid, q, opts, ans, ...}) written when the questions went in.
Skipped: questions whose choices say "all/none of the above" or "both", and ones whose text names a letter.
A question already shuffled (choices no longer in record order) is left alone. Copies are matched on the
question text as well as the choices (two questions can share identical choices), and each copy is
reordered at most once per run.
"""
import sys, os, re, json, glob, random, html, unicodedata

DRY = '--dry' in sys.argv
RX = r'(<script\b[^>]*id="qbank"[^>]*>)(.*?)(</script>)'
QS = 'assets/quiz-study'


def normal(v):
    s = html.unescape(re.sub(r'<[^>]+>', ' ', str(v or ''))); s = unicodedata.normalize('NFKD', s).lower()
    return re.sub(r'[^a-z0-9]', '', s)


def fnv(s):
    h = 2166136261
    for ch in s:
        h = ((h ^ ord(ch)) * 16777619) & 0xFFFFFFFF
    return format(h, 'x')


def perm_for(qid, n):
    p = list(range(n))
    random.Random('shuffle:' + qid).shuffle(p)
    return p                     # new position i shows old choice p[i]


def skip(r):
    t = ' '.join(map(str, r['opts'])).lower()
    if re.search(r'all of the above|none of the above|\bboth\b|all of these', t):
        return True
    txt = r.get('why', '') + ' ' + ' '.join(w or '' for w in r.get('wrong', []))
    return bool(re.search(r'\b(option|choice|answer) [A-H]\b|\([A-H]\)', txt))


def main():
    recs = []
    for f in [a for a in sys.argv[1:] if not a.startswith('--')]:
        recs += json.load(open(f, encoding='utf-8'))
    todo = {}
    for r in recs:
        if r.get('qid') and len(r['opts']) > 1 and not skip(r):
            todo[r['qid']] = r
    # pages
    pages = [('super-mega-quiz.html', (',', ':'))] + [('nur%s-quiz.html' % c, None) for c in ('234', '235', '258')] + \
            [(p, None) for p in sorted(glob.glob('nur234-m*.html') + glob.glob('nur235-m*.html'))]
    loaded = {}
    for p, sep in pages:
        s = open(p, encoding='utf-8').read(); m = re.search(RX, s, re.S)
        if m:
            loaded[p] = (s, m, json.loads(m.group(2)), sep)
    qs = open('nur258-qbank.js', encoding='utf-8').read()
    qb258 = json.loads(re.match(r'window\.NUR258_QBANK=(.*)\n?$', qs, re.S).group(1))
    # index bank items by (opts tuple, ans tuple)
    def items():
        for p, (s, m, d, sep) in loaded.items():
            L = [x for v in d.values() for x in v] if isinstance(d, dict) else d
            for x in L:
                yield p, x
        for v in qb258.values():
            for x in v:
                yield 'nur258-qbank.js', x
    idx = {}
    for p, x in items():
        o = x.get('opts') if 'opts' in x else x.get('o')
        a = x.get('ans') if 'ans' in x else x.get('correct')
        if isinstance(o, list) and isinstance(a, list):
            q = x.get('q') or x.get('stem') or ''
            idx.setdefault((normal(q)[:60], tuple(map(str, o)), tuple(a)), []).append((p, x))
    cat = json.load(open(os.path.join(QS, 'question-links.json'), encoding='utf-8'))
    fbs = {}
    def fb(k):
        if k not in fbs:
            fbs[k] = json.load(open(os.path.join(QS, 'feedback-%s.json' % k), encoding='utf-8'))
        return fbs[k]
    mega_by_qid = {x.get('qid'): x for x in loaded['super-mega-quiz.html'][2]}
    done = copies = fbn = 0; changed = set(); seen = set()
    for qid, r in todo.items():
        opts, ans = list(map(str, r['opts'])), list(r['ans'])
        hits = [h for h in idx.get((normal(r['q'])[:60], tuple(opts), tuple(ans)), []) if id(h[1]) not in seen]
        if not hits:
            continue                                  # already shuffled, or edited since
        p = perm_for(qid, len(opts))
        if p == list(range(len(opts))):
            continue
        inv = {old: new for new, old in enumerate(p)}
        new_opts = [opts[p[i]] for i in range(len(opts))]
        new_ans = sorted(inv[a] for a in ans)
        for page, x in hits:
            seen.add(id(x))
            if 'opts' in x:
                x['opts'] = [x['opts'][p[i]] for i in range(len(p))]; x['ans'] = new_ans
            else:
                x['o'] = [x['o'][p[i]] for i in range(len(p))]; x['correct'] = new_ans
            changed.add(page); copies += 1
        mq = mega_by_qid.get(qid)
        qtext = mq['q'] if mq else r['q']
        hit = cat['keys'].get(fnv(normal(qtext)))
        fid = (hit[0] if isinstance(hit, list) else hit) if hit else None
        if fid:
            F = fb(fid[0]); e = F.get(fid)
            if e and isinstance(e.get('choices'), list) and len(e['choices']) == len(p):
                e['choices'] = [e['choices'][p[i]] for i in range(len(p))]
                if isinstance(e.get('options'), list) and len(e['options']) == len(p):
                    e['options'] = [e['options'][p[i]] for i in range(len(p))]
                fbn += 1
        done += 1
    print('questions shuffled %d · copies %d · feedback rows %d · pages %d' % (done, copies, fbn, len(changed)))
    if DRY:
        return
    for p, (s, m, d, sep) in loaded.items():
        if p in changed:
            body = json.dumps(d, ensure_ascii=False, separators=sep) if sep else json.dumps(d, ensure_ascii=False)
            open(p, 'w', encoding='utf-8').write(s[:m.start(2)] + body + s[m.end(2):])
    if 'nur258-qbank.js' in changed:
        open('nur258-qbank.js', 'w', encoding='utf-8').write('window.NUR258_QBANK=' + json.dumps(qb258, ensure_ascii=False) + '\n')
    for k, F in fbs.items():
        json.dump(F, open(os.path.join(QS, 'feedback-%s.json' % k), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))


if __name__ == '__main__':
    main()
