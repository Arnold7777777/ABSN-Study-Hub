"""Use verified normal-speed, loudness-matched Drive copies in VLC playlists."""

import argparse
from html import unescape
import json
from pathlib import Path
import re
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parents[1]
EDITS = ROOT / 'tools' / 'vlc-recording-edits.json'


def load():
    return json.loads(EDITS.read_text(encoding='utf-8'))


def drive_id(url):
    parts = urlsplit(unescape(url))
    if parts.hostname not in {'drive.google.com', 'drive.usercontent.google.com'}:
        return None
    match = re.match(r'/file/d/([^/]+)', parts.path)
    return match[1] if match else parse_qs(parts.query).get('id', [None])[0]


def remap_time(value, edit):
    seconds = float(value)
    removed = sum(max(0, min(end, seconds) - start) for start, end in edit['cuts'])
    return round(max(0, seconds - removed) * edit['scale'], 3)


def adjusted_duration(edit, start=0, stop=None):
    end = remap_time(stop, edit) if stop is not None else edit['seconds']
    return max(0, end - remap_time(start, edit))


def chapter_title(title):
    return title.replace('(starts at 43:00 of the Osmosis compilation)', '(shock chapter)')


def segment_times(text):
    start = re.search(r'start-time=([\d.]+)', text)
    stop = re.search(r'stop-time=([\d.]+)', text)
    return (start[1] if start else 0, stop[1] if stop else None)


def adjusted_row(row, edits):
    edit = edits.get(row.get('id'))
    if not edit:
        return row
    out = {**row, 'id': edit['id'], 'rate': 1.0, 'title': chapter_title(row['title']),
           'seconds': adjusted_duration(edit, row.get('start', 0), row.get('stop'))}
    for key in ('start', 'stop'):
        if key in out:
            out[key] = remap_time(out[key], edit)
    return out


def static_m3u(text, edits):
    def replace(match):
        meta, location = match.groups()
        identifier = drive_id(location)
        if identifier not in edits:
            return match[0]
        edit = edits[identifier]
        length = round(adjusted_duration(edit, *segment_times(meta)))
        meta = re.sub(r'(?m)^#EXTINF:-?\d+', '#EXTINF:'+str(length), chapter_title(meta), count=1)
        has_rate = re.search(r'(?m)^#EXTVLCOPT:rate=[^\n]+', meta)
        if has_rate:
            meta = re.sub(r'(?m)^#EXTVLCOPT:rate=[^\n]+', '#EXTVLCOPT:rate=1.0', meta)
        else:
            meta += '#EXTVLCOPT:rate=1.0\n'
        meta = re.sub(r'((?:start|stop)-time=)([\d.]+)', lambda m: m[1]+str(remap_time(m[2], edit)), meta)
        return meta + location.replace(identifier, edit['id'])

    return re.sub(r'(?m)(^#EXTINF:[^\n]*\n(?:#[^\n]*\n)*)([^#\n][^\n]*)', replace, text)


def static_xspf(text, edits):
    def replace(match):
        track = match[0]
        location = re.search(r'<location>([^<]+)</location>', track)
        identifier = drive_id(location[1]) if location else None
        if identifier not in edits:
            return track
        edit = edits[identifier]
        track = track.replace(location[1], location[1].replace(identifier, edit['id']), 1)
        length = round(adjusted_duration(edit, *segment_times(track))*1000)
        duration = f'<duration>{length}</duration>'
        track = chapter_title(track)
        if '<duration>' in track:
            track = re.sub(r'<duration>[^<]*</duration>', duration, track, count=1)
        else:
            track = track.replace('</title>', '</title>\n      '+duration, 1)
        track = re.sub(r'>rate=[^<]+</', '>rate=1.0</', track)
        return re.sub(r'((?:start|stop)-time=)([\d.]+)', lambda m: m[1]+str(remap_time(m[2], edit)), track)

    return re.sub(r'<track\b[^>]*>.*?</track>', replace, text, flags=re.S)


def playback_url(url, edits):
    identifier = drive_id(url)
    if identifier not in edits:
        return url
    edit = edits[identifier]
    url = url.replace(identifier, edit['id'])
    return re.sub(r'(#t=)([\d.]+)$', lambda m: m[1]+str(remap_time(m[2], edit)), url)


def static_page(text, edits):
    def replace_button(match):
        tag = match[0]
        source = re.search(r'data-media="([^"]+)"', tag)
        if source is None or drive_id(source[1]) not in edits:
            return tag
        edit = edits[drive_id(source[1])]
        start = re.search(r'#t=([\d.]+)$', source[1])
        duration = round(adjusted_duration(edit, start[1] if start else 0))
        title = f'<time>{duration//60}:{duration%60:02}</time>'
        tag = re.sub(r'(data-(?:media|drive)=")([^"]+)(")',
                     lambda m: m[1]+playback_url(m[2], edits)+m[3], tag)
        tag = re.sub(r'<time>[^<]*</time>', '', tag)
        return chapter_title(tag).replace('</button>', title+'</button>', 1).replace(
            "Open timestamped transcript", "Transcript on the original timeline")

    text = re.sub(r'<button\b[^>]*\bdata-media="[^"]+"[^>]*>.*?</button>'
                  r'(?:\s*<a\b[^>]*>Open timestamped transcript</a>)?', replace_button, text, flags=re.S)
    text = re.sub(r'(data-(?:stream|copy)=")([^"]+)(")',
                  lambda m: m[1]+playback_url(m[2], edits)+m[3], text)

    def split(match):
        section = re.sub(r'(href=")(https://drive\.google\.com/file/d/[^"]+)(")',
                         lambda m: m[1]+playback_url(m[2], edits)+m[3], match[0])
        return section.replace(
            'Two videos were captured at 2×. The playlist requests 0.50× for those tracks to restore the original speaking pace. If VLC ignores the setting, select 0.50× for those two tracks.',
            'The two accelerated LSC recordings use restored copies at normal playback speed.')

    return re.sub(r'<section class="speaker-playlist".*?</section>', split, text, flags=re.S)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Check for stale published playlist entries')
    args = parser.parse_args()
    edits = load()
    stale = []
    unexpected_rates = []
    for file in sorted([*(ROOT/'playlists').iterdir(), *ROOT.glob('*playlist*.html')]):
        if file.suffix not in {'.m3u','.m3u8','.xspf','.html'}:
            continue
        old = file.read_text(encoding='utf-8')
        rewrite = {'.xspf': static_xspf, '.html': static_page}.get(file.suffix, static_m3u)
        new = rewrite(old, edits)
        if file.suffix != '.html':
            rates = re.findall(r'(?:#EXTVLCOPT:|<vlc:option>)rate=([0-9.]+)', new)
            if any(float(rate) != 1.0 for rate in rates):
                unexpected_rates.append(file.name)
        if new != old:
            stale.append(file.name)
            if not args.check:
                file.write_text(new, encoding='utf-8', newline='\n')
    print(f'{len(edits)} verified recording copies, {len(stale)} playlist files or pages {"need regeneration" if args.check else "updated"}.')
    if unexpected_rates:
        print('Nonstandard VLC playback rates:', ', '.join(unexpected_rates))
    return int(bool(unexpected_rates) or args.check and bool(stale))


if __name__ == '__main__':
    raise SystemExit(main())
