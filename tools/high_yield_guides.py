"""Render the three review filters on each main course page."""

import argparse
from functools import lru_cache
from html import escape
from pathlib import Path
import re
from urllib.parse import urlsplit

from clinical_abbreviations import expand_card
from concise_guides import SCENE_KEYS, catalogue, scene_markup

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / "tools"
PAGES = {"234": "nur234.html", "235": "nur235.html", "258": "nur258.html", "adult": "adult-med-surg.html"}
NAMES = {"general": "General", "pharmacology": "Pharmacology", "nutrition": "Nutrition"}
PEDS_ICONS = {
    "Child in respiratory distress": "🫁", "Infant with bronchiolitis": "🫁",
    "Shock, dehydration and blood loss": "💧", "Anaphylaxis": "🚨",
    "Tet spell and Kawasaki disease": "🫀", "Neuro and fracture emergencies": "🦴",
    "Pediatric abdominal patterns": "🩺", "Renal red flags": "💧",
    "Development, safety and pain": "🧸", "Pediatric dose checks": "🧮",
    "Asthma medicines": "🫁", "Epinephrine and croup therapy": "💉", "Type 1 diabetes medication": "💉",
    "Kawasaki treatment": "🫀", "Pain, fever and poisoning": "🌡️", "Rescue seizure medication": "🧠",
    "Infant timeline": "🍼", "Toddler choking and iron": "🍽️", "Vomiting and diarrhea": "💧",
    "Cystic fibrosis": "🫁", "Celiac disease": "🌾", "Pediatric diabetes at meals": "🍽️",
}
ASSETS = '<link rel="stylesheet" href="assets/study-reviews/high-yield.css">\n<script defer src="assets/study-reviews/high-yield.js"></script>\n'
START = "<!-- high-yield:start -->"
END = "<!-- high-yield:end -->"
SOURCES = {
    "234": [
        ("CDC · Urgent maternal warning signs", "https://www.cdc.gov/hearher/maternal-warning-signs/"),
        ("WHO · Postpartum hemorrhage", "https://www.who.int/publications/b/81071"),
        ("CDC · Perinatal hepatitis B", "https://www.cdc.gov/hepatitis-b/hcp/perinatal-provider-overview/vaccine-administration.html"),
        ("FDA · Pregnancy food safety", "https://www.fda.gov/food/people-risk-foodborne-illness/dietary-advice-and-during-pregnancy"),
        ("CDC · Prepare and store formula", "https://www.cdc.gov/infant-toddler-nutrition/formula-feeding/infant-formula-preparation-and-storage.html"),
        ("CDC · Infant vitamin D", "https://www.cdc.gov/infant-toddler-nutrition/vitamins-minerals/vitamin-d.html"),
    ],
    "235": [
        ("CDC · Signs of hemolytic uremic syndrome", "https://www.cdc.gov/ecoli/signs-symptoms/hus.html"),
        ("American Academy of Pediatrics · Reye syndrome", "https://www.healthychildren.org/english/health-issues/conditions/abdominal/pages/reye-syndrome.aspx"),
        ("CDC · Kawasaki disease treatment", "https://www.cdc.gov/kawasaki/hcp/clinical-overview/"),
        ("American Heart Association · Kawasaki disease management", "https://doi.org/10.1161/CIR.0000000000001295"),
        ("CDC · Choking hazards", "https://www.cdc.gov/infant-toddler-nutrition/foods-and-drinks/choking-hazards.html"),
        ("CDC · Infant foods to avoid", "https://www.cdc.gov/infant-toddler-nutrition/foods-and-drinks/foods-and-drinks-to-avoid-or-limit.html"),
        ("AAP · Oral rehydration", "https://www.healthychildren.org/English/health-issues/conditions/abdominal/Pages/Treating-Dehydration-with-Electrolyte-Solution.aspx"),
    ],
    "258": [
        ("ADA · Adult DKA and HHS", "https://doi.org/10.2337/dci24-0032"),
        ("ADA · Glycemic goals and sick-day care", "https://doi.org/10.2337/dc26-S006"),
        ("SCCM · 2026 sepsis guidelines", "https://sccm.org/clinical-resources/guidelines/guidelines/surviving-sepsis-campaign-international-guidelines-for-management-of-sepsis-and-septic-shock-2026"),
    ],
    "adult": [
        ("AHA · Acute coronary syndromes", "https://professional.heart.org/en/science-news/2025-guideline-for-the-management-of-patients-with-acute-coronary-syndromes/top-things-to-know"),
        ("NIDDK · Nutrition for hemodialysis", "https://www.niddk.nih.gov/health-information/kidney-disease/kidney-failure/hemodialysis/eating-nutrition"),
        ("NICE · Nutrition support and refeeding", "https://www.nice.org.uk/guidance/cg32/chapter/Recommendations"),
    ],
}
ADULT_HANDOUTS = {
    "more/NG-038_heart-failure-patho-signs-causes.html": "img/simplenursing/sn-038-heart-failure-patho-signs-causes.webp",
    "renal/NG-047_renal-failure-acute-chronic.html": "img/simplenursing/sn-047-renal-failure-acute-chronic.webp",
}


@lru_cache(maxsize=3)
def final_guide(code):
    return (ROOT / "study-reviews" / f"nur{code}-final-simple.html").read_text(encoding="utf-8")


@lru_cache(maxsize=1)
def content():
    data = {}
    for line in (TOOLS / "high-yield-guides.txt").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        if line.startswith("[") and line.endswith("]"):
            key = line[1:-1]
            if key in PAGES:
                course = data.setdefault(key, {})
            else:
                group = course.setdefault(key, [])
            continue
        fields = tuple(part.strip() for part in line.split("|"))
        if len(fields) != 4 or not all(fields):
            raise ValueError(f"Expected title, cue, action and reference in {line!r}")
        group.append(fields)
    if data.keys() != PAGES.keys() or any(group.keys() != NAMES.keys() for group in data.values()):
        raise ValueError("Every course needs general, pharmacology and nutrition cards.")
    return data


@lru_cache(maxsize=1)
def topics():
    return {t["id"]: (code, t) for code in ("234", "235", "258") for t in catalogue(code)["topics"]}


def link(url, title):
    return f'<a href="{escape(url, quote=True)}">{escape(title)}</a>'


def figure_from_root(markup):
    return re.sub(r'\b(href|src)="\.\./', r'\1="', markup)


def picture_figure(path, caption):
    url = escape(path, quote=True)
    return (f'<figure><a href="{url}"><img src="{url}" loading="lazy" decoding="async" alt="{escape(caption)}"></a>'
            f'<figcaption>{escape(caption)} {link(path, "Open full size")}</figcaption></figure>')


def reye_picture_help():
    path = 'assets/diagram-replacements/illustrated-library-09/topic-diagrams--reye.webp'
    image = (f'<figure><a href="{path}"><img src="{path}" width="1536" height="1024" '
             'alt="Illustrated explanation of how Reye syndrome affects the brain and liver" loading="lazy" decoding="async"></a>'
             f'<figcaption>Study Hub original · Reye syndrome {link(path, "Open full size")}</figcaption></figure>')
    readout = (
        '<section class="hy-handout-key" aria-label="Reye syndrome handout in plain language">'
        '<h5>Read the handout in plain language</h5><ul>'
        '<li><strong>What happens:</strong> The liver stops working normally, and the brain can swell. '
        'New confusion, unusual sleepiness or seizures are warning signs.</li>'
        '<li><strong>What the lab labels mean:</strong> Liver enzymes can rise. AST means aspartate aminotransferase and ALT means alanine aminotransferase. '
        'Ammonia can rise as the liver struggles to clear it. Blood sugar can fall and the blood can take longer to clot.</li>'
        '<li><strong>What ALOC means:</strong> Altered level of consciousness. The child may be harder to wake or less alert than usual.</li>'
        '</ul></section>'
    )
    return image, readout


def pictures(reference, category, topic_code, topic):
    figures = ""
    readout = ''
    if topic:
        anchor = f'id="{topic["id"]}" data-topic='
        guide = final_guide(topic_code)
        if anchor in guide:
            section = guide.split(anchor, 1)[1].split("</article>", 1)[0]
            match = re.search(r'<div class="visual-pair">(.*?)</div>', section, re.S)
            if match:
                figures = figure_from_root(match[1])
    if not figures:
        scene = {"general": "alarm", "pharmacology": "balance", "nutrition": "food"}[category]
        visual = f"assets/study-reviews/topic-cues/high-yield-{scene}.svg"
        figures = picture_figure(visual, "Study Hub original memory cue · " + SCENE_KEYS[scene])
    if handout := ADULT_HANDOUTS.get(reference):
        label = {"renal/NG-047_renal-failure-acute-chronic.html": "Acute and chronic kidney failure",
                 "more/NG-038_heart-failure-patho-signs-causes.html": "Heart failure"}[reference]
        figures += picture_figure(handout, "Simple Nursing original · " + label)
    if reference == '@235-m7-reye-syndrome':
        reye_picture, readout = reye_picture_help()
        figures = reye_picture + figures
    has_handout = "Simple Nursing original" in figures or "Simple Nursing handout:" in figures
    missing = "" if has_handout else '<p class="hy-note">No matching Simple Nursing handout in the library.</p>'
    return f'<details class="hy-visual" open><summary>Pictures and handouts</summary>{readout}<div class="hy-figures">{figures}</div>{missing}</details>'


def study_points(label, text):
    bullets = "".join(f"<li>{escape(point)}</li>" for point in text.split(" ~ "))
    return f"<li><strong>{label}</strong><ul>{bullets}</ul></li>"


def peds_points(label, text, name):
    rows = []
    for point in text.split(" ~ "):
        finding, arrow, meaning = point.partition(" → ")
        if arrow:
            value = (f'<strong>{escape(finding)}</strong>'
                     f'<span class="hy-cue-arrow"> → </span>{escape(meaning)}')
        else:
            value = escape(point)
        rows.append(f"<li>{value}</li>")
    return f'<div class="hy-{name}"><p>{label}</p><ul>{"".join(rows)}</ul></div>'


def card(fields, category, *, peds=False):
    title, cue, action, reference = fields
    code, topic = topics()[reference[1:]] if reference.startswith("@") else (None, None)
    target = topic["source"] if topic else reference
    path = urlsplit(target).path
    if not urlsplit(target).scheme and not (ROOT / path).is_file():
        raise ValueError(f"Missing review page for {title}: {target}")
    icon = f'<span class="hy-card-icon" aria-hidden="true">{PEDS_ICONS[title]}</span>' if peds else ""
    if peds:
        points = (peds_points("See this → Think this", cue, "cue")
                  + peds_points("Nursing action", action, "action"))
    else:
        points = ('<ul>' + study_points("See this → think this", cue)
                  + study_points("Nursing action", action) + '</ul>')
    card_id = ' id="hy-renal-red-flags"' if peds and title == "Renal red flags" else ""
    return expand_card(
        f'<article class="hy-card"{card_id}><details class="hy-card-details"><summary><h4>{icon}{escape(title)}</h4></summary>{points}'
        f'{pictures(reference, category, code, topic)}'
        f'<p class="hy-review">{link(target, "Full explanation")}</p></details></article>'
    )


def render(code):
    data = content()[code]
    peds = code == "235"
    filters = "".join(
        f'<span class="hy-option"><input type="radio" name="hy-filter" id="hy-{key}" value="{key}"'
        f'{" checked" if key == "general" else ""}><label for="hy-{key}">{label}</label></span>'
        for key, label in NAMES.items()
    )
    panels = "\n".join(
        f'<section class="hy-panel" data-hy-panel="{key}" id="need-to-know-{key}" aria-labelledby="hy-heading-{key}">'
        f'<h3 id="hy-heading-{key}">{NAMES[key]} · {len(cards)} topics</h3><div class="hy-grid">\n' +
        "\n".join(card(row, key, peds=peds) for row in cards) + "\n</div></section>"
        for key, cards in data.items()
    )
    quiz = ("super-mega-quiz.html?course=NUR198,NUR258&n=20&start=1"
            if code == "adult" else f"nur{code}-quiz.html")
    extras = (link(quiz, "Practice in the combined Mega Quiz") +
              " · " + link("study-reviews/nur198-final-simple.html", "Full NUR 198 review") +
              " · " + link("study-reviews/nur258-final-simple.html", "Full NUR 258 review")
              if code == "adult" else link(quiz, "Practice in the course Mega Quiz") +
              " · " + link(f"study-reviews/nur{code}-final-simple.html", "Full final review"))
    source_links = "".join(f'<li>{link(url, label)}</li>' for label, url in SOURCES[code])
    guide_class = "hy-guide hy-guide--peds" if peds else "hy-guide"
    heading = ('<header class="hy-heading"><h2 id="hy-heading">Pediatrics Need to Know</h2>'
               '<p>Read the clue, say your first action, then check the card.</p></header>\n'
               if peds else '<h2 id="hy-heading">Need to Know</h2>\n'
               '<p>Start with General. Read the cue, say your first action, then check the card.</p>\n')
    if peds:
        extras = " · ".join((
            link(quiz, "Practice in the course Mega Quiz"),
            link("nur235-m14.html#final-quick-start", "Final quick start"),
            link("nur235-final-vlc-playlists.html", "Final VLC playlists"),
            link("study-reviews/nur235-final-simple.html", "Full final review"),
        ))
    return (f'{START}\n<section class="{guide_class}" id="need-to-know" aria-labelledby="hy-heading">\n'
            + heading +
            f'<fieldset class="hy-filter"><legend>Choose a guide</legend><div>{filters}</div></fieldset>\n'
            f'{panels}\n<p class="hy-next">{extras}</p>\n'
            f'<details class="hy-sources"><summary>Clinical references</summary><ul>{source_links}</ul></details>\n'
            f'</section>\n{END}')


def update(page, code):
    block = render(code)
    if START in page:
        left, rest = page.split(START, 1)
        page = left + block + rest.split(END, 1)[1]
    else:
        header, rest = page.split("</header>", 1)
        page = header + "</header>\n" + block + "\n" + rest
    shortcut = '<a class="hy-jump" href="#need-to-know">Need to Know guides ↓</a>'
    if shortcut not in page:
        page = page.replace("</h1>", "</h1>" + shortcut, 1)
    mark_k = '<a class="hy-jump hy-jump-secondary" href="mark-k/index.html">Mark K</a>'
    if mark_k not in page:
        page = page.replace(shortcut, shortcut + mark_k, 1)
    if ASSETS not in page:
        page = page.replace("</head>", "\n" + ASSETS + "</head>", 1)
    return page


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    stale = []
    for scene in ("alarm", "balance", "food"):
        path = ROOT / "assets/study-reviews/topic-cues" / f"high-yield-{scene}.svg"
        svg = (
            '<svg xmlns="http://www.w3.org/2000/svg" width="560" height="320" viewBox="0 0 560 320" role="img" aria-labelledby="cue">'
            f'<title id="cue">{escape(SCENE_KEYS[scene])}</title><rect width="560" height="320" rx="24" fill="#162238"/>'
            '<circle cx="280" cy="165" r="137" fill="#1e3447"/>' + scene_markup(scene) + '</svg>\n'
        )
        if not path.exists() or path.read_text(encoding="utf-8") != svg:
            stale.append(path.name)
            if not args.check:
                path.write_text(svg, encoding="utf-8", newline="\n")
    for code, page in PAGES.items():
        path = ROOT / page
        original = path.read_text(encoding="utf-8")
        result = update(original, code)
        if result != original:
            stale.append(page)
            if not args.check:
                path.write_text(result, encoding="utf-8", newline="\n")
    print(("Stale: " if args.check else "Updated: ") + ", ".join(stale) if stale else "All four high-yield guides are current.")
    return bool(args.check and stale)


if __name__ == "__main__":
    raise SystemExit(main())
