"""Build the original study diagrams and the chapter illustrations."""
import argparse
import hashlib
from html import escape
import json
from pathlib import Path
import re
from textwrap import wrap

from concise_guides import scene_markup

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / 'tools'
OUT = 'assets/study-reviews/storybook-illustrations'
SPEC = json.loads((TOOLS / 'storybook-illustrations.json').read_bytes())
PRIOR = json.loads((TOOLS / 'prior-module-scenes.json').read_bytes())
PALETTES = {
    '175': ('#160e2b', '#37254c', '#bea1ed'),
    '198': ('#0a2125', '#163d3d', '#8bdec7'),
    '234': ('#10182e', '#263951', '#9fd9ed'),
    '235': ('#201332', '#423057', '#ecc2e9'),
    '258': ('#251023', '#4d2943', '#efb9d7'),
}
FEATURED = {
    'nur234-m08-t01': ('nur234-m08-high-risk-pregnancy',
        'Study Hub original memory picture · The cuff and heart cue blood pressure and cardiac history. The kidney and glucose meter cue renal and metabolic risks. The calendar and twins cue prior complications and multiple gestation. The bus cues access barriers.'),
    'nur198-m01': ('nur198-m01-older-adult-story',
        'Study Hub original story illustration · The home visit moves from usual function to a new change, then to a practical plan for a safer day.'),
    'nur175-m01': ('nur175-m01-therapeutic-visit-story',
        'Study Hub original story illustration · An attentive first visit, a picture of messages passing between neurons, and a recovery plan agreed on together.'),
}

# Small drawings use a 128px square. Existing physiological symbols supply
# the rest of the palette so the illustrations stay recognizable across guides.
ICONS = {
    'heart': '<path d="M64 106S10 78 10 43C10 10 53 10 64 36c11-26 54-26 54 7 0 35-54 63-54 63Z" fill="#b64b68"/><path d="M18 62h21l10-16 13 32 12-47 11 31h25" stroke="#ffd994" fill="none"/>',
    'people': '<circle cx="42" cy="37" r="16" fill="#d79c82"/><circle cx="88" cy="37" r="16" fill="#b97a62"/><path d="M10 102V86a32 32 0 0 1 64 0v16Z" fill="#579b94"/><path d="M63 102V81a26 26 0 0 1 52 0v21Z" fill="#9c6cb3"/><path d="M39 86q25 21 51-1" fill="none" stroke="#ffd994"/>',
    'mirror': '<ellipse cx="64" cy="50" rx="33" ry="42" fill="#4a7896"/><path d="M61 93v27m16-27-3 27M45 35l22-14m-24 38 43-31" fill="none" stroke="#cde5ef"/>',
    'calendar': '<rect x="12" y="26" width="104" height="83" rx="10" fill="#284c63"/><path d="M12 50h104M36 16v26m56-26v26M34 70h13m18 0h13m18 0h10M34 88h13m18 0h13m18 0h10" stroke="#f6cf81" fill="none"/>',
    'clipboard': '<rect x="26" y="18" width="76" height="100" rx="9" fill="#377873"/><rect x="47" y="9" width="34" height="17" rx="4" fill="#e7bc77"/><path d="m39 51 5 7 9-12m-14 28 5 7 9-12m-14 28 5 7 9-12m11-44h22M64 75h22M64 97h22" stroke="#fff0c6" fill="none"/>',
    'route': '<path d="M12 104C29 84 73 108 79 83 85 59 42 63 44 42 45 29 69 22 106 21" fill="none" stroke="#83d2c0" stroke-width="13"/><path d="M12 104C29 84 73 108 79 83 85 59 42 63 44 42 45 29 69 22 106 21" fill="none" stroke="#f8d89e" stroke-width="2" stroke-dasharray="6 9"/><circle cx="104" cy="22" r="12" fill="#cc789b"/>',
    'dialogue': '<path d="M11 24h83v49H49L28 91V73H11Z" fill="#497b88"/><path d="M64 80h52v32l-13-9H64Z" fill="#9f70a2"/><path d="M28 41h47M28 55h33" stroke="#f8dda5"/>',
    'flask': '<path d="M43 12h42M53 14v40L20 99q-8 14 9 14h70q17 0 9-14L75 54V14" fill="#45758d"/><path d="M35 80q17-11 30 0t28 0l16 25H19Z" fill="#66bba6"/><circle cx="52" cy="92" r="5" fill="#fff0c0"/><circle cx="76" cy="99" r="4" fill="#fff0c0"/>',
    'pulse': '<rect x="12" y="25" width="104" height="77" rx="8" fill="#234755"/><path d="M19 66h20l9-15 11 31 13-44 10 28h26" fill="none" stroke="#98ecbf"/>',
    'monitor': '<rect x="10" y="16" width="108" height="82" rx="8" fill="#42678b"/><path d="M20 72q23-23 38-4t47-23M64 98v17m-23 0h46" fill="none" stroke="#a9e7ee"/><circle cx="94" cy="35" r="5" fill="#ffd894"/>',
    'twins': '<path d="M14 65q50-85 100 0-4 56-50 54T14 65Z" fill="#794e82"/><circle cx="43" cy="58" r="15" fill="#edac8a"/><circle cx="85" cy="58" r="15" fill="#edac8a"/><path d="M36 72 57 94l-27-7m62-15L72 94l27-7" fill="none" stroke="#f7d0a8"/>',
    'iv': '<path d="M65 8v112m-24 0h50M64 12H28v14" stroke="#f2c985" fill="none"/><rect x="15" y="23" width="45" height="58" rx="8" fill="#487b9e"/><path d="M19 56q12-10 37 1v19H19Z" fill="#91cae5"/><path d="M37 81v19q0 18 21 17" fill="none" stroke="#c9e1ef"/>',
    'placenta': '<path d="M21 69c-15-15-8-44 12-46 12-18 44-9 47-3 21-2 39 14 34 36 7 19-4 39-29 39-16 13-57 5-64-26Z" fill="#9d4d73"/><path d="M67 64 42 38m25 26 25-27M67 64l-25 19m25-19 28 16m-28-16 0 24q0 19 20 31" stroke="#f6b9be" fill="none"/>',
    'vessels': '<path d="M18 108q74-68 93-87m-71 66 2-42m27 16 35 14M41 86l-24-3m68-37 0-25" stroke="#f6b0c4" fill="none" stroke-width="8"/><path d="M19 111q78-48 96-33M67 89 62 56" stroke="#83c2e3" fill="none"/>',
    'layer': '<path d="M14 31q46 21 101-7v20q-56 25-101 9Zm0 29q46 21 101-7v20q-56 25-101 9Zm0 29q46 21 101-7v20q-56 25-101 9Z" fill="#a3618b"/><path d="M63 15v73m-12-13 12 13 12-14" fill="none" stroke="#fff0bc"/>',
    'stitch': '<path d="M18 43q44 42 92 0v48q-44-22-92 0Z" fill="#9f6585"/><path d="M22 66h84m-67-13 10 27m10-26 10 26m11-26 9 26" stroke="#ffe4a9" fill="none"/>',
    'candle': '<path d="M53 57q-23-14 6-44 21 34-6 44Z" fill="#f9c36e"/><rect x="40" y="60" width="38" height="51" rx="7" fill="#c09cbe"/><path d="M22 113h77" stroke="#e9ba82"/>',
    'glove': '<path d="M39 112 17 70q-7-18 6-16l18 17V27q0-15 11-15t10 14V61 17q0-11 10-11t10 13v42-33q4-13 13-8 6 3 6 13v39l8-10q12-8 14 4-11 34-30 46Z" fill="#659ab3"/>',
    'pill': '<path d="M85 17a26 26 0 0 1 27 43l-49 49a26 26 0 0 1-36-38z" fill="#8f57a3"/><path d="M50 49 85 17a26 26 0 0 1 27 43L85 87Z" fill="#79b7aa"/><path d="M53 42 91 80" stroke="#f9ddb7"/>',
    'glucose': '<rect x="30" y="13" width="70" height="100" rx="16" fill="#6b84b5"/><rect x="42" y="30" width="46" height="32" rx="6" fill="#183444"/><path d="M64 35q-23 27 0 25 22 0 0-25" fill="#e391a6"/><path d="M62 114v12m-8-37h22" stroke="#f9d88d"/>',
    'lantern': '<path d="M46 20q4-22 36 0m-45 4h54l-9 72H45Z" fill="#5b4762"/><path d="M54 42h20l5 44H49Z" fill="#ffd788"/><path d="M33 105h62" stroke="#ffd788"/>',
    'cell': '<path d="M11 64q0-42 42-48 47-18 63 30 14 41-15 63-39 19-68 0Q7 98 11 64Z" fill="#735982"/><circle cx="64" cy="62" r="28" fill="#bd779f"/><circle cx="72" cy="54" r="10" fill="#f1bcce"/><path d="m35 49 9-12m43 55 7-9m-65-8 9 6" stroke="#f1bcce"/>',
    'kidney': '<path d="M70 21C27-3 3 44 20 79c12 31 49 41 58 12 8-25-26-22-21-40 3-9 24-15 13-30Z" fill="#a94f72"/><path d="M64 50q28-18 49-19M62 59q21-5 32 16 9 18 9 43" fill="none" stroke="#f5b5c5"/>',
    'snake': '<path d="M17 96q5 21 33 11 24-10 6-31-32-33 5-44 12-4 31 5" fill="none" stroke="#7cc893" stroke-width="11"/><path d="M85 25q30-8 34 14l-24 12Z" fill="#9dc996"/><circle cx="106" cy="33" r="4" fill="#172325"/>',
    'map': '<path d="m13 34 30-18 36 17 36-17v76l-38 18-35-17L13 110Z" fill="#626797"/><path d="M43 17v76m34-59v76" stroke="#b8e5db"/><circle cx="76" cy="58" r="10" fill="#f5be86"/>',
    'clinic': '<path d="M13 54 64 17l51 37v59H13Z" fill="#5d7da2"/><path d="M52 112V82h24v30" fill="#24384f"/><path d="M64 36v32M48 52h32" stroke="#f7c77d" stroke-width="7"/>',
}

SCENE_OBJECTS = {
    'balance': r'weight|balance|comparing|compare',
    'water': r'intake|output|fluid|drain',
    'eye': r'vision|vision changes|glasses|pupil',
    'ear': r'hearing|ear|sound|noisy',
    'kidney': r'urine|renal|dialysis|kidney|filtration',
    'airway': r'airway|breath|oxygen|lung|swallow',
    'heart': r'heart|cardiac|comfort|pain',
    'vessels': r'circulation|bleeding|perfusion|pulse',
    'pulse': r'vital|heart rate|pulse|blood pressure|monitor|reassess',
    'brain': r'cogniti|thinking|confusion|neural|brain|mental status',
    'bones': r'fall|limb|fracture|mobility|movement',
    'calendar': r'usual|routine|history|baseline|follow-up|daily',
    'pill': r'medication|treatment|drug|prescrib',
    'clipboard': r'plan|findings|instruction|document|assessment|diagnos|check',
    'flask': r'lab|pH|culture|test|sample|electrolyte',
    'dialogue': r'ask|teach|tell|listen|answer|question|talk',
    'people': r'patient|family|caregiver|support',
    'alarm': r'new change|red flag|urgent|escalat|risk|warning',
}


def heading(lines, x, y, size, color, *, serif=False, center=False, spacing=None):
    rows = [lines] if isinstance(lines, str) else lines
    family = 'Georgia,serif' if serif else 'Arial,sans-serif'
    anchor = 'middle' if center else 'start'
    return ''.join(f'<text x="{x}" y="{y + i*(spacing or size+6)}" font-family="{family}" '
                   f'font-size="{size}" font-weight="{700 if serif else 600}" text-anchor="{anchor}" fill="{color}">{escape(line)}</text>'
                   for i, line in enumerate(rows))


def icon(name, x, y, size):
    if name in ICONS:
        return (f'<g transform="translate({x} {y}) scale({size/128:.5f})" '
                f'stroke="#f1ce9a" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g>')
    return (f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="95 20 370 270">'
            f'{scene_markup(name)}</svg>')


def tiles(seed, x, y, width, height):
    """Use offset mosaic tiles, with a stable pattern tied to the story."""
    colors = ('#c78c57', '#f5ce7e', '#ad7797', '#539b91', '#6587a8', '#7e67a0')
    cells = []
    for row in range(height//15):
        for col in range(width//16):
            v = (seed + row*41 + col*97 + row*col*31) % 113
            color = colors[v % len(colors)]
            if v % 3:
                cells.append(f'<rect x="{x+col*16}" y="{y+row*15}" width="{11+v%4}" height="{10+v%4}" '
                             f'rx="2" fill="{color}" opacity="{.25+v%7*.09:.2f}"/>')
    return ''.join(cells)


def frame(course, key, title, alt, height, content):
    base, mid, light = PALETTES[course]
    seed = int.from_bytes(hashlib.sha256(key.encode()).digest()[:3], 'big')
    edge = tiles(seed, 25, 25, 622, 30) + tiles(seed+3, 25, height-55, 622, 30)
    edge += tiles(seed+7, 25, 55, 30, height-110) + tiles(seed+11, 626, 55, 30, height-110)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="680" height="{height}" viewBox="0 0 680 {height}" '
            f'role="img" aria-labelledby="title desc"><title id="title">{escape(title)}</title><desc id="desc">{escape(alt)}</desc>'
            '<defs><linearGradient id="ink" x2="0" y2="1"><stop stop-color="' + mid +
            '"/><stop offset="1" stop-color="' + base + '"/></linearGradient><linearGradient id="gold" x2="1" y2=".6">'
            '<stop stop-color="#ffe3a1"/><stop offset=".55" stop-color="#ecc183"/><stop offset="1" stop-color="#d99b5a"/></linearGradient></defs>'
            f'<rect width="680" height="{height}" rx="24" fill="{base}"/><rect x="14" y="14" width="652" height="{height-28}" rx="20" fill="url(#ink)" stroke="#e9b575" stroke-width="2"/>'
            f'{edge}<rect x="47" y="47" width="586" height="{height-94}" rx="24" fill="{base}" stroke="{light}" stroke-opacity=".4"/>'
            f'{content}</svg>\n')


def medicine_art(course, topic, cues):
    title = topic['title']
    lines = wrap(title, 26)
    title_y = 122
    tile_y = title_y + len(lines)*47 - 8
    base, mid, accent = PALETTES[course]
    content = [heading(f'NUR {course}  ·  MODULE {topic["module"]}', 340, 83, 21, accent, center=True),
               heading(lines, 340, title_y, 39, '#fff0c9', serif=True, center=True, spacing=44)]
    for i, (name, label) in enumerate(cues):
        x = 64 + i*186
        content.extend([f'<path d="M{x} {tile_y+182}v-106a87 74 0 0 1 174 0v106z" fill="{mid}" stroke="#c89162"/>',
                        f'<circle cx="{x+87}" cy="{tile_y+72}" r="52" fill="{base}" stroke="{accent}" stroke-opacity=".55" />',
                        icon(name,x+43,tile_y+28,88),
                        heading(wrap(label,16), x+87, tile_y+134, 18, '#fff0d4', center=True, spacing=20)])
    top = tile_y+196
    for label, field in [('Recognize','recognize'), ('Nursing priority','act'), ('Remember','remember')]:
        lines = wrap(topic[field], 41, break_long_words=False)
        height = 61 + len(lines)*33
        priority = field == 'act'
        fill, ink, head = ('url(#gold)', '#2b1721', '#37172a') if priority else (mid, '#fff3db', accent)
        content.extend([f'<rect x="67" y="{top}" width="546" height="{height}" rx="15" fill="{fill}" stroke="#cc9a69" stroke-opacity=".62"/>',
                        heading(label,88,top+35,24,head,serif=True),
                        heading(lines,88,top+71,24,ink,spacing=33)])
        top += height + 14
    alt = f'{title}. ' + '; '.join(label for _, label in cues) + '. Nursing priority: ' + topic['act']
    return title, alt, top+49, ''.join(content)


def prior_art(course, number, scene_number, entry, cue):
    title, text = entry
    symbol, meaning = cue
    base, mid, accent = PALETTES[course]
    title_lines = wrap(title, 26)
    y = 122 + len(title_lines)*42
    lines = wrap(text, 41, break_long_words=False)
    props = []
    for shape, expression in SCENE_OBJECTS.items():
        if shape != symbol and (match := re.search(expression, text, re.I)):
            props.append((match.start(), shape))
    supporting = [shape for _, shape in sorted(props)[:2]]
    side_objects = []
    for x, name in zip((170, 510), supporting):
        side_objects.append(f'<circle cx="{x}" cy="{y+92}" r="40" fill="{base}" stroke="#d7a878"/>')
        side_objects.append(icon(name, x-32, y+60, 64))
    content = [
        heading(f'NUR {course}  ·  MODULE {number}  ·  SCENE {scene_number}', 340, 80, 20, accent, center=True),
        heading(title_lines, 340, 123, 38, '#ffedbf', serif=True, center=True, spacing=43),
        f'<path d="M77 {y+153}V{y+70}Q340 {y-65} 603 {y+70}v83Z" fill="{mid}" stroke="#d6a16e" stroke-width="2"/>',
        f'<circle cx="340" cy="{y+75}" r="66" fill="{base}" stroke="{accent}" stroke-width="2"/>',
        f'<path d="M103 {y+116}q42-42 82 0t76 1m158-1q36-43 76 0t82-1" fill="none" stroke="#edbf78" stroke-width="3"/>',
        ''.join(side_objects),
        icon(symbol,283,y+18,114),
        f'<rect x="85" y="{y+132}" width="510" height="40" rx="14" fill="url(#gold)"/>',
        heading(wrap(meaning, 44), 340, y+159, 22, '#331a28', serif=True, center=True, spacing=22),
        heading(lines, 84, y+210, 24, '#fff1d4', spacing=33),
    ]
    return title, f'{meaning}. {text}', y+232+len(lines)*33, ''.join(content)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    stale = []

    def write(path, content):
        previous = path.read_bytes() if path.exists() else b''
        encoded = content.encode('utf-8')
        if previous != encoded:
            stale.append(path.relative_to(ROOT).as_posix())
            if not args.check:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(encoded)

    def build(course, key, art, caption):
        title, alt, height, content = art
        relative = f'{OUT}/{key}.svg'
        write(ROOT / relative, frame(course, key, title, alt, height, content))
        return {'src': relative, 'width':680, 'height':height, 'caption':caption, 'alt':alt}

    metadata = {'topics':{}, 'prior':{}, 'openings':{}}
    uncovered = set()
    for course in ('234','235','258'):
        topics = json.loads((TOOLS/f'concise-topics-{course}.json').read_bytes())['topics']
        for topic in topics:
            key = topic['id']
            if key in SPEC['topics']:
                cues = SPEC['topics'][key]
                caption = 'Study Hub original mini infographic · ' + ' · '.join(label for _, label in cues)
                metadata['topics'][key] = build(course, key, medicine_art(course, topic, cues), caption)
            elif not any(topic.get(k) for k in ('sn','visual','handout','memory','sn_also')):
                uncovered.add(key)
    if missing := uncovered - FEATURED.keys():
        raise ValueError(f'Missing illustration specifications: {sorted(missing)}')
    for key, (name, caption) in FEATURED.items():
        relative = f'{OUT}/{name}.webp'
        if not (ROOT / relative).is_file():
            raise FileNotFoundError(relative)
        category = 'topics' if key == 'nur234-m08-t01' else 'openings'
        metadata[category][key] = {'src':relative, 'width':1122, 'height':1402, 'caption':caption}
    for course, lessons in PRIOR.items():
        assert len(SPEC['prior'][course]) == len(lessons)
        for module, lesson in enumerate(lessons, 1):
            cues = SPEC['prior'][course][module-1]
            assert len(cues) == len(lesson)
            for scene_number, (entry,cue) in enumerate(zip(lesson,cues), 1):
                key = f'nur{course}-m{module:02}-scene-{scene_number}'
                metadata['prior'][key] = build(course, key, prior_art(course, module, scene_number, entry, cue),
                                                  'Study Hub original story illustration · ' + cue[1])
    write(TOOLS/'storybook-illustration-assets.json', json.dumps(metadata, indent=2, ensure_ascii=False)+'\n')
    print(f'{len(metadata["topics"])} review pictures and {len(metadata["prior"])} story scenes, {len(stale)} files ' + ('stale' if args.check else 'written'))
    return bool(stale and args.check)


if __name__ == '__main__':
    raise SystemExit(main())
