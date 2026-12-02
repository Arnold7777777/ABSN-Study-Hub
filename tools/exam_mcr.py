"""Insert downloadable portrait MCRs on their exam study pages."""
from html import escape
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / 'tools' / 'exam-mcr-downloads.json'
START = '<!-- exam-mcr:start -->'
END = '<!-- exam-mcr:end -->'
STYLE = '<link rel="stylesheet" href="../assets/study-reviews/exam-mcr.css">'


def render_mcr(html, course, exam):
    if not CATALOG.exists():
        return html
    item = json.loads(CATALOG.read_bytes()).get(course + '-' + exam)
    if not item:
        return html
    file = escape(item['file'])
    basis = escape(item['basis'])
    block = (f'{START}<section class="exam-mcr" id="filled-mcr" aria-labelledby="filled-mcr-title">'
             '<div><h2 id="filled-mcr-title">Filled Module Content Review</h2>'
             f'<p>{basis} · {item["slides"]} slides</p>'
             '<p>Review answers by module, with a page index for the individual topics.</p>'
             f'<a class="exam-mcr-download" href="../downloads/mcr/{file}.pptx" download>'
             'Download PowerPoint · 11 × 17 in portrait</a></div>'
             '<details><summary>Preview the cover</summary>'
             f'<a href="../img/previews/mcr/{file}.png"><img src="../img/previews/mcr/{file}.png" '
             f'width="{item["width"]}" height="{item["height"]}" alt="Full-size cover of the exam’s filled Module Content Review" '
             'loading="lazy" decoding="async"></a></details></section>'+END)
    pattern = re.compile(re.escape(START) + '.*?' + re.escape(END), re.S)
    if pattern.search(html):
        html = pattern.sub(lambda _:block, html, count=1)
    else:
        index = html.index('</header>') + len('</header>')
        html = html[:index] + block + html[index:]
    if STYLE not in html:
        html = html.replace('</head>',STYLE+'</head>',1)
    return html
