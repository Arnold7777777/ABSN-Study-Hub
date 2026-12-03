#!/usr/bin/env python3
"""Put each memory tip's own drawing back beside it.

Caroline, 3 Dec: "put the picture with the memory tip". Codex's graphics resend of 24 Oct (commit a2382800)
replaced 1,466 old drawn diagrams with 263 new pictures - mostly ONE topic picture per NG page - and the cards
whose drawing went kept only a heading and a 🧠 memory tip ("The four tracings you must recognize" with no
tracings). Asked which picture, she chose "its own original": the exact drawing the tip was written for, back in
its card. The new topic pictures stay where they are.

For every card on a guide page that holds only a heading plus note blocks (.mn / .tip / .note), this finds the same
card in the page as it stood before a2382800 (or before eb2d2aa8, the 23 Oct shock/neuro redesigns) - by heading text, else by the memory tip's text - and puts back what
sat between the heading and the tip: the inline <svg> (and any caption line with it). absn-diagrams.js, loaded on
every one of these pages, gives each wide drawing its own sideways-scrolling box sized so the smallest label is
>= 12px, so nothing else is needed for the phone. Restored blocks are wrapped in <div data-tip-drawing>, so a re-run
skips them. SVG ids that would collide with ids already on the page are suffixed inside that drawing only.

A tip with no recoverable drawing is moved under the page's new topic picture ("🧠 Memory tips") and its empty card is
deleted - after any quiz pointer aimed at the card is moved to the picture.

    python3 tools/restore-tip-drawings.py            # write
    python3 tools/restore-tip-drawings.py --check    # exit 1 if a card still has a tip and no drawing
    python3 tools/restore-tip-drawings.py --list     # what would happen to each card
"""
import glob, html, json, os, re, subprocess, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
BEFORE = ('a2382800~1', 'eb2d2aa8~1')   # Codex's graphics resend (24 Oct), the shock/neuro redesigns (23 Oct)
NOTE = re.compile(r'<div class="(?:mn|tip|note|trap)"[^>]*>', re.I)
CARD = re.compile(r'<div id="([^"]+)" class="(?:card|mcard|vcard)\b[^"]*"[^>]*>', re.I)
HEAD = re.compile(r'<(h[2-5])\b[^>]*>(.*?)</\1>', re.S | re.I)
MARK = 'data-tip-drawing'


def norm(t):
    t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
    t = unicodedata.normalize('NFKD', t).encode('ascii', 'ignore').decode().lower()
    return ' '.join(re.findall(r'[a-z0-9]+', t))


def element_end(s, start, tag='div'):
    depth = 0
    for m in re.compile(r'<(/?)%s\b[^>]*>' % tag, re.I).finditer(s, start):
        if m.group(0).endswith('/>'):
            continue
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return m.end()
    return None


def thin_cards(s):
    """(start, end, id, heading match, list of note blocks) for cards holding only a heading and notes"""
    out = []
    for m in CARD.finditer(s):
        end = element_end(s, m.start())
        if not end:
            continue
        inner = s[m.end():end - len('</div>')]
        if MARK in inner:
            continue
        h = HEAD.search(inner)
        if not h or inner[:h.start()].strip():
            continue
        rest = inner[h.end():]
        notes, pos = [], 0
        for n in NOTE.finditer(rest):
            if rest[pos:n.start()].strip():
                break
            ne = element_end(rest, n.start())
            notes.append(rest[n.start():ne])
            pos = ne
        else:
            if notes and not rest[pos:].strip():
                out.append((m.start(), end, m.group(1), h, notes))
    return out


def old_pages(path, cache={}):
    if path not in cache:
        cache[path] = []
        for rev in BEFORE:
            r = subprocess.run(['git', 'show', '%s:%s' % (rev, path)], capture_output=True, text=True)
            if r.returncode == 0:
                cache[path].append(r.stdout)
    return cache[path]


def find_old_block(old, head_text, note_html):
    """the old block between the matching card's heading and its tip, or None"""
    want_h, want_n = norm(head_text), norm(note_html)[:120]
    cands = []
    for h in HEAD.finditer(old):
        if norm(h.group(2)) == want_h:
            cands.append(h)
    if not cands:   # renamed heading ("All Pigs Eat Too Much" -> "All People Enjoy Time Magazine"): first 4 words
        lead = ' '.join(want_h.split()[:4])
        cands = [h for h in HEAD.finditer(old) if len(lead) > 12 and norm(h.group(2)).startswith(lead)]
    if not cands and want_n:
        for n in NOTE.finditer(old):
            ne = element_end(old, n.start())
            if norm(old[n.start():ne])[:120] == want_n:
                hs = [h for h in HEAD.finditer(old, max(0, n.start() - 40000), n.start())]
                if hs:
                    cands.append(hs[-1])
    for h in cands:
        nxt = NOTE.search(old, h.end())
        close = old.find('</div>', h.end())
        block_end = nxt.start() if nxt else close
        # the block must stay inside this card: no other card opens before it
        if re.search(r'<div[^>]*class="(?:card|mcard|vcard)\b', old[h.end():block_end]):
            continue
        block = old[h.end():block_end].strip()
        if '<svg' in block or '<img' in block:
            return block
    return None


def dedupe_ids(block, taken):
    ids = re.findall(r'\sid="([^"]+)"', block)
    for i in ids:
        if i in taken:
            new = i + '-tip'
            n = 2
            while new in taken:
                new = '%s-tip%d' % (i, n); n += 1
            block = re.sub(r'(\sid=")%s(")' % re.escape(i), r'\g<1>%s\2' % new, block)
            block = block.replace('url(#%s)' % i, 'url(#%s)' % new).replace('"#%s"' % i, '"#%s"' % new)
        taken.add(i)
    return block


def topic_figure(s):
    m = re.search(r'<figure\b[^>]*(?:data-new-diagram=|class="[^"]*replacement-graphic)[^>]*>', s) or \
        re.search(r'<figure\b[^>]*>(?:(?!</figure>).)*?illustrated-library-\d+/topic-diagrams--', s, re.S)
    if not m:
        return None
    start = m.start()
    end = s.find('</figure>', start) + len('</figure>')
    return start, end


def pages():
    from importlib.util import spec_from_file_location, module_from_spec
    sp = spec_from_file_location('w', os.path.join(ROOT, 'tools/wire-section-anchors.py'))
    w = module_from_spec(sp); sp.loader.exec_module(w)
    return [os.path.relpath(p, ROOT) for p in w.pages()]


def main():
    check, lst = '--check' in sys.argv, '--list' in sys.argv
    write = not (check or lst)
    prec_path = 'tools/quiz-pointer-precise.json'
    prec = json.load(open(prec_path, encoding='utf-8'))
    restored = moved = left = 0
    prec_changed = False
    for path in pages():
        s = open(path, encoding='utf-8').read()
        cards = thin_cards(s)
        if not cards:
            continue
        olds = old_pages(path)
        taken = set(re.findall(r'\sid="([^"]+)"', s))
        edits, tips_to_move = [], []
        for start, end, cid, h, notes in cards:
            block = None
            for old in olds:
                block = find_old_block(old, h.group(2), notes[0])
                if block:
                    break
            if block:
                # the site's heart-point mnemonic is "All People Enjoy Time Magazine" (Caroline, 29 Oct)
                block = re.sub(r'All Pigs Eat Too Much|APE To Man|Ape To Man', 'All People Enjoy Time Magazine', block)
                block = dedupe_ids(block, taken)
                ins = '\n      <div %s>\n      %s\n      </div>' % (MARK, block)
                pos = s.index(h.group(0), start) + len(h.group(0))
                edits.append((pos, pos, ins)); restored += 1
                if lst: print('restore  %s#%s' % (path, cid))
            else:
                tips_to_move.append((start, end, cid, h, notes))
        fig = topic_figure(s) if tips_to_move else None
        if tips_to_move and fig:
            fid = re.search(r'\sid="([^"]+)"', s[fig[0]:fig[0] + 400])
            items = ''.join('\n        <div class="mn" style="margin-top:10px"><b>%s</b><br>%s</div>' %
                            (re.sub(r'<[^>]+>', '', h.group(2)).strip(),
                             re.sub(r'^<div class="(?:mn|tip|note)"[^>]*>|</div>$', '', n.strip()))
                            for _, _, _, h, ns in tips_to_move for n in ns)
            box = '\n      <div %s="moved" class="tip-moved">%s\n      </div>' % (MARK, items)
            edits.append((fig[1], fig[1], box))
            for start, end, cid, h, notes in tips_to_move:
                edits.append((start, end, ''))
                moved += 1
                target = '%s#%s' % (path, fid.group(1)) if fid else None
                for q, v in prec.items():
                    if v[0] == '%s#%s' % (path, cid):
                        prec[q] = [target, v[1], v[2], v[3]] if target else ['', '', '', 'none']
                        prec_changed = True
                if lst: print('move tip %s#%s -> under the topic picture' % (path, cid))
        else:
            for _, _, cid, _, _ in tips_to_move:
                left += 1
                if lst: print('LEFT     %s#%s (no old drawing, no topic picture)' % (path, cid))
        if write and edits:
            for a, b, ins in sorted(edits, key=lambda e: (e[0], e[1]), reverse=True):
                s = s[:a] + ins + s[b:]
            open(path, 'w', encoding='utf-8').write(s)
    if write and prec_changed:
        json.dump(prec, open(prec_path, 'w', encoding='utf-8'), indent=0, ensure_ascii=False, sort_keys=True)
    verb = 'would ' if not write else ''
    print('%srestore %d drawings · %smove %d tips under the topic picture · %d left as they are' %
          (verb, restored, verb, moved, left))
    if check and (restored or moved):
        sys.exit(1)


if __name__ == '__main__':
    main()
