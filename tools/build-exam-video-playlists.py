from collections import OrderedDict
import html
import json
import re
import sys
from pathlib import Path
import subprocess
from urllib.parse import quote
from xml.sax.saxutils import escape

from playlist_runtime import measured_recordings, playlist_document, published_runtime, playlist_runtime
from combined_final_recaps import recap_list, recap_tracks
from vlc_recording_edits import adjusted_row, load

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / 'tools' / 'exam-video-playlists.json'
EPISODES = ROOT / 'tools' / 'spotify-episodes.json'
SITE = 'https://arnold7777777.github.io/ABSN-Study-Hub/'
CSS = 'assets/exam-video-playlists/player.css'
JS = 'assets/exam-video-playlists/player.js'
VLC_EDITS = load()

def write(path, data):
    with path.open('w',encoding='utf-8',newline='\n') as out:
        out.write(data.rstrip()+'\n')

def stream(file_id):
    return f'https://drive.usercontent.google.com/download?id={file_id}&export=download&confirm=t'

def view(file_id):
    return f'https://drive.google.com/file/d/{file_id}/view'

def e(text):
    return html.escape(str(text), quote=True)

def files(title, rows, base, online):
    m3u=['#EXTM3U', '#PLAYLIST:'+title]
    xspf=['<?xml version="1.0" encoding="utf-8"?>',
          '<playlist version="1" xmlns="http://xspf.org/ns/0/">',
          f'  <title>{escape(title)}</title>', '  <trackList>']
    for row in rows:
        if online:
            row = adjusted_row(row, VLC_EDITS)
        duration = round(row.get('seconds', 0))
        rate = row.get('rate', 1.0)
        path = row.get('url') or (stream(row['id']) if online else f'Media/{row["media"]}')
        options = [f'rate={rate}']
        for field in ('start', 'stop'):
            if row.get(field):
                options.append(f'{field}-time={row[field]}')
        m3u += [f'#EXTINF:{duration or -1},{row["title"]}']
        m3u += [f'#EXTVLCOPT:{option}' for option in options] + [path]
        xspf += ['    <track>',f'      <location>{escape(path if online else quote(path, safe="/"))}</location>',
                 f'      <title>{escape(row["title"])}</title>']
        if duration:
            xspf.append(f'      <duration>{round(row["seconds"] * 1000)}</duration>')
        xspf.append('      <extension application="http://www.videolan.org/vlc/playlist/0" xmlns:vlc="http://www.videolan.org/vlc/playlist/ns/0/">')
        xspf += [f'        <vlc:option>{option}</vlc:option>' for option in options]
        xspf += ['      </extension>', '    </track>']
    xspf += ['  </trackList>', '</playlist>']
    write(base.with_suffix('.m3u'),'\n'.join(m3u))
    write(base.with_suffix('.xspf'),'\n'.join(xspf))

def phone_buttons(m3u):
    """Caroline, 1 Dec: the playlists must open in VLC on Android and iPhone. A plain .m3u link only downloads
    on a phone (Android then hands it to Chrome's media viewer: broken icon, 0:00), so these name VLC itself:
    an Android intent with VLC's package, and VLC for iOS's x-callback stream URL. player.js moves the one for
    the phone in hand to the front."""
    url = SITE + m3u
    android = ('intent://' + url.split('://', 1)[1] + '#Intent;scheme=https;type=audio/x-mpegurl;'
               'package=org.videolan.vlc;S.browser_fallback_url=' + quote(url, safe='') + ';end')
    ios = 'vlc-x-callback://x-callback-url/stream?url=' + quote(url, safe='')
    return (f'<a class="vlc vlc-android" href="{e(android)}">&#128241; Open in VLC (Android)</a>'
            f'<a class="vlc vlc-ios" href="{e(ios)}">&#128241; Open in VLC (iPhone)</a>')

def module_range(text):
    nums = [int(n) for n in re.findall(r'\d+', str(text))]
    return range(nums[0], nums[-1] + 1) if nums else range(0)

def episodes_for(course, modules):
    data = json.loads(EPISODES.read_text(encoding='utf-8'))
    eps = data['episodes'] if isinstance(data, dict) and 'episodes' in data else data
    want = module_range(modules)
    out = [x for x in eps if x.get('class') == course and str(x.get('module', '')).isdigit()
           and int(x['module']) in want and x.get('spotify')]
    return sorted(out, key=lambda x: (int(x['module']), x.get('published', '')))

def spotify_block(collection, exam, playlist):
    """Learn Nursing 101 episodes for this exam: one tap each opens the Spotify app; the same episodes, as their
    own MP3s from the public feed, make a VLC audio playlist (Caroline, 1 Dec: "on Spotify where applicable")."""
    course = collection.get('spotify_class')
    if not course or exam.get('spotify') is False:
        return ''
    eps = episodes_for(course, exam['modules'])
    if not eps:
        return ''
    slug = f'{playlist}-podcast'
    rows = [{'id': x['spotify'], 'url': x['audio'], 'title': f'Module {x["module"]} · {x["title"]}',
             'seconds': int(x.get('minutes') or 0) * 60} for x in eps if x.get('audio')]
    files(f'{collection["title"]} · {exam["label"]} · Learn Nursing 101 episodes', rows, ROOT / slug, online=True)
    items = ''.join(f'<li><a class="spot" href="{e(x["spotify"])}" target="_blank" rel="noopener">'
                    f'<span>Module {e(x["module"])} · {e(x["title"])}</span>'
                    f'<time>{e(x.get("minutes", ""))} min</time></a></li>' for x in eps)
    n = len(eps)
    return (f'<details class="spotify-fold" id="{e(exam["key"])}-spotify"><summary>&#127911; Learn Nursing 101 on Spotify '
            f'· {n} episode{"s" if n != 1 else ""}</summary>'
            '<p>Tap an episode to open it in the Spotify app. To play them all in a row instead, use VLC:</p>'
            f'<div class="playlist-actions">{phone_buttons(slug + ".m3u")}'
            f'<a href="{e(slug)}.m3u" download>Download the episodes as a VLC playlist</a></div>'
            f'<ol class="spotify-list">{items}</ol></details>')

def track_markup(row):
    original = row
    row = adjusted_row(row, VLC_EDITS)
    total = round(row.get('seconds',0))
    duration = f'<time>{total//60}:{total%60:02}</time>' if total else ''
    media = stream(row['id']) + (f'#t={row["start"]}' if row.get('start') else '')
    subtitle_id = row.get('transcript_id')
    transcript_label = 'Transcript on the original timeline' if row is not original else 'Open timestamped transcript'
    caption = (f' <a href="{e(view(subtitle_id))}">{transcript_label}</a>'
               if subtitle_id else '')
    return (f'<li class="track"><button type="button" data-media="{e(media)}" '
            f'data-drive="{e(view(row["id"]))}">{e(row["title"])}{duration}</button>{caption}</li>')

def split_playlists(exam, base):
    if not exam.get('splits'):
        return ''
    tracks = {track['id']: track for track in exam['tracks']}
    blocks = []
    for split in exam['splits']:
        name = split['label']
        slug = f'{base}-{split["key"]}'
        rows = [{**tracks[track_id], 'title': title}
                for track_id, title in split.get('tracks', {}).items()]
        rows.extend({'id': track_id, 'title': title} for track_id, title in split.get('review_tracks', {}).items())
        files(f'NUR 234 · Exam 4 · {name}', rows, ROOT / slug, online=True)
        items = ''.join(f'<li><a href="{e(view(adjusted_row(row, VLC_EDITS)["id"]))}">{e(row["title"])}</a></li>' for row in rows)
        note = f'<p>{e(split["note"])}</p>' if split.get('note') else ''
        blocks.append(f'<section class="speaker-playlist" id="exam4-{e(split["key"])}">'
                      f'<h4>{e(name)} · {len(rows)} recordings</h4>'
                      f'<div class="playlist-actions">{phone_buttons(slug + ".m3u")}'
                      f'<a href="{e(slug)}.m3u" download>Download {e(name)} M3U</a>'
                      f'<a href="{e(slug)}.xspf" download>Download {e(name)} XSPF</a></div>'
                      f'<details class="course-help"><summary>See {e(name)} recordings</summary><ol>{items}</ol>{note}</details></section>')
    podcast = ('<p class="course-help"><a href="spotify-nur234.html#exam-4">'
               'Learn Nursing 101 · Exam 4 Spotify episodes</a></p>')
    return '<div class="speaker-playlists"><h3>Separate Exam 4 playlists</h3>' + ''.join(blocks) + podcast + '</div>'

def combined_simple_nursing_final(collection):
    source = next(exam['tracks'] for exam in collection['exams'] if exam['key'] == 'sn-all')
    by_id = {track['id']: track for track in source}
    rows, items = [], []
    for choice in collection['short_final']:
        row = {**by_id[choice['id']], **choice}
        excerpt = 'stop' in row
        full_length = row.get('seconds') or measured_recordings().get(row['id'])
        if not full_length or (excerpt and not 0 <= row['start'] < row['stop'] <= full_length):
            raise ValueError(f'Invalid recording duration or excerpt boundaries: {row["title"]}')
        row['seconds'] = row['stop'] - row['start'] if excerpt else full_length
        row['rate'] = 1.0
        rows.append(row)
        seconds = round(adjusted_row(row, VLC_EDITS)['seconds'])
        suffix = ' · excerpt' if excerpt else ''
        suffix += ' · verified audio cleanup' if row['id'] in VLC_EDITS else ' · original recording'
        items.append(f'<li>{e(row["title"])} · {seconds // 60}:{seconds % 60:02d}{suffix}</li>')
    recaps = list(recap_tracks())
    rows.extend(recaps)
    base = 'playlists/nur258-nur198-review-playlists-sn-short-final'
    files('NUR 198 + NUR 258 · Simple Nursing · Short combined final', rows, ROOT / base, online=True)
    guides = []
    for course in ('198', '258'):
        url = f'study-reviews/nur{course}-final-simple.html'
        guide = playlist_document(url)
        modules = []
        for module in (13, *range(1, 13)):
            anchor = f'topic-{module}'
            topic, = guide.xpath('//*[@id=$anchor]/summary', anchor=anchor)
            title = ' '.join(topic.text_content().split())
            if course == '258':
                title = f'Module {module} · {title}'
            modules.append(f'<li><a href="{url}#{anchor}">{e(title)}</a></li>')
        full_guide = 'topics' if course == '198' else 'quick-guide'
        guides.append(f'<details><summary>NUR {course} · All final topics</summary>'
                      f'<p><a href="{url}#{full_guide}">Open the full NUR {course} final guide</a></p>'
                      f'<ul>{"".join(modules)}</ul></details>')
    return f'''<section class="exam-list" id="sn-short-final" aria-labelledby="sn-short-final-heading">
  <h2 id="sn-short-final-heading">Simple Nursing · Short combined final</h2>
  <p><strong>{published_runtime(base + '.m3u')} at 1×</strong> · {len(rows)} tracks for NUR 198 + NUR 258</p>
  <p>Start with Simple Nursing videos on shock, fractures, prioritization, and diabetic emergencies. The playlist continues with Study Hub audio recaps for all 26 final modules across both courses.</p>
  <div class="playlist-actions">{phone_buttons(base + '.m3u')}
    <a href="{base}.m3u" download>Download M3U</a><a href="{base}.xspf" download>Download XSPF</a>
  </div>
  <details><summary>Simple Nursing videos</summary><ol>{''.join(items)}</ol></details>
  {recap_list(recaps)}
  <h3>Review all final topics</h3>
  <p>The recaps follow the final study guides. Open a guide for the full explanations, handouts, and practice questions.</p>
  {''.join(guides)}
  <details><summary>More Simple Nursing lessons</summary><ul>
    <li><a href="https://www.youtube.com/watch?v=nudDS0B9yD8">Burns, the Rule of Nines, and fluid resuscitation · YouTube</a></li>
    <li><a href="https://simplenursing.com/ekg-interpretation-rhythms-strips-cheat-sheet/">ECG interpretation and rhythms</a></li>
    <li><a href="https://simplenursing.com/nursing-care-plan-for-arf/">Acute kidney injury nursing care</a></li>
    <li><a href="#sn-all">Full library of saved Simple Nursing recordings</a></li>
  </ul></details>
</section>'''


def render(collection):
    title = collection['title']
    prefix = collection['key']
    exams = collection['exams']
    picker = ''.join(f'<a href="#{e(exam["key"])}">{e(exam["label"])}</a>' for exam in exams)
    short_final = ''
    if prefix == "nur258-nur198-review-playlists":
        picker = ('<a href="#sn-short-final">Short combined final · Simple Nursing</a>'
                  '<a href="osmosis-nclex-playlists.html#nur198-nur258-final">High-yield combined final · Osmosis</a>'
                  + picker)
        short_final = combined_simple_nursing_final(collection)
    folder = collection.get('folder')
    offline_label = e(collection.get('offline_label', 'Get the offline files from Google Drive'))
    offline = (f'<p><a href="https://drive.google.com/drive/folders/{e(folder)}">{offline_label}</a></p>'
               if folder else '')
    sections=[]
    for exam in exams:
        key = exam['key']
        tracks = exam['tracks']
        playlist = f'playlists/{prefix}-{key}'
        if tracks:
            files(f'{title} · {exam["label"]}',tracks,ROOT/playlist,online=True)
        caption = f'{exam["label"]} · {exam["modules"]}'
        note=f'<p>{e(exam["note"])}</p>' if exam.get('note') else ''
        guide=(f' <a href="{e(exam["guide"])}">Open the full exam guide</a>' if exam.get('guide') else '')
        groups=OrderedDict()
        for track in tracks:
            groups.setdefault(track.get('group',''),[]).append(track)
        if len(groups)>1:
            track_items=''.join(f'<h3>{e(group)}</h3><ol>{"".join(map(track_markup, items))}</ol>' for group,items in groups.items())
        else:
            track_items='<ol>'+''.join(map(track_markup,tracks))+'</ol>'
        split = split_playlists(exam, playlist)
        split = f'  {split}\n' if split else ''
        sections.append(f'''<section class="exam-list" id="{e(key)}" aria-labelledby="{e(key)}-heading">
  <h2 id="{e(key)}-heading">{e(caption)}</h2>
  <p>{e(exam['topics'])} · {len(tracks)} {'recording' if len(tracks)==1 else 'recordings'}</p>
  <p><strong>Runtime:</strong> {e(published_runtime(playlist + '.m3u') or 'Runtime unavailable')}</p>
{split}  <div class="playlist-actions">{phone_buttons(playlist + '.m3u')}<button type="button" data-start>Play in browser</button>
    <a href="{e(playlist)}.m3u" download>Download VLC playlist (computer)</a>
  </div>
  <div class="player" tabindex="-1" hidden>
    <p data-playing aria-live="polite"></p><video controls playsinline preload="none" aria-label="{e(caption)} video"></video>
    <a data-drive href="https://drive.google.com/">Open this video in Google Drive</a>
  </div>
  <details><summary>Choose a recording</summary>{track_items}</details>
  {spotify_block(collection, exam, playlist)}
  <p class="course-help">{guide}</p>
{note}
</section>''')
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(collection['intro'])}">
<link rel="stylesheet" href="assets/exam4-playlists/player.css"><link rel="stylesheet" href="{CSS}">
<script defer src="{JS}"></script></head>
<body class="exam4-playlist-page exam-video"><main id="main">
<header><h1>{e(title)}</h1><p>{e(collection['intro'])}</p><nav class="exam-picker" aria-label="Choose an exam">{picker}</nav></header>
<details class="course-help"><summary>Open the playlists on your phone or computer</summary>
<p><strong>Android:</strong> install VLC from the Play Store once, then tap the orange <strong>Open in VLC (Android)</strong> button. The whole exam plays in order.</p>
<p><strong>iPhone or iPad:</strong> install VLC from the App Store once, then tap the orange <strong>Open in VLC (iPhone)</strong> button.</p>
<p><strong>Computer:</strong> tap <strong>Download VLC playlist (computer)</strong>, then double-click the file or drag it onto VLC.</p>
<p><strong>No VLC?</strong> Use <strong>Play in browser</strong>, or open one video at a time in Google Drive.</p>
<p><strong>Spotify:</strong> under each exam, <strong>Learn Nursing 101 on Spotify</strong> lists that exam's podcast episodes; each one opens in the Spotify app.</p>
<p>The playlists start at 1×. If your VLC app remembers another speed, set Playback speed to 1.00×.</p>
{offline}</details>
{short_final}
{chr(10).join(sections)}
</main><script src="assets/vlc/open-playlist.js"></script></body></html>'''

PROVIDER_COURSES = {
    "175": "Mental Health Nursing",
    "198": "Adult Health I",
    "234": "Maternal and Newborn Nursing",
    "235": "Nursing Care of the Child",
    "258": "Adult Health II",
}

PROVIDER_TOPIC_SUMMARIES = {
    ("175", "exam1"): "Mental health foundations, psychopharmacology, and therapeutic communication",
    ("175", "final"): "Cumulative mental health review, including cognitive disorders and psychopharmacology",
    ("198", "exam1"): "Older adult care, fluid and electrolytes, perioperative care, pain, and skin integrity",
    ("198", "final"): "Cumulative Adult Health I review, including musculoskeletal disorders and trauma",
    ("258", "final"): "Cumulative Adult Health II review, including shock and multiple organ dysfunction",
}


def render_provider_index(collections):
    nclex = json.loads((ROOT / "tools/osmosis-nclex-playlists.json").read_text(encoding="utf-8"))
    by_key = {collection["key"]: collection for collection in collections}
    sections = []
    for course, course_title in PROVIDER_COURSES.items():
        code = f"nur{course}"
        providers = {}
        for slug, label in (("osmosis", "Osmosis"), ("simple-nursing", "Simple Nursing")):
            collection = next(
                item for key, item in by_key.items() if key.startswith(f"{code}-{slug}-")
            )
            providers[label] = (
                collection["key"],
                {exam["key"]: exam for exam in collection["exams"]},
            )
        exams = []
        for exam in by_key[f"{code}-instructor-lsc-exam-playlists"]["exams"]:
            key = exam["key"]
            if not re.fullmatch(r"exam\d+|final", key):
                continue
            topic = PROVIDER_TOPIC_SUMMARIES.get((course, key), exam["topics"])
            links = []
            for label, (playlist, entries) in providers.items():
                if key in entries:
                    count = len(entries[key]["tracks"])
                    href = f'{playlist}.html#{key}'
                    runtime = playlist_runtime(href)
                    suffix = f' · {e(runtime)}' if runtime else ''
                    links.append(f'<a href="{e(href)}">{e(label)} ({count}){suffix}</a>')
            if course in {"198", "258"}:
                supplements = {
                    ("198", "exam1"): (("https://www.osmosis.org/learn/Postoperative_Nursing_Care", "Osmosis · Postoperative care"),),
                    ("198", "exam2"): (("https://simplenursing.com/copd-nursing-care-plan/", "Simple Nursing · COPD lesson"),),
                    ("258", "exam2"): (("https://www.osmosis.org/learn/Burn_injury%3A_Nursing", "Osmosis · Burns"),),
                    ("258", "exam3"): (
                        ("https://www.osmosis.org/learn/Stroke%3A_Nursing_process_%28ADPIE%29?from=%2Fplaylist%2FrBj54pV0YGk", "Osmosis · Stroke"),
                        ("https://www.osmosis.org/learn/Spinal_cord_injuries%3A_Nursing", "Osmosis · Spinal cord injury"),
                    ),
                }
                for source, name in supplements.get((course, key), ()):
                    links.append(f'<a href="{e(source)}">{e(name)}</a>')
                guide = f"study-reviews/nur{course}-{key}-simple.html"
                if (ROOT / guide).is_file():
                    links.append(f'<a href="{guide}#quick-guide">Full exam topic list</a>')
            if course == "234" and key in {"exam4", "final"}:
                links.append(f'<a href="nur234-exam-review-playlists.html#{key}">All providers for this exam</a>')
                if key == "final":
                    links.append('<a href="nur234-exam-review-playlists.html#final-modules">Final modules only</a>')
            if course == "235" and key in {"exam4", "final"}:
                scope = "exam4" if key == "exam4" else "comprehensive"
                page = "nur235-exam4-vlc-playlists.html" if key == "exam4" else "nur235-final-vlc-playlists.html"
                links = [
                    f'<a href="{page}#{scope}-{slug}">{label}</a>'
                    for slug, label in (("simple-nursing", "Simple Nursing"), ("osmosis", "Osmosis"), ("lsc", "LSC"))
                ]
            if key in nclex.get(code, {}).get("exams", {}):
                links.append(f'<a href="osmosis-nclex-playlists.html#{code}-{key}">Osmosis NCLEX short list</a>')
            if course == "235" and key == "exam3":
                links.append(
                    '<a href="https://www.youtube.com/watch?v=sqk9ZuYLEDE">'
                    'Simple Nursing · Cardiac defects on YouTube</a>'
                )
            recordings = (
                f'<div class="playlist-actions">{"".join(links)}</div>'
                if links else '<p class="provider-empty">No recorded playlists for this exam.</p>'
            )
            exams.append(
                f'<li id="{code}-{e(key)}"><h3>{e(exam["label"])}</h3>\n'
                f'  <p class="provider-topic">{e(topic)}</p>\n'
                f'  {recordings}</li>'
            )
        sections.append(
            f'<section class="exam-list" id="{code}" aria-labelledby="{code}-heading">\n'
            f'  <h2 id="{code}-heading">NUR {course} · {e(course_title)}</h2>\n'
            f'  <ul class="provider-exams">\n    '
            + "\n    ".join(exams) + "\n  </ul>\n</section>"
        )
    combined = ('<p class="playlist-actions">'
                '<a href="nur258-nur198-review-playlists.html#sn-short-final">Short combined final · Simple Nursing</a>'
                '<a href="osmosis-nclex-playlists.html#nur198-nur258-final">High-yield combined final · Osmosis</a>'
                '<a href="nur258-nur198-review-playlists.html#sn-all">'
                'NUR 198 + NUR 258 · Combined Simple Nursing</a>'
                '<a href="nur258-nur198-review-playlists.html#osmosis-all">NUR 198 + NUR 258 · Combined Osmosis</a></p>')
    picker = "".join(f'<a href="#nur{code}">NUR {code}</a>' for code in PROVIDER_COURSES)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Osmosis and Simple Nursing exam playlists</title>
  <link rel="stylesheet" href="assets/exam4-playlists/player.css">
  <link rel="stylesheet" href="{CSS}">
</head>
<body class="exam4-playlist-page exam-video">
<main>
  <header>
    <p><a href="index.html">Study Hub</a> · <a href="lecture-library.html">Lecture Library</a></p>
    <h1>Osmosis and Simple Nursing exam playlists</h1>
    <p>Find the saved Simple Nursing and Osmosis recordings for each exam. Open the exam topic list to review topics without a provider recording.</p>
    <p><a href="osmosis-nclex-playlists.html">High-yield Osmosis NCLEX playlists</a></p>
    <nav class="exam-picker" aria-label="Choose a course">{picker}</nav>
  </header>
  {combined}
  {chr(10).join(sections)}
</main>
</body>
</html>"""


NUR235_FINAL_PAGE = 'nur235-final-vlc-playlists'
NUR235_FINAL_SOURCES = {
    'simple-nursing': ('Simple Nursing', 'nur235-simple-nursing-exam-playlists'),
    'osmosis': ('Osmosis', 'nur235-osmosis-exam-playlists'),
    'lsc': ('Learning Success Center (LSC)', 'nur235-instructor-lsc-exam-playlists'),
    'fuller': ('Ellie Fuller', 'nur235-instructor-lsc-exam-playlists'),
}
NUR235_FULLER_FALL_2026 = {
    '1i762Zyf4ODv8P3jjAuEWGiYsS4Iy4zku': 'Fall 2026 final review · Day 1',
    '1t9cTOo8jRnmFL-R5rRd5IV-TPBEMiqpv': 'Fall 2026 final review · Day 2',
}
NUR235_MODULE14_TRACKS = {
    'osmosis': {
        '1XjhjTRAxRLArNa6p0E48vgnliqLbhBOc': 'Growth and development',
        '1wXqyzcoJRO9YYk240zrqLWzDKbi87kb-': 'Urinary tract infection',
        '1MXcEuipcKEOO-lbjFzo_2FDrJuZnKyOe': 'Hemolytic uremic syndrome',
        '1YF0dCtGvjAEaqNNShIDTZA68bFjCLcb2': 'Asthma',
        '1DE32spJJ1zE1QvZXJtsaW9pNWdU_tcRZ': 'Bronchiolitis and respiratory syncytial virus',
        '1n6sjZdJJoJzuSRLM_rRdNMxSsT6oiDt9': 'Sickle cell vaso-occlusive crisis',
    },
    'simple-nursing': {
        '1x-9h1DVSJdOzCfNaCcp6u7E_kAkL0jxm': 'Module 14 · Down syndrome and Marfan syndrome',
    },
    'lsc': {
        '1vx2gy4TweCACMsjHOHIBJhV7xVMkFfDb': 'Growth, development, and immunizations',
        '1gmNqpBrkjivfHAtEny_iAF85yh6pABVk': 'Pediatric urinary tract disorders',
        '17uOk-fV7-YXqGhkVGnZZ-dqjGHvAOu5s': 'Pediatric neurologic disorders',
        '1bj3FuOyib3vP1Wa5jctRWepsmMjjeIxW': 'Pediatric respiratory disorders',
        '1d_bEQJjCqnsH9mQIEsl6vRIz2Wh5gZAI': 'Pediatric hematology and childhood cancers',
    },
    'fuller': {
        **NUR235_FULLER_FALL_2026,
        '1pvRIoJTyknef4TVk57Ajdng5oGCH5EHt': 'Earlier Fuller final-review recording',
    },
}
NUR235_COMPREHENSIVE_EXCLUSIONS = {
    'osmosis': {'1HVvbKUUkDkY9prkkMbRYqnMSHGmjWMXM'},  # Duplicate arthritis capture.
    'lsc': {
        '1JwaR3f16rJ4pRerDYTyBWV3275ec2DCK',  # NUR 234 maternity.
        '1kMhFyoZkanB1fY70f60xCQYtWXqw5FLN', '1Aj9UzswT3iwPQ9YpN-f-Ca7BmAncXFIh',
        '1AFJSw1WwSZMX7AJUdhzAO5uqQaFoQ88M', '1-3bpWU5za3O0ESqv0UAKhJaUU-g4MrO_',
        '1QLZwItf6tc5FKvE-j1u-1Ht3Oxi8dZ6u', '1HiOeuECMP5y-YdO1222nr89UxXmwZpGU',
        '1VzQ-fvdMpID-Bdfuj0AapURhCUkqCNc7',  # Alternate captures.
    },
    'fuller': {'1JYpS6jdnrx19EXKXhJpvTPz8tLrSbBpT'},  # Partial copy of the infant lecture.
}


def nur235_final_tracks(collections):
    final = {c['key']: next(exam['tracks'] for exam in c['exams'] if exam['key'] == 'final')
             for c in collections if c['key'] in {key for _, key in NUR235_FINAL_SOURCES.values()}}
    filters = {'lsc': 'LSC', 'fuller': 'Fuller'}
    for slug, (provider, source) in NUR235_FINAL_SOURCES.items():
        rows = final[source]
        if slug in filters:
            rows = [row for row in rows if row['title'].startswith(filters[slug])]
        by_id = {row['id']: row for row in rows}
        module = [{**by_id[track_id], 'title': name} for track_id, name in NUR235_MODULE14_TRACKS[slug].items()]
        exclude = NUR235_COMPREHENSIVE_EXCLUSIONS.get(slug, set())
        module_ids = {row['id'] for row in module}
        full = [*module, *(row for row in rows if row['id'] not in module_ids | exclude)]
        if not module or len({row['id'] for row in full}) != len(full) or len(full) <= len(module):
            raise ValueError(f'Invalid NUR 235 review playlists: {provider}')
        yield slug, provider, module, full


def fuller_fall_2026_playlist(groups):
    _, _, fuller_module, _ = next(group for group in groups if group[0] == 'fuller')
    rows = [row for row in fuller_module if row['id'] in NUR235_FULLER_FALL_2026]
    if [row['id'] for row in rows] != list(NUR235_FULLER_FALL_2026):
        raise ValueError('Expected both Fall 2026 Fuller finals in day order')
    base = 'playlists/nur235-fuller-week-14-fall-2026'
    files('NUR 235 · Fuller · Fall 2026 Week 14 final reviews', rows, ROOT / base, online=True)
    return (f'<section class="exam-list" id="fuller-fall-2026"><h2>Fuller · Fall 2026 Week 14</h2>'
            '<p>Day 1 → Day 2. About 74 minutes total. Day 1 stops when the lecture audio ends.</p>'
            f'<div class="playlist-actions">{phone_buttons(base + ".m3u")}'
            f'<a href="{base}.m3u" download>Download M3U</a>'
            f'<a href="{base}.xspf" download>Download XSPF</a></div></section>')


def provider_card(scope, slug, provider, exam, rows, base, description='', course='NUR 235', browser_lessons=()):
    files(f'{course} · {exam} · {provider}', rows, ROOT / base, online=True)
    runtime = published_runtime(base + '.m3u')
    cleaned = sum(row['id'] in VLC_EDITS for row in rows)
    audio = f'{cleaned} with verified audio cleanup · {len(rows) - cleaned} original recordings'
    note = (f'<p class="provider-topic">{e(description)}</p>' if description else '') + f'<p>{audio}</p>'
    if browser_lessons:
        links = ''.join(f'<li><a href="{e(url)}">{e(title)}</a></li>' for url, title in browser_lessons)
        note += f'<details><summary>Supplemental lessons in the browser</summary><ul>{links}</ul></details>'
    items = ''.join(
        f'<li><a href="{e(row["id"] if row.get("url") else view(adjusted_row(row, VLC_EDITS)["id"]))}" target="_blank" rel="noopener">{e(row["title"])}</a>'
        + (' <small>· Cleaned audio</small>' if row['id'] in VLC_EDITS else '') + '</li>'
        for row in rows
    )
    return (f'<li id="{scope}-{slug}"><h3>{e(provider)} · {len(rows)} recording{"s" if len(rows) != 1 else ""}</h3><p><strong>Runtime:</strong> {e(runtime or "Runtime unavailable")}</p>{note}'
            f'<div class="playlist-actions">{phone_buttons(base + ".m3u")}'
            f'<a href="{base}.m3u" download>Download M3U</a></div>'
            f'<details class="course-help"><summary>See recordings</summary><ol>{items}</ol>'
            f'<p><a href="{base}.xspf" download>Download XSPF</a></p></details></li>')


def nur235_exam4_page(collections):
    tracks_by_source = {
        collection['key']: next(exam['tracks'] for exam in collection['exams'] if exam['key'] == 'exam4')
        for collection in collections if collection['key'] in {key for _, key in NUR235_FINAL_SOURCES.values()}
    }
    descriptions = {
        'simple-nursing': 'Modules 10 and 11 recordings. Use the provider’s child health library for GI videos.',
        'osmosis': 'Musculoskeletal, type 1 diabetes, and GI videos and cases.',
        'lsc': 'Musculoskeletal and endocrine exam prep. A standalone GI LSC session was not found in the course library.',
    }
    cards = []
    for slug in ('simple-nursing', 'osmosis', 'lsc'):
        provider, source = NUR235_FINAL_SOURCES[slug]
        rows = tracks_by_source[source]
        if slug == 'lsc':
            rows = [row for row in rows if row['title'].startswith('LSC')]
        if slug == 'osmosis':
            rows = [row for row in rows if row['id'] not in NUR235_COMPREHENSIVE_EXCLUSIONS['osmosis']]
        cards.append(provider_card('exam4', slug, provider, 'Exam 4', rows, f'playlists/nur235-exam4-{slug}',
                                         descriptions[slug]))
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>NUR 235 Exam 4 playlists</title>
<link rel="stylesheet" href="assets/exam4-playlists/player.css"><link rel="stylesheet" href="{CSS}">
<script defer src="{JS}"></script><script defer src="absn-top.js"></script></head>
<body class="exam4-playlist-page exam-video"><main>
<header><h1>NUR 235 Exam 4 playlists</h1>
<p>Modules 10–12 · Musculoskeletal, endocrine and GI disorders</p>
<nav class="exam-picker" aria-label="NUR 235 playlists"><a href="#exam4-simple-nursing">Simple Nursing</a><a href="#exam4-osmosis">Osmosis</a><a href="#exam4-lsc">LSC</a><a href="nur235-final-vlc-playlists.html#comprehensive">Final playlists</a></nav></header>
<section class="exam-list"><h2>Recordings by provider</h2><ul class="provider-exams">{"".join(cards)}</ul></section>
<section class="exam-list"><h2>Review every Exam 4 topic</h2>
<p>Use the course guide to check the full topic list. The provider libraries add videos beyond the saved VLC recordings.</p>
<div class="playlist-actions"><a href="study-reviews/nur235-exam4-simple.html#quick-guide">Exam 4 topic list</a><a href="https://simplenursing.com/ca/nursing-school/">Simple Nursing child health library</a><a href="nur235-m12.html#story-235-m12-pyloric-stenosis">Module 12 GI lessons and Simple Nursing handouts</a><a href="https://www.osmosis.org/library/full">Osmosis topic library</a></div>
<ul><li><a href="https://www.osmosis.org/learn/Celiac_disease%3A_Clinical_sciences?from=%2Fplaylist%2Fcn_49Fe2M88">Osmosis · Celiac disease</a></li>
<li><a href="https://www.osmosis.org/learn/Gastroesophageal_reflux_disease_%28pediatrics%29%3A_Clinical_sciences?from=%2Fplaylist%2FXEwspn8gt8E">Osmosis · Pediatric reflux</a></li></ul>
</section></main><script src="assets/vlc/open-playlist.js"></script></body></html>'''


def nur235_final_page(collections):
    groups = tuple(nur235_final_tracks(collections))
    descriptions = {
        'osmosis': 'Available clips matched to Module 14 review topics.',
        'simple-nursing': 'Recording filed under Module 14.',
        'lsc': 'Available teaching sessions matched to the Module 14 review topics.',
        'fuller': 'Both current final reviews and an earlier cumulative review.',
    }
    sections = []
    for scope, label, position in (('module-14', 'Module 14 only', 2), ('comprehensive', 'Comprehensive final', 3)):
        cards = []
        for group in groups:
            slug, provider = group[:2]
            rows = group[position]
            description = descriptions[slug] if position == 2 else ''
            cards.append(provider_card(
                scope, slug, provider, label, rows, f'playlists/nur235-final-{scope}-{slug}', description))
        intro = ('Module 14 recordings and closely matched clips from the existing library.'
                 if position == 2 else 'Module 14 review first, followed by earlier course material from the same provider.')
        sections.append(f'<section class="exam-list" id="{scope}"><h2>{label}</h2><p>{intro}</p>'
                        f'<ul class="provider-exams">{"".join(cards)}</ul></section>')
    sections.reverse()
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>NUR 235 final · VLC playlists</title>
<link rel="stylesheet" href="assets/exam4-playlists/player.css"><link rel="stylesheet" href="{CSS}">
<script defer src="{JS}"></script><script defer src="absn-top.js"></script>
</head><body class="exam4-playlist-page exam-video"><main>
<header><h1>NUR 235 final · VLC playlists</h1>
<p>Install VLC on your phone, then tap the button for Android or iPhone. If the app handoff fails, download the M3U and open it from Downloads or Files with VLC.</p>
<nav class="exam-picker" aria-label="Final review choices"><a href="#comprehensive">Comprehensive final</a><a href="#module-14">Module 14 only</a><a href="nur235-exam4-vlc-playlists.html">Exam 4 playlists</a><a href="nur235-m14.html#final-quick-start">NUR 235 final study guide</a></nav></header>
{"".join(sections)}
{fuller_fall_2026_playlist(groups)}
<section class="exam-list"><h2>Review every final exam topic</h2>
<p>The course guide lists the full exam scope. Check provider libraries for topics beyond the saved VLC recordings.</p>
<div class="playlist-actions"><a href="study-reviews/nur235-final-simple.html#quick-guide">Final exam topic list</a><a href="https://simplenursing.com/ca/nursing-school/">Simple Nursing child health library</a><a href="https://www.osmosis.org/library/full">Osmosis topic library</a></div></section>
</main><script src="assets/vlc/open-playlist.js"></script></body></html>"""


NUR234_FINAL_ONLY = {
    'simple-nursing': {'1f_zRVwX1ESPiNw9NP_EnJ0Aua03stm3G'},
    'osmosis': {
        '1nGG6Spu54b7-ulX9DyPiOHnyMmJCVG7u', '16hl-FGKUD-tHd89LfFGUOHWElqaj9c9K',
        '1-0y3wc0jz8fXbU3FnVTjjV3G_1rq44o1', '1WXZmKvUpyDZQQIrglOh2xyo0Hvb7ZmH1',
        '1nSmxrgxzns-WhhpUAero5zJ8WSKBfOQt',
    },
}


def nur234_exam_review_page(collections):
    manifest = {c['key']: {exam['key']: exam['tracks'] for exam in c['exams']}
                for c in collections if c['key'].startswith('nur234-')}
    providers = (
        ('simple-nursing', 'Simple Nursing', 'nur234-simple-nursing-exam-playlists'),
        ('osmosis', 'Osmosis', 'nur234-osmosis-review-playlists'),
        ('learn-nursing-101', 'Learn Nursing 101', None),
        ('lsc', 'Learning Success Center (LSC)', 'nur234-instructor-lsc-exam-playlists'),
    )
    scopes = (
        ('exam4', 'Exam 4', 'Modules 11–13 · Postpartum care, complications, and newborn care', 'nur234-exam4-simple.html'),
        ('final-modules', 'Final modules only', 'Module 14 · High-risk newborn', 'nur234-final-simple.html'),
        ('final', 'Comprehensive final', 'Modules 1–14 · Reproductive planning through high-risk newborn care', 'nur234-final-simple.html'),
    )
    notes = {
        ('exam4', 'osmosis'): 'VLC has newborn nutrition and circumcision. Open supplemental browser lessons for postpartum care, complications, and newborn assessment.',
        ('final-modules', 'learn-nursing-101'): 'Related newborn episodes cover early adaptation, cold stress, and hypoglycemia. Dedicated episodes for every Module 14 complication were not found.',
        ('final-modules', 'lsc'): 'The available high-risk newborn LSC session also appears in the comprehensive playlist.',
    }
    osmosis_supplements = (
        ('https://www.osmosis.org/learn/Postpartum_care%3A_Nursing', 'Postpartum care'),
        ('https://www.osmosis.org/learn/Postpartum_complications%3A_Nursing', 'Postpartum hemorrhage, thromboembolism, and infection'),
        ('https://www.osmosis.org/learn/Preeclampsia_and_eclampsia%3A_Nursing', 'Preeclampsia and postpartum teaching'),
        ('https://www.osmosis.org/learn/Assessment_of_the_Newborn', 'Newborn assessment'),
        ('https://www.osmosis.org/learn/Newborn_care%3A_Nursing', 'Newborn adaptation and jaundice'),
    )
    sections = []
    for scope, label, coverage, guide in scopes:
        cards = []
        for slug, provider, key in providers:
            if slug == 'learn-nursing-101':
                episodes = episodes_for('NUR 234', '11–13' if scope == 'exam4' else '1–14')
                if scope == 'final-modules':
                    episodes = [ep for ep in episodes if re.search(r'ATI Chapter 2[34] Review|Week 4 Review', ep['title'])]
                tracks = [{'id': ep['spotify'], 'url': ep['audio'], 'title': ep['title'],
                           'seconds': int(ep['minutes']) * 60} for ep in episodes if ep.get('audio') and ep.get('minutes')]
            else:
                tracks = manifest[key]['exam4' if scope == 'exam4' else 'final']
                if slug == 'lsc':
                    tracks = [row for row in tracks if row['title'].upper().startswith('LSC')]
                    if scope == 'final-modules':
                        tracks = [row for row in tracks if row['id'] == '1X0e8ICF2Ym4JkqEsxhVuoF4M0Xm6Epq-']
                elif scope != 'final':
                    final_only = NUR234_FINAL_ONLY[slug]
                    tracks = [row for row in tracks if (row['id'] in final_only) == (scope == 'final-modules')]
            tracks = list({row['id']: row for row in tracks}.values())
            if not tracks:
                raise ValueError(f'No recordings for NUR 234 {scope} {provider}')
            cards.append(provider_card(scope, slug, provider, label, tracks,
                                       f'playlists/nur234-review-{scope}-{slug}',
                                       notes.get((scope, slug), ''), course='NUR 234',
                                       browser_lessons=osmosis_supplements if slug == 'osmosis' and scope != 'final-modules' else ()))
        sections.append(f'<section class="exam-list" id="{scope}"><h2>{label}</h2><p>{coverage}</p>'
                        f'<p><a href="study-reviews/{guide}#quick-guide">Open the full course topic list</a></p>'
                        f'<ul class="provider-exams">{"".join(cards)}</ul></section>')
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>NUR 234 Exam 4 and final playlists</title>
<link rel="stylesheet" href="assets/exam4-playlists/player.css"><link rel="stylesheet" href="{CSS}">
<script defer src="{JS}"></script><script defer src="absn-top.js"></script></head>
<body class="exam4-playlist-page exam-video"><main>
<header><h1>NUR 234 Exam 4 and final playlists</h1>
<p>Choose an exam, then a provider. Times are for the VLC recordings at 1×. Supplemental browser lessons are listed separately. Use the course topic list to review any remaining gaps.</p>
<nav class="exam-picker" aria-label="Choose exam"><a href="#exam4">Exam 4</a><a href="#final-modules">Final modules only</a><a href="#final">Comprehensive final</a></nav></header>
{"".join(sections)}
</main><script src="assets/vlc/open-playlist.js"></script></body></html>'''


def write_playlist_page(filename, content):
    write(ROOT / filename, re.sub(r"(?m)^[ \t]+$", "", content))
    for script in ('wire-back-links.py', 'wire-top-arrow.py'):
        subprocess.run([sys.executable, str(ROOT / 'tools' / script), '--only', filename], check=True)


def main():
    collections=json.loads(MANIFEST.read_text(encoding='utf-8'))
    if sys.argv[1:] == ['--combined-review-only']:
        record = next(c for c in collections if c['key'] == 'nur258-nur198-review-playlists')
        write_playlist_page(f'{record["key"]}.html', render(record))
        return
    if sys.argv[1:] == ['--nur234-review-only']:
        write_playlist_page('nur234-exam-review-playlists.html', nur234_exam_review_page(collections))
        return
    if sys.argv[1:] == ['--nur235-exam4-only']:
        write_playlist_page('nur235-exam4-vlc-playlists.html', nur235_exam4_page(collections))
        return
    if sys.argv[1:] == ['--nur235-final-only']:
        write_playlist_page(f'{NUR235_FINAL_PAGE}.html', nur235_final_page(collections))
        return
    if sys.argv[1:] == ["--provider-index-only"]:
        write_playlist_page('exam-provider-playlists.html', render_provider_index(collections))
        return
    for col in collections:
        for exam in col['exams']:
            if not exam['tracks']:
                raise ValueError(f'Empty playlist: {col["key"]} / {exam["key"]}')
            identities=[track['id'] for track in exam['tracks']]
            if len(set(identities)) != len(identities):
                raise ValueError(f'Duplicate video: {col["key"]} / {exam["key"]}')
        write(ROOT/f'{col["key"]}.html',render(col))
    write_playlist_page("exam-provider-playlists.html", render_provider_index(collections))

if __name__ == '__main__':
    main()
