"""Generate the Mark K lecture index, review pages and printable cue graphics."""

from html import escape
from pathlib import Path
import sys
import subprocess
import argparse
import re

from high_yield_guides import final_guide, topics

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "mark-k"
STYLES = "assets/study-reviews/mark-k.css"
NCLEX = "https://www.ncsbn.org/publications/2026-nclex-rn-test-plan"
THEMES = {
    "sapphire": "#88c6ff", "ruby": "#ff9aac", "emerald": "#8fe8be", "amethyst": "#dabcff",
    "teal": "#82e9e3", "garnet": "#ffa987", "topaz": "#ffd58a", "violet": "#c7acff",
    "raspberry": "#ffa6d4", "aquamarine": "#8be8da", "tanzanite": "#acbdff", "peridot": "#cee896",
}
ICONS = ("◈", "✦", "◆", "◇")
MATCHES = {
    3: "235-m9-tetralogy-of-fallot",
    5: "258-m06-dka-and-hhs",
    7: "258-m05-dx-hyperthyroidism-and-thyroid-storm",
    8: "258-m10-dx-chemotherapy-and-radiation-care-15",
    10: "nur234-m10-t07",
    11: "nur234-m06-t13",
}
ADVANCED = ("08", "12")
MATERNAL = ("10", "11")
CORE = ("01", "02", "03", "04", "05", "06", "07", "09")


def load_notes():
    notes = {}
    for line in (ROOT / "tools/mark-k-notes.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        if line.startswith("["):
            code, title, theme = line[1:-1].split(" | ")
            if code in notes or theme not in THEMES:
                raise ValueError(line)
            note = {"title": title, "theme": theme, "groups": [], "links": []}
            notes[code] = note
            continue
        kind, *values = line.split(" | ")
        if kind == "lead":
            note[kind], = values
        elif kind in {"visual", "recall"}:
            note[kind] = values
        elif kind == "teach":
            path, name = values
            if not (ROOT / path.split("#")[0]).is_file():
                raise ValueError(path)
            note["links"].append((name, "../" + path))
        elif kind == "source":
            note["links"].append(tuple(values))
        else:
            note["groups"].append((kind, values))
    if list(notes) != [f"{number:02}" for number in range(1, 13)]:
        raise ValueError("Expected lectures 01 through 12 in order.")
    return notes


def audio_links():
    page = (ROOT / "nclex-prep.html").read_text(encoding="utf-8")
    entries = re.findall(r'<a class="ep" href="(https://drive\.google\.com/file/d/[^"]+)"[^>]*><span class="n">(\d{2})</span> Mark Klimek</a>', page)
    links = {code: url for url, code in entries}
    if set(links) != {f"{number:02}" for number in range(1, 13)}:
        raise ValueError("Cannot resolve all 12 existing audio links.")
    return links


CHROME = [re.compile(r'\n?<nav\b[^>]*\bclass="absn-back (?:top|bottom)"[^>]*>.*?</nav>', re.S),
          re.compile(r'<style\b[^>]*\bid="absnBackCss"[^>]*>.*?</style>\n?', re.S),
          re.compile(r'\n?<script\b[^>]*\bsrc="(?:\.\./)?absn-(?:top|hidebar)\.js"[^>]*></script>', re.S)]


def site_chrome_free(text):
    """The page as this tool wrote it, before wire-back-links.py / wire-top-arrow.py added their parts."""
    for rx in CHROME:
        text = rx.sub("", text)
    return text


def anchor(url, label, cls=""):
    attr = f' class="{escape(cls)}"' if cls else ""
    return f'<a href="{escape(url, quote=True)}"{attr}>{escape(label)}</a>'


def frame(title, theme, content):
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} · Mark K · ABSN Study Hub</title>
<link rel="icon" href="../favicon.ico">
<link rel="stylesheet" href="../{STYLES}">
</head>
<body class="mk-page" data-theme="{theme}">
<main id="main">{content}</main>
</body></html>
"""


def header(kicker, title, lead, actions):
    return (f'<header class="mk-hero"><p class="mk-kicker">{escape(kicker)}</p>'
            f'<h1>{escape(title)}</h1><p class="mk-lead">{escape(lead)}</p>'
            f'<nav class="mk-actions" aria-label="Page navigation">{actions}</nav></header>')


def cue_pairs(note):
    title, *items = note["visual"]
    pairs = [item.split(" · ", 1) for item in items]
    if not 3 <= len(pairs) <= len(ICONS) or any(len(pair) != 2 for pair in pairs):
        raise ValueError(note["title"])
    return title, pairs


def svg_art(note):
    title, pairs = cue_pairs(note)
    color = THEMES[note["theme"]]
    height = 102 + 100 * len(pairs)
    groups = []
    for i, (label, meaning) in enumerate(pairs):
        y = 86 + i * 100
        groups.append(
            f'<rect x="35" y="{y}" width="810" height="83" rx="15" fill="#17263a" stroke="{color}" stroke-opacity=".48"/>'
            f'<circle cx="83" cy="{y+41}" r="26" fill="{color}" fill-opacity=".19"/>'
            f'<text x="83" y="{y+49}" text-anchor="middle" fill="{color}" font-size="25">{ICONS[i]}</text>'
            f'<text x="124" y="{y+33}" fill="{color}" font-size="24" font-weight="700">{escape(label)}</text>'
            f'<text x="124" y="{y+63}" fill="#fff6e9" font-size="21">{escape(meaning)}</text>'
        )
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="880" height="{height}" viewBox="0 0 880 {height}" role="img" aria-labelledby="title">'
            f'<title id="title">{escape(title)}</title><rect width="880" height="{height}" rx="23" fill="#10192b"/>'
            f'<path d="M35 23H845" stroke="{color}" stroke-width="3"/>'
            f'<g font-family="Segoe UI,Arial,sans-serif"><text x="35" y="61" fill="#fff6e9" font-family="Georgia,serif" font-size="31">{escape(title)}</text>'
            + "".join(groups) + '</g></svg>\n')


def visual(code, note):
    name, pairs = cue_pairs(note)
    tiles = "".join(f'<li><span class="mk-glyph" aria-hidden="true">{ICONS[i]}</span>'
                    f'<strong>{escape(label)}</strong><span>{escape(meaning)}</span></li>'
                    for i, (label, meaning) in enumerate(pairs))
    return (f'<figure class="mk-visual" id="visual"><figcaption><h2>{escape(name)}</h2></figcaption>'
            f'<ul class="mk-cues">{tiles}</ul><p>Study Hub original · '
            f'{anchor(f"visuals/lecture-{code}.svg", "Open full size")}</p></figure>')


def handout(n):
    direct = {
        1: ("img/previews/acid-base-imbalances-drive.webp", "https://drive.google.com/file/d/1hsRdjUmV3pO8rFXl5fSdnTEbs7KPT4SO/view", "Acid–base imbalances"),
        12: ("img/previews/sn-180-delegation-5-rights.webp", "../img/simplenursing/sn-180-delegation-5-rights.webp", "Five rights of delegation"),
    }
    if n in direct:
        preview, target, name = direct[n]
        use = f'<figure><a href="{escape(target, quote=True)}"><img src="../{preview}" alt="Simple Nursing handout, {escape(name)}" loading="lazy"></a><figcaption>Simple Nursing original · {escape(name)} · {anchor(target, "Open full size")}</figcaption></figure>'
    elif n in MATCHES:
        topic_id = MATCHES[n]
        course, _ = topics()[topic_id]
        card = final_guide(course).split(f'id="{topic_id}" data-topic=', 1)[1].split("</article>", 1)[0]
        use = next((f for f in re.findall(r"<figure>.*?</figure>", card, re.S) if "Simple Nursing original" in f), "")
    else:
        use = ""
    if not use:
        return '<details class="mk-reading"><summary>Study handout</summary><p>No matching Simple Nursing handout used for this lecture.</p></details>'
    return f'<details class="mk-reading"><summary>Simple Nursing handout</summary>{use}</details>'


def lesson(code, note, audio):
    number = int(code)
    actions = anchor("index.html", "All lectures", "mk-button") + anchor(audio, "Original lecture audio", "mk-button")
    intro = header(f"Lecture {number} · Mark K", note["title"], note["lead"], actions)
    groups = []
    for heading, points in note["groups"]:
        bullets = "".join(f"<li>{escape(point)}</li>" for point in points)
        groups.append(f'<section class="mk-note"><h3>{escape(heading)}</h3><ul>{bullets}</ul></section>')
    question, answer = note["recall"]
    refs = "".join(f"<li>{anchor(url, name)}</li>" for name, url in note["links"] + [("NCSBN · 2026 NCLEX-RN Test Plan", NCLEX)])
    steps = []
    if number > 1:
        steps.append(anchor(f"lecture-{number-1:02}.html", f"← Lecture {number-1}", "mk-button"))
    if number < 12:
        steps.append(anchor(f"lecture-{number+1:02}.html", f"Lecture {number+1} →", "mk-button"))
    overview = player(code)
    body = (intro + overview + visual(code, note) + '<section class="mk-panel"><h2>See this → Think this</h2>'
            + "".join(groups) + '</section>'
            + f'<details class="mk-recall"><summary>Quick recall · {escape(question)}</summary><p>{escape(answer)}</p></details>'
            + handout(number) + f'<details class="mk-reading"><summary>Teaching and references</summary><ul>{refs}</ul></details>'
            + f'<nav class="mk-actions mk-footer" aria-label="Adjacent lectures">{"".join(steps)}</nav>')
    return frame(note["title"], note["theme"], body)


def player(code):
    url = f"media/lecture-{code}.mp4"
    poster = f"media/lecture-{code}.webp"
    if not (DEST / url).is_file():
        return ""
    if not (DEST / poster).is_file():
        raise FileNotFoundError(DEST / poster)
    return ('<section class="mk-panel mk-view" id="watch"><h2>Animated overview</h2>'
            '<p>Two timed highlights with cleaned lecture audio.</p>'
            f'<video controls playsinline preload="none" poster="{poster}" src="{url}" aria-label="Animated lecture overview"></video>'
            f'<p>{anchor(url, "Open the video directly", "mk-button")}</p></section>')


def index(notes):
    categories = (("Bedside and pharmacology", CORE), ("Maternal and newborn", MATERNAL), ("Labs and decisions", ADVANCED))
    blocks = []
    for name, numbers in categories:
        links = []
        for code in numbers:
            note = notes[code]
            links.append(f'<li data-theme="{note["theme"]}"><a href="lecture-{code}.html"><span>Lecture {int(code)}</span>'
                         f'<strong>{escape(note["title"])}</strong><span class="mk-arrow" aria-hidden="true">↗</span></a></li>')
        blocks.append(f'<section class="mk-panel"><h2>{name}</h2><ul class="mk-lectures">{"".join(links)}</ul></section>')
    # No home-made "Study Hub" button (Caroline, 6 Dec: "this one is confusing"): the standard
    # nav.absn-back bar that wire-back-links.py adds carries the Study Hub button on every page.
    actions = anchor("../nclex-prep.html#audio", "All original recordings", "mk-button")
    return frame("Lecture study guides", "sapphire",
                 header("NCLEX review · 12 lectures", "Mark K", "Choose a lecture for quick notes, a visual cue and a short video overview.", actions) + "".join(blocks))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    notes = load_notes()
    audio = audio_links()
    output = {DEST / "index.html": index(notes)}
    for code, note in notes.items():
        output[DEST / f"lecture-{code}.html"] = lesson(code, note, audio[code])
        output[DEST / "visuals" / f"lecture-{code}.svg"] = svg_art(note)
    stale = []
    for path, value in output.items():
        if path.is_file() and site_chrome_free(path.read_text(encoding="utf-8")) == value:
            continue
        stale.append(path.name)
        if not args.check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(value, encoding="utf-8", newline="\n")
    if stale and not args.check:
        # Every page carries the standard Study Hub bar and the up arrow (Caroline, 6 Dec). The
        # site's own tools add them; --check above compares with them stripped back out.
        for tool in ("tools/wire-back-links.py", "tools/wire-top-arrow.py"):
            subprocess.run([sys.executable, str(ROOT / tool), "--only", "mark-k/"], cwd=ROOT, check=True,
                           stdout=subprocess.DEVNULL)
    print(f"{len(output)} Mark K artifacts · {len(stale)} {'stale' if args.check else 'updated'}.")
    return int(args.check and bool(stale))


if __name__ == "__main__":
    raise SystemExit(main())
