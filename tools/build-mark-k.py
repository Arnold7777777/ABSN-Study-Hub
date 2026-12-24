"""Generate the Mark K lecture index, review pages and printable cue graphics."""

from html import escape
from pathlib import Path
import argparse
import subprocess
import sys
import re

from cardiac_medications import guide as cardiac_guide, CSS as CARDIAC_CSS, JUMP as CARDIAC_JUMP
from high_yield_guides import final_guide, topics
from mark_k_art import ICONS, LECTURE_ICONS, TILE_COLORS, ornament_markup

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / "mark-k"
STYLES = "assets/study-reviews/mark-k.css"
def load_full_videos():
    videos = {}
    for line in (ROOT / "tools/mark-k-full-drive.txt").read_text(encoding="utf8").splitlines():
        code, duration, drive_id = line.split(" | ")
        if code in videos or not re.fullmatch(r"[A-Za-z0-9_-]+", drive_id):
            raise ValueError(f"Invalid full lecture {code}")
        videos[code] = (float(duration), drive_id)
    return videos


FULL_LENGTH = load_full_videos()


def duration_label(seconds):
    hours, remainder = divmod(int(seconds), 3600)
    minutes = remainder // 60
    return f"{hours} hr {minutes} min" if hours else f"{minutes} min"


NCLEX = "https://www.ncsbn.org/publications/2026-nclex-rn-test-plan"
THEMES = {
    "sapphire": "#88c6ff", "ruby": "#ff9aac", "emerald": "#8fe8be", "amethyst": "#dabcff",
    "teal": "#82e9e3", "garnet": "#ffa987", "topaz": "#ffd58a", "violet": "#c7acff",
    "raspberry": "#ffa6d4", "aquamarine": "#8be8da", "tanzanite": "#acbdff", "peridot": "#cee896",
}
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
        elif kind in {"visual", "recall", "scan"}:
            note[kind] = values
        elif kind == "drill":
            clue, answer, heading = values
            note.setdefault("drills", []).append((clue, answer, heading))
        elif kind == "teach":
            path, name = values
            if not (ROOT / path.split("#")[0]).is_file():
                raise ValueError(path)
            note["links"].append((name, "../" + path))
        elif kind == "source":
            note["links"].append(tuple(values))
        else:
            pairs = [value.split(" → ", 1) for value in values]
            if not kind or not pairs or any(len(pair) != 2 or not all(pair) for pair in pairs):
                raise ValueError(f"Missing cue or interpretation in lecture {code}: {kind}")
            note["groups"].append((kind, pairs))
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


def clip_links():
    library = (ROOT / "lecture-library.html").read_text(encoding="utf8")
    entries = re.findall(
        r'<article\b[^>]*data-id="([A-Za-z0-9_-]+)"[^>]*data-course="Mark Klimek"[^>]*data-s="clip ([a-l]) ·',
        library,
    )
    links = {f"{ord(letter) - ord('a') + 1:02}": f"https://drive.google.com/file/d/{file_id}/view"
             for file_id, letter in entries}
    if len(entries) != 12 or len(links) != 12:
        raise ValueError("Cannot resolve all 12 short clips from the Lecture Library.")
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
    extra_css = f'<link rel="stylesheet" href="../{CARDIAC_CSS}">\n' if 'id="cardiac-meds"' in content else ""
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} · Mark K · ABSN Study Hub</title>
<link rel="icon" href="../favicon.ico">
<link rel="stylesheet" href="../{STYLES}?v=chapters-2">
{extra_css}</head>
<body class="mk-page" data-theme="{theme}" id="top">
<main id="main">{content}</main>
</body></html>
"""


def header(kicker, title, lead, actions, artwork=""):
    return (f'<header class="mk-hero">{artwork}<p class="mk-kicker">{escape(kicker)}</p>'
            f'<h1>{escape(title)}</h1><p class="mk-lead">{escape(lead)}</p>'
            f'<nav class="mk-actions" aria-label="Page navigation">{actions}</nav></header>')


def cue_pairs(note):
    title, *items = note["visual"]
    pairs = [item.split(" · ", 1) for item in items]
    if not 3 <= len(pairs) <= len(TILE_COLORS) or any(len(pair) != 2 for pair in pairs):
        raise ValueError(note["title"])
    return title, pairs


def svg_art(code, note):
    title, pairs = cue_pairs(note)
    color = THEMES[note["theme"]]
    height = 112 + 112 * len(pairs)
    groups = []
    for i, (label, meaning) in enumerate(pairs):
        y = 98 + i * 112
        tile = TILE_COLORS[i]
        icon = ornament_markup(44, y+9, f"chart-{i}", LECTURE_ICONS[code][i], tile, 78)
        groups.append(
            f'<rect x="28" y="{y}" width="824" height="98" rx="15" fill="#15263a" stroke="{tile}" stroke-opacity=".7"/>'
            f'<path d="M31 {y+15}v68" stroke="{tile}" stroke-width="4"/>{icon}'
            f'<text x="139" y="{y+40}" fill="{tile}" font-size="25" font-weight="700">{escape(label)}</text>'
            f'<text x="139" y="{y+73}" fill="#fff6e9" font-size="22">{escape(meaning)}</text>'
        )
    border = '<defs><pattern id="mosaic" width="42" height="42" patternUnits="userSpaceOnUse"><path d="M0 21 21 0 42 21 21 42Z" fill="#26364d" stroke="#c79e5d" stroke-opacity=".42"/><circle cx="21" cy="21" r="5" fill="#a56192" opacity=".8"/></pattern></defs>'
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="880" height="{height}" viewBox="0 0 880 {height}" role="img" aria-labelledby="title">'
        f'<title id="title">{escape(title)}</title>{border}<rect width="880" height="{height}" rx="23" fill="#0a1525"/>'
        f'<rect x="9" y="9" width="862" height="{height-18}" rx="17" fill="url(#mosaic)" stroke="#ceac64"/>'
        f'<rect x="25" y="20" width="830" height="67" rx="16" fill="#101b30" stroke="{color}"/>'
        f'<g font-family="Segoe UI,Arial,sans-serif"><text x="45" y="64" fill="#fff2d5" font-family="Georgia,serif" font-size="32">{escape(title)}</text>'
        + "".join(groups) + '</g></svg>\n'
    )


def emblem(code, index=0, size=96, seed="emblem"):
    accent = TILE_COLORS[index]
    icon = LECTURE_ICONS[code][index]
    art = ornament_markup(0, 0, f"{seed}-{code}-{index}", icon, accent)
    return f'<svg class="mk-emblem" viewBox="0 0 96 96" width="{size}" height="{size}" aria-hidden="true" focusable="false">{art}</svg>'


def visual(code, note):
    name, pairs = cue_pairs(note)
    tiles = "".join(f'<li>{emblem(code, i, 66, "cue")}'
                    f'<strong>{escape(label)}</strong><span>{escape(meaning)}</span></li>'
                    for i, (label, meaning) in enumerate(pairs))
    return (f'<figure class="mk-visual" id="visual"><figcaption><h2>{escape(name)}</h2></figcaption>'
            f'<ul class="mk-cues">{tiles}</ul><p>Study Hub original · '
            f'{anchor(f"visuals/lecture-{code}.svg", "Open full size")}</p></figure>')


INSULIN_CARDS = (
    ("Rapid · Mealtime", "≈1–2 hr", "shock"),
    ("Regular · Short-acting", "≈2–3 hr", "clock"),
    ("NPH · Intermediate", "≈4–12 hr", "vial"),
    ("Glargine · Basal", "No pronounced peak", "monitor"),
)


def insulin_guide(points):
    cards = []
    for i, ((kind, peak, icon), (name, care)) in enumerate(zip(INSULIN_CARDS, points[:4], strict=True)):
        accent = TILE_COLORS[i]
        art = ornament_markup(0, 0, f"insulin-clock-{i}", icon, accent)
        cards.append(
            f'<article class="mk-insulin-card">'
            f'<svg viewBox="0 0 96 96" width="52" height="52" aria-hidden="true" focusable="false">{art}</svg>'
            f'<h4>{escape(kind)}</h4><p class="mk-insulin-name"><strong>{escape(name)}</strong></p>'
            f'<p class="mk-insulin-time">{escape(peak)}</p><p>{escape(care)}</p></article>'
        )

    # The vial fills depict appearance. Order and names are also written out.
    mix = (
        '<div class="mk-insulin-mix">'
        '<span><i class="mk-insulin-vial" aria-hidden="true"></i><strong>1 · Clear regular</strong></span>'
        '<span class="mk-insulin-next" aria-hidden="true">→</span>'
        '<span><i class="mk-insulin-vial is-cloudy" aria-hidden="true"></i><strong>2 · Cloudy NPH</strong></span>'
        '</div>'
    )
    safety = "".join(
        f'<li><strong>{escape(cue)}</strong><span class="mk-cue-arrow"> → </span>{escape(think)}'
        + (mix if cue.startswith("Ordered compatible regular") else "") + '</li>'
        for cue, think in points[4:]
    )
    handout = "https://drive.google.com/file/d/1JVSo8PPkiSdC75lqpvSqaXoN9j0ZCX_9/view"
    return (
        '<figure class="mk-insulin-board"><figcaption>'
        '<strong>Four insulin clocks</strong><span>Typical peaks after a subcutaneous dose</span>'
        '</figcaption><div class="mk-insulin-grid">' + "".join(cards) + '</div>'
        '<p class="mk-insulin-credit">Study Hub original · '
        + anchor("../img/infographics/29-insulin-peaks-hypoglycemia.webp", "Open full-size insulin timing chart")
        + '</p></figure><ul class="mk-insulin-safety">' + safety + '</ul>'
        '<details class="mk-reading mk-insulin-handout"><summary>Simple Nursing handout · Insulin &amp; Education</summary>'
        f'<figure><a href="{handout}"><img src="../img/previews/insulin-education-2.webp" width="538" height="760" '
        'loading="lazy" decoding="async" alt="Simple Nursing original insulin and education handout"></a>'
        f'<figcaption>Simple Nursing original · {anchor(handout, "Open full-size handout")}</figcaption></figure></details>'
    )


def handout(n):
    direct = {
        1: ("img/previews/acid-base-imbalances-drive.webp", "https://drive.google.com/file/d/1hsRdjUmV3pO8rFXl5fSdnTEbs7KPT4SO/view", "Acid–base imbalances", 424, 760),
        4: ("img/previews/sn-064-crutch-cane-training.webp", "../img/simplenursing/sn-064-crutch-cane-training.webp", "Crutches and cane training", 537, 760),
        6: ("img/previews/sn-034-electrolyte-imbalances.webp", "../img/simplenursing/sn-034-electrolyte-imbalances.webp", "Electrolyte imbalances", 537, 760),
        12: ("img/previews/sn-180-delegation-5-rights.webp", "../img/simplenursing/sn-180-delegation-5-rights.webp", "Five rights of delegation", 537, 760),
    }
    if n in direct:
        preview, target, name, width, height = direct[n]
        use = f'<figure><a href="{escape(target, quote=True)}"><img src="../{preview}" alt="Simple Nursing handout, {escape(name)}" width="{width}" height="{height}" loading="lazy"></a><figcaption>Simple Nursing original · {escape(name)} · {anchor(target, "Open full size")}</figcaption></figure>'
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


def group_id(heading):
    return re.sub(r"[^a-z0-9]+", "-", heading.lower()).strip("-")


def scan_links(note):
    items = []
    headings = {heading for heading, _ in note["groups"]}
    if len(note["scan"]) != len(TILE_COLORS):
        raise ValueError(f'Expected four scan cards for {note["title"]}')
    for i, raw in enumerate(note["scan"]):
        icon, name, cue, heading = raw.split(" · ")
        if icon not in ICONS or heading not in headings:
            raise ValueError(f"Invalid quick-scan card: {raw}")
        art = ornament_markup(0, 0, f"scan-tile-{i}", icon, TILE_COLORS[i])
        lines = []
        for line in cue.split(" / "):
            finding, arrow, action = line.partition(" → ")
            text = f'<b>{escape(finding)}</b><span class="mk-scan-arrow"> → </span>{escape(action)}' if arrow else escape(line)
            lines.append(f'<span class="mk-scan-line">{text}</span>')
        items.append(
            f'<a href="#{group_id(heading)}"><svg viewBox="0 0 96 96" width="40" height="40" '
            f'aria-hidden="true" focusable="false">{art}</svg>'
            f'<strong>{escape(name)}</strong><span class="mk-scan-detail">{"".join(lines)}</span></a>'
        )
    return '<nav class="mk-scan" aria-label="Quick scan">' + "".join(items) + '</nav>'


def recall_drill(note):
    drills = note.get("drills", [])
    if not drills:
        return ""
    valid_headings = {heading for heading, _ in note["groups"]}
    prompts = []
    for clue, answer, heading in drills:
        if heading not in valid_headings:
            raise ValueError(f"Missing drill teaching section: {heading}")
        teaching = anchor("#" + group_id(heading), "Review the teaching")
        prompts.append(
            f'<li><details><summary>{escape(clue)}</summary>'
            f'<p>{escape(answer)}</p>{teaching}</details></li>'
        )
    return ('<section id="quick-drill" class="mk-drill" aria-labelledby="quick-drill-title">'
            '<h3 id="quick-drill-title">Quick recall</h3><p>Say the concern or next action, then tap to check.</p>'
            f'<ol>{"".join(prompts)}</ol></section>')


def lesson(code, note, audio, clip):
    number = int(code)
    full_video = full_player(code)
    full_button = anchor("#full-video", "▶ Watch full lecture", "mk-button mk-watch") if full_video else ""
    cue_button = anchor("#see-think", "See this → Think this", "mk-button")
    drill_button = anchor("#quick-drill", "Quick recall", "mk-button") if note.get("drills") else ""
    actions = full_button + cue_button + drill_button + anchor("index.html", "All lectures", "mk-button") + anchor(audio, "Full lecture audio", "mk-button")
    if code == "03":
        actions += anchor("#cardiac-meds", "Four cardiac medications", "mk-button")
    actions += anchor(clip, f"Clip {chr(64 + number)} audio", "mk-button")
    intro = header(f"Lecture {number} · Mark K", note["title"], note["lead"], actions, emblem(code, seed="hero"))

    groups = []
    jumps = []
    for heading, points in note["groups"]:
        section_id = group_id(heading)
        jumps.append(f'<li>{anchor("#" + section_id, heading)}</li>')
        if code == "05" and section_id == "insulin-names-timing-and-handling":
            content = insulin_guide(points)
        else:
            bullets = "".join(
                f'<li><strong>{escape(cue)}</strong><span class="mk-cue-arrow"> → </span>{escape(think)}</li>'
                for cue, think in points[1:]
            )
            content = f"<ul>{bullets}</ul>" if bullets else ""
        # The insulin comparison covers its own lead cue along with its timing cards.
        if not (code == "05" and section_id == "insulin-names-timing-and-handling"):
            cue, think = points[0]
            content = (
                '<p class="mk-topic-cue"><span>See this → Think this</span>'
                f'<strong>{escape(cue)}</strong><span class="mk-cue-arrow"> → </span>{escape(think)}</p>'
                + content
            )
        if code == "03" and section_id == "named-rhythm-medications":
            content = cardiac_guide() + content
        groups.append(f'<section class="mk-note" id="{section_id}"><h3>{escape(heading)}</h3>{content}</section>')
    question, answer = note["recall"]
    refs = "".join(f"<li>{anchor(url, name)}</li>" for name, url in note["links"] + [("NCSBN · 2026 NCLEX-RN Test Plan", NCLEX)])
    steps = [
        anchor("../index.html", "Home", "mk-button"),
        anchor("#top", "Back to top", "mk-button"),
    ]
    if number > 1:
        steps.append(anchor(f"lecture-{number-1:02}.html", f"← Lecture {number-1}", "mk-button"))
    if number < 12:
        steps.append(anchor(f"lecture-{number+1:02}.html", f"Lecture {number+1} →", "mk-button"))
    cue_list = ('<section class="mk-panel mk-checklist" id="see-think" aria-labelledby="see-think-title">'
                '<h2 id="see-think-title">See this → Think this</h2>'
                + scan_links(note) + recall_drill(note) + '<details class="mk-topic-jump"><summary>Jump to a topic</summary>'
                f'<ul>{"".join(jumps)}</ul></details>' + "".join(groups) + '</section>')
    body = (intro + full_video + visual(code, note) + cue_list
            + f'<details class="mk-recall"><summary>Quick recall · {escape(question)}</summary><p>{escape(answer)}</p></details>'
            + handout(number) + f'<details class="mk-reading"><summary>Teaching and references</summary><ul>{refs}</ul></details>'
            + f'<nav class="mk-actions mk-footer" aria-label="Lecture and page navigation">{"".join(steps)}</nav>')
    return frame(note["title"], note["theme"], body)


def full_player(code):
    if code not in FULL_LENGTH:
        return ""
    duration, drive_id = FULL_LENGTH[code]
    poster = f"media/lecture-{code}-full.webp"
    if not (DEST / poster).is_file():
        raise FileNotFoundError(DEST / poster)
    direct = f"https://drive.usercontent.google.com/download?id={drive_id}&export=download&confirm=t"
    fallback = f"https://drive.google.com/file/d/{drive_id}/view"
    chapters = []
    for line in (ROOT / f"tools/mark-k-full-{code}.txt").read_text(encoding="utf8").splitlines():
        start, title, *_ = line.split(" | ")
        minutes, seconds = divmod(int(start), 60)
        if not 0 <= int(start) < duration:
            raise ValueError(f"Chapter outside lecture {code}: {start}")
        chapters.append(f'<li><a href="{fallback}?t={int(start)}" data-start="{int(start)}" target="_blank" rel="noopener">'
                        f'<span>{minutes}:{seconds:02}</span> {escape(title)}</a></li>')
    policy_links = (
        '<p>Current guidance · ' + anchor("https://ncsbn.org/delegation", "Delegation") + ' · '
        + anchor("https://www.nclex.com/faqs.page", "NCLEX format and scoring") + '</p>'
        if code == "12" else ""
    )
    if code == "09":
        policy_links = '<p>' + anchor("https://www.fda.gov/drugs/drug-safety-communications/fda-removes-risk-evaluation-and-mitigation-strategy-rems-program-antipsychotic-drug-clozapine", "FDA · Current clozapine monitoring guidance") + '</p>'
    if code == "05":
        policy_links = '<p>' + anchor("https://diabetesjournals.org/care/article/47/8/1257/156750/Hyperglycemic-Crises-in-Adults-With-Diabetes-A", "ADA · DKA and HHS consensus report") + '</p>'
    return ('<section class="mk-panel mk-view" id="full-video"><h2>Full lecture video</h2>'
            f'<p>{duration_label(duration)} · Full recording with timed slides.</p>'
            '<div class="mk-actions">'
            + anchor(fallback, "▶ Watch in Google Drive", "mk-button mk-watch")
            + anchor(direct, "↓ Download MP4", "mk-button")
            + anchor("#see-think", "See this → Think this", "mk-button") + '</div>'
            + topic_picker(code) +
            '<h3 id="chapters">Full lecture chapters</h3>'
            '<p class="mk-destination" role="status">Tap a time to open Google Drive at that chapter. Press Play if prompted.</p>'
            '<details class="mk-reading mk-offline"><summary>Use a downloaded MP4 instead</summary>'
            '<p>Choose this lecture’s full MP4. Chapter links will play it here.</p>'
            '<label class="mk-video-file">Choose video <input type="file" accept="video/mp4,.mp4"></label>'
            f'<video controls playsinline preload="metadata" hidden poster="{poster}" '
            f'aria-label="Full Mark K lecture {int(code)}"></video>'
            '<button class="mk-button mk-reset" type="button" hidden>Switch back to Google Drive</button></details>'
            f'<ol class="mk-chapters" aria-labelledby="chapters">{"".join(chapters)}</ol>'
            + policy_links +
            '<script src="../assets/study-reviews/mark-k-chapters.js?v=2" defer></script></section>')



BUNDLE_SHEET = "https://docs.google.com/spreadsheets/d/1Jdn7vVCfwo3RzqCf03DAAXD4ylba8SC1-_rvl4zUR5M/edit#gid=864539683"
BUNDLE_GROUPS = (
    ("Priority, delegation and exam strategy", (
        (34, "Prioritization, delegation and staffing, part 1"),
        (35, "Prioritization, delegation and staffing, part 2"),
        (22, "Interdisciplinary care"),
        (32, "Picture-based questions"),
        (39, "Select-all-that-apply questions"),
        (40, "Test-taking skills"),
    )),
    ("Cardiac, respiratory and safety", (
        (1, "Acid–base and ventilators, part 1"),
        (2, "Acid–base and ventilators, part 2"),
        (6, "Biochemical terrorism"),
        (8, "Cardiac arrhythmias"),
        (9, "Chest tubes"),
        (10, "Congenital heart defects"),
        (21, "Infection control"),
        (33, "Personal protective equipment"),
    )),
    ("Pharmacology and lab values", (
        (5, "Aminoglycosides"),
        (7, "Calcium channel blockers"),
        (16, "Drug toxicities"),
        (18, "Electrolytes"),
        (20, "Generic drug name syllables"),
        (24, "Lab values, part 1"),
        (25, "Lab values, part 2"),
        (29, "Medication tips"),
    )),
    ("Endocrine, digestion and mobility", (
        (11, "Crutches, canes and walkers"),
        (14, "Diabetes, part 1"),
        (15, "Diabetes, part 2"),
        (17, "Dumping syndrome and hiatal hernia"),
        (19, "Endocrine disorders"),
        (26, "Laminectomy and spinal cord"),
        (30, "Organ donation and transplant"),
    )),
    ("Mental health and substance use", (
        (3, "Alcohol use and withdrawal, part 1"),
        (4, "Alcohol use and withdrawal, part 3"),
        (12, "Delusions, hallucinations and illusions, part 1"),
        (13, "Delusions, hallucinations and illusions, part 2"),
        (36, "Psychiatric treatment protocols"),
        (37, "Psychotropic medications, part 1"),
        (38, "Psychotropic medications, part 2"),
    )),
    ("Maternal–newborn and pediatrics", (
        (23, "Pediatric toys"),
        (27, "Maternal–newborn nursing, part 1"),
        (28, "Maternal–newborn nursing, part 2"),
        (31, "Pediatric teaching"),
    )),
)


# These topic videos have their own timelines. Never use the full-lecture offsets on them.
TOPICS_BY_LECTURE = {
    "01": (1, 2),
    "02": (3, 4, 5),
    "03": (7, 8, 9, 10, 21, 33, 6),
    "04": (11, 12, 13),
    "05": (14, 15),
    "06": (16, 17, 18, 20, 29),
    "07": (19, 26, 23, 31),
    "08": (24, 25),
    "09": (37, 38, 36),
    "10": (27, 28),
    "11": (27, 28),
    "12": (34, 35, 22, 32, 39, 40),
}
TOPIC_NAMES = {key: title for _, group in BUNDLE_GROUPS for key, title in group}
TOPIC_FILES = {}
for row in (ROOT / "tools/mark-k-2025-drive.txt").read_text(encoding="utf8").splitlines():
    number, video_id = row.split(" | ")
    if int(number) in TOPIC_FILES or not re.fullmatch(r"[A-Za-z0-9_-]+", video_id):
        raise ValueError(f"Invalid topic video {number}")
    TOPIC_FILES[int(number)] = video_id
if TOPIC_FILES.keys() != TOPIC_NAMES.keys() or len(set(TOPIC_FILES.values())) != len(TOPIC_FILES):
    raise ValueError("Every Mark K topic needs its own recording")


def topic_link(number):
    return anchor(f"https://drive.google.com/file/d/{TOPIC_FILES[number]}/view",
                  TOPIC_NAMES[number], "mk-button")


def topic_picker(code):
    videos = TOPICS_BY_LECTURE[code]
    links = "".join(f"<li>{topic_link(number)}</li>" for number in videos)
    return (f'<details class="mk-reading mk-edition" id="videos-2025"><summary>2025 Mark K videos · Choose a topic ({len(videos)})</summary>'
            '<p>Each topic opens its own video in Google Drive.</p>'
            f'<ul class="mk-library">{links}</ul>'
            '<a href="index.html#bundle-videos">Browse all 40 videos from the 2025 set</a></details>')


def bundle_index():
    groups = []
    for label, videos in BUNDLE_GROUPS:
        links = "".join(
            f"<li>{topic_link(number)}</li>"
            for number, _ in videos
        )
        groups.append(
            f'<details class="mk-topic-jump"><summary>{escape(label)}</summary>'
            f'<ul class="mk-library">{links}</ul></details>'
        )
    booklets = "".join(
        f'<li>{anchor(f"{BUNDLE_SHEET}&range=B{row}:D{row}", title, "mk-button")}</li>'
        for row, title in ((79, "Yellow Booklet · Lecture notes"), (80, "Blue Booklet · Practice questions"))
    )
    return (
        '<section class="mk-panel mk-view" id="bundle-videos"><h2>2025 Mark K videos by topic</h2>'
        '<p>Choose a topic to open the video in Google Drive. Sign in to the Google account that has access to the recordings.</p>'
        + anchor("https://drive.google.com/drive/folders/1iBV-HOXCKZ6Ho4XJBhsH34V8denao5Et", "Browse Drive folders", "mk-button")
        + " " + anchor(f"{BUNDLE_SHEET}&range=B39:D78", "Open Lecture Library", "mk-button")
        + "".join(groups)
        + f'<h3>Companion booklets</h3><ul class="mk-library">{booklets}</ul></section>'
    )


def index(notes):
    categories = (("Bedside and pharmacology", CORE), ("Maternal and newborn", MATERNAL), ("Labs and decisions", ADVANCED))
    blocks = []
    for name, numbers in categories:
        links = []
        for code in numbers:
            note = notes[code]
            target = f"lecture-{code}.html"
            watch = anchor(f"{target}#full-video", "▶ Full lecture video", "mk-tile-watch mk-full") if code in FULL_LENGTH else ""
            links.append(f'<li data-theme="{note["theme"]}"><a class="mk-tile-notes" href="{target}">'
                         f'{emblem(code, size=54, seed="index")}<span class="mk-number">Lecture {int(code)}</span>'
                         f'<strong>{escape(note["title"])}</strong></a>{watch}</li>')
        blocks.append(f'<section class="mk-panel"><h2>{name}</h2><ul class="mk-lectures">{"".join(links)}</ul></section>')
    full_links = []
    for code, (duration, _) in sorted(FULL_LENGTH.items()):
        label = f'{int(code)}. {notes[code]["title"]} · {duration_label(duration)}'
        full_links.append(f'<li>{anchor(f"lecture-{code}.html#full-video", label, "mk-button")}</li>')
    library = (
        '<section class="mk-panel mk-view" id="full-lectures"><h2>Full lecture videos</h2>'
        f'<ol class="mk-library">{"".join(full_links)}</ol></section>'
        if full_links else ""
    )
    actions = (
        anchor("#full-lectures", "▶ Full lecture videos", "mk-button mk-watch")
        + anchor("#bundle-videos", "2025 videos by topic", "mk-button")
        + anchor("#lectures", "Lecture notes", "mk-button")
        + anchor(CARDIAC_JUMP, "Lecture 3 · Four cardiac medications", "mk-button")
        + anchor("../nclex-prep.html#audio", "Full lecture recordings", "mk-button")
    )
    return frame("Lecture study guides", "sapphire",
                 header("NCLEX review · 12 lectures", "Mark K", "Full videos and See this → Think this study lists.", actions)
                 + library + bundle_index() + '<div id="lectures">' + "".join(blocks) + "</div>")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    notes = load_notes()
    audio = audio_links()
    clips = clip_links()
    output = {DEST / "index.html": index(notes)}
    for code, note in notes.items():
        output[DEST / f"lecture-{code}.html"] = lesson(code, note, audio[code], clips[code])
        output[DEST / "visuals" / f"lecture-{code}.svg"] = svg_art(code, note)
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
