#!/usr/bin/env python3
"""Wire Drive-hosted topic clips into a module page and the lecture library.

    python3 tools/wire-module-videos.py
    python3 tools/wire-module-videos.py --check   # exit 1 if anything is unwired

The sibling of tools/wire-module-decks.py, for recordings instead of slides.

These are Drive recordings, so they follow what the rest of the site already
does with a recording: a .rec card that opens it in Drive. They are NOT
embedded. Every one of the ~2,500 Drive recording links here is a link-out;
the only /preview iframes on the site are the podcast players, and an iframe
could not be tested from the build environment anyway - drive.google.com is
refused by its egress proxy.

The clips go in their own .recs strip inside the module's existing lectures
slot rather than being mixed into the day-by-day list, because they are one
lecture cut by topic, not six more lectures.

Counts are always derived by counting the cards actually present. Hand-typed
counts on this site have been wrong more than once.
"""
import glob
from html import escape
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
CHECK = '--check' in sys.argv
REG = 'tools/module-videos.json'
LIB = 'lectures.html'


def cards(g):
    """The clip cards, in registry order."""
    out = []
    for c in g['clips']:
        kind = c.get('media_kind') or ('audio' if re.search(r'\.(m4a|mp3|wav|ogg)$', c['file'], re.I) else 'video')
        label = 'Listen' if kind == 'audio' else 'Watch'
        transcript = c.get('transcript', '')
        extra = ' data-transcript="%s"' % escape(transcript, quote=True) if transcript else ''
        url = c.get('url') or f"https://drive.google.com/file/d/{c['id']}/view"
        card = (
            '<a class="rec" href="%s" '
            'target="_blank" rel="noopener" title="%s"%s>'
            '<span class="pl" aria-hidden="true">&#9654;&#65039;</span>'
            '<span class="rt">%s &middot; %s<span class="rl">%s</span></span></a>'
            % (escape(url, quote=True), c['file'], extra, label, c['title'], c['len']))
        if transcript:
            card = ('<span class="rec-with-transcript" style="display:grid;gap:.25rem">' + card
                    + '<a class="recording-transcript" style="display:inline-flex;align-items:center;min-height:44px" '
                    + f'href="{escape(transcript, quote=True)}">Read timestamped transcript</a></span>')
        out.append(card)
    return ''.join(out)


def strip(g, lede=True):
    """The group's own .recs strip, marked so a re-run replaces it in place."""
    p = ('<p class="vgl">%s</p>' % g['lede']) if lede else ''
    anchor = ' id="%s"' % escape(g['group'], quote=True) if g.get('link_target') else ''
    return ('%s<div class="recs" data-vidgroup="%s"%s>%s</div>'
            % (p, g['group'], anchor, cards(g)))


def span(s, g):
    """Existing strip for this group, or None. Bounded by its own closing tag."""
    m = re.search(r'(?:<p class="vgl">[^<]*</p>)?<div class="recs" '
                  r'data-vidgroup="%s"(?: id="[^"]+")?>.*?</div>' % re.escape(g['group']), s, re.S)
    return m

WK = re.compile(r'<div(?=[^>]*\bclass="wk)[^>]*>')


def wk_start(s, k):
    """Opening tag of the week block containing offset k.  The tag may carry
    data-exam before class, so a literal '<div class="wk' misses it."""
    # no endpos: the tag containing k runs past k and must still match
    return max(m.start() for m in WK.finditer(s) if m.start() < k)


def wk_end(s, k):
    """Where that block ends: the next week block or the course's </section>."""
    ends = [x for x in (WK.search(s, k), re.compile('</section>').search(s, k)) if x]
    return min(x.start() for x in ends) if ends else len(s)


def recount(s, start, end, pat, fmt):
    """Rewrite a count from the cards actually present between start and end."""
    n = s.count('class="rec"', start, end)
    m = re.search(pat, s[start:end])
    if not m:
        return s, n
    cur = m.group(1)
    if cur == str(n):
        return s, n
    at = start + m.start()
    return s[:at] + fmt % n + s[at + len(m.group(0)):], n


def wire_page(g):
    """Into the module page's lectures slot, just before 'All … recordings ->'."""
    f = g['page']
    s = old = open(f).read()
    i = s.find('<div class="slot filled" data-slot="lectures">')
    if i < 0:
        sys.exit('%s: no lectures slot to wire into' % f)
    end = s.index('</div>', s.index('class="lecall"', i)) + 6
    m = span(s[i:end], g)
    block = strip(g)
    if m:
        s = s[:i + m.start()] + block + s[i + m.end():]
    else:
        at = i + s[i:end].index('<a class="lecall"')
        s = s[:at] + block + s[at:]
    end = s.index('</div>', s.index('class="lecall"', i)) + 6
    s, n = recount(s, i, end, r'<span class="cnt">(\d+)</span>',
                   '<span class="cnt">%d</span>')
    if s != old and not CHECK:
        open(f, 'w').write(s)
    return f, n, (s != old)


def wire_library(g):
    """Into lectures.html, inside this module's week block."""
    s = old = open(LIB).read()
    k = s.find('id="%s"' % g['week'])
    if k < 0:
        sys.exit('%s: no week block id="%s"' % (LIB, g['week']))
    i = wk_start(s, k)
    end = wk_end(s, k)
    m = span(s[i:end], g)
    block = strip(g, lede=False)
    if m:
        s = s[:i + m.start()] + block + s[i + m.end():]
    else:
        # after the existing .recs closes, before the week block's own </div>
        at = i + s[i:end].rindex('</div>')
        s = s[:at] + block + s[at:]
    end = wk_end(s, k)
    s, n = recount(s, i, end, r'(?<=</span>)(\d+) recordings', '%d recordings')
    if s != old and not CHECK:
        open(LIB, 'w').write(s)
    return n, (s != old)


def recount_all():
    """Recount every week block in lectures.html and every module page's
    lectures slot from the cards present, not just the wired groups.  The
    hand-added Simmons rows drifted both M4 and M5 by one on 4 Oct."""
    fixed = 0
    s = old = open(LIB).read()
    for m in list(WK.finditer(s)):
        i = m.start()
        end = wk_end(s, m.end())
        s, _ = recount(s, i, end, r'(?<=</span>)(\d+) recordings', '%d recordings')
    if s != old:
        fixed += 1
        if not CHECK:
            open(LIB, 'w').write(s)
    for f in sorted(glob.glob('nur*-module-*.html')) + sorted(glob.glob('nur23[45]-m*.html')):
        s = old = open(f).read()
        i = s.find('<div class="slot filled" data-slot="lectures">')
        if i < 0:
            continue
        k = s.find('class="lecall"', i)
        if k < 0:
            continue
        end = s.index('</div>', k) + 6
        s, _ = recount(s, i, end, r'<span class="cnt">(\d+)</span>',
                       '<span class="cnt">%d</span>')
        if s != old:
            fixed += 1
            if not CHECK:
                open(f, 'w').write(s)
    return fixed


def main():
    groups = json.load(open(REG))
    pending = 0
    for g in groups:
        relocated = False
        for f in [g.get('previous_page'), LIB if g.get('previous_week') else None]:
            if not f:
                continue
            s = old = open(f).read()
            i, end = 0, len(s)
            if f == LIB:
                k = s.index('id="%s"' % g['previous_week'])
                i, end = wk_start(s, k), wk_end(s, k)
            m = span(s[i:end], g)
            if m:
                s = s[:i + m.start()] + s[i + m.end():]
                relocated = True
                if not CHECK:
                    open(f, 'w').write(s)
        f, n, page_changed = wire_page(g) if g.get('page') else (g['week'], 0, False)
        for related in g.get('related_pages', []):
            _, _, related_changed = wire_page(dict(g, page=related))
            page_changed = page_changed or related_changed
        libn, lib_changed = wire_library(g)
        changed = page_changed or lib_changed or relocated
        pending += 1 if changed else 0
        print('%-46s %-11s page %2d / library %2d'
              % (f, 'unwired' if (CHECK and changed) else
                    ('wired' if changed else 'ok'), n, libn))
    stale = recount_all()
    if CHECK:
        print('%d group(s) unwired, %d file(s) with a stale count' % (pending, stale))
        return 1 if (pending or stale) else 0
    if stale:
        print('%d file(s) recounted' % stale)
    print('%d group(s), %d clip(s)' % (len(groups), sum(len(g['clips']) for g in groups)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
