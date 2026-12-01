#!/usr/bin/env python3
"""Make every link in the NUR Lecture Library say whether it is a recorded file or a link.

Caroline, 1 Dec: "on all these sheets i need to differentiate whether or not it is a recorded file or a link".
Every recording used to read "▶ Watch" whether it opened her own video in Drive or someone's YouTube page.
This rewrites the label of each =HYPERLINK in the Recording / Link / Open / Other link columns:

    Drive video                  📁 Recorded file
    Drive audio ("Listen")       📁 Recorded audio
    YouTube video / playlist     🔗 YouTube link / 🔗 YouTube playlist
    Spotify episode / show / pl  🔗 Spotify link / 🔗 Spotify show / 🔗 Spotify playlist
    a Study Hub page             🔗 Study Hub page (🔗 Playlist page for the VLC playlist pages)
    anything else on the web     🔗 Web link

Documents (Open PDF / Open Word / Open JPG / 📄 Open) are left alone. Targets never change, only labels.
Run it before tools/fit-workbook.py (fit last), on every workbook build:

    python3 tools/label-file-or-link.py IN.xlsx OUT.xlsx
"""
import re
import sys
from urllib.parse import urlparse

import openpyxl

COLS = ('Recording', 'Link', 'Open', 'Other link')
DOC = re.compile(r'(pdf|word|jpg|png|doc|slides?|powerpoint)\b|📄', re.I)
HL = re.compile(r'^=HYPERLINK\((.*),\s*"((?:[^"]|"")*)"\)\s*$', re.S)


def label_for(url, old):
    u = urlparse(url)
    host, path = u.netloc.lower(), u.path
    audio = 'listen' in old.lower() or '🎧' in old or re.search(r'\.(mp3|m4a|wav|ogg)$', path, re.I)
    if host.endswith('drive.google.com') or host == 'docs.google.com':
        if DOC.search(old) or '/folders/' in path:
            return None
        if host == 'docs.google.com':
            return None
        return '📁 Recorded audio' if audio else '📁 Recorded file'
    if 'youtube.com' in host or host == 'youtu.be':
        return '🔗 YouTube playlist' if '/playlist' in path else '🔗 YouTube link'
    if 'spotify.com' in host:
        for k in ('show', 'playlist'):
            if '/%s/' % k in path:
                return '🔗 Spotify %s' % k
        return '🔗 Spotify link'
    if 'github.io' in host:
        return '🔗 Playlist page' if 'playlist' in path.lower() else '🔗 Study Hub page'
    if host:
        return '🔗 MP3 link' if audio and re.search(r'\.mp3$', path, re.I) else '🔗 Web link'
    return None


def main(src, dst):
    wb = openpyxl.load_workbook(src)
    n = 0
    seen = {}
    for ws in wb:
        if ws.title in ('START HERE', 'Sort me'):
            continue
        head = {str(c.value).strip(): c.column for c in ws[5] if c.value}
        for name in COLS:
            ci = head.get(name)
            if not ci:
                continue
            for r in range(6, ws.max_row + 1):
                c = ws.cell(r, ci)
                v = c.value
                if not isinstance(v, str):
                    continue
                m = HL.match(v)
                if not m:
                    continue
                url = ''.join(re.findall(r'"((?:[^"]|"")*)"', m.group(1))).replace('""', '"')
                old = m.group(2)
                new = label_for(url, old)
                if not new or new == old:
                    continue
                c.value = v[:m.start(2)] + new.replace('"', '""') + v[m.end(2):]
                n += 1
                seen[new] = seen.get(new, 0) + 1
    wb.save(dst)
    print('relabelled', n, dict(sorted(seen.items(), key=lambda x: -x[1])))


if __name__ == '__main__':
    main(*sys.argv[1:3])
