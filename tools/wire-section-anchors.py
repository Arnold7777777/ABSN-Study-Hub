#!/usr/bin/env python3
"""Give every block of teaching on the guide pages an anchor, so a quiz pointer can land on it.

Caroline, 3 Dec: "make sure the questions precisely point to the specific teaching in their
where it's taught". The quiz's "Where this is taught" link can only be as precise as the page
lets it be, and the NG pages carried five or six ids each (back bars, nav) against 15-30 cards
and headings - so 5,900 pointers opened the top of a long page.

This adds a stable id to every <div class="card ...">, <figure> and <h2>/<h3>/<h4> that has
none, on the hand-written guide pages only:
  NG-*.html in the topic folders, non-stub root NG-*.html, pediatric-visuals/, visual-mnemonics/
It never touches an element that already has an id, anything inside <script>/<style>/comments,
course pages or generated pages. On the module pages (nur234-m*, nur235-m*, nur258-module-*) it anchors
only the hand-written study boxes (div.mcard: High-yield, exam-prep recording, ATI ...; div.vcard teaching
boxes), never a slot. The id is a slug of the block's heading (else its
first bold phrase, else its first words; figures: fig-<image stem>), unique on the page, so a
re-run changes nothing. It also adds <style id="sec-anchors">[id]{scroll-margin-top:80px}</style>
so the target is not hidden under the sticky bar.

    python3 tools/wire-section-anchors.py           # write
    python3 tools/wire-section-anchors.py --check   # exit 1 if any page still has an unanchored block
    python3 tools/wire-section-anchors.py --list    # pages and how many anchors each would get
"""
import glob, html, os, re, sys, unicodedata

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDERS = ('cardio', 'core', 'endo', 'essentials', 'gi', 'mh', 'more', 'musc', 'neuro', 'peds',
           'pharm', 'renal', 'resp', 'skin')
STYLE = '<style id="sec-anchors">[id]{scroll-margin-top:80px}</style>'
MASK = re.compile(r'<script\b.*?</script>|<style\b.*?</style>|<!--.*?-->|<template\b.*?</template>', re.S | re.I)
OPEN = re.compile(r'<(div|figure|h2|h3|h4)\b([^>]*)>', re.I)
HAS_ID = re.compile(r'\sid\s*=\s*["\']', re.I)
NOTES = re.compile(r'\sdata-slot="(?:notes|course)"', re.I)   # no tool matches these two slot openers
MCARD = re.compile(r'\sclass\s*=\s*"(?:[^"]*\s)?[mv]card(?:\s[^"]*)?"', re.I)   # mcard study boxes, vcard teaching boxes
CARD = re.compile(r'\sclass\s*=\s*"(?:[^"]*\s)?card(?:\s[^"]*)?"', re.I)


def pages():
    out = []
    for d in FOLDERS:
        out += glob.glob(os.path.join(ROOT, d, 'NG-*.html'))
    for p in glob.glob(os.path.join(ROOT, 'NG-*.html')):
        s = open(p, encoding='utf-8').read()
        if len(s) < 6000 and re.search(r'http-equiv="refresh"|location\.replace', s, re.I):
            continue                      # redirect stub
        out.append(p)
    out += glob.glob(os.path.join(ROOT, 'pediatric-visuals', '*.html'))
    out += glob.glob(os.path.join(ROOT, 'visual-mnemonics', '*.html'))
    return sorted(out) + module_pages()


def module_pages():
    # module pages: only their hand-written study boxes (div.mcard: High-yield, From the exam-prep
    # recording, ATI ...). Their generated slots and wired blocks are left exactly as the tools wrote them.
    return sorted(glob.glob(os.path.join(ROOT, 'nur234-m[0-9]*.html')) + glob.glob(os.path.join(ROOT, 'nur235-m[0-9]*.html'))
                  + glob.glob(os.path.join(ROOT, 'nur258-module-[0-9]*.html')))


def plain(t):
    t = re.sub(r'<[^>]+>', ' ', t)
    return re.sub(r'\s+', ' ', html.unescape(t)).strip()


def slug(t, n=6):
    t = unicodedata.normalize('NFKD', plain(t)).encode('ascii', 'ignore').decode().lower()
    words = re.findall(r'[a-z0-9]+', t)
    s = '-'.join(words[:n])[:48].strip('-')
    return s


def masked_spans(s):
    return [(m.start(), m.end()) for m in MASK.finditer(s)]


def inside(pos, spans):
    for a, b in spans:
        if a <= pos < b:
            return True
        if a > pos:
            return False
    return False


def name_for(s, m):
    tag = m.group(1).lower()
    after = s[m.end():m.end() + 2500]
    if tag in ('h2', 'h3', 'h4'):
        end = re.search(r'</%s>' % tag, after, re.I)
        return slug(after[:end.start()] if end else after[:120])
    if tag == 'figure':
        close = after.find('</figure>')
        body = after[:close if close > 0 else 1500]
        img = re.search(r'<img\b[^>]*\ssrc="([^"]+)"', body)
        if img:
            stem = re.sub(r'\.[a-z0-9]+$', '', os.path.basename(img.group(1)))
            return 'fig-' + slug(stem.replace('_', ' '), 8)
        cap = re.search(r'<figcaption\b[^>]*>(.*?)</figcaption>', body, re.S)
        return 'fig-' + slug(cap.group(1) if cap else body[:200])
    # a card: its first heading, else its first bold phrase, else its first words
    nxt = re.search(r'<div\b[^>]*\sclass\s*=\s*"(?:[^"]*\s)?card[\s"]', after)
    body = after[:nxt.start()] if nxt else after
    h = re.search(r'<h[2-5]\b[^>]*>(.*?)</h[2-5]>', body, re.S)
    if h and slug(h.group(1)):
        return slug(h.group(1))
    b = re.search(r'<(?:b|strong)\b[^>]*>(.*?)</(?:b|strong)>', body, re.S)
    if b and len(slug(b.group(1))) >= 4:
        return slug(b.group(1))
    return slug(body[:400]) or 'card'


def wire(path, write):
    s = open(path, encoding='utf-8').read()
    spans = masked_spans(s)
    taken = set(re.findall(r'\sid\s*=\s*"([^"]+)"', MASK.sub('', s)))
    opens = [m for m in OPEN.finditer(s) if not inside(m.start(), spans)]
    # openers that carry (or will carry) an anchor: existing ids on block elements, then new cards/figures
    anchored = [m.end() for m in re.finditer(r'<(?:div|section|figure|article|li)\b[^>]*\sid\s*=\s*"[^"]+"[^>]*>', s, re.I)
                if not inside(m.start(), spans)]
    edits = []

    def give(m):
        base = name_for(s, m) or m.group(1).lower()
        if base[0].isdigit():
            base = 's-' + base
        new, i = base, 2
        while new in taken:
            new, i = '%s-%d' % (base, i), i + 1
        taken.add(new)
        edits.append((m.start() + 1 + len(m.group(1)), ' id="%s"' % new))

    modpage = path in MODS
    for m in opens:                       # pass 1: cards and figures (module pages: study boxes only)
        tag, attrs = m.group(1).lower(), m.group(2)
        if modpage:
            if tag != 'div' or HAS_ID.search(attrs) or not (MCARD.search(attrs) or NOTES.search(attrs)):
                continue
            give(m)
            continue
        if HAS_ID.search(attrs) or tag in ('h2', 'h3', 'h4') or (tag == 'div' and not CARD.search(attrs)):
            continue
        give(m)
        anchored.append(m.end())
    anchored.sort()
    for m in ([] if modpage else opens):  # pass 2: headings not already covered by the block around them
        tag, attrs = m.group(1).lower(), m.group(2)
        if tag not in ('h2', 'h3', 'h4') or HAS_ID.search(attrs):
            continue
        prev = [e for e in anchored if e <= m.start()]
        if prev:
            between = s[prev[-1]:m.start()]
            if len(between) < 400 and not re.search(r'</(?:div|section|figure|article|li)>|<h[1-6]\b', between, re.I):
                continue
        give(m)
    edits.sort()
    need_style = 'id="sec-anchors"' not in s and bool(edits or re.search(r'\sid="', s))
    if write and (edits or need_style):
        for pos, ins in reversed(edits):
            s = s[:pos] + ins + s[pos:]
        if need_style and '</head>' in s:
            s = s.replace('</head>', STYLE + '\n</head>', 1)
        open(path, 'w', encoding='utf-8').write(s)
    return len(edits), need_style


MODS = set(module_pages())


def main():
    check, lst = '--check' in sys.argv, '--list' in sys.argv
    total = changed = 0
    for p in pages():
        n, st = wire(p, write=not (check or lst))
        if n or st:
            changed += 1
            total += n
            if lst:
                print('%4d  %s%s' % (n, os.path.relpath(p, ROOT), '  +style' if st else ''))
    verb = 'would add' if (check or lst) else 'added'
    print('%s %d anchors on %d pages (of %d guide pages)' % (verb, total, changed, len(pages())))
    if check and changed:
        sys.exit(1)


if __name__ == '__main__':
    main()
