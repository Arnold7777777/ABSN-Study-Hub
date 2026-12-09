"""Build the illustrated lesson openings from the reviewed module and media catalogues."""
import argparse
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha1
from pathlib import Path
import json
import re
from runpy import run_path
from urllib.parse import parse_qs, urlsplit

from bs4 import BeautifulSoup
from openpyxl import load_workbook
from clinical_abbreviations import expand_card
from concise_guides import catalogue, e, postpartum_bullets, storybook_art
from module_recording_links import recording_groups
from storybook_resources import course_book, shelf
from storybook_checklist import mcr_checklist, study_checklist

ROOT = Path(__file__).resolve().parents[1]
VISUALS = run_path(str(ROOT / "tools/build-simple-exams.py"))
handout, memory = VISUALS["handout"], VISUALS["memory"]
OPENINGS = json.loads((ROOT / "tools/module-story-openings.json").read_text(encoding="utf-8"))
PRIOR_TOPICS = json.loads((ROOT / "tools/prior-course-topics.json").read_bytes())
PRIOR_SCENES = json.loads((ROOT / "tools/prior-module-scenes.json").read_bytes())
START = "<!-- module-story:start -->"
END = "<!-- module-story:end -->"
CSS = "assets/study-reviews/module-story.css"
PRIOR = {
    "175": ("Psychiatric–Mental Health Nursing", "NUR-175-Study-Guide/index.html", [3, 7, 10]),
    "198": ("Adult Medical–Surgical Nursing", "NUR-198-Study-Guide/NUR198%20Study%20Hub.html", [3, 6, 8, 10, 12]),
}
SUPPLEMENTAL_VIDEOS = {
    ("175", 3): [
        ("https://leveluprn.com/blogs/psychiatric-mental-health/4-principles-nurse-client-relationship-therapeutic-communication",
         "Nurse–client relationship and therapeutic communication", "Level Up RN · video and transcript", "")
    ],
    ("175", 4): [
        ("https://www.youtube.com/watch?v=92NsfZ6EEuE", "Mental status examination", "Level Up RN", ""),
        ("https://thehub.utoronto.ca/psychiatry/mental-status-examination/", "Mental status examination video examples",
         "University of Toronto Faculty of Medicine", ""),
    ],
    ("175", 8): [
        ("https://www.youtube.com/watch?v=M70q5UYGEaI", "Bipolar disorder and nursing care", "Level Up RN", ""),
        ("https://leveluprn.com/blogs/psychiatric-mental-health/15-therapies-ect-vns", "ECT and vagus nerve stimulation",
         "Level Up RN · video and transcript", ""),
    ],
    ("175", 9): [
        ("https://www.youtube.com/watch?v=UyY3VVumHvM", "Schizophrenia and nursing care", "Level Up RN", "")
    ],
}
COURSES = {
    "234": "Maternal–Newborn Nursing", "235": "Pediatric Nursing",
    "258": "Complex Adult Health", **{code: name for code, (name, _, _) in PRIOR.items()},
}
ORIGINAL_TEXT = "Read the full module"
NOTES_ID = '<div class="ms-full-anchor" id="module-full-notes" tabindex="-1"></div>'
RECORDINGS_ID = '<div class="ms-full-anchor" id="module-recordings" tabindex="-1"></div>'


def parse(raw):
    return BeautifulSoup(raw, "html.parser")


def read(relative):
    return (ROOT / relative).read_text(encoding="utf-8")


def action(url, label, kind="ms-action"):
    return f'<a class="{kind}" href="{e(url)}">{e(label)}</a>'


def figures(markup, prefix):
    if prefix:
        return markup
    return re.sub(r'(href|src)="\.\./', r'\1="', markup)


class LessonPictures:
    """Keep one copy of a plate in the illustrated lesson and retain distinct notes and links."""

    def __init__(self):
        self.shown = {}

    def add(self, markup, scope=''):
        result = []
        for item in parse(markup).select('figure'):
            image = item.find('img', src=True)
            if not image:
                result.append(str(item))
                continue
            key = image['src']
            if scope and key in self.shown:
                key = scope + key
            caption = item.find('figcaption')
            caption_text = ' '.join(caption.stripped_strings) if caption else ''
            links = {a['href']: a for a in item.select('a[href]')}
            previous = self.shown.get(key)
            if previous:
                anchor, captions, destinations = previous
                alternate_links = [str(a) for url, a in links.items() if url not in destinations]
                if caption_text not in captions or alternate_links:
                    # A cover can reuse the illustration while the chapter still needs its mnemonic key.
                    for a in list(caption.find_all('a')) if caption else ():
                        a.extract()
                    note = caption.get_text(' ', strip=True) if caption and caption_text not in captions else ''
                    if note or alternate_links:
                        result.append(f'<p class="ms-shared-figure">{e(note)} '
                                      + action('#' + anchor, 'See the illustration', 'ms-text-link')
                                      + (' ' + ' '.join(alternate_links) if alternate_links else '') + '</p>')
                captions.add(caption_text)
                destinations.update(links)
                continue
            anchor = 'story-picture-' + sha1(key.encode('utf-8')).hexdigest()[:12]
            item['id'] = anchor
            self.shown[key] = (anchor, {caption_text}, set(links))
            image_link = image.find_parent('a')
            if image_link and caption and caption.find('a', href=image_link.get('href')):
                image_link.unwrap()
            result.append(str(item))
        return ''.join(result)


def visual_pair(topic, course, prefix, pictures):
    cue = topic_picture(topic)
    if companion := topic.get("companion_visual"):
        cue = figure(companion) + cue
    original = handout(course, topic["sn"], topic.get("sn_note", "")) if topic.get("sn") else ""
    if detail := topic.get("handout"):
        # Prefer the full-size copy when both entries point to the same Drive handout.
        destination = urlsplit(detail.get("href", ""))
        if destination.netloc == "drive.google.com" and destination.path.startswith("/file/d/"):
            link = parse(original).find("a", href=True)
            if link:
                source = urlsplit(link["href"])
                if source.netloc == destination.netloc and source.path == destination.path:
                    original = ""
        original += figure(detail)
    for title in topic.get("sn_also", []):
        original += handout(course, title)
    if topic.get("postpartum_review"):
        plates = pictures.add(figures(cue, prefix)) + pictures.add(figures(original, prefix), topic["id"])
    else:
        plates = pictures.add(figures(cue + original, prefix))
    return f'<div class="ms-images">{plates}</div>' if plates else ''


def topic_picture(topic):
    if topic.get("memory"):
        return memory(topic["memory"])
    if topic.get("visual"):
        return figure(topic["visual"])
    return ''


def cover_picture(markup, title):
    doc = parse(markup)
    image = doc.find('img')
    if not image:
        return ''
    target = image.find_parent('a')
    href = target.get('href') if target else image['src']
    original_caption = doc.find('figcaption')
    caption = (original_caption.decode_contents() if original_caption else
               f'Study Hub visual · {e(title)} {action(href, "Open full size", "ms-full-size")}')
    return f'<figure class="ms-cover"><a href="{e(href)}">{image}</a><figcaption>{caption}</figcaption></figure>'


def figure(detail):
    source = '../' + detail['src']
    target = detail.get('href', detail['src'])
    target = target if target.startswith('https://') else '../' + target
    caption = detail.get('caption', 'Study Hub visual')
    return (f'<figure><a href="{e(target)}"><img src="{e(source)}" width="{e(detail["width"])}" '
            f'height="{e(detail["height"])}" alt="{e(detail.get("alt", caption))}" loading="lazy" decoding="async"></a>'
            f'<figcaption>{e(caption)} {action(target, "Open full size", "ms-full-size")}</figcaption></figure>')


def topic_map(course):
    work = defaultdict(list)
    for topic in catalogue(course)["topics"]:
        number = topic["module"]
        if course == "234":
            # The concise review follows the faculty outline. These pages are named by subject.
            direct = re.match(r'nur234-m(\d+)\.html', topic['source'])
            if direct and number in (2, 3, 4, 6, 7, 11, 12, 13):
                number = int(direct[1])
            if topic["module"] == 9 and topic["id"].startswith("234-"):
                slug = topic['source'].rsplit('-', 1)[-1]
                if slug in ("ectopic", "gtd", "previa", "abruption", "cervical", "dic", "abortion"):
                    number = 8
            if topic["module"] == 9 and any(x in topic["title"].lower() for x in ("abortion", "ectopic", "trophoblastic", "previa", "abruption", "cervical", "coagulation")):
                number = 8
            if topic["module"] == 8 and "hypertensive" in topic["title"].lower():
                number = 9
            if topic["module"] in (11, 12) and any(x in topic["title"].lower() for x in ("lactation", "nutrition", "breastfeeding", "engorgement", "formula")):
                number = 13
            if topic["module"] == 12:
                number = 14 if topic["title"] in ("Infant with illness/physical challenge", "Neonatal death") else 11
            if topic["module"] == 13:
                number = 14 if any(x in topic["title"].lower() for x in ("bilirubin", "gestational age", "respiratory distress", "meconium", "apnea", "sudden infant", "infection", "withdrawal")) else 12
        work[number].append(topic)
    return work


def clean_title(value):
    return re.sub(r'^[▶\ufe0f\s]+|^Watch\s*·\s*', '', value).strip()


def media_links(links):
    for link in links:
        address = link.get("href", "")
        if not re.match(r'https://(?:drive\.google\.com/file/d/|(?:www\.)?youtube\.com/(?:watch|playlist)\?|youtu\.be/)', address):
            continue
        title_node = link.select_one('.rt')
        source_node = link.select_one('.rl')
        title = clean_title(title_node.get_text(" ", strip=True) if title_node else link.get_text(" ", strip=True))
        source = source_node.get_text(" ", strip=True) if source_node else ""
        if source and title.endswith(source):
            title = title[:-len(source)].strip()
        if title and not re.search(r'\b(?:transcript|audio only)\b', title, re.I):
            yield (address, title, source, link.get("data-transcript", ""))


def recording_key(address):
    parsed = urlsplit(address)
    host = parsed.netloc.lower().removeprefix('www.')
    if host == 'drive.google.com' and (match := re.match(r'/file/d/([^/]+)', parsed.path)):
        return 'drive', match[1]
    if host == 'youtu.be':
        return 'youtube', parsed.path.strip('/')
    if host == 'youtube.com' and parsed.path == '/watch':
        identity = parse_qs(parsed.query).get('v')
        if identity:
            return 'youtube', identity[0]
    return 'url', address


def watch_box(items, library, heading, featured_only=False, title='Watch the lesson', section_id=''):
    # Show a named topic first when the only other choices are "Day 1" and "Day 2".
    unique = {}
    for item in items:
        key = recording_key(item[0])
        if key not in unique or (item[3] and not unique[key][3]):
            unique[key] = item
    items = list(unique.values())
    if not items:
        return '' if featured_only else action(library, 'Browse recordings')
    items.sort(key=lambda it: (not bool(it[3]), bool(re.fullmatch(r'Day [12]', it[1]))))
    cards = []
    for address, title, source, transcript in items:
        extra = f'<span class="ms-source">{e(source)}</span>' if source else ''
        provider, identity = recording_key(address)
        thumb = (f'https://i.ytimg.com/vi/{identity}/mqdefault.jpg' if provider == 'youtube'
                 else f'https://drive.google.com/thumbnail?id={identity}&sz=w360' if provider == 'drive' else '')
        artwork = (f'<span class="sb-video-thumb"><img src="{e(thumb)}" alt="" width="320" height="180" loading="lazy" decoding="async"></span>'
                   if thumb and not cards else '')
        if artwork:
            embed = (f'https://www.youtube-nocookie.com/embed/{identity}' if provider == 'youtube'
                     else f'https://drive.google.com/file/d/{identity}/preview')
            extra += ('<details class="vprev sb-reveal"><summary>Preview the recording</summary>'
                      f'<div class="vprevb" data-type="video" data-src="{e(embed)}" data-open="{e(address)}"></div></details>')
        if transcript:
            extra += action(transcript, "Read timestamped transcript", "ms-transcript")
        transcript_attr = f' data-transcript="{e(transcript)}"' if section_id and transcript else ''
        cards.append(f'<div class="ms-video"><a class="ms-action" href="{e(address)}"{transcript_attr}>{artwork}<span>{e(title)}</span></a>{extra}</div>')
    extra = ''
    if len(cards) > 2:
        extra = '<details><summary>More recordings</summary><div class="ms-watch-list">' + ''.join(cards[2:]) + '</div></details>'
    content = '<div class="ms-watch-list">' + ''.join(cards[:2]) + '</div>' + extra
    library_link = '' if featured_only else action(library, "Open the lecture library")
    section_attr = f' id="{e(section_id)}"' if section_id else ''
    return (f'<section class="ms-videos"{section_attr} aria-label="{e(title if section_id else "Module videos")}"><{heading}>{e(title)}</{heading}>'
            + content + library_link + '</section>')


def topic_chapter(topic, course, prefix, pictures, source_link):
    key = "story-" + topic["id"]
    cover = f'<p>{e(" · ".join(topic["covers"]))}</p>' if len(topic.get("covers", [])) > 1 else ""
    teaching = (
        f'<p>{e(topic["recognize"])}</p>'
        f'<p class="ms-priority"><strong>What the nurse does</strong><br>{e(topic["act"])}</p>'
        f'<p><strong>Remember</strong> {e(topic["remember"])}</p>'
    )
    visuals = visual_pair(topic, course, prefix, pictures)
    if topic.get("postpartum_review"):
        body = postpartum_bullets(topic["postpartum_review"]) + visuals
    elif topic.get("checks"):
        body = checklist_teaching(topic, "ms-priority") + visuals
    else:
        body = f'{visuals}{cover}{teaching}'
    return expand_card('<details class="ms-chapter ms-topic">'
            f'<summary><h3>{e(topic["title"])}</h3></summary><div class="ms-topic-body" id="{e(key)}">'
            f'{body}{source_link}</div></details>')


def checklist_teaching(topic, callout_class):
    urgent = ''.join(f'<li>{e(sign)}</li>' for sign in topic["urgent_signs"])
    checks = ''.join(f'<li><strong>{e(label)}.</strong> {e(note)}</li>' for label, note in topic["checks"])
    return (f'<div class="{callout_class}"><strong>Urgent assessment</strong><ul>{urgent}</ul></div>'
            f'<p><strong>What the nurse checks</strong></p><ul>{checks}</ul>')


def chapter_sources(topics, file):
    paths = [('#' + src.split('#', 1)[1]) if src.startswith(file + '#') else src
             for src in (topic['source'] for topic in topics)]
    totals = Counter(paths)
    used = set()
    for target in paths:
        if target != file and target not in used:
            used.add(target)
            label = 'Full notes for these topics' if totals[target] > 1 else 'Read the full explanation'
            yield action(target, label)
        else:
            yield ''


def missing_handouts(topics):
    missing = [t['title'] for t in topics if not (t.get('sn') or t.get('sn_also')
               or 'Simple Nursing original' in t.get('handout', {}).get('caption', ''))]
    if not missing:
        return ''
    return ('<details class="ms-toc"><summary>Topics without a Simple Nursing handout</summary><ul>'
            + ''.join(f'<li>{e(title)}</li>' for title in missing) + '</ul></details>')


def story(course, number, full, items, library, chapters, index, cover='', prior_final=False, module_recordings=False, resources='', reviews=(), checklist=''):
    title, opening = OPENINGS[course][number - 1]
    course_label = f"NUR {course} · " + ("Final review" if prior_final else f"Module {number}")
    role = "h1" if course in PRIOR else "h2"
    watch_heading = "h2" if role == "h1" else "h3"
    player = ''
    recordings_target = '#module-recordings' if module_recordings else library
    if not module_recordings and (items or reviews):
        panels = watch_box(items, library, watch_heading, featured_only=not items)
        if reviews:
            panels = watch_box(reviews, library, watch_heading, featured_only=True, title='Review videos', section_id='review-videos') + panels
        player = ('<section id="module-recordings" class="ms-recording-list" tabindex="-1" aria-label="Module recordings">'
                  + action('#story-heading', 'Back to the storybook') + panels + '</section>')
        recordings_target = '#module-recordings'
    recordings = action(recordings_target, 'All module recordings')
    return (f'<section class="module-story sb-{course}" id="module-story" aria-labelledby="story-heading"><header class="sb-cover">'
            f'<p class="ms-label">{e(course_label)} · Illustrated study</p>'
            f'<{role} class="ms-title" id="story-heading">{e(title)}</{role}></header>'
            '<div class="ms-feature">' + cover + '<div>'
            f'<p>{e(opening)}</p><nav class="ms-links" aria-label="Module study navigation">{recordings}{action(full, ORIGINAL_TEXT)}'
            f'{action(index, "Choose another module")}'
            + (action('#study-previews', 'Preview study materials') if resources else '')
            + '</nav></div></div>'
            + checklist + resources + chapters + player + '</section>')


def lecture_links(lectures, week):
    tag = lectures.find(id=week)
    if tag is None:
        return []
    container = tag if 'wk' in tag.get('class', []) else tag.find_parent(class_='wk')
    return list(media_links(container.select("a.rec") if container else []))


def module_review_links(lectures, group_id):
    if group_id not in recording_groups():
        return []
    section = lectures.find(id=group_id)
    return list(media_links(section.select('a.rec'))) if section else []


@lru_cache
def review_videos(course):
    workbook = load_workbook(ROOT / 'files/NUR-Lecture-Library.xlsx', read_only=True)
    source = workbook[f'NUR{course} Review videos']
    items = defaultdict(list)
    for values in source.iter_rows(min_row=6, values_only=True):
        if len(values) < 6 or not values[1] or not values[3]:
            continue
        module = re.fullmatch(r'Module 0?(\d+)', str(values[1]))
        recording = re.match(r'=HYPERLINK\("(https://(?:www\.youtube\.com/watch\?|youtu\.be/|drive\.google\.com/file/d/)[^"]+)","([^"]*)"\)', str(values[3]), re.I)
        if not module or not recording or not re.search(r'watch|video|youtube', recording[2], re.I):
            continue
        text = str((values[5] if course == '198' else values[4]) or values[4] or '')
        title = text.split(' · ', 1)[0].strip()
        if len(title) > 135:
            title = title.split(' — ', 1)[0]
        if title:
            source_label = str(values[2] or '')
            items[int(module[1])].append((recording[1], title, source_label, ''))
    workbook.close()
    return items


def prior_chapters(course, number):
    bands = PRIOR[course][2]
    exam = next((f'exam{i}' for i, limit in enumerate(bands, 1) if number <= limit), 'final')
    file = f'study-reviews/nur{course}-{exam}-simple.html'
    doc = parse(read(file))
    if number == 14 and course == "198":
        links = [(f'nur{course}-m{m:02}.html', f'Module {m} · {title}')
                 for m, (title, _) in enumerate(OPENINGS[course][:-1], 1)]
        cards = ''.join(action(link, title) for link, title in links)
        image = doc.select_one('.art-plate img')
        cover = cover_picture(str(image), 'Adult Health course mosaic') if image else ''
        guide = action('../' + file, 'Read the concise final guide')
        return f'<section class="ms-chapter"><h2>Revisit the course</h2>{guide}<div class="ms-watch-list">{cards}</div></section>', cover
    review_number = min(number, 13)
    original = doc.find(id=f'topic-{review_number}')
    heading = original.find(['h3', 'summary']).get_text(" ", strip=True).split(' · ', 1)[-1]
    illustration = next((node for node in original.select('figure') if 'memory picture' in node.get_text(" ", strip=True)), None)
    pictures = LessonPictures()
    cover = pictures.add(cover_picture(str(illustration), heading)) if illustration else ''
    images = pictures.add(''.join(str(item) for item in original.select('figure')))
    facts = ''.join(f'<p>{e(node.get_text(" ", strip=True))}</p>' for node in original.select('ul.guide-details > li'))
    lesson = PRIOR_TOPICS[course][review_number - 1]
    priority = f'<p class="ms-priority"><strong>What the nurse does</strong><br>{e(lesson["action"])}</p>'
    check = f'<p><strong>What to check next</strong><br>{e(lesson["outcome"])}</p>'
    chapter = f'<article class="ms-chapter"><h2>{e(heading)}</h2><div class="ms-images">{images}</div>{facts}{priority}{check}'
    chapter += action('../' + file + f'#topic-{review_number}', "Read the concise review")
    if number == 14:
        chapter += action('../' + file, "Open the cumulative final review")
    chapter += '</article>'
    art = storybook_art()
    if opening := art['openings'].get(f'nur{course}-m{number:02}'):
        chapter += '<div class="ms-story-opening">' + figure(opening) + '</div>'
    for i, (title, text) in enumerate(PRIOR_SCENES[course][number - 1], 1):
        key = f'scene-{i}'
        illustration = figure(art['prior'][f'nur{course}-m{number:02}-{key}'])
        chapter += (f'<article class="ms-chapter" id="{key}"><h2>{e(title)}</h2>'
                    f'<div class="ms-scene-layout">{illustration}<p>{e(text)}</p></div></article>')
    return chapter, cover


def final_chapters(course, paths):
    links = ''.join(action(file, f'Module {m} · {OPENINGS[course][m-1][0]}') for m, file in paths.items() if m < 14)
    return f'<section class="ms-chapter"><h3>Return to any chapter</h3><div class="ms-watch-list">{links}</div></section>'


def write(path, new, checking):
    before = path.read_bytes().decode("utf-8") if path.exists() else ""
    if path.parent.name == "module-stories":
        # The shared back-link generator owns these bars and its stylesheet.
        before = before.replace('\r\n', '\n')
        before = re.sub(r'<style\b[^>]*\bid="absnBackCss"[^>]*>.*?</style>\r?\n?', '', before, flags=re.S)
        before = re.sub(r'\r?\n?<nav\b[^>]*\bclass="absn-back (?:top|bottom)"[^>]*>.*?</nav>', '', before, flags=re.S)
        before = re.sub(r'\r?\n(?=</body>)', '', before)
    if before.replace('\r\n', '\n') == new.replace('\r\n', '\n'):
        return False
    if checking:
        print(f"Stale {path.relative_to(ROOT)}")
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(new.encode("utf-8"))
    return True


def install(absolute, raw, panel, checking, module_recordings):
    raw = re.sub(r'\r?\n' + re.escape(START) + '.*?' + re.escape(END) + r'\r?\n?', '', raw, flags=re.S)
    link = f'<link rel="stylesheet" href="{CSS}" data-module-story-css>'
    raw = re.sub(re.escape(link) + r'\r?\n?', '', raw)
    for script in ('absn-vprev.js', 'assets/study-reviews/module-story.js'):
        if f'src="{script}"' not in raw:
            raw = raw.replace('</body>', f'<script defer src="{script}"></script></body>', 1)
    raw = raw.replace(RECORDINGS_ID, '')
    if module_recordings:
        slot = re.search(r'<div\b[^>]*\bdata-slot="lectures"[^>]*>', raw)
        raw = raw[:slot.start()] + RECORDINGS_ID + raw[slot.start():]
    header = re.search(r'<h1\b.*?</h1>', raw, re.I | re.S)
    if not header:
        raise ValueError(f'Missing module heading: {absolute}')
    before = raw[:header.start()]
    opening_header = before.lower().rfind('<header') > before.lower().rfind('</header>')
    end = raw.lower().find('</header>', header.end()) + len('</header>') if opening_header else header.end()
    insert = '\n' + START + '\n' + panel + '\n' + NOTES_ID + '\n' + END + '\n'
    return write(absolute, (raw[:end] + insert + raw[end:]).replace('</head>', link + '\n</head>', 1), checking)


def shell(title, body):
    return ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{e(title)} · ABSN Study Hub</title><link rel="stylesheet" href="../{CSS}">'
            '<style>body{margin:0;padding:0 .5rem;background:#100f20;color:#fff6f0}</style></head>'
            f'<body><main>{body}</main><script defer src="../absn-top.js"></script>'
            '<script defer src="../absn-vprev.js"></script>'
            '<script defer src="../assets/study-reviews/module-story.js"></script></body></html>\n')


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    lectures = parse(read("lectures.html"))
    paths = {}
    covers = defaultdict(dict)
    maternal = defaultdict(list)
    changed = 0
    for course in ("234", "235", "258"):
        paths[course] = {m: next(ROOT.glob(f'nur258-module-{m:02}-*.html')).name if course == "258"
                         else f'nur{course}-m{m}.html' for m in range(1, 15)}
        topics = topic_map(course)
        targets = {topic['id']: paths[course][number]
                   for number, items in topics.items() for topic in items}
        entries = catalogue(course)['topics']
        for number, file in paths[course].items():
            raw = read(file)
            doc = parse(raw)
            anchor = f'nur{course}-m{number}'
            has_recordings = bool(doc.select_one('[data-slot=lectures] a.rec'))
            watch = list(media_links(doc.select('[data-slot=lectures] a.rec')))[:1] if has_recordings else lecture_links(lectures, anchor)
            library = f'lectures.html#{anchor}' if lectures.find(id=anchor) else 'lectures.html'
            curated = topics[number]
            cover_topic = next((t for t in curated if t.get('memory') and not t['memory'].startswith('cue:')), None)
            cover_topic = cover_topic or (curated[0] if curated else None)
            cover = cover_picture(figures(topic_picture(cover_topic), ''), cover_topic['title']) if cover_topic else ''
            if not cover and number == 14:
                final = parse(read(f'study-reviews/nur{course}-final-simple.html'))
                art = final.select_one('.art-plate')
                if art:
                    cover = cover_picture(figures(str(art), ''), f'NUR {course} final review')
            pictures = LessonPictures()
            cover = pictures.add(cover)
            body = ''.join(topic_chapter(topic, course, "", pictures, source)
                           for topic, source in zip(curated, chapter_sources(curated, file)))
            if number == 14:
                body += final_chapters(course, paths[course])
            body += missing_handouts(curated)
            if (image := parse(cover).find('img', src=True)):
                covers[course][number] = image['src']
            if course == '234':
                for topic in curated:
                    maternal[topic['module']].append((topic, file))
            previews = shelf(course, number, file, '', cover + body, curated if course != '234' else [], doc)
            panel = story(course, number, '#module-full-notes', watch, library,
                          body, f'module-stories/nur{course}.html', cover,
                          module_recordings=has_recordings, resources=previews,
                          checklist=mcr_checklist(course, number, entries, file, targets))
            changed += install(ROOT / file, raw, panel, args.check, has_recordings)
    for course, (_, origin, _) in PRIOR.items():
        paths[course] = {}
        for number in range(1, 15):
            final = number == 14 and course == "198"
            file = f'nur{course}-m{number:02}.html'
            paths[course][number] = 'module-stories/' + file
            chapters, cover = prior_chapters(course, number)
            review_id = f'review-nur{course}-m{number}'
            review_group = recording_groups().get(review_id)
            reviews = module_review_links(lectures, review_id)
            anchor = f'nur{course}-' + ('final' if final else f'm{min(number, 13)}')
            complete = ('../../NUR-198-Study-Guide/NUR198%20Final%20Review%20QA.html' if final
                        else '../../' + origin + ('#medications' if number == 14 else f'#m{number}'))
            watch = lecture_links(lectures, anchor)
            watch += review_videos(course).get(number, [])
            review_keys = {recording_key(r[0]) for r in reviews}
            if final:
                review_keys.update(recording_key(r[0]) for r in module_review_links(lectures, 'review-nur198-m13'))
            watch = [item for item in watch if recording_key(item[0]) not in review_keys]
            if not watch:
                watch = SUPPLEMENTAL_VIDEOS.get((course, number), [])
            library_anchor = review_group['week'] if review_group else anchor
            library = f'../lectures.html#{library_anchor}' if lectures.find(id=library_anchor) else '../lecture-library.html#other-classes'
            if (image := parse(cover).find('img', src=True)):
                covers[course][number] = image['src'].removeprefix('../')
            targets = [PRIOR_TOPICS[course][number-1]] if number < 14 else []
            previews = shelf(course, number, file, '../', cover + chapters, targets)
            body = story(course, number, complete, watch, library, chapters,
                         f'nur{course}.html', cover, prior_final=final, resources=previews, reviews=reviews,
                         checklist=study_checklist(course, [] if final else PRIOR_SCENES[course][number-1], final=final))
            changed += write(ROOT / 'module-stories' / file, shell(OPENINGS[course][number - 1][0], body), args.check)
    grid = []
    for course, name in COURSES.items():
        book = course_book(course, name, OPENINGS[course], paths[course], covers[course], maternal if course=='234' else {})
        changed += write(ROOT / "module-stories" / f"nur{course}.html", shell(name, book), args.check)
        grid.append(f'<section class="ms-course sb-{course}" id="course-{course}"><h2>NUR {course} · {e(name)}</h2>'
                    + action(f'nur{course}.html', "Open the course storybook") + '</section>')
    grid.insert(0, '<section class="ms-course sb-125" id="course-125"><h2>NUR 125 · Nursing Fundamentals</h2>'
                + action("nur125.html", "Open the course storybook") + '</section>')
    hub = ('<section class="module-story sb-book"><header class="sb-cover"><h1 class="ms-title">Illustrated nursing storybooks</h1>'
           '<p>Choose a course to find its exams, modules, and study materials.</p></header>'
           + '<div class="ms-course-grid">' + ''.join(grid) + '</div></section>')
    changed += write(ROOT / "module-stories/index.html", shell("Illustrated nursing modules", hub), args.check)
    print(f"{changed} pages " + ("need regeneration" if args.check else "written"))
    return bool(changed and args.check)


if __name__ == "__main__":
    raise SystemExit(main())
