#!/usr/bin/env python3
"""Give every multiple-choice quiz question a row in assets/quiz-study/feedback-*.json.

    python3 tools/add-feedback-rows.py [--check]

Caroline, 3 Dec: "Incorrect answers need explained". The "Incorrect answers" panel (assets/quiz-study/links.js)
is built only for a question that has a feedback row; about 500 single-answer and select-all questions in the
course quizzes and the Mega Quiz had none, so they showed the rationale and nothing per choice. This writes a row
(choices, answers, why, prompt, empty options) for each, keyed by the same id links.js finds the question by.
Then tools/choice-explain-batches.py lists the empty slots for helpers and apply-choice-explanations.py fills them.
Never changes an existing row. Run tools/build-quiz-pointers.py --compile first so new questions have ids.
"""
import glob
import importlib.util
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
spec = importlib.util.spec_from_file_location('bqp', 'tools/build-quiz-pointers.py')
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)
BANKS = ['nur234-quiz.html', 'nur235-quiz.html', 'nur258-quiz.html', 'nur258-qbank.js', 'super-mega-quiz.html']


def bank_rows(rel):
    s = open(rel, encoding='utf-8').read()
    m = re.search(r'<script\b[^>]*id="qbank"[^>]*>(.*?)</script>', s, re.S)
    d = json.loads(m.group(1)) if m else json.loads(s[s.index('=') + 1:].rstrip().rstrip(';'))
    return [q for v in d.values() for q in v] if isinstance(d, dict) else d


def main():
    check = '--check' in sys.argv
    B.load_questions()
    cat = json.load(open('assets/quiz-study/question-links.json', encoding='utf-8'))
    keys = cat['keys']
    files = {p: json.load(open(p, encoding='utf-8')) for p in sorted(glob.glob('assets/quiz-study/feedback-*.json'))}
    have = {k for d in files.values() for k in d}
    added, missing = {}, 0
    for rel in BANKS:
        for q in bank_rows(rel):
            opts = q.get('opts') or q.get('o')
            if not q.get('q') or not isinstance(opts, list) or len(opts) < 2:
                continue
            hit = keys.get(B.fnv(B.normal(q['q'])))
            hit = hit if isinstance(hit, list) else ([hit] if hit else [])
            if not hit:
                hit = [k for k, v in B.ADDED.items() if v[0] == B.fnv(B.normal(q['q']))]
            if len(hit) != 1 or hit[0] in have or hit[0] in added:
                continue
            ans = q.get('ans') if q.get('ans') is not None else q.get('correct')
            ans = ans if isinstance(ans, list) else [ans]
            choices = [B.plain(o) for o in opts]
            right = [choices[i] for i in ans if isinstance(i, int) and i < len(choices)]
            if not right:
                continue
            missing += 1
            added[hit[0]] = {'choices': choices, 'answers': right, 'why': B.plain(q.get('why') or q.get('r') or ''),
                             'options': [None if c in right else '' for c in choices], 'prompt': B.plain(q['q'])}
    print('multiple-choice questions with no feedback row: %d' % missing)
    if check:
        sys.exit(1 if missing else 0)
    for qid, row in added.items():
        p = 'assets/quiz-study/feedback-%s.json' % qid[0]
        files.setdefault(p, {})[qid] = row
    for p, d in files.items():
        json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('added %d rows' % len(added))


if __name__ == '__main__':
    main()
