"""Build the NUR 258 cue sections and their final-review index."""

import argparse
from html import escape
from pathlib import Path
import re

from study_outline import study_list


ROOT = Path(__file__).resolve().parents[1]
START = "<!-- nur258-cues:start -->"
END = "<!-- nur258-cues:end -->"
MODULES = {path.name[14:16]: path.name for path in ROOT.glob("nur258-module-*.html")}
POSITION = "core/NG-072_positioning.html"
FINAL = MODULES["14"]
PARKLAND = MODULES["04"] + "#parkland-formula"


def load_cues():
    groups = {}
    for line in (ROOT / "tools/nur258-final-cues.txt").read_text(encoding="utf-8").splitlines():
        if not line:
            continue
        if line.startswith("[") and line.endswith("]"):
            code, title = line[1:-1].split(" | ")
            if code in groups:
                raise ValueError(f"Duplicate topic: {code}")
            rows = []
            groups[code] = (title, rows)
        else:
            cue, thought = line.split(" → ", 1)
            if not cue.strip() or not thought.strip():
                raise ValueError(line)
            rows.append((cue, thought))
    if set(groups) != set(MODULES) | {"POS"} or any(not rows for _, rows in groups.values()):
        raise ValueError("Expected one cue list for each NUR 258 module plus positioning.")
    return groups


def cue_list(rows):
    return study_list(
        f'<strong>{escape(cue)}</strong> <span class="n258-cue-arrow" aria-hidden="true">→</span> {escape(thought)}'
        for cue, thought in rows
    )


def button(url, title, *, new_tab=False):
    tab_attributes = ' target="_blank" rel="noopener"' if new_tab else ""
    return f'<a class="n258-cue-button" href="{escape(url, quote=True)}"{tab_attributes}>{escape(title)}</a>'


def section(body):
    return ('<section class="n258-cue-panel" id="see-think" aria-labelledby="see-think-heading">'
            '<h2 id="see-think-heading">See this → Think this</h2>' + body + '</section>')


def parkland():
    visual = "img/infographics/parkland-formula-memory.webp"
    handout = "https://drive.google.com/file/d/1YtzTZPpdnxcjropHMH8fG9SIGBsiwJB8/view"
    preview = "assets/simple-nursing/previews/1YtzTZPpdnxcjropHMH8fG9SIGBsiwJB8.webp"
    return (
        '<section id="parkland-formula" class="n258-parkland" aria-labelledby="parkland-heading">'
        '<h3 id="parkland-heading">Parkland formula · Course calculation</h3>'
        '<p class="n258-parkland-equation"><strong>4 mL × kg × %TBSA = total for 24 hours</strong></p>'
        + study_list([
            '<strong>Count partial- and full-thickness burns.</strong> Enter 30 for 30% TBSA.',
            '<strong>Split the total in half.</strong> First half by 8 hours from injury. Second half over the next 16 hours.',
            '<strong>Late arrival?</strong> Subtract fluid already given from the first half. Divide by the hours left.',
        ])
        + '<h4>Worked example · 70 kg, 30% TBSA</h4>'
        + study_list([
            '<strong>4 × 70 × 30 = 8,400 mL</strong> total. First half = 4,200 mL.',
            '<strong>Arrives 2 hours after the burn with 600 mL already given.</strong> '
            '(4,200 − 600) ÷ (8 − 2) = <strong>600 mL/hr</strong> for the next 6 hours.',
            '<strong>Second half.</strong> 4,200 ÷ 16 = <strong>262.5 mL/hr</strong> before rounding.',
        ], kind="steps")
        + '<p class="n258-cue-source">For practice questions, use the formula given. At the bedside, use the prescribed protocol and titrate to the patient’s response. '
        '<a href="https://pubmed.ncbi.nlm.nih.gov/38051821/">American Burn Association guideline</a>.</p>'
        '<details class="n258-cue-topic"><summary>Parkland and Rule of Nines visuals</summary>'
        '<div class="n258-parkland-figures">'
        f'<figure><a href="{visual}"><img src="{visual}" width="1024" height="1536" loading="lazy" '
        'decoding="async" alt="Parkland memory visual with two fluid bags and the 8-hour and 16-hour clocks"></a>'
        f'<figcaption>Study Hub original · <a href="{visual}">Open full-size Parkland visual</a></figcaption></figure>'
        f'<figure><a href="{handout}"><img src="{preview}" width="1400" height="1980" loading="lazy" '
        'decoding="async" alt="Simple Nursing original Rule of Nines and burn rehabilitation handout"></a>'
        f'<figcaption>Simple Nursing original · <a href="{handout}">Open full-size Rule of Nines handout</a></figcaption></figure>'
        '</div></details></section>'
    )


def final_index(groups):
    sections = []
    for code, (title, rows) in groups.items():
        target = MODULES.get(code, POSITION) + "#see-think"
        review = "" if code == "14" else button(target, f"Open {title} cue list", new_tab=True)
        sections.append(f'<details class="n258-cue-topic"{" open" if code == "13" else ""}>'
                        f'<summary>{escape(title)}</summary>{cue_list(rows)}{review}</details>')
    shortcuts = (
        button(PARKLAND, "Parkland formula", new_tab=True)
        + button(POSITION + "#see-think", "Positioning cues", new_tab=True)
        + button("nur258-quiz.html", "Mega Quiz", new_tab=True)
    )
    return section(f'<div class="n258-cue-actions">{shortcuts}</div>' + "".join(sections))


def positioning(rows):
    picture = (
        '<figure class="n258-cue-picture"><div class="n258-bed-grid">'
        '<div><span class="n258-bed n258-bed-down" aria-hidden="true"></span>'
        '<strong>Trendelenburg</strong><span>Whole bed, head down</span></div>'
        '<div><span class="n258-bed n258-bed-up" aria-hidden="true"></span>'
        '<strong>Reverse Trendelenburg</strong><span>Whole bed, head up</span></div>'
        '</div><figcaption>Study Hub original · The circle is the head. '
        '<a href="#fig-topic-diagrams-positioning">Open the full positioning diagram</a></figcaption></figure>'
    )
    guide = button("#fig-1rjgqyklrc5o9vddkxwjcizxau7ecvk64", "Simple Nursing positioning handout")
    source = ('<p class="n258-cue-source"><a href="https://www.merckmanuals.com/professional/critical-care-medicine/'
              'how-to-do-central-vascular-procedures/how-to-do-infraclavicular-subclavian-vein-cannulation-ultrasound-guided">'
              'Merck Manual · Subclavian positioning</a></p>')
    return section(picture + cue_list(rows) + '<div class="n258-cue-actions">' + guide + '</div>' + source)


def insert(page, path, body, placement):
    block = f"{START}\n{body}\n{END}\n"
    if START in page:
        return re.sub(re.escape(START) + ".*?" + re.escape(END) + r"\r?\n?", lambda _: block, page, count=1, flags=re.S)
    if placement == "module":
        token = "<!-- module-story:start -->"
        if token not in page:
            raise ValueError(f"Can't find module story on {path}")
        offset = page.index(token)
    elif placement == "positioning":
        token = '<section id="clues">'
        offset = page.index(token)
    else:
        title = re.search(r"<h1\b[^>]*>.*?</h1>", page, flags=re.S)
        if title is None:
            raise ValueError(f"Can't find main title on {path}")
        offset = title.end()
    return page[:offset] + "\n" + block + page[offset:]


def render_pages():
    groups = load_cues()
    pages = []
    for code, (_, rows) in groups.items():
        if code == "14":
            pages.append((FINAL, final_index(groups), "module"))
        elif code == "POS":
            pages.append((POSITION, positioning(rows), "positioning"))
        else:
            link = button(FINAL + "#see-think", "All final-exam cues")
            if code == "12":
                link += button(POSITION + "#see-think", "Positioning cues")
            content = cue_list(rows)
            if code == "04":
                jump = button("#parkland-formula", "Parkland formula and worked example")
                content = f'<div class="n258-cue-actions">{jump}</div>' + content + parkland()
            pages.append((MODULES[code], section(content + f'<div class="n258-cue-actions">{link}</div>'), "module"))
    pages.extend(
        (path,
         '<div class="n258-cue-actions">' + button(prefix + FINAL + "#see-think", "See this → Think this · Final cues")
         + button(prefix + POSITION + "#see-think", "Positioning cues") + '</div>', "heading")
        for path, prefix in [("nur258.html", ""), ("study-reviews/nur258-final-simple.html", "../")]
    )
    for path, body, placement in pages:
        file = ROOT / path
        page = file.read_text(encoding="utf8")
        rendered = insert(page, path, body, placement)
        prefix = "../" if "/" in path else ""
        for style in ("guide-outline", "nur258-final-cues"):
            if f"/{style}.css" not in rendered:
                tag = f'<link rel="stylesheet" href="{prefix}assets/study-reviews/{style}.css">\n'
                rendered = rendered.replace("</head>", tag + "</head>", 1)
        yield file, page, rendered


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    updated = []
    for file, page, rendered in render_pages():
        if page != rendered:
            updated.append(file.name)
            if not args.check:
                file.write_text(rendered, encoding="utf8")
    print(f"{len(updated)} cue pages {'out of date' if args.check else 'updated'}.")
    return int(bool(updated) and args.check)


if __name__ == "__main__":
    raise SystemExit(main())
