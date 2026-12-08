"""Read playback lengths from published playlists and verified recording metadata."""

from functools import lru_cache
from html import escape, unescape
import json
from pathlib import Path
import re
from urllib.parse import unquote, urljoin, urlsplit
from xml.etree import ElementTree

from lxml import html

from vlc_recording_edits import drive_id

ROOT = Path(__file__).resolve().parents[1]
SITE = 'https://arnold7777777.github.io/ABSN-Study-Hub/'
TIME_IN_TITLE = re.compile(r'\((\d{1,3}):([0-5]\d)\)\s*$|(?:video|case study|clinical judgment case), (\d{1,3}):([0-5]\d)[:\s]', re.I)


@lru_cache(maxsize=1)
def measured_recordings():
    return json.loads((ROOT / 'tools/playlist-track-runtimes.json').read_bytes())


def track_seconds(location, title, duration, options):
    start = float(options.get('start-time', 0))
    if 'stop-time' in options:
        return max(0, float(options['stop-time']) - start)
    if duration > 0:
        # Generated EXTINF and XSPF durations already account for excerpt boundaries.
        return duration
    full = measured_recordings().get(drive_id(location))
    if full is None and (match := TIME_IN_TITLE.search(title)):
        minutes, seconds = match.groups()[:2] if match[1] else match.groups()[2:]
        full = int(minutes) * 60 + int(seconds)
    return max(0, full - start) if full is not None else None


def m3u_tracks(path):
    duration, title, options = -1, '', {}
    for raw in path.read_text(encoding='utf-8-sig').splitlines():
        line = raw.strip()
        if line.startswith('#EXTINF:'):
            value, _, title = line[8:].partition(',')
            try:
                duration = float(value)
            except ValueError:
                duration = -1
        elif line.startswith('#EXTVLCOPT:'):
            name, _, value = line[11:].partition('=')
            if name in {'start-time', 'stop-time'} and re.fullmatch(r'\d+(?:\.\d+)?', value):
                options[name] = value
        elif line and not line.startswith('#'):
            yield track_seconds(line, title, duration, options)
            duration, title, options = -1, '', {}


def xspf_tracks(path):
    for track in ElementTree.parse(path).iterfind('.//{*}track'):
        yield track_seconds(track.findtext('{*}location', ''), track.findtext('{*}title', ''),
                            int(track.findtext('{*}duration', '0')) / 1000, {})


@lru_cache(maxsize=None)
def published_runtime(relative):
    path = ROOT / relative
    if not path.is_file():
        return None
    if path.suffix.lower() == '.xspf' and path.with_suffix('.m3u').is_file():
        path = path.with_suffix('.m3u')
    tracks = tuple(xspf_tracks(path) if path.suffix.lower() == '.xspf' else m3u_tracks(path))
    if not tracks:
        return None
    known = [value for value in tracks if value is not None]
    if not known:
        return 'Runtime unavailable'
    missing = len(tracks) - len(known)
    minutes = int(sum(known) // 60) if missing else int((sum(known) + 30) // 60)
    hours, minutes = divmod(minutes, 60)
    label = f'{hours} h {minutes:02d} min' if hours else (f'{minutes} min' if minutes else '<1 min')
    if missing:
        return f'{label} timed + {missing} untimed'
    return label


@lru_cache(maxsize=None)
def playlist_document(relative):
    return html.parse(str(ROOT / relative)) if (ROOT / relative).is_file() else None


def site_relative(url):
    absolute = urljoin(SITE, url)
    if not absolute.startswith(SITE):
        return None
    return unquote(urlsplit(absolute[len(SITE):]).path)


def playlist_runtime(url):
    relative = site_relative(url)
    if not relative:
        return None
    if Path(relative).suffix in {'.m3u', '.m3u8', '.xspf'}:
        return published_runtime(relative)
    if Path(relative).suffix != '.html' or 'playlist' not in relative:
        return None
    doc = playlist_document(relative)
    if doc is None:
        return None
    fragment = unquote(urlsplit(url).fragment)
    group = doc.xpath('//*[@id=$fragment]', fragment=fragment) if fragment else [doc]
    if not group:
        return None
    files = {}
    for href in group[0].xpath('.//a[@href]/@href'):
        local = site_relative(urljoin(urljoin(SITE, relative), href))
        if local and Path(local).suffix in {'.m3u', '.m3u8', '.xspf'}:
            stem = str(Path(local).with_suffix(''))
            if stem not in files or local.endswith(('.m3u', '.m3u8')):
                files[stem] = local
    if len(files) == 1:
        return published_runtime(next(iter(files.values())))
    primary = next((file for stem, file in files.items()
                    if Path(stem).name == f'{Path(relative).stem}-{fragment}'), None)
    if primary:
        return published_runtime(primary)
    return 'Varies by playlist' if len(files) > 1 or not fragment else None

def lecture_playlist_links(page):
    """Keep time next to the linked playlist in the existing library layout."""
    def label(match):
        tag, href, content = match.groups()
        if 'data-playlist-time' in content:
            return match[0]
        runtime = playlist_runtime(unescape(href))
        if not runtime or runtime == 'Varies by playlist':
            return match[0]
        return tag + content + f' <span data-playlist-time>· {escape(runtime)}</span></a>'

    return re.sub(r'(<a\b[^>]*?\bhref="([^"]+)"[^>]*>)([^<>]*)</a>', label, page)
