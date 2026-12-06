"""Build focused Osmosis playlists from checked course playlist tracks and chapter ranges."""

import argparse
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import quote
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
PAGE = "osmosis-nclex-playlists.html"
SITE = "arnold7777777.github.io/ABSN-Study-Hub"
XSPF = "http://xspf.org/ns/0/"
VLC = "http://www.videolan.org/vlc/playlist/ns/0/"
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


def render_exam(course, exam, data, tracks):
    anchor = f"{course}-{exam}"
    filename = f"{anchor}-osmosis-nclex"
    listing = f"playlists/{filename}.m3u"
    published = f"{SITE}/{listing}"
    encoded = quote(f"https://{published}", safe="")
    count = f'{len(tracks)} {"track" if len(tracks) == 1 else "tracks"}'
    items = []
    for seconds, title, options, _ in tracks:
        runtime = f' · {seconds // 60}:{seconds % 60:02d}' if seconds > 0 else ""
        chapter = " · excerpt" if "stop-time=" in options else ""
        items.append(f"<li>{escape(display_title(title))}{runtime}{chapter}</li>")
    return f"""
    <li id="{anchor}">
      <h3>{course_exam_label(exam)} <span>· {count}</span></h3>
      <p class="provider-topic">{escape(data["topics"])}</p>
      <div class="playlist-actions">
        <a href="{listing}" download>Download M3U</a>
        <a href="playlists/{filename}.xspf" download>Download XSPF</a>
        <a class="vlc" href="intent://{published}#Intent;scheme=https;type=audio/x-mpegurl;package=org.videolan.vlc;S.browser_fallback_url={encoded};end">VLC on Android</a>
        <a class="vlc" href="vlc-x-callback://x-callback-url/stream?url={encoded}">VLC on iPhone</a>
      </div>
      <details><summary>See tracks</summary><ol>{''.join(items)}</ol></details>
    </li>"""


def render_page(sections, course_ids):
    picker = "".join(f'<a href="#{course}">NUR {course[3:]}</a>' for course in course_ids)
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


def build(local=None):
    output = {}
    sections = []
    courses = selections()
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
        output[ROOT / PAGE] = render_page(sections, courses)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--local", type=Path, help="Build companion files from the installed Windows playlists.")
    args = parser.parse_args()
    outputs = build(args.local)
    stale = []
    for path, content in outputs.items():
        if args.check:
            if not path.exists() or path.read_text(encoding="utf-8") != content:
                stale.append(path.name)
        else:
            path.write_text(content, encoding="utf-8", newline="\n")
    if stale:
        print("Stale outputs:", ", ".join(stale))
    else:
        print(f"Verified {len(outputs)} outputs." if args.check else f"Built {len(outputs)} outputs.")
    return bool(stale)


if __name__ == "__main__":
    raise SystemExit(main())
