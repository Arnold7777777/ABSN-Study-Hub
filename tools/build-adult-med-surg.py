#!/usr/bin/env python3
"""Build the Adult Med Surg course outline from the existing course sources."""

import argparse
from html import escape
import json
from pathlib import Path
import re
import subprocess
import sys
from xml.etree import ElementTree

from high_yield_guides import update as add_high_yield_guide
from lxml import html
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "adult-med-surg.html"
NUR198 = "../NUR-198-Study-Guide/NUR198%20Study%20Hub.html"
COMBINED_QUIZ = "super-mega-quiz.html?course=NUR198,NUR258"
PICTURES_258 = {
    1: "img/previews/05-vision-hearing.webp",
    2: "assets/study-reviews/topic-cues/258-m02-review-258-A5.svg",
    3: "visual-mnemonics/images/acid-immune-workshop.webp",
    4: "assets/study-reviews/topic-cues/258-m04-dx-burns.svg",
    5: "visual-mnemonics/images/adh-water-workshop.webp",
    6: "assets/study-reviews/topic-cues/258-m06-glucose-warning-signs.svg",
    7: "assets/diagram-replacements/illustrated-m7-m8/shock-refresh--cpp-pressure-difference.webp",
    8: "visual-mnemonics/images/autonomic-alarm-tower.webp",
    9: "assets/study-reviews/atlas/blood-small.webp",
    10: "assets/study-reviews/atlas/oncology-comfort-small.webp",
    11: "assets/study-reviews/topic-cues/258-m11-dx-repro.svg",
    12: "assets/study-reviews/atlas/triage.webp",
    13: "visual-mnemonics/images/shock-four-failures.webp",
    14: "assets/study-reviews/atlas/mosaic-small.webp",
}


def tag_class(name):
    return f"contains(concat(' ', normalize-space(@class), ' '), ' {name} ')"


def read_json(name):
    return json.loads((ROOT / "tools" / name).read_text(encoding="utf-8"))


def dimensions(src):
    path = ROOT / src
    if path.suffix == ".svg":
        viewbox = ElementTree.parse(path).getroot().attrib["viewBox"]
        _, _, width, height = [float(num) for num in viewbox.split()]
        return round(width), round(height)
    with Image.open(path) as image:
        return image.size


def exam_link(course, number):
    slug = "final" if number == "F" else f"exam{number}"
    href = f"study-reviews/nur{course}-{slug}-simple.html"
    if not (ROOT / href).is_file():
        raise ValueError(f"Missing exam guide: {href}")
    return href


def nur198_outline():
    topics = {row["module"]: row["topic"] for row in read_json("prior-course-topics.json")["198"]}
    covered = set()
    for exam in read_json("prior-course-exams.json")["198"]:
        number = exam["exam"]
        modules = []
        for n in exam["modules"]:
            if n in covered:
                continue
            covered.add(n)
            modules.append((n, topics[n], f"{NUR198}#m{n}", f"assets/study-reviews/course-cues/198-{n}.webp"))
        yield number, exam["title"], modules
    if covered != topics.keys():
        raise ValueError("NUR 198 modules and exam coverage differ.")


def nur258_outline():
    doc = html.fromstring((ROOT / "nur258.html").read_text(encoding="utf-8"))
    for exam in doc.xpath(f"//div[@id and {tag_class('exsec')}]"):
        number = exam.get("id").removeprefix("exam-")
        title = exam.xpath(f"string(./div[{tag_class('exhead')}]/span[{tag_class('et')}])")
        modules = []
        for row in exam.xpath(f".//details[@data-m and {tag_class('mod')}]"):
            n = int(row.get("data-m").removeprefix("m"))
            label = row.xpath(f"string(./summary//*[@class='mttl'])")
            label = re.sub(r"\s*Week\s+\d+$", "", label).strip()
            (page,) = ROOT.glob(f"nur258-module-{n:02d}-*.html")
            modules.append((n, label, page.name, PICTURES_258[n]))
        yield "F" if number == "final" else number, title.strip(), modules


def module_tile(row):
    number, label, target, picture = row
    width, height = dimensions(picture)
    return (
        f'<li><a href="{escape(target, quote=True)}"><span class="module-art">'
        f'<img src="{escape(picture, quote=True)}" alt="" width="{width}" height="{height}" '
        f'loading="lazy" decoding="async"></span><span><small>Module {number}</small>'
        f'<strong>{escape(label)}</strong></span></a></li>'
    )


def course_panel(code, title, landing, quiz, outline):
    exams = []
    for number, description, modules in outline:
        name = "Final" if number == "F" else f"Exam {number}"
        guide = exam_link(code, number)
        labels = "".join(module_tile(row) for row in modules)
        exams.append(
            f'<article class="adult-exam"><div class="adult-exam-head"><h3>'
            f'<a href="{guide}">{name} study guide <span aria-hidden="true">→</span></a></h3>'
            f'<p>{escape(description)}</p></div>'
            f'<details><summary>Modules for {name}</summary>'
            f'<ul class="adult-modules">{labels}</ul></details></article>'
        )
    return (
        f'<section id="nur{code}-outline" class="adult-course course-{code}" aria-labelledby="nur{code}-heading">'
        f'<h2 id="nur{code}-heading">NUR {code} · {escape(title)}</h2>'
        f'<nav class="adult-actions" aria-label="NUR {code} resources">'
        f'<a href="{landing}">Class main page</a>'
        f'<a href="{quiz}">NUR {code} Mega Quiz</a></nav>'
        + "\n".join(exams) + "</section>"
    )


def render():
    panels = (
        course_panel("198", "Adult Health I", NUR198,
                     "../NUR-198-Study-Guide/NUR198%20Mega%20Quiz.html", nur198_outline()),
        course_panel("258", "Adult Health II", "nur258.html",
                     "nur258-quiz.html", nur258_outline()),
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Adult Med Surg · NUR 198 and NUR 258 · ABSN Study Hub</title>
  <link rel="icon" href="favicon.ico" sizes="any">
  <link rel="stylesheet" href="assets/study-reviews/adult-med-surg.css">
  <script defer src="absn-top.js"></script>
</head>
<body>
<!-- Generated by tools/build-adult-med-surg.py. -->
<main id="top" class="adult-hub">
  <header class="adult-hero">
    <a class="adult-back" href="index.html">← Study Hub</a>
    <h1>Adult Med Surg</h1>
    <p>Study NUR 198 and NUR 258 by class, exam, and module.</p>
    <nav class="adult-actions" aria-label="Adult Med Surg shortcuts">
      <a class="adult-primary" href="adult-med-surg-content-mastery.html">Content Mastery review</a>
      <a href="nclex-prep.html#review-materials">NCLEX quick reviews</a>
      <a href="hurst-review.html#adult">Hurst Adult Med-Surg videos</a>
      <a class="adult-primary" href="{COMBINED_QUIZ}&amp;n=20&amp;start=1">Start the combined Mega Quiz</a>
      <a href="{COMBINED_QUIZ}">Choose quiz filters</a>
      <a href="#nur198-outline">NUR 198</a>
      <a href="#nur258-outline">NUR 258</a>
    </nav>
  </header>
  {panels[0]}
  {panels[1]}
  <footer><a class="adult-back" href="index.html">← Back to Study Hub</a></footer>
</main>
</body>
</html>
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    content = add_high_yield_guide(render(), "adult")
    if args.check:
        generated = OUTPUT.read_text(encoding="utf-8") if OUTPUT.exists() else ""
        generated = re.sub(r'<style id="absnBackCss">.*?</style>\n', '', generated, flags=re.S)
        generated = re.sub(r'\n<nav class="absn-back (?:top|bottom)"[^>]*>.*?</nav>', '', generated, flags=re.S)
        current = generated == content
        print(f"Adult Med Surg outline: {'current' if current else 'STALE'}")
        raise SystemExit(0 if current else 1)
    OUTPUT.write_text(content, encoding="utf-8")
    subprocess.run([sys.executable, str(ROOT / "tools/wire-back-links.py"), "--only", OUTPUT.name],
                   cwd=ROOT, check=True)
