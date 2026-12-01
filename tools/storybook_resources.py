"""Build module resource shelves and the exam-first course books from reviewed catalogues."""
from collections import defaultdict
from functools import lru_cache
from html import escape
from pathlib import Path
import json
import posixpath
import re
from collections import Counter
from runpy import run_path
from urllib.parse import unquote, urlsplit

from bs4 import BeautifulSoup
from module_guide_links import deck_group, exam_slug, module_guide

ROOT = Path(__file__).resolve().parents[1]
STYLE = 'assets/study-reviews/module-story.css'
PREVIEW = 'absn-vprev.js'
DRIVE = re.compile(r'https://drive\.google\.com/file/d/([\w-]+)')
PICTURE = re.compile(r'\.(?:webp|png|jpe?g|gif|svg)(?:\?.*)?$', re.I)
CATEGORIES = {'powerpoint': 'PowerPoints', 'sn': 'Simple Nursing handouts',
              'pdf': 'Study guides and assignments', 'infographic': 'Infographics',
              'visual': 'Images and diagrams', 'calc': 'Dosage and calculation'}
PSYCH_CHAPTERS = ((1, 2), (3, 4), (5, 6), (7, 8), (9, 10), (11, 12), (13, 14, 15),
                  (17,), (16,), (18, 19, 20), (21, 22), (23,), (2,), (2,))
PSYCH_MODULES_BY_CHAPTER = {
    chapter: tuple(n for n, chapters in enumerate(PSYCH_CHAPTERS, 1) if chapter in chapters)
    for chapter in {c for chapters in PSYCH_CHAPTERS for c in chapters}
}


def read_json(name):
    return json.loads((ROOT / 'tools' / (name + '.json')).read_bytes())


def e(x):
    return escape(str(x), quote=True)


def plain(x):
    return BeautifulSoup(str(x), 'html.parser').get_text(' ', strip=True)


def href_for(href, prefix, page=''):
    if page and href.startswith(page + '#'):
        return href[len(page):]
    if href.startswith(('#', 'https://', 'http://')):
        return href
    return prefix + href if href else ''


def track(href):
    drive = DRIVE.match(href)
    return ('drive:' + drive[1]) if drive else unquote(href).removeprefix('./')


def acceptable(href):
    return href and not re.search(r'zoom\.us|fbsbx\.com|^file:|^javascript:|backups', href, re.I)


@lru_cache
def catalogue():
    art = run_path(str(ROOT / 'tools/wire-module-visuals.py'))['read_cards']()
    output = defaultdict(list)
    for item in read_json('module-decks'):
        output[item['course'][3:], int(item['module'][1:])].append(
            ('powerpoint', plain(item['title']), item['href'], item.get('preview') or '', '', 'Course PowerPoint'))
    for course, items in read_json('prior-course-decks').items():
        for item in items:
            title = item['title'].replace('�', '–')
            mod = re.match(r'Module\s+(\d+)', title, re.I)
            chapter = re.match(r'Ch\s+(\d+)\b', title) if course == '175' else None
            numbers = (int(mod[1]),) if mod else PSYCH_MODULES_BY_CHAPTER.get(int(chapter[1]), ()) if chapter else ()
            for number in numbers:
                output[course, number].append(('powerpoint', title, item['href'], '', '', 'Course PowerPoint'))
    for card in art:
        course = re.fullmatch(r'NUR\s*(175|198|234|235|258)', card['cls'])
        if not course or card['kind'] not in CATEGORIES:
            continue
        href = next((a[1] for a in card['plinks'] if DRIVE.match(a[1])), '')
        href = href or (card['plinks'][0][1] if card['plinks'] else '')
        if not acceptable(href):
            continue
        img = card['img']
        label = ('Simple Nursing original' if card['kind']=='sn' else plain(card['label']))
        for module in card['mods']:
            mod = re.fullmatch(r'M(\d+)', module)
            if mod:
                output[course[1], int(mod[1])].append((card['kind'], plain(card['title']), href,
                    img[0] if img else '', (img[2], img[3]) if img else '', label))
    return output


@lru_cache
def podcast_modules():
    output = defaultdict(list)
    for item in read_json('spotify-episodes')['episodes']:
        course = item['class'].removeprefix('NUR ')
        output[course, item['module']].append(item['title'])
    return output


@lru_cache
def podcast_anchors(course):
    p = ROOT / f'spotify-nur{course}.html'
    return {tag['id'] for tag in BeautifulSoup(p.read_bytes(), 'html.parser').find_all(id=True)}


def card(item, prefix, page, shown):
    kind, title, href, image, size, label = item
    target = href_for(href, prefix, page)
    preview = ''
    if image and unquote(image) not in shown:
        shown.add(unquote(image))
        dims = f' width="{e(size[0])}" height="{e(size[1])}"' if size and all(str(n).isdigit() for n in size) else ''
        preview = f'<span class="sb-plate"><img src="{e(href_for(image,prefix))}"{dims} alt="" loading="lazy" decoding="async"></span>'
    elif not image and PICTURE.search(href) and unquote(href) not in shown:
        shown.add(unquote(href))
        preview = f'<span class="sb-plate"><img src="{e(target)}" alt="" loading="lazy" decoding="async"></span>'
    drive = DRIVE.match(href)
    reveal = ''
    if drive and not preview:
        src = f'https://drive.google.com/file/d/{drive[1]}/preview'
        reveal = (f'<details class="vprev sb-reveal"><summary>Preview {e(title)}</summary>'
                  f'<div class="vprevb" data-type="drive" data-src="{e(src)}" data-open="{e(target)}"></div></details>')
    button = (f'<a class="sb-card-link" href="{e(target)}">{preview}<span>{e(title)}</span>'
              + (f'<small>{e(label)}</small>' if label and label.casefold()!=title.casefold() else '') + '</a>')
    return f'<li>{button}{reveal}</li>'


def study_targets(topics):
    lines = []
    seen = set()
    for topic in topics:
        if 'id' in topic:
            labels = topic.get('covers') or [topic['title']]
            anchor = '#story-' + topic['id']
        else:
            labels = [topic.get('topic') or topic['title']]
            anchor = ''
        for label in labels:
            if label in seen:
                continue
            seen.add(label)
            lines.append(f'<li><a href="{e(anchor)}">{e(label)}</a></li>' if anchor else f'<li>{e(label)}</li>')
    if not lines:
        return ''
    return ('<details class="ms-toc sb-group"><summary>Review checklist</summary><ul class="sb-check">'
            + ''.join(lines) + '</ul></details>')


def shelf(course, module, page, prefix, body, topics, legacy=None):
    dom = BeautifulSoup(body, 'html.parser')
    already = {unquote(image['src']).removeprefix('../') for image in dom.select('img[src]')}
    # Original illustrations are shown beside their explanation. Skip an additional copy of the same image.
    seen = set()
    shown = set(already)
    picks = defaultdict(list)
    items = list(catalogue().get((course, module), []))
    if legacy is not None:
        for link in legacy.select('[data-slot] a[href]'):
            title = link.get_text(' ', strip=True)
            href = link['href']
            if acceptable(href) and (DRIVE.match(href) or re.search(r'\.(?:pdf|docx)(?:\?|$)', href, re.I)) and re.search(
                    r'\b(?:worksheet|assignment|activity|scoring tool|case study|student copy|guided notes)\b', title, re.I):
                items.append(('pdf', title, href, '', '', 'Course material'))
    for item in items:
        kind, _title, href, image, _size, _label = item
        key = track(href)
        if key in seen or (image and unquote(image) in already and kind in ('infographic','visual','sn')):
            continue
        seen.add(key)
        picks[kind].append(item)
    sections = []
    for kind, label in CATEGORIES.items():
        if picks[kind]:
            cards = ''.join(card(item,prefix,page,shown) for item in picks[kind])
            sections.append(f'<details class="sb-group"><summary>{e(label)} <span>{len(picks[kind])}</span></summary>'
                            f'<ul class="sb-cards">{cards}</ul></details>')
    if not picks['powerpoint']:
        decks=deck_group(int(course), exam_slug(int(course), module), prefix)
        sections.insert(0, '<details class="sb-group"><summary>PowerPoints</summary>'
                        f'<a class="ms-action" href="{e(decks)}">Browse the exam slide collection</a></details>')
    if not picks['pdf']:
        guide=module_guide(int(course),module,prefix+'study-reviews/')
        if course=='234' and module in (11,12,13,14):
            guide=prefix+'nur234.html#exam-4'
        if course=='198' and module==14:
            guide=prefix+'study-reviews/nur198-final-simple.html#topics'
        sections.append('<details class="sb-group"><summary>Study guides</summary>'
                        f'<a class="ms-action" href="{e(guide)}">Open the course review guide</a></details>')
    if (episodes := podcast_modules().get((course,module))):
        anchor = f'nur{course}-m{module}'
        link = f'{prefix}spotify-nur{course}.html' + ('#'+anchor if anchor in podcast_anchors(course) else '')
        # Keep the podcast audio and listings on their own course pages.
        sections.append('<details class="sb-group"><summary>Podcasts</summary><p>Learn Nursing 101</p><ul>'
                        + ''.join(f'<li>{e(title)}</li>' for title in episodes)
                        + f'</ul><a class="ms-action" href="{e(link)}">Open the podcast previews</a></details>')
    checklist=study_targets(topics)
    if not sections and not checklist:
        return ''
    return ('<section class="sb-shelf" id="study-previews" aria-labelledby="study-previews-title">'
            '<h3 id="study-previews-title">Module study materials</h3>' + checklist + ''.join(sections) + '</section>')


@lru_cache
def exam_map():
    rows = defaultdict(list)
    for exam in read_json('simple-exams'):
        rows[exam['course']].append(exam)
    rows['258'].insert(3, {'exam':'4','modules':[9,10],'title':'Blood disorders, cancer and comfort care'})
    rows.update(read_json('prior-course-exams'))
    return rows


def maternal_details(module, entries):
    rows = []
    for item,page in entries:
        for label in item.get('covers') or [item['title']]:
            rows.append((label, f'../{page}#story-{item["id"]}'))
    exact = f'../nur234.html#review-m{module}'
    return ('<details class="sb-mcr"><summary>Module Content Review</summary>'
            f'<a class="ms-action" href="{exact}">Open the original module checklist</a><ul class="sb-source-links">'
            + ''.join(f'<li><a href="{e(url)}">{e(label)}</a></li>' for label,url in dict(rows).items())
            + '</ul></details>')


def course_book(course, name, openings, paths, covers, maternal):
    groups = []
    picker = []
    assigned = set()
    titles={row['module']:row['title'] for row in read_json('concise-topics-234')['modules']} if maternal else {}
    for entry in exam_map()[course]:
        final = entry['exam'] == 'F'
        label = 'Final review' if final else f'Exam {entry["exam"]}'
        id = 'final' if final else 'exam-' + entry['exam']
        modules = [number for number in sorted(entry['modules']) if number not in assigned]
        if final:
            modules = sorted(set(paths)-assigned)
        elif maternal:
            modules = [m for m in modules if m in titles]
        assigned.update(modules)
        picker.append(f'<a class="ms-action" href="#{id}">{e(label)}</a>')
        guide = '../study-reviews/nur' + course + ('-final' if final else '-exam'+entry['exam']) + '-simple.html'
        if not (ROOT / guide.removeprefix('../')).is_file():
            guide = '../nur258.html#exam-4'
        links = []
        for number in modules:
            page=paths[number]
            target='../'+page+'#module-story'
            title=openings[number-1][0]
            flag='Final review' if number==14 and course=='198' else f'Module {number}'
            plate=covers.get(number,'')
            extra=''
            if number in titles:
                title=titles[number]
                entries=maternal[number]
                favorite=Counter(path for _,path in entries).most_common(1)[0][0]
                topic=next(item for item,path in entries if path==favorite)
                target=f'../{favorite}#story-{topic["id"]}'
                plate=covers.get(int(re.search(r'm(\d+)\.html',favorite)[1]),'')
                extra=maternal_details(number,entries)
            if number==14 and course in ('234','235','258'):
                flag='Course review'
            photo=(f'<span class="sb-plate"><img src="../{e(plate)}" alt="" loading="lazy" decoding="async"></span>' if plate else '')
            links.append(f'<li><a class="sb-chapter-link" href="{e(target)}">{photo}<small>{e(flag)}</small>'
                         f'<strong>{e(title)}</strong></a>{extra}</li>')
        groups.append(f'<section class="sb-exam" id="{id}"><h2>{e(label)}</h2><p>{e(entry["title"])}</p>'
                      f'<ul class="sb-book-grid">{"".join(links)}</ul><div class="ms-links"><a class="ms-action" href="{e(guide)}">Open the exam review checklist</a>'
                      f'<a class="ms-action" href="../nur{course}-instructor-lsc-exam-playlists.html#{id.replace("exam-","exam")}">Exam lecture playlist</a></div></section>')
    return (f'<section class="module-story sb-book sb-{course}"><header class="sb-cover"><p class="ms-label">NUR {course}</p>'
            f'<h1 class="ms-title">{e(name)}</h1><p>Choose an exam, then open a module to see its study materials.</p></header>'
            f'<nav class="ms-links" aria-label="Choose an exam">{"".join(picker)}</nav>{"".join(groups)}</section>')
