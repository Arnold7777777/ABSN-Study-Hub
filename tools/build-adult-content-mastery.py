"""Build the combined Adult Med Surg Content Mastery review."""

from argparse import ArgumentParser
from functools import lru_cache
from html import escape
from pathlib import Path
from urllib.parse import unquote, urlsplit

from lxml import html
from PIL import Image

from study_outline import study_list


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "adult-med-surg-content-mastery.html"
QUIZ = "super-mega-quiz.html?course=NUR198,NUR258&n=20&start=1"
FOCUSED_PRACTICE = (
    ("Breathing and circulation", "resp,cardiac", (("Respiratory", "respiratory"), ("Cardiac", "cardiac"), ("Shock", "shock"))),
    ("Fluids, electrolytes and diabetes", "fluids,renal,endo", (("Renal and fluids", "renal"), ("Endocrine", "endo"))),
    ("Neuro, safety and post-op", "neuro,periop,leadership", (("Neuro", "neuro"), ("Safety", "priorities"), ("Post-op", "postop"))),
)
TOPICS = ("priorities", "respiratory", "cardiac", "shock", "renal", "endo", "neuro", "gi", "postop",
          "heme", "infection", "sensory", "medications", "nutrition", "practice")


def load_topics():
    topics = {}
    for line in (ROOT / "tools/adult-content-mastery.txt").read_text(encoding="utf8").splitlines():
        if not line:
            continue
        if line.startswith("[") and line.endswith("]"):
            code, heading, course = line[1:-1].split(" | ")
            icon, title = heading.split(" ", 1)
            topic = {"icon": icon, "title": title, "course": course, "cues": [], "links": [], "media": []}
            if code in topics:
                raise ValueError(f"Duplicate topic {code}")
            topics[code] = topic
        elif line.startswith("See "):
            cue, action = line[4:].split(" → ", 1)
            topic["cues"].append((cue, action))
        elif line.startswith(("Visual | ", "Handout | ")):
            kind, label, path, *target = line.split(" | ")
            topic["media"].append((kind, label, path, target[0] if target else path))
        else:
            label, path = line.split(" | ")
            topic["links"].append((label, path))
    if tuple(topics) != TOPICS or any(not t["cues"] or not t["links"] or not t["media"] for t in topics.values()):
        raise ValueError("Each Content Mastery topic needs cue, teaching, and visual content.")
    return topics


@lru_cache(maxsize=None)
def read_html(path):
    return html.fromstring(path.read_text(encoding="utf8"))


def validate_target(target):
    url = urlsplit(target)
    if url.scheme:
        return
    if not url.path and url.fragment:
        return
    path = ROOT / unquote(url.path)
    if not path.is_file():
        raise ValueError(f"Missing link: {target}")
    if url.fragment and path.suffix == ".html" and not read_html(path).xpath("//*[@id=$id]", id=url.fragment):
        raise ValueError(f"Missing anchor: {target}")


def link(path, label, style=""):
    validate_target(path)
    cls = f' class="{style}"' if style else ""
    return f'<a{cls} href="{escape(path, quote=True)}">{escape(label)}</a>'


def dimensions(path):
    source = ROOT / path
    if source.suffix == ".svg":
        from xml.etree import ElementTree
        _, _, width, height = map(float, ElementTree.parse(source).getroot().attrib["viewBox"].split())
        return round(width), round(height)
    with Image.open(source) as image:
        return image.size


def figures(media):
    cards = []
    for kind, label, path, target in media:
        validate_target(target)
        width, height = dimensions(path)
        credit = "Study Hub illustration" if kind == "Visual" else "Simple Nursing original"
        image = (f'<img src="{escape(path, quote=True)}" width="{width}" height="{height}" '
                 f'alt="{escape(label)}" loading="lazy" decoding="async">')
        cards.append(
            f'<figure><a href="{escape(target, quote=True)}">{image}</a><figcaption>{escape(credit)} · '
            f'{escape(label)} {link(target, "Open full size")}</figcaption></figure>'
        )
    has_handout = any(kind == "Handout" for kind, *_ in media)
    label = "Illustration &amp; Simple Nursing handout" if has_handout else "Illustration"
    note = "" if has_handout else '<p class="cms-note">Matching Simple Nursing handout unavailable for this cue set.</p>'
    return ('<details class="cms-visuals" open><summary>' + label + '</summary>'
            '<div class="cms-figures">' + "".join(cards) + '</div>' + note + '</details>')


def topic_section(code, topic):
    cues = study_list(
        f'<strong>{escape(cue)}</strong> <span class="cms-arrow" aria-hidden="true">→</span> {escape(action)}'
        for cue, action in topic["cues"]
    )
    links = "".join(link(path, label) for label, path in topic["links"])
    return (
        f'<details id="{code}" class="adult-course cms-topic" aria-labelledby="{code}-title">'
        f'<summary><h2 id="{code}-title"><span aria-hidden="true">{escape(topic["icon"])}</span> {escape(topic["title"])}</h2></summary>'
        f'<p class="cms-course-label">{escape(topic["course"])}</p>'
        f'<p class="cms-cue-label">See this → Think this</p>{cues}'
        f'<div class="adult-actions cms-links">{links}</div>{figures(topic["media"])}</details>'
    )


def quick_start():
    rows = []
    for title, filters, headings in FOCUSED_PRACTICE:
        drill = link(f"super-mega-quiz.html?course=NUR198,NUR258&sys={filters}&n=10&start=1",
                     f"Practice {title.lower()} · 10 questions")
        review = " ".join(link("#" + slug, name) for name, slug in headings)
        rows.append(f'<li><strong>{escape(title)}</strong><div class="adult-actions">{review}{drill}</div></li>')
    return (
        '<section class="adult-course cms-start" id="exam-prep" aria-labelledby="exam-prep-title">'
        '<h2 id="exam-prep-title">Start here for ATI practice</h2>'
        '<p>Use the mixed set to find weak spots. For every miss, say the clue, first action and what to reassess.</p>'
        f'<div class="adult-actions">{link(QUIZ, "Start 20 mixed questions", "adult-primary")}</div>'
        '<h3>Review and drill one area</h3><ul class="cms-prep-list">' + "".join(rows) + '</ul>'
        '<p class="cms-note">These are Study Hub practice sets. Use ATI Focused Review to revisit the topics ATI flags for you.</p>'
        '</section>'
    )


def render():
    topics = load_topics()
    nav = "".join(
        f'<li><a href="#{code}"><span aria-hidden="true">{escape(t["icon"])}</span> {escape(t["title"])}</a></li>'
        for code, t in topics.items()
    )
    quiz = link(QUIZ, "Start 20 mixed questions", "adult-primary")
    sections = "\n".join(topic_section(code, topic) for code, topic in topics.items())
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Adult Med Surg Content Mastery · NUR 198 + 258</title>
  <link rel="icon" href="favicon.ico">
  <link rel="stylesheet" href="assets/study-reviews/adult-med-surg.css">
  <link rel="stylesheet" href="assets/study-reviews/guide-outline.css">
  <link rel="stylesheet" href="assets/study-reviews/adult-content-mastery.css">
  <script src="absn-top.js" defer></script>
</head>
<body>
<!-- Generated by tools/build-adult-content-mastery.py. -->
<main class="adult-hub cms-review" id="top">
<header class="adult-hero">
  <a class="adult-back" href="adult-med-surg.html">← Adult Med Surg</a>
  <p class="cms-course-label">NUR 198 + NUR 258</p>
  <h1>Adult Med Surg Content Mastery</h1>
  <p>Use the patient clue to name the concern, choose the first action and decide what to reassess.</p>
  <nav class="adult-actions" aria-label="Study shortcuts">
    {quiz}
    <a href="#exam-prep">Targeted practice</a>
    <a href="#topics">Jump to a topic</a>
  </nav>
</header>
{quick_start()}
<section class="adult-course cms-start" id="topics" aria-labelledby="topics-heading">
  <h2 id="topics-heading">Choose a topic</h2>
  <ul class="cms-index">{nav}</ul>
</section>
{sections}
<section class="adult-course cms-next" aria-labelledby="course-reviews">
  <h2 id="course-reviews">Course reviews and practice</h2>
  <div class="adult-actions">
    {quiz}
    {link("adult-med-surg.html#nur198-outline", "NUR 198 modules")}
    {link("adult-med-surg.html#nur258-outline", "NUR 258 modules")}
    {link("study-reviews/nur198-final-simple.html", "NUR 198 final guide")}
    {link("study-reviews/nur258-final-simple.html", "NUR 258 final guide")}
  </div>
  <p class="cms-note">Course-based study guide. For your individual remediation topics, open ATI Focused Review.</p>
  <p><a href="https://www.atitesting.com/educator/solutions/content-mastery-series">ATI · Content Mastery Series</a></p>
</section>
</main>
<script>
  document.querySelector('.cms-review').addEventListener('click', event => {{
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    const link = event.target.closest('a[href^="#"]');
    if (!link) return;
    const topic = document.getElementById(link.hash.slice(1));
    if (topic?.matches('.cms-topic')) topic.open = true;
  }});
</script>
</body>
</html>
"""


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    page = render()
    if args.check:
        current = OUTPUT.is_file() and OUTPUT.read_text(encoding="utf8") == page
        print("Content Mastery review " + ("current." if current else "out of date."))
        raise SystemExit(not current)
    OUTPUT.write_text(page, encoding="utf8")
    print(f"Generated {OUTPUT.name} with {len(TOPICS)} topics.")
