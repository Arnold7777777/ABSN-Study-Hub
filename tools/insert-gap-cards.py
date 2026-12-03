#!/usr/bin/env python3
"""Insert helper-written teaching cards and point their questions at them.

    python3 tools/insert-gap-cards.py [--dry] answer-*.json
(Caroline, 3 Dec: teach every quiz question no guide covered; helper brief: tools/gap-teaching-brief.md)
Reads each answer file (see TEACH.md), inserts every card after its `after` element on its page,
then writes tools/quiz-pointer-precise.json entries: covered questions -> page#cardid, pointers -> as given.
Disputes and skips are collected into disputes.json / skips.json beside this script. Re-runnable: a card
whose id already exists on its page is not inserted twice.
"""
import html as H, json, os, re, sys
from html.parser import HTMLParser

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.getcwd()  # disputes.json / skips.json are written to the current directory
VOID = {'br', 'img', 'hr', 'input', 'meta', 'link', 'source', 'wbr', 'col', 'area', 'base', 'embed', 'track'}


class Bal(HTMLParser):
    def __init__(s):
        super().__init__(); s.stack = []; s.bad = []; s.top = 0
    def handle_starttag(s, t, a):
        if t in VOID: return
        if not s.stack: s.top += 1
        s.stack.append(t)
    def handle_startendtag(s, t, a): pass
    def handle_endtag(s, t):
        if t in VOID: return
        if not s.stack or s.stack[-1] != t:
            s.bad.append(t)
            if t in s.stack:
                while s.stack and s.stack.pop() != t: pass
        else:
            s.stack.pop()


def well_formed(h):
    b = Bal(); b.feed(h); b.close()
    return not b.bad and not b.stack and b.top == 1


def element_end(s, start, tag):
    """index just after the element that opens at `start`"""
    depth = 0
    for m in re.compile(r'<(/?)(%s)\b[^>]*>' % tag, re.I).finditer(s, start):
        if m.group(0).endswith('/>'): continue
        depth += -1 if m.group(1) else 1
        if depth == 0: return m.end()
    return None


def plain(t):
    return re.sub(r'\s+', ' ', H.unescape(re.sub(r'<[^>]+>', ' ', t))).strip()


def main():
    dry = '--dry' in sys.argv
    files = [a for a in sys.argv[1:] if not a.startswith('--')]
    prec_path = os.path.join(REPO, 'tools/quiz-pointer-precise.json')
    prec = json.load(open(prec_path))
    pages, problems, disputes, skips = {}, [], [], []
    n_cards = n_cov = n_ptr = 0
    for f in files:
        d = json.load(open(f))
        for c in d.get('cards', []):
            p = os.path.join(REPO, c['page'])
            if not os.path.exists(p): problems.append((f, c['id'], 'no page ' + c['page'])); continue
            s = pages.get(p) or open(p, encoding='utf-8').read()
            if len(s) < 6000 and re.search(r'http-equiv="refresh"|location\.replace', s, re.I):
                problems.append((f, c['id'], 'redirect stub ' + c['page'])); continue
            h = c['html'].strip()
            if not re.match(r'<(\w+)\b[^>]*\sid="%s"' % re.escape(c['id']), h):
                problems.append((f, c['id'], 'outer tag lacks id')); continue
            if not well_formed(h):
                problems.append((f, c['id'], 'not well formed')); continue
            if re.search(r'style="[^"]*font-size', h):
                problems.append((f, c['id'], 'inline font-size')); continue
            if 'id="%s"' % c['id'] not in s:
                m = re.search(r'<(\w+)\b[^>]*\sid="%s"[^>]*>' % re.escape(c['after']), s)
                if not m: problems.append((f, c['id'], 'after id missing: ' + c['after'])); continue
                if re.search(r'data-slot=|vr-index|absn-arcade-card|sn-inline', m.group(0)):
                    problems.append((f, c['id'], 'after is a generated block')); continue
                end = element_end(s, m.start(), m.group(1))
                if end is None: problems.append((f, c['id'], 'cannot find end of ' + c['after'])); continue
                # a generated <!-- pv-study --> row right after the block belongs to it: insert after that row
                pv = re.match(r'\s*<!-- pv-study -->.*?<!-- /pv-study -->', s[end:], re.S)
                if pv: end += pv.end()
                # several cards after the same block go in list order: skip past cards already inserted there
                while True:
                    nxt = re.match(r'\s*<(\w+)\b[^>]*\sdata-gap-card="%s"[^>]*>' % re.escape(c['after']), s[end:])
                    if not nxt: break
                    end = element_end(s, end + nxt.start(1) - 1, nxt.group(1))
                h = re.sub(r'^<(\w+)\b', r'<\1 data-gap-card="%s"' % c['after'], h, count=1)
                s = s[:end] + '\n' + h + '\n' + s[end:]
                n_cards += 1
            pages[p] = s
            hd = re.search(r'<h[2-6]\b[^>]*>(.*?)</h[2-6]>', h, re.S)
            if not hd: hd = re.search(r'<(?:b|strong)\b[^>]*>(.*?)</(?:b|strong)>', h, re.S)
            name = plain(hd.group(1))[:90] if hd else c['id']
            for q in c.get('covers', []):
                prec[q] = [c['page'] + '#' + c['id'], name, 'section', 'helper']; n_cov += 1
        for q, tgt in d.get('pointers', {}).items():
            path, _, i = tgt.partition('#')
            fp = os.path.join(REPO, path)
            s = pages.get(fp) or (open(fp, encoding='utf-8').read() if os.path.exists(fp) else '')
            m = re.search(r'<(\w+)\b[^>]*\sid="%s"[^>]*>(.{0,600})' % re.escape(i), s, re.S) if i else None
            if not m: problems.append((f, q, 'pointer target missing: ' + tgt)); continue
            hd = re.search(r'<h[1-6]\b[^>]*>(.*?)</h[1-6]>', m.group(2), re.S)
            prec[q] = [tgt, plain(hd.group(1))[:90] if hd else plain(m.group(2))[:60], 'section', 'helper']; n_ptr += 1
        disputes += d.get('disputes', []); skips += d.get('skip', [])
    print('cards inserted', n_cards, '· questions covered', n_cov, '· pointers', n_ptr,
          '· disputes', len(disputes), '· skips', len(skips), '· problems', len(problems))
    for pr in problems: print('  PROBLEM', *pr)
    if dry: return
    for p, s in pages.items(): open(p, 'w', encoding='utf-8').write(s)
    json.dump(prec, open(prec_path, 'w'), indent=0, ensure_ascii=False, sort_keys=True)
    json.dump(disputes, open(os.path.join(HERE, 'disputes.json'), 'w'), indent=1)
    json.dump(skips, open(os.path.join(HERE, 'skips.json'), 'w'), indent=1)


if __name__ == '__main__':
    main()
