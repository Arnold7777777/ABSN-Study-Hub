"""Use the NUR 125 source site's verified exam guides and module visuals."""
import argparse
from pathlib import Path
import re
from runpy import run_path
from urllib.parse import quote

from bs4 import BeautifulSoup

from storybook_resources import card, e, podcast_anchors, podcast_modules

ROOT = Path(__file__).resolve().parents[1]
SOURCE = '../../NUR-125-Fundamentals/'
MAIN = '../ABSN-Study-Hub/'
MODULES = 'NUR125%20All%20Modules.html'
INTRO = (
    "The shift begins with a new patient. Notice what the nurse learns, what gets handed off, and who does each part of the work.",
    "A medication is due. Walk with the nurse from the order to the bedside and follow the checks along the way.",
    "At the room door, pause before entering. Follow the supplies, the precautions, and the care that happens when the room is quiet again.",
    "A patient wants to get out of bed. Look around the room and follow the nurse as they make a plan to move safely.",
    "During an assessment, the nurse spots an area of skin that looks different. Follow what they observe and how they describe it.",
    "A patient is ready for morning care. Watch how an ordinary bath becomes a chance to notice changes.",
    "A patient is having trouble breathing. Move through the room with the nurse and notice which findings shape the next action.",
    "A urine specimen is needed. Follow the process from explaining it to the patient to getting the sample where it belongs.",
    "A patient explains that eating and going to the bathroom have both changed. Follow the clues as the nurse works through the concerns.",
    "A patient struggles to follow what is happening around them. Imagine the room through their senses as the nurse adjusts the care.",
    "A patient is getting ready to go home. Follow the conversation and see how the nurse checks what the patient will do next.",
    "A family gathers at the bedside. Watch how the nurse makes space for questions, comfort, and the patient's wishes.",
    "The lights go down for the night. Notice what keeps waking the patient and how the nurse can help protect their rest.",
    "A patient says they hurt. Follow the nurse through listening, choosing a comfort measure, and checking how the patient feels afterward.",
)


def action(url, label):
    return f'<a class="ms-action" href="{e(url)}">{e(label)}</a>'


def group(label, content):
    return f'<details class="sb-group"><summary>{e(label)}</summary>{content}</details>' if content else ''


def source_url(href):
    return SOURCE + quote(href, safe='/%#?=&')


def module_panel(number, source):
    title = source.h2.get_text(' ', strip=True).split(' · ', 1)[1]
    full = SOURCE + MODULES + f'#module-{number}'
    seen = set()
    slides = []
    for figure in source.select('details figure:has(img)'):
        image = figure.img
        url = source_url(image['src'])
        if url in seen:
            continue
        seen.add(url)
        name = figure.figcaption.get_text(' ', strip=True) if figure.figcaption else image.get('alt', 'Course slide')
        slides.append(card(('powerpoint', name, url, url, '', 'NUR 125 lecture slide'), '', '', set()))
    art = ''
    if visual := source.select_one('figure.drawnfig svg'):
        art = (f'<figure class="sb-fundamentals-art">{visual}<figcaption>Fundamentals study visual '
               + action(full, 'See this visual in the full module') + '</figcaption></figure>')
    elif number <= 12:
        roadmap = source_url(f'infographics/ig-rm-m{("123","456","789","1012")[(number-1)//3]}.jpg')
        art = (f'<figure class="sb-fundamentals-art"><a href="{roadmap}"><img src="{roadmap}" '
               'loading="lazy" alt="Fundamentals roadmap for this group of modules"></a>'
               '<figcaption>Fundamentals roadmap</figcaption></figure>')
    readings = ''.join(f'<li>{action(source_url(link["href"]),link.get_text(" ",strip=True))}</li>'
                       for link in source.select('.chips a[href]'))
    preview = group('Lecture slides', '<ul class="sb-cards">' + ''.join(slides) + '</ul>') if slides else ''
    preview += group('Reading and study guides', '<ul class="sb-check">' + readings + '</ul>') if readings else ''
    lecture_group = 'e1' if number <= 3 else ('e2' if number <= 6 else 'mx')
    preview += group('Lecture recordings', action(f'../lectures.html#nur125-{lecture_group}', 'Browse Fundamentals recordings'))
    if episodes := podcast_modules().get(('125',number)):
        anchor = f'nur125-m{number}'
        target = '../spotify-nur125.html' + ('#'+anchor if anchor in podcast_anchors('125') else '')
        preview += group('Podcasts', '<ul>' + ''.join(f'<li>{e(t)}</li>' for t in episodes)
                         + '</ul>' + action(target, 'Open the podcast previews'))
    return title, (f'<details class="ms-chapter sb-group sb-fundamentals-module" id="module-{number}">'
                   f'<summary>Module {number} · {e(title)}</summary>{art}<p>{e(INTRO[number-1])}</p>'
                   f'<p>{e(source.p.get_text(" ",strip=True))}</p>{preview}{action(full,"Open the full module")}</details>')


def build(repo, check):
    native_modules = repo / 'NUR125 All Modules.html'
    source = native_modules.read_bytes().decode('utf-8')
    document = BeautifulSoup(source, 'html.parser')
    panels = [module_panel(i, node) for i, node in enumerate(document.select('.modcard')[:14],1)]
    if len(panels) != len(INTRO):
        raise ValueError('Expected 14 Fundamentals modules')
    headline = ('<header class="sb-cover"><span class="ms-label">NUR 125</span>'
                '<h1 class="ms-title">Nursing Fundamentals</h1></header>')
    exams = [('exam-1','Exam 1',0,3), ('exam-2','Exam 2',3,6), ('later','Later modules',6,14)]
    nav = '<nav class="ms-watch-list" aria-label="Fundamentals sections">' + ''.join(
        action('#'+anchor, title) for anchor,title,_,_ in exams) + '</nav>'
    sections = []
    for anchor,title,start,stop in exams:
        review = action(source_url(f'NUR125 {title} Study Guide.html'), 'Open the exam study guide') if start < 6 else ''
        sections.append(f'<section class="sb-exam" id="{anchor}"><h2>{title}</h2>{review}'
                        + ''.join(panel for _, panel in panels[start:stop]) + '</section>')
    shared = run_path(str(ROOT / 'tools/build-module-stories.py'))
    page = shared['shell']('Nursing Fundamentals', '<section class="module-story sb-book sb-125" id="module-story">'
                           + headline + nav + ''.join(sections) + '</section>')
    changed = shared['write'](ROOT / 'module-stories/nur125.html', page, check)
    modules = iter(range(1, len(panels) + 1))
    source, count = re.subn(r'<div class="modcard"(?: id="module-\d+")?', lambda m: (
        f'<div class="modcard" id="module-{next(modules)}"'), source)
    if count != len(panels):
        raise ValueError('Fundamentals module anchors do not match the source modules')
    top = repo / 'index.html'
    index = top.read_bytes().decode('utf-8')
    index, count = re.subn(r'href="(?:NUR125 All Modules\.html|\.\./ABSN-Study-Hub/module-stories/nur125\.html)"',
                           f'href="{MAIN}module-stories/nur125.html"', index, count=1)
    if count != 1:
        raise ValueError('Fundamentals module entrance is missing')
    for path,new in ((native_modules,source),(top,index)):
        if path.read_bytes() != new.encode('utf-8'):
            changed = True
            if not check:
                path.write_bytes(new.encode('utf-8'))
            print(path.name)
    return bool(check and changed)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('course_repository', type=Path)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    raise SystemExit(build(args.course_repository, args.check))
