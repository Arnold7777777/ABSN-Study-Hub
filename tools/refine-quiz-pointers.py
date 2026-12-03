#!/usr/bin/env python3
"""Narrow each quiz pointer to the exact block on the page that teaches the item.

Caroline, 3 Dec: "make sure the questions precisely point to the specific teaching in their
where it's taught". build-quiz-pointers.py chooses the page (a hand-set card, the 24 Nov helper
decision, or the module page); this tool chooses the spot on that page. tools/wire-section-anchors.py
gave every card, figure and heading on the guide pages an id; module pages carry alt-/dx- ids.

For a question whose pointer has no #anchor, or points at a module page, every id'd block on that
page is scored against the question (stem and right answers count fully, the rationale lightly,
the block's heading three times its body) - the same overlap build-quiz-pointers uses. A block
that holds an infographic gets a small bonus (her preference). The top block is taken when it is
clearly ahead; the rest go to helpers.

    python3 tools/refine-quiz-pointers.py --auto              # write confident picks into tools/quiz-pointer-precise.json
    python3 tools/refine-quiz-pointers.py --review DIR [--n 120] [--audit]
          write review-NN.json batches (question + top blocks) for helpers; --audit adds
          already-anchored pointers whose block scores near zero, and the 'none' questions
          that now have a strong candidate
    python3 tools/refine-quiz-pointers.py --review DIR --unreviewed [--n 180]
          every question no helper has checked yet, pointer or not (rows with no pointer carry
          site-wide candidates and need a path#id answer); current courses first
    python3 tools/refine-quiz-pointers.py --ingest DIR        # fold DIR/answer-NN.json into the same file
    python3 tools/refine-quiz-pointers.py --stats             # how precise the pointers are now
    python3 tools/refine-quiz-pointers.py --gaps              # questions no guide teaches (tab-separated)

tools/quiz-pointer-precise.json: {qid: [href#id, name, "picture"|"section", "auto"|"helper"]}, or
["", "", "", "none"] when a helper found that no guide teaches the item (the question then shows no pointer).
build-quiz-pointers.py applies a helper's pick always (helpers read the question and may move it to
the page that really teaches it); an automatic pick only when it stays on the pointer's own page or
replaces a module-page pointer. (Automatic picks were graded 50% right on 3 Dec, so none are kept.)
"""
import collections, glob, html, importlib.util, json, math, os, random, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location('bqp', os.path.join(ROOT, 'tools', 'build-quiz-pointers.py'))
B = importlib.util.module_from_spec(spec)
spec.loader.exec_module(B)
PRECISE = os.path.join(ROOT, 'tools', 'quiz-pointer-precise.json')

MASK = re.compile(r'<script\b.*?</script>|<style\b.*?</style>|<!--.*?-->|<template\b.*?</template>', re.S | re.I)
IDTAG = re.compile(r'<(section|div|figure|article|h2|h3|h4|li|tr|p|table|details|aside)\b([^>]*\sid\s*=\s*"([^"]+)"[^>]*)>', re.I)
SKIP_ID = re.compile(r'^(?:absn|sec-anchors|absnNav|top$|main$|site-extras$|sr-|ngx|qbank|quiz|mm-|deck$|slot)', re.I)
PIC = re.compile(r'<img\b[^>]*\ssrc="[^"]*(?:img/infographics/|simple-nursing/previews/|diagram-replacements/|'
                 r'visual-mnemonics/images/|pediatric-visuals/|img/previews/|modules-1-7/visuals/|course-materials/)', re.I)


def plain(t):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t))).strip()


def element_end(s, start, tag):
    depth, pos = 0, start
    pat = re.compile(r'<(/?)%s\b[^>]*>' % tag, re.I)
    for m in pat.finditer(s, start):
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return m.end()
    return min(len(s), start + 4000)


def blocks(rel, cache={}):
    """[{id, name, text, pic, start, end}] for every id'd block on the page."""
    if rel in cache:
        return cache[rel]
    path = os.path.join(ROOT, rel)
    if not os.path.isfile(path):
        cache[rel] = []
        return []
    raw = open(path, encoding='utf-8').read()
    s = MASK.sub(lambda m: ' ' * len(m.group(0)), raw)       # keep offsets
    out = []
    heads = [(m.start(), int(m.group(1))) for m in re.finditer(r'<h([2-4])\b', s, re.I)]
    for m in IDTAG.finditer(s):
        tag, bid = m.group(1).lower(), m.group(3)
        if SKIP_ID.search(bid):
            continue
        if tag in ('h2', 'h3', 'h4'):
            lvl = int(tag[1])
            nxt = next((p for p, l in heads if p > m.start() and l <= lvl), len(s))
            end = min(nxt, m.start() + 6000)
        else:
            end = element_end(s, m.start(), tag)
        body = s[m.start():end]
        h = re.search(r'<h[1-5]\b[^>]*>(.*?)</h[1-5]>', body, re.S)
        cap = re.search(r'<figcaption\b[^>]*>(.*?)</figcaption>', body, re.S)
        bold = re.search(r'<(?:b|strong)\b[^>]*>(.*?)</(?:b|strong)>', body, re.S)
        alt = ' '.join(re.findall(r'\salt="([^"]*)"', body))
        name = plain((h or cap or bold).group(1)) if (h or cap or bold) else plain(body)[:60]
        name = re.sub(r'^[^\w(]+', '', name)[:90] or bid
        text = plain(body) + ' ' + html.unescape(alt)
        out.append({'id': bid, 'name': name, 'head': plain(h.group(1)) if h else name, 'text': text[:5000],
                    'pic': bool(PIC.search(body)), 'start': m.start(), 'end': end, 'tag': tag})
    cache[rel] = out
    return out


class Scorer:
    def __init__(self):
        self.df = collections.Counter()
        self.n = 0
        self.vec = {}

    def add(self, key, b):
        if key in self.vec:
            return
        w = collections.Counter()
        for t in B.toks(b['head']):
            w[t] += 3
        for t in set(B.toks(b['text'])[:400]):
            w[t] += 1
        self.vec[key] = (w, math.sqrt(8 + len(w)))
        for t in w:
            self.df[t] += 1
        self.n += 1

    def idf(self, t):
        return math.log(1 + (self.n - self.df.get(t, 0) + .5) / (self.df.get(t, 0) + .5))

    def score(self, key, strong, weak):
        w, norm = self.vec[key]
        sc = 0.0
        for words, f in ((strong, 1.0), (weak, .35)):
            for t in set(words):
                if t in w:
                    sc += f * w[t] * self.idf(t)
        return sc / norm


def qtokens(q):
    return B.toks(q['stem'] + ' ' + ' '.join(q['answers'])), B.toks(q['why']) + B.toks(q['label'])


def current():
    old = getattr(B, 'USE_PRECISE', True)
    B.USE_PRECISE = False
    out, _ = B.build()
    B.USE_PRECISE = old
    return out


def related(a, b):
    return (a['start'] <= b['start'] < a['end']) or (b['start'] <= a['start'] < b['end'])


def ranked(sc, rel, q):
    strong, weak = qtokens(q)
    bl = blocks(rel)
    res = []
    for b in bl:
        k = (rel, b['id'])
        sc.add(k, b)
    for b in bl:
        v = sc.score((rel, b['id']), strong, weak)
        if b['pic']:
            v *= 1.12
        res.append((v, b))
    res.sort(key=lambda x: -x[0])
    return res


def pick(res):
    """(best, confident) - the top block, preferring the innermost well-scoring picture inside it."""
    if not res:
        return None, False
    s1, b1 = res[0]
    # a figure nested in the top block that scores nearly as well is the more precise target
    for v, b in res[1:6]:
        if b['pic'] and b1['start'] <= b['start'] < b1['end'] and v >= .85 * s1:
            s1, b1 = v, b
            break
    rival = next((v for v, b in res if b is not b1 and not related(b, b1)), 0.0)
    confident = s1 >= 2.2 and s1 >= 1.35 * max(rival, .01)
    return (s1, b1), confident


def load_precise():
    if os.path.exists(PRECISE):
        return json.load(open(PRECISE, encoding='utf-8'))
    return {}


def save_precise(d):
    with open(PRECISE, 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=0, sort_keys=True)


def targets():
    """(qid, question, current row, page to search) for every pointer that can be narrowed."""
    qs = B.load_questions()
    cur = current()
    for qid, row in cur.items():
        q = qs.get(qid)
        if not q:
            continue
        href, name, kind = row[0], row[1], row[2]
        page = href.split('#')[0]
        yield qid, q, row, page, ('#' in href)


def auto():
    sc = Scorer()
    prec = {k: v for k, v in load_precise().items() if v[3] in ('helper', 'none')}
    n = collections.Counter()
    for qid, q, row, page, anchored in targets():
        if anchored or qid in prec:
            continue
        res = ranked(sc, page, q)
        best, ok = pick(res)
        if not best:
            n['no blocks'] += 1
            continue
        if ok:
            b = best[1]
            prec[qid] = [page + '#' + b['id'], b['name'], 'picture' if b['pic'] else 'section', 'auto']
            n['auto'] += 1
        else:
            n['ambiguous'] += 1
    save_precise(prec)
    print('narrowed automatically: %(auto)d · left for helpers: %(ambiguous)d · page has no blocks: %(no blocks)d' % n)


def review(out, size, audit, courses=None):
    os.makedirs(out, exist_ok=True)
    sc = Scorer()
    prec = load_precise()
    qs = B.load_questions()
    rows = []
    for qid, q, row, page, anchored in targets():
        if qid in prec or (courses and (q['course'] or 'MEGA') not in courses):     # MEGA = no course (Mega Quiz only)
            continue
        res = ranked(sc, page, q)
        if anchored:
            if not audit:
                continue
            frag = row[0].split('#', 1)[1]
            mine = next((v for v, b in res if b['id'] == frag), None)
            best = res[0][0]
            if mine is None or mine >= .3 * best or best < 2.5:
                continue        # the chosen block holds its own against the page
        rows.append({'id': qid, 'course': (q['course'] + (' M' + q['mod'] if q['mod'] else '')).strip(),
                     'q': q['stem'][:420], 'answer': ' / '.join(q['answers'])[:260], 'why': q['why'][:300],
                     'now': row[0], 'page': page,
                     'blocks': ['%s | %s%s | %s' % (b['id'], '[PICTURE] ' if b['pic'] else '', b['name'][:80],
                                                   b['text'][:220]) for v, b in res[:7]]})
    random.Random(3).shuffle(rows)
    rows.sort(key=lambda r: r['page'])
    for i in range(0, len(rows), size):
        with open(os.path.join(out, 'review-%02d.json' % (i // size)), 'w', encoding='utf-8') as f:
            json.dump(rows[i:i + size], f, ensure_ascii=False, indent=0)
    print('%d questions in %d batches -> %s' % (len(rows), (len(rows) + size - 1) // size, out))


COURSE_ORDER = ['NUR258', 'NUR234', 'NUR235', 'NUR198', 'MEGA', 'NUR125', 'NUR175', 'ETHX', 'LEAD', 'COMM']


def review_unreviewed(out, size):
    """Every question no helper has checked (its id is not in quiz-pointer-precise.json).

    Caroline, 3 Dec, with four screenshots: "These questions need to point to a specific teaching. Precise."
    The first review only took pointers that had no #anchor yet, so 2,917 index picks and 684 hand-set cards
    that already ended in #... (often a whole module section) were never read by anyone, and 1,869 questions
    with no pointer at all were never in it. A row with a pointer carries its page's top blocks as before;
    a row with none carries 'page': null and 'candidates' - the best headed sections and pictures anywhere
    in the guides (the same shortlist build-quiz-pointers.py --candidates uses), each as path#id."""
    os.makedirs(out, exist_ok=True)
    sc = Scorer()
    prec = load_precise()
    qs = B.load_questions()
    cur = current()
    secs, pics = B.load_sections(), B.load_pictures()
    sx, px = B.Index(secs), B.Index(pics)
    rows = []
    for qid, q in qs.items():
        if qid in prec:
            continue
        course = q['course'] or 'MEGA'
        row = {'id': qid, 'course': (q['course'] + (' M' + q['mod'] if q['mod'] else '')).strip() or 'Mega Quiz only',
               'q': q['stem'][:420], 'answer': ' / '.join(q['answers'])[:260], 'why': q['why'][:300],
               '_order': (COURSE_ORDER.index(course) if course in COURSE_ORDER else 99)}
        if qid in cur:
            page = cur[qid][0].split('#')[0]
            res = ranked(sc, page, q)
            row.update(now=cur[qid][0], page=page,
                       blocks=['%s | %s%s | %s' % (b['id'], '[PICTURE] ' if b['pic'] else '', b['name'][:80],
                                                   b['text'][:220]) for v, b in res[:7]])
        else:
            strong = B.toks(q['stem'] + ' ' + ' '.join(q['answers']))
            weak, topic = B.toks(q['why']), B.toks(q['label'])
            cand = ['%s | [PICTURE] %s | %s' % (pics[i]['href'], pics[i]['name'][:80], pics[i]['where'][:60])
                    for i in px.top(strong, weak, 4, topic)]
            cand += ['%s | %s | %s' % (secs[i]['href'], secs[i]['name'][:80], secs[i]['where'][:60])
                     for i in sx.top(strong, weak, 8, topic) if '#' in secs[i]['href']]
            row.update(now=None, page=None, topic=q['label'], candidates=cand)
        rows.append(row)
    random.Random(3).shuffle(rows)
    rows.sort(key=lambda r: (r['_order'], r['page'] or '~'))
    for r in rows:
        del r['_order']
    for i in range(0, len(rows), size):
        with open(os.path.join(out, 'review-%02d.json' % (i // size)), 'w', encoding='utf-8') as f:
            json.dump(rows[i:i + size], f, ensure_ascii=False, indent=0)
    print('%d unreviewed questions (%d with a pointer, %d with none) in %d batches -> %s' %
          (len(rows), sum(1 for r in rows if r['page']), sum(1 for r in rows if not r['page']),
           (len(rows) + size - 1) // size, out))


def ingest(src):
    prec = load_precise()
    n = collections.Counter()
    for f in sorted(glob.glob(os.path.join(src, 'answer-*.json'))):
        rev = {r['id']: r for r in json.load(open(f.replace('answer-', 'review-'), encoding='utf-8'))}
        for qid, pick_ in json.load(open(f, encoding='utf-8')).items():
            r = rev.get(qid)
            if not r:
                continue
            pick_ = (pick_ or '').strip()
            if pick_ in ('keep', ''):
                n['keep'] += 1
                continue
            if pick_ == 'none':
                # nothing in the guides teaches it: no pointer at all (her 24 Nov rule - no close match, no
                # pointer), and the question goes on the teaching-gap list (--gaps)
                prec[qid] = ['', '', '', 'none']
                n['none'] += 1
                continue
            page, _, bid = pick_.rpartition('#') if '#' in pick_ else (r['page'], '', pick_)
            page = page or r['page']
            if not page or not bid:
                n['bad id'] += 1        # a question with no page of its own needs a full path#id
                continue
            b = next((b for b in blocks(page) if b['id'] == bid), None)
            if not b:
                ids = B.anchors(page) or set()
                if bid not in ids:
                    n['bad id'] += 1
                    continue
                b = {'id': bid, 'name': B.page_title(page), 'pic': False}
            prec[qid] = [page + '#' + b['id'], b['name'], 'picture' if b['pic'] else 'section', 'helper']
            n['other page' if page != r['page'] else 'set'] += 1
    save_precise(prec)
    print('ingested', dict(n))


def gaps():
    qs = B.load_questions()
    for qid, v in sorted(load_precise().items()):
        if v[3] == 'none' and qid in qs:
            q = qs[qid]
            print('%s\t%s\t%s\t%s' % (q['course'] + (' M' + q['mod'] if q['mod'] else ''), q['stem'][:160],
                                      ' / '.join(q['answers'])[:120], qid))


def stats():
    out, kinds = B.build()
    anch = sum(1 for v in out.values() if '#' in v[0])
    print('%d pointers · %d land on an anchor · %d on a page top · %d module pages' %
          (len(out), anch, sum(1 for v in out.values() if '#' not in v[0] and v[2] != 'module'),
           sum(1 for v in out.values() if v[2] == 'module')), dict(kinds))


def main():
    a = sys.argv[1:]
    if '--auto' in a:
        return auto()
    if a[:1] == ['--review']:
        size = int(a[a.index('--n') + 1]) if '--n' in a else 120
        courses = a[a.index('--courses') + 1].split(',') if '--courses' in a else None
        if '--unreviewed' in a:
            return review_unreviewed(a[1], size)
        return review(a[1], size, '--audit' in a, courses)
    if a[:1] == ['--ingest']:
        return ingest(a[1])
    if '--stats' in a:
        return stats()
    if '--gaps' in a:
        return gaps()
    print(__doc__)


if __name__ == '__main__':
    main()
