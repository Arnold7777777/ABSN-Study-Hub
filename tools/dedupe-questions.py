#!/usr/bin/env python3
"""Find (and remove) duplicate and near-duplicate quiz questions inside each bank.

    python3 tools/dedupe-questions.py --report [--min 0.85] [--json OUT]
    python3 tools/dedupe-questions.py --apply tools/dedupe-decisions.json

Caroline, 4 Dec: "Deduplicate and also near duplicates." One question, one copy per bank.
A pair is two questions in the same bank whose stem+choices share >= --min of their words (Jaccard)
AND have the same keyed answer text. The same question in two different banks (course quiz and Mega
Quiz) is fine: every copy rule in QUIZ-RULES.md wants that. Inside one bank the more complete copy is
kept (src, rationale, longer explanation), the other removed.
Decisions live in tools/dedupe-decisions.json: {"<bank>": {"remove": [exact stem...], "remove_qid": [Mega Quiz qid...]}}.
Use remove_qid in the Mega Quiz: two copies there can share an identical stem.
The same item under two weeks of nur258-qbank.js is on purpose (one module page each).
Game banks are never touched (their item ids hold her saved progress).
"""
import json, re, sys, os, html, itertools
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
BANKS = ['nur234-quiz.html', 'nur235-quiz.html', 'nur258-quiz.html', 'nur258-qbank.js', 'super-mega-quiz.html']
STOP = set('a an the of to and or in on for is are be with which what that this nurse client patient should would most following'.split())


def plain(x):
    return html.unescape(re.sub(r'<[^>]+>', ' ', str(x or ''))).lower()


def words(x):
    return {w for w in re.findall(r'[a-z0-9]+', plain(x)) if w not in STOP}


def load(rel):
    s = open(rel, encoding='utf-8').read()
    m = re.search(r'(<script\b[^>]*id="qbank"[^>]*>)(.*?)(</script>)', s, re.S)
    if m:
        return s, m, json.loads(m.group(2))
    return s, None, json.loads(s[s.index('=') + 1:].rstrip().rstrip(';'))


def rows(d):
    if isinstance(d, dict):
        return [(k, i, q) for k, v in d.items() for i, q in enumerate(v)]
    return [(None, i, q) for i, q in enumerate(d)]


def fields(q):
    stem = q.get('q') or q.get('stem') or ''
    opts = q.get('opts') or q.get('o') or []
    ans = q.get('ans') if q.get('ans') is not None else q.get('correct')
    ans = ans if isinstance(ans, list) else [ans]
    right = sorted(plain(opts[i]).strip() for i in ans if isinstance(i, int) and i < len(opts))
    return stem, opts, right


def score(q):
    return (bool(q.get('src')), len(plain(q.get('why') or q.get('r') or '')), len(json.dumps(q)))


def pairs(rel, mn):
    _, _, d = load(rel)
    R = rows(d)
    info = []
    for k, i, q in R:
        stem, opts, right = fields(q)
        if not stem or not opts:
            continue
        info.append((k, i, q, words(stem) | set().union(*[words(o) for o in opts]), words(stem), right))
    out = []
    for a, b in itertools.combinations(info, 2):
        if a[5] != b[5]:
            continue
        if rel.endswith('qbank.js') and a[0] != b[0]:
            continue  # each NUR 258 module page shows only its own week: the same item under two modules is on purpose
        ws = len(a[3] & b[3]) / max(1, len(a[3] | b[3]))
        if ws >= mn:
            out.append((round(ws, 3), a, b))
    return out


def main():
    a = sys.argv[1:]
    mn = float(a[a.index('--min') + 1]) if '--min' in a else 0.85
    if '--report' in a:
        allp = {}
        for rel in BANKS:
            ps = pairs(rel, mn)
            print('%-22s %d pairs >= %.2f' % (rel, len(ps), mn))
            allp[rel] = [{'sim': s, 'a': {'week': x[0], 'q': fields(x[2])[0], 'o': fields(x[2])[1], 'right': x[5], 'src': x[2].get('src'), 'course': x[2].get('course'), 'why': x[2].get('why') or x[2].get('r')},
                          'b': {'week': y[0], 'q': fields(y[2])[0], 'o': fields(y[2])[1], 'right': y[5], 'src': y[2].get('src'), 'course': y[2].get('course'), 'why': y[2].get('why') or y[2].get('r')}} for s, x, y in ps]
        if '--json' in a:
            json.dump(allp, open(a[a.index('--json') + 1], 'w'), indent=1, ensure_ascii=False)
        return
    if '--apply' in a:
        dec = json.load(open(a[a.index('--apply') + 1], encoding='utf-8'))
        for rel, d in dec.items():
            rm = set(d.get('remove', []))
            rq = set(d.get('remove_qid', []))
            if not rm and not rq:
                continue
            gone = lambda q: fields(q)[0] in rm or (q.get('qid') in rq if q.get('qid') else False)
            s, m, data = load(rel)
            orig = m.group(2) if m else s[s.index('=') + 1:].rstrip().rstrip(';')
            if json.dumps(data, ensure_ascii=False, separators=(',', ':')) != orig:
                sys.exit('%s is not stored as compact JSON; cut the question out as text instead' % rel)
            n = 0
            if isinstance(data, dict):
                for k in data:
                    before = len(data[k]); data[k] = [q for q in data[k] if not gone(q)]; n += before - len(data[k])
            else:
                before = len(data); data = [q for q in data if not gone(q)]; n = before - len(data)
            body = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
            if m:
                s = s[:m.start(2)] + body + s[m.end(2):]
            else:
                s = s[:s.index('=') + 1] + body + ';\n'
            open(rel, 'w', encoding='utf-8').write(s)
            print(rel, 'removed', n)


if __name__ == '__main__':
    main()
