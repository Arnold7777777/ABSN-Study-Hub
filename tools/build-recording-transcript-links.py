"""File a verified Drive transcript batch on the ABSN Study Hub."""
from html import escape
import json
from pathlib import Path
import re
import sys
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
INDEX = "recording-transcripts.html"
REGISTRY = ROOT / "tools" / "recording-transcript-links.json"
MARKER = '<!-- recording-transcript-index -->'


def e(value):
    return escape(value, quote=True)


def write(path, content):
    out = content.encode("utf-8")
    if not path.exists() or path.read_bytes() != out:
        path.write_bytes(out)


def anchor(course):
    return course.lower().replace(" ", "-") if course else "unfiled"


def index_page(records):
    groups = {}
    for r in sorted(records, key=lambda item: (not item["course"], item["course"], item["title"].casefold())):
        groups.setdefault(r["course"], []).append(r)
    nav = ' '.join(f'<a class="ms-action" href="#{anchor(course)}">{e(course or "Course to be identified")}</a>'
                   for course in groups)
    sections = []
    for course, entries in groups.items():
        cards = []
        for entry in entries:
            origin = f' <a href="{e(entry["video"])}">Recording</a>' if entry["video"] else ""
            cards.append(f'<li><a class="sb-card-link" href="{e(entry["srt"])}">{e(entry["title"])}</a>{origin}</li>')
        sections.append(f'<section class="sb-exam" id="{anchor(course)}"><h2>{e(course or "Course to be identified")}</h2>'
                        f'<ul class="sb-cards">{"".join(cards)}</ul></section>')
    return ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            '<title>Recording transcripts · ABSN Study Hub</title>'
            '<link rel="stylesheet" href="assets/study-reviews/module-story.css">'
            '<style>body{margin:.75rem;background:#101021;color:#fff6f0}.sb-cards li>a+a{display:inline-flex;'
            'align-items:center;min-height:44px;color:#dccaff;padding:0 .65rem}</style></head>'
            '<body><main class="module-story sb-book"><a class="ms-action" href="lecture-library.html">Lecture Library</a>'
            '<header class="sb-cover"><h1 class="ms-title">Recording transcripts</h1>'
            '<p>Timestamped captions with silent sections omitted.</p></header>'
            f'<nav class="ms-links" aria-label="Courses">{nav}</nav>{"".join(sections)}</main>'
            '<script defer src="absn-top.js"></script></body></html>\n')


def entry_links(records):
    by_id = {r["video_id"]: r for r in records if r["video_id"]}
    ids = '|'.join(re.escape(key) for key in by_id)
    media = re.compile(r'<(?P<tag>a|button)\b[^>]*drive\.google\.com/file/d/(?P<id>'+ids+r')/'
                       r'[^>]*>.*?</(?P=tag)>', re.S) if ids else None
    candidates = {ROOT / p for p in ("lectures.html","lecture-library.html","playlists.html")}
    for pattern in ("nur*-exam-playlists.html","nur*-simple-nursing-playlists.html","nur[0-9]*-m[0-9]*.html"):
        candidates.update(ROOT.glob(pattern))
    candidates.update((ROOT/"module-stories").glob("nur*.html"))
    courses = {r["course"] for r in records if r["course"]}
    topic_pages = {}
    for record in records:
        if not record.get("module"):
            continue
        code = record["course"].split()[-1]
        number = record["module"]
        if code in {"175", "198"}:
            path = ROOT/"module-stories"/f"nur{code}-m{number:02}.html"
        elif code == "258":
            path = next(ROOT.glob(f"nur258-module-{number:02}-*.html"), None)
        else:
            path = ROOT/f"nur{code}-m{number}.html"
        if path:
            topic_pages.setdefault(path, []).append(record)
            candidates.add(path)
    for course in courses:
        code = course.split()[-1]
        candidates.add(ROOT/f"nur{code}.html")
        candidates.add(ROOT/"module-stories"/f"nur{code}.html")
    touched = []
    for path in sorted(candidates):
        if not path.is_file():
            continue
        text = path.read_bytes().decode("utf-8")
        original = text

        def link(match):
            record = by_id[match["id"]]
            tail = match.string[match.end():].lstrip()
            transcript = e(record['srt'].split('?', 1)[0])
            if (' data-transcript=' in match[0] or tail.startswith(f'<a class="batch-transcript" data-for="{match["id"]}"')
                    or tail.startswith((f'<a class="play doc" href="{transcript}"', f'<a class="play doc" href="{transcript}?'))):
                return match[0]
            return (match[0] + f'<a class="batch-transcript" data-for="{match["id"]}" href="{e(record["srt"])}" '
                    'style="display:inline-flex;align-items:center;min-height:44px">Read transcript</a>')

        if media:
            text = media.sub(link, text)
        course_page = re.fullmatch(r"nur(\d{3})(?:-.*)?\.html", path.name)
        course = f"NUR {course_page[1]}" if course_page else ""
        home = path.stem in {"lectures","lecture-library","playlists"}
        course_landing = course in courses and (path.stem == f"nur{course[-3:]}" or "playlist" in path.stem)
        if (home or course_landing) and MARKER not in text:
            url = ("../" if path.parent.name == "module-stories" else "") + INDEX
            if course_landing:
                url += "#" + anchor(course)
            entry = MARKER + f'<p><a class="ms-action" href="{quote(url, safe="/#")}">Recording transcripts</a></p>'
            text = re.sub(r'</h1>', lambda match: match[0] + entry, text, count=1)
        if path in topic_pages:
            items = ''.join(f'<li><a style="display:inline-flex;align-items:center;min-height:44px" href="{e(r["srt"])}">{e(r["title"])}</a></li>' for r in topic_pages[path]
                            if f'class="ms-transcript" href="{e(r["srt"].split("?", 1)[0])}' not in text)
            block = ('<!-- linked-topic-transcripts:start --><details class="ms-toc"><summary>More recordings with transcripts</summary>'
                     f'<ul>{items}</ul></details><!-- linked-topic-transcripts:end -->') if items else ''
            pattern = r'<!-- linked-topic-transcripts:start -->.*?<!-- linked-topic-transcripts:end -->'
            if re.search(pattern, text, re.S):
                text = re.sub(pattern, lambda _: block, text, count=1, flags=re.S)
            else:
                text = re.sub(r'</h1>', lambda match: match[0] + block, text, count=1)
        if text != original:
            write(path, text)
            touched.append(str(path.relative_to(ROOT)))
    return touched


if __name__ == "__main__":
    batch = json.loads(Path(sys.argv[1]).read_bytes()) if len(sys.argv) > 1 else []
    records = {r["video_id"] or r["srt"]:r for r in json.loads(REGISTRY.read_bytes())} if REGISTRY.exists() else {}
    for item in batch:
        records[item["video_id"] or item["srt"]] = item
    all_records = list(records.values())
    write(REGISTRY, json.dumps(all_records, indent=2, ensure_ascii=False) + "\n")
    write(ROOT/INDEX, index_page(all_records))
    print(json.dumps(entry_links(all_records)))
