"""Build the user's verified NotebookLM audio playlists, grouped by course and exam."""
import json
from html import escape
from pathlib import Path
from runpy import run_path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / 'tools/notebooklm-audio.json'
EXAMS = {
    '198': [(1, 3), (4, 6), (7, 8), (9, 10), (11, 12)],
    '234': [(1, 4), (5, 7), (8, 10), (11, 13)],
    '235': [(1, 4), (5, 7), (8, 9), (10, 12)],
    '258': [(1, 3), (4, 6), (7, 8), (9, 10), (11, 12)],
}
BASENAME = 'notebooklm-playlists'


def module_label(modules):
    if len(modules) == 1:
        return f'Module {modules[0]}'
    if len(modules) > 1:
        return 'Modules ' + ', '.join(str(n) for n in modules)
    return 'Course review'


def ordered(rows):
    return sorted(rows, key=lambda row: (row['modules'][0] if row['modules'] else 99, row['title'].casefold()))


def playlists(course, tracks):
    groups = [('comprehensive', 'Comprehensive review', ordered(tracks), 'All verified audio')]
    for n, (first, last) in enumerate(EXAMS[course], 1):
        selected = [t for t in tracks if t.get('exam') == n or any(first <= m <= last for m in t['modules'])]
        groups.append((f'exam{n}', f'Exam {n}', ordered(selected), f'Modules {first}–{last}'))
    last_numbered_module = EXAMS[course][-1][-1]
    remaining = ordered(t for t in tracks if any(m > last_numbered_module for m in t['modules']))
    if remaining:
        groups.append(('final-topics', 'Final topics', remaining, f'Modules {last_numbered_module + 1} and later'))
    return groups


def render():
    tracks_by_course = json.loads(SOURCES.read_text(encoding='utf8'))
    base = run_path(str(ROOT / 'tools/build-exam-video-playlists.py'))
    rows = []
    course_blocks = []
    for course in EXAMS:
        actual = tracks_by_course[course]
        if len({t['id'] for t in actual}) != len(actual):
            raise ValueError(f'Duplicate recording in NUR {course}')
        blocks = []
        unavailable = []
        for key, label, tracks, modules in playlists(course, actual):
            if not tracks:
                unavailable.append(label)
                continue
            folder_path = f'playlists/nur{course}-notebooklm-{key}'
            media = [{'id': t['id'],
                      'title': f"{'Exam '+str(t['exam']) if t.get('exam') and not t['modules'] else module_label(t['modules'])} · {t['title']}",
                      'rate': 1.0} for t in tracks]
            base['files'](f'NUR {course} · NotebookLM · {label}', media, ROOT / folder_path, online=True)
            rows.append({'course': course, 'key': key, 'label': label, 'modules': modules, 'count': len(tracks),
                         'file': folder_path + '.m3u'})
            summary = ('1 episode' if len(tracks)==1 else f'{len(tracks)} episodes')
            bullets = ''.join(f'<li><a href="{escape(base["view"](t["id"]), quote=True)}">{escape(t["title"])}</a></li>'
                              for t in media)
            blocks.append(f'<article id="nur{course}-{key}" class="exam-list"><h3>{escape(label)}</h3>'
                          f'<p>{escape(modules)} · {summary}</p><div class="playlist-actions">'
                          f'{base["phone_buttons"](folder_path+".m3u")}'
                          f'<a href="{folder_path}.m3u" download>Download M3U for VLC</a>'
                          f'<a href="{folder_path}.xspf" download>Download XSPF</a></div>'
                          f'<details><summary>Episodes in this playlist</summary><ol>{bullets}</ol></details></article>')
        missing = f'<p>Audio still to locate for {", ".join(unavailable)}.</p>' if unavailable else ''
        course_blocks.append(f'<section id="nur{course}" class="course-help"><h2>NUR {course}</h2>{missing}'+''.join(blocks)+'</section>')
    nav = ''.join(f'<a href="#nur{c}">NUR {c}</a>' for c in EXAMS)
    page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>NotebookLM audio playlists · ABSN Study Hub</title>
<link rel="stylesheet" href="assets/exam4-playlists/player.css"><link rel="stylesheet" href="assets/exam-video-playlists/player.css">
<style>.exam-video main{{overflow-wrap:anywhere}}.exam-video .course-help{{scroll-margin-top:5rem}}.exam-video .course-help > h2{{color:#ffe1a4;margin-top:2rem}}.exam-video .exam-list li a{{display:inline-flex;align-items:center;min-height:44px}}.exam-video .exam-list li{{margin:.25rem 0}}</style>
<script defer src="assets/exam-video-playlists/player.js"></script><script defer src="absn-top.js"></script></head>
<body class="exam4-playlist-page exam-video"><main id="main"><header><h1>NotebookLM audio playlists</h1>
<p>Choose a course, then play the comprehensive review or an exam playlist. Episodes play at 1×, in module order.</p>
<nav class="exam-picker" aria-label="Choose a course">{nav}</nav></header>
{''.join(course_blocks)}</main></body></html>'''
    base['write'](ROOT / f'{BASENAME}.html', page)
    return rows


if __name__ == '__main__':
    print(json.dumps(render(), ensure_ascii=False))
