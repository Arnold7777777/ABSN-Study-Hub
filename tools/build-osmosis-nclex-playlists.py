"""Build focused Osmosis playlists from checked course playlist tracks and chapter ranges."""

import argparse
from html import escape
import json
from pathlib import Path
import re
import subprocess
import sys
from functools import lru_cache
from urllib.parse import quote
import xml.etree.ElementTree as ET

from playlist_runtime import track_seconds
from combined_final_recaps import recap_list, recap_tracks
from vlc_recording_edits import drive_id, load, remap_time

ROOT = Path(__file__).resolve().parents[1]
PAGE = "osmosis-nclex-playlists.html"
SITE = "arnold7777777.github.io/ABSN-Study-Hub"
XSPF = "http://xspf.org/ns/0/"
VLC = "http://www.videolan.org/vlc/playlist/ns/0/"
COMBINED = "nur198-nur258-final"
TRACK = re.compile(r"(?m)^#EXTINF:(-?\d+),([^\n]*)\n((?:#[^\n]*\n)*)([^#\n][^\n]*)")


def selections():
    return json.loads((ROOT / "tools/osmosis-nclex-playlists.json").read_text(encoding="utf-8"))


def pick(source, entries, reference=None):
    original = TRACK.findall(source.read_text(encoding="utf-8-sig"))
    if reference is None:
        reference = original
    if [row[1] for row in original] != [row[1] for row in reference]:
        raise ValueError(f"Track titles or order differ in {source.name}.")
    by_title = {row[1]: row for row in original}
    if len(by_title) != len(original):
        raise ValueError(f"Ambiguous track title in {source.name}.")
    for entry in entries:
        title = entry if isinstance(entry, str) else entry["source_title"]
        seconds, _, options, location = by_title[title]
        seconds = int(seconds)
        if isinstance(entry, dict):
            start, stop = entry["start"], entry["stop"]
            if not 0 <= start < stop or seconds > 0 and stop > seconds:
                raise ValueError(f"Invalid chapter bounds for {title}.")
            title = entry["title"]
            seconds = stop - start
            options = re.sub(r"(?m)^#EXTVLCOPT:(?:start|stop)-time=[^\n]*\n", "", options)
            options += f"#EXTVLCOPT:start-time={start}\n#EXTVLCOPT:stop-time={stop}\n"
        yield seconds, title, options, location


def m3u(title, tracks):
    return "#EXTM3U\n" + f"#PLAYLIST:{title}\n" + "".join(
        f"#EXTINF:{seconds},{display_title(name)}\n{options}{url}\n"
        for seconds, name, options, url in tracks
    )


def xspf(title, tracks):
    playlist = ET.Element("playlist", {"version": "1", "xmlns": XSPF, "xmlns:vlc": VLC})
    ET.SubElement(playlist, "title").text = title
    listing = ET.SubElement(playlist, "trackList")
    for seconds, name, options, url in tracks:
        track = ET.SubElement(listing, "track")
        ET.SubElement(track, "location").text = url
        ET.SubElement(track, "title").text = display_title(name)
        if seconds > 0:
            ET.SubElement(track, "duration").text = str(seconds * 1000)
        if options:
            extension = ET.SubElement(track, "extension", {"application": "http://www.videolan.org/vlc/playlist/0"})
            for option in options.splitlines():
                ET.SubElement(extension, "vlc:option").text = option.removeprefix("#EXTVLCOPT:")
    ET.indent(playlist, space="  ")
    return ET.tostring(playlist, encoding="unicode", xml_declaration=True) + "\n"


def course_exam_label(exam):
    return "Final" if exam == "final" else "Exam " + exam.removeprefix("exam")


def display_title(title):
    title = re.sub(r"^NUR \d+ M\d+(?: / NUR \d+ M\d+)? · ", "", title)
    return title.split(" - Osmosis", 1)[0].strip()


def render_exam(course, exam, data, tracks, *, recaps=()):
    combined = bool(recaps)
    anchor = f"{course}-{exam}"
    filename = f"{anchor}-osmosis-nclex"
    listing = f"playlists/{filename}.m3u"
    published = f"{SITE}/{listing}"
    encoded = quote(f"https://{published}", safe="")
    count = f'{len(tracks)} {"track" if len(tracks) == 1 else "tracks"}'
    if combined:
        minutes = (sum(row[0] for row in tracks) + 30) // 60
        hours, remaining = divmod(minutes, 60)
        duration = f'{hours} h {remaining:02d} min' if hours else f'{remaining} min'
        count += f" · {duration} at 1×"
    label = "Combined final" if combined else course_exam_label(exam)
    items = []
    for seconds, title, options, _ in tracks:
        if title.startswith('Study Hub audio recap · '):
            continue
        runtime = f' · {seconds // 60}:{seconds % 60:02d}' if seconds > 0 else ""
        chapter = " · excerpt" if "stop-time=" in options else ""
        items.append(f"<li>{escape(display_title(title))}{runtime}{chapter}</li>")
    return f"""
    <li id="{anchor}">
      <h3>{label} <span>· {count}</span></h3>
      <p class="provider-topic">{escape(data["topics"])}</p>
      <div class="playlist-actions">
        <a href="{listing}" download>Download M3U</a>
        <a href="playlists/{filename}.xspf" download>Download XSPF</a>
        <a class="vlc" href="intent://{published}#Intent;scheme=https;type=audio/x-mpegurl;package=org.videolan.vlc;S.browser_fallback_url={encoded};end">VLC on Android</a>
        <a class="vlc" href="vlc-x-callback://x-callback-url/stream?url={encoded}">VLC on iPhone</a>
      </div>
      <details><summary>{'Osmosis videos' if combined else 'See tracks'}</summary><ol>{''.join(items)}</ol></details>{chr(10) + '      ' + recap_list(recaps) if recaps else ""}
    </li>"""


def render_page(sections, course_ids):
    picker = '<a href="#nur198-nur258-final">Combined NUR 198 + NUR 258 final</a>' + "".join(
        f'<a href="#{course}">NUR {course[3:]}</a>' for course in course_ids)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Osmosis · High-yield NCLEX playlists</title>
  <link rel="stylesheet" href="assets/exam4-playlists/player.css">
  <link rel="stylesheet" href="assets/exam-video-playlists/player.css">
  <script defer src="assets/vlc/open-playlist.js"></script>
</head>
<body class="exam4-playlist-page exam-video">
<main>
  <header>
    <p><a href="index.html">Study Hub</a> · <a href="exam-provider-playlists.html">Full exam playlists</a></p>
    <h1>Osmosis · High-yield NCLEX playlists</h1>
    <p>Review priority assessments, nursing actions, medication safety and clinical judgment cases. Based on the <a href="https://www.ncsbn.org/publications/2026-nclex-rn-test-plan">2026 NCLEX-RN Test Plan</a> and the Osmosis recordings available for each course.</p>
    <nav class="exam-picker" aria-label="Choose a course">{picker}</nav>
  </header>
  {''.join(sections)}
</main>
</body>
</html>
"""


@lru_cache(maxsize=None)
def source_tracks(name):
    path = ROOT / "playlists" / f"{name}.m3u"
    return {row[1]: row for row in TRACK.findall(path.read_text(encoding="utf-8-sig"))}


def combined_tracks(selection):
    edits = load()
    tracks = []
    for item in selection["tracks"]:
        source = ROOT / "playlists" / f'{item["source"]}.m3u'
        title = item["source_title"]
        if "caption_source" in item:
            original_id = item["caption_source"]
            location = source_tracks(item["source"])[title][3]
            edit = edits[original_id]
            if drive_id(location) != edit["id"]:
                raise ValueError(f"Unexpected recording timeline for {title}.")
            excerpt = {
                "source_title": title,
                "title": item["title"],
                "start": round(remap_time(item["caption_start"], edit)),
                "stop": round(remap_time(item["caption_stop"], edit)),
            }
        else:
            excerpt = title
        seconds, label, options, location = next(pick(source, [excerpt]))
        playback = dict(re.findall(r"#EXTVLCOPT:([\\w-]+)=([^\\n]+)", options))
        if float(playback.get("rate", 1)) != 1.0:
            raise ValueError(f"Unexpected playback speed for {label}.")
        duration = track_seconds(location, label, seconds, playback)
        if duration is None or duration <= 0:
            raise ValueError(f"Missing playback length for {label}.")
        tracks.append((round(duration), label, options, location))
    if len({row[1] for row in tracks}) != len(tracks):
        raise ValueError("Duplicate combined final track titles.")
    return tracks


def build(local=None, combined_only=False):
    output = {}
    sections = []
    courses = selections()
    combined = courses.pop("combined_final")
    for course, content in courses.items():
        exams = []
        for exam, data in content["exams"].items():
            source_name = f'{content["source"]}-{exam}.m3u'
            source = ROOT / "playlists" / source_name
            tracks = list(pick(source, data["tracks"]))
            if local:
                tracks = list(pick(local / source_name, data["tracks"], TRACK.findall(source.read_text(encoding="utf-8"))))
            title = f"NUR {course[3:]} · {course_exam_label(exam)} · Osmosis NCLEX"
            directory = local or ROOT / "playlists"
            prefix = f"{course}-{exam}-osmosis-nclex"
            if not combined_only:
                output[directory / f"{prefix}.m3u"] = m3u(title, tracks)
                output[directory / f"{prefix}.xspf"] = xspf(title, tracks)
            exams.append(render_exam(course, exam, data, tracks))
        sections.append(
            f'<section class="exam-list" id="{course}">'
            f'<h2>NUR {course[3:]} · {escape(content["title"])}</h2>'
            f'<p><a href="{content["source"]}.html">Full NUR {course[3:]} Osmosis playlists</a></p>'
            f'<ul class="provider-exams">{"".join(exams)}</ul></section>'
        )
    if not local:
        tracks = combined_tracks(combined)
        recaps = list(recap_tracks())
        tracks.extend((round(row['seconds']), row['title'], '#EXTVLCOPT:rate=1.0\n', row['url'])
                      for row in recaps)
        title = "NUR 198 + NUR 258 · High-yield combined final · Osmosis"
        directory = ROOT / "playlists"
        output[directory / f"{COMBINED}-osmosis-nclex.m3u"] = m3u(title, tracks)
        output[directory / f"{COMBINED}-osmosis-nclex.xspf"] = xspf(title, tracks)
        card = render_exam("nur198-nur258", "final", combined, tracks, recaps=recaps)
        sections.insert(0, f'<section class="exam-list" aria-labelledby="combined-final-heading">'
                        '<h2 id="combined-final-heading">NUR 198 + NUR 258 · High-yield final</h2>'
                        f'<ul class="provider-exams">{card}</ul>'
                        '<p><a href="study-reviews/nur198-final-simple.html#quick-guide">NUR 198 final topics</a> · '
                        '<a href="study-reviews/nur258-final-simple.html#quick-guide">NUR 258 final topics</a></p></section>')
        output[ROOT / PAGE] = render_page(sections, courses)
    return output


def without_site_navigation(page):
    return re.sub(
        r'<style id="absnBackCss">.*?</style>\n?'
        r'|<nav class="absn-back (?:top|bottom)".*?</nav>\n?'
        r'|<script defer src="absn-top\.js"></script>\n?',
        "",
        page,
        flags=re.S,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--local", type=Path, help="Build companion files from the installed Windows playlists.")
    parser.add_argument("--combined-only", action="store_true", help="Write the combined final files and index page.")
    args = parser.parse_args()
    if args.local and args.combined_only:
        parser.error("--combined-only uses the published streaming recordings.")
    outputs = build(args.local, args.combined_only)
    stale = []
    for path, content in outputs.items():
        if args.check:
            current = path.read_text(encoding="utf-8") if path.exists() else ""
            if path.name == PAGE:
                current = without_site_navigation(current)
            if current != content:
                stale.append(path.name)
        else:
            path.write_text(content, encoding="utf-8", newline="\n")
    if not args.check and not args.local:
        for script in ("wire-back-links.py", "wire-top-arrow.py"):
            subprocess.run([sys.executable, str(ROOT / "tools" / script), "--only", PAGE], check=True)
    if stale:
        print("Stale outputs:", ", ".join(stale))
    else:
        print(f"Verified {len(outputs)} outputs." if args.check else f"Built {len(outputs)} outputs.")
    return bool(stale)


if __name__ == "__main__":
    raise SystemExit(main())
